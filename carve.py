"""File carving: find files by their headers when the file system no longer knows about them.

This is the deep scan: it reads the raw disk (or only its unused clusters when the NTFS bitmap is known),
looks for the start of common file types at sector boundaries, and works out where each one ends from its
own structure. A carved file is assumed to sit in one piece, so a fragmented file may come out damaged.
Read-only on the source.
"""
import os
import re
import struct
import threading
from dataclasses import dataclass

CHUNK = 8 * 1024 * 1024
OVERLAP = 64
MB = 1024 * 1024

_MARKER = re.compile(rb"\xff[^\x00\xd0-\xd7]")
_BOXES = {b"ftyp", b"moov", b"mdat", b"free", b"skip", b"wide", b"pnot", b"junk", b"uuid", b"moof",
          b"sidx", b"styp", b"meta", b"udta"}
_ZIP_KINDS = ((b"word/", "docx"), (b"xl/", "xlsx"), (b"ppt/", "pptx"), (b"AndroidManifest.xml", "apk"),
              (b"META-INF/MANIFEST.MF", "jar"), (b"application/vnd.oasis.opendocument.text", "odt"))


@dataclass
class Carved:
    offset: int
    size: int
    ext: str
    state: str = "good"


# ---- sizers: each returns the file size, (size, ext), None for "need more bytes", or 0 for "not a file" ----
def _jpeg(buf, src, pos):
    if buf[:3] != b"\xff\xd8\xff":
        return 0
    i, n = 2, len(buf)
    while True:
        if i + 4 > n:
            return None
        if buf[i] != 0xFF:
            return 0
        m = buf[i + 1]
        if m == 0xD9:
            return i + 2
        if m == 0xFF:
            i += 1
            continue
        if m == 0x01 or 0xD0 <= m <= 0xD7:
            i += 2
            continue
        i += 2 + struct.unpack_from(">H", buf, i + 2)[0]
        if m == 0xDA:                                    # entropy-coded data runs to the next real marker
            j = _MARKER.search(buf, i)
            if j is None:
                return None
            i = j.start()


def _png(buf, src, pos):
    if buf[:8] != b"\x89PNG\r\n\x1a\n":
        return 0
    i = 8
    while True:
        if i + 12 > len(buf):
            return None
        length, kind = struct.unpack_from(">I4s", buf, i)
        if not kind.isalpha():
            return 0
        i += 12 + length
        if kind == b"IEND":
            return i


def _gif(buf, src, pos):
    if len(buf) < 13:
        return None
    flags = buf[10]
    i = 13 + (3 * (2 << (flags & 7)) if flags & 0x80 else 0)
    while True:
        if i >= len(buf):
            return None
        b = buf[i]
        if b == 0x3B:
            return i + 1
        if b == 0x21:
            i += 2
        elif b == 0x2C:
            if i + 10 > len(buf):
                return None
            lf = buf[i + 9]
            i += 10 + (3 * (2 << (lf & 7)) if lf & 0x80 else 0) + 1
        else:
            return 0
        while True:                                       # data sub-blocks
            if i >= len(buf):
                return None
            ln = buf[i]
            i += 1 + ln
            if ln == 0:
                break


def _pdf(buf, src, pos):
    if buf[:5] != b"%PDF-":
        return 0
    i = buf.find(b"%%EOF")
    if i < 0:
        return None
    i += 5
    while i < len(buf) and buf[i:i + 1] in (b"\r", b"\n"):
        i += 1
    return i


def _zip(buf, src, pos):
    if buf[:4] != b"PK\x03\x04":
        return 0
    i = buf.find(b"PK\x05\x06")
    while i >= 0:
        if i + 22 > len(buf):
            return None
        cd_size, cd_off, clen = struct.unpack_from("<IIH", buf, i + 12)
        if i - cd_size == cd_off:
            end = i + 22 + clen
            head = buf[:min(end, 65536)]
            ext = next((e for key, e in _ZIP_KINDS if key in head), "zip")
            return end, ext
        i = buf.find(b"PK\x05\x06", i + 4)
    return None


def _mp4(buf, src, pos):
    i, first = 0, True
    while True:
        h = src.read(pos + i, 16)
        if len(h) < 8:
            break
        size, kind = struct.unpack_from(">I4s", h)
        if kind not in _BOXES or (first and kind != b"ftyp"):
            break
        if size == 1:
            if len(h) < 16:
                break
            size = struct.unpack_from(">Q", h, 8)[0]
        if size < 8:
            break
        i += size
        first = False
    if i < 16:
        return 0
    brand = buf[8:12]
    return i, ("mov" if brand == b"qt  " else "m4a" if brand == b"M4A " else "mp4")


def _bmp(buf, src, pos):
    if len(buf) < 18:
        return None
    size, _res, _off, hdr = struct.unpack_from("<IIII", buf, 2)
    return size if _res == 0 and hdr in (12, 40, 52, 56, 108, 124) and 54 <= size <= 200 * MB else 0


def _riff(buf, src, pos):
    kind = buf[8:12]
    ext = {b"WAVE": "wav", b"AVI ": "avi", b"WEBP": "webp"}.get(kind)
    return (struct.unpack_from("<I", buf, 4)[0] + 8, ext) if ext else 0


def _sqlite(buf, src, pos):
    if len(buf) < 32:
        return None
    page = struct.unpack_from(">H", buf, 16)[0]
    page = 65536 if page == 1 else page
    pages = struct.unpack_from(">I", buf, 28)[0]
    return page * pages if page >= 512 and page & (page - 1) == 0 and pages else 0


def _7z(buf, src, pos):
    if len(buf) < 32:
        return None
    off, size = struct.unpack_from("<QQ", buf, 12)
    return 32 + off + size if off < 1 << 40 and size < 1 << 32 else 0


def _exe(buf, src, pos):
    if len(buf) < 0x40:
        return None
    pe = struct.unpack_from("<I", buf, 0x3C)[0]
    if pe < 0x40 or pe > 4096:
        return 0
    head = src.read(pos + pe, 24)
    if len(head) < 24 or head[:4] != b"PE\0\0":
        return 0
    nsec, opt = struct.unpack_from("<H", head, 6)[0], struct.unpack_from("<H", head, 20)[0]
    table = src.read(pos + pe + 24 + opt, 40 * nsec)
    end = 0
    for k in range(min(nsec, len(table) // 40)):
        raw_size, raw_ptr = struct.unpack_from("<II", table, 40 * k + 16)
        end = max(end, raw_ptr + raw_size)
    return end or 0


# (extension, magic, offset of magic inside the file, sizer, first read, cap)
SIGNATURES = [
    ("jpg", b"\xff\xd8\xff", 0, _jpeg, 1 * MB, 64 * MB),
    ("png", b"\x89PNG\r\n\x1a\n", 0, _png, 1 * MB, 64 * MB),
    ("gif", b"GIF8", 0, _gif, 1 * MB, 32 * MB),
    ("pdf", b"%PDF-", 0, _pdf, 1 * MB, 128 * MB),
    ("zip", b"PK\x03\x04", 0, _zip, 1 * MB, 256 * MB),
    ("mp4", b"ftyp", 4, _mp4, 64, 64),
    ("bmp", b"BM", 0, _bmp, 64, 64),
    ("wav", b"RIFF", 0, _riff, 64, 64),
    ("sqlite", b"SQLite format 3\x00", 0, _sqlite, 64, 64),
    ("7z", b"7z\xbc\xaf\x27\x1c", 0, _7z, 64, 64),
    ("exe", b"MZ", 0, _exe, 4096, 4096),
]


def _size_at(src, pos, sig, limit):
    ext, _magic, _off, sizer, first, cap = sig
    n = first
    while True:
        buf = src.read(pos, n)
        res = sizer(buf, src, pos) if buf else 0
        if res is None:
            if len(buf) == n and n < cap:
                n = min(n * 4, cap)
                continue
            return 0, ext
        if isinstance(res, tuple):
            res, ext = res
        return (res, ext) if 0 < res <= limit else (0, ext)


def _fully_allocated(bitmap: bytes, first_cluster: int, count: int) -> bool:
    """True if every cluster in the range is marked in use (so there is nothing deleted to find there)."""
    b0, b1 = first_cluster >> 3, (first_cluster + count) >> 3
    part = bitmap[b0:b1 + 1]
    return len(part) > 2 and part[1:-1].count(255) == len(part) - 2


def carve(src, align: int = 512, bitmap: bytes | None = None, cluster: int = 4096,
          types=None, cancel: threading.Event | None = None, progress=None) -> list[Carved]:
    """Find files by signature. With the NTFS `bitmap`, clusters still in use are skipped."""
    sigs = [s for s in SIGNATURES if types is None or s[0] in types]
    found: list[Carved] = []
    skip_until = 0
    pos = 0
    while pos < src.size:
        if cancel is not None and cancel.is_set():
            break
        if bitmap is not None and _fully_allocated(bitmap, pos // cluster, CHUNK // cluster):
            pos += CHUNK
            continue
        buf = src.read(pos, CHUNK + OVERLAP)
        if not buf:
            pos += CHUNK
            continue
        hits = []
        for sig in sigs:
            magic, moff = sig[1], sig[2]
            i = buf.find(magic)
            while i >= 0 and i < CHUNK:
                start = pos + i - moff
                if start >= 0 and start % align == 0:
                    hits.append((start, sig))
                i = buf.find(magic, i + 1)
        for start, sig in sorted(hits, key=lambda h: h[0]):
            if start < skip_until:
                continue
            if bitmap is not None:
                c = start // cluster
                if c >> 3 < len(bitmap) and bitmap[c >> 3] >> (c & 7) & 1:
                    continue
            size, ext = _size_at(src, start, sig, src.size - start)
            if size:
                found.append(Carved(start, size, ext))
                skip_until = start + size
        pos += CHUNK
        if progress:
            progress(min(pos, src.size), src.size, len(found))
    return found


def extract(src, item: Carved, dest_dir: str, index: int = 0) -> str:
    """Write one carved file into dest_dir and return its path."""
    os.makedirs(dest_dir, exist_ok=True)
    out = os.path.join(dest_dir, f"carved_{index:05d}_{item.offset:x}.{item.ext}")
    try:
        with open(out, "wb") as fh:
            done = 0
            while done < item.size:
                n = min(CHUNK, item.size - done)
                data = src.read(item.offset + done, n)
                if not data:
                    break
                fh.write(data)
                done += len(data)
    except OSError:
        try:
            os.remove(out)
        except OSError:
            pass
        raise
    return out
