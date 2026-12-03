"""Partition recovery: read a disk's partition table, find partitions that are missing from it, put them back.

Finding is read-only. A partition that was deleted or lost (table wiped, disk re-initialised) still has its
file system's boot sector on the disk, and that sector says how big the partition is. So the search looks
for those boot sectors (NTFS, FAT16/32, exFAT, ext2/3/4) and cross-checks them (NTFS: the MFT must be where
the boot sector says; backup boot sectors give the same answer from the other end).

Restoring only ever writes the partition table itself (MBR, or GPT header + entries and their backup).
`plan_restore` returns the exact bytes to write and never touches a disk; `apply_writes` saves the old
bytes to a backup folder first, writes, reads back to verify and asks Windows to re-read the disk.
Sectors are assumed to be 512 bytes.
"""
import json
import os
import struct
import sys
import threading
import time
import uuid
import zlib
from dataclasses import dataclass, field

SECTOR = 512
MIB = 1024 * 1024
CHUNK = 8 * MIB
GPT_ENTRIES_SECTORS = 32
GPT_SIG = b"EFI PART"
GPT_BASIC = uuid.UUID("EBD0A0A2-B9E5-4433-87C0-68B6B72699C7")
GPT_LINUX = uuid.UUID("0FC63DAF-8483-4772-8E79-3D69D8477DE4")
GPT_EFI = uuid.UUID("C12A7328-F81F-11D2-BA4B-00A0C93EC93B")
MBR_TYPES = {0x07: "NTFS/exFAT", 0x0B: "FAT32", 0x0C: "FAT32", 0x0E: "FAT16", 0x06: "FAT16", 0x04: "FAT16",
             0x01: "FAT12", 0x83: "Linux", 0x82: "Linux swap", 0xEE: "GPT protective", 0x27: "Recovery",
             0xEF: "EFI system", 0x05: "Extended", 0x0F: "Extended"}
MBR_TYPE_FOR_FS = {"NTFS": 0x07, "exFAT": 0x07, "FAT32": 0x0C, "FAT16": 0x0E, "FAT12": 0x01, "ext": 0x83}


class PartError(Exception):
    pass


@dataclass
class Part:
    start: int                       # bytes from the start of the disk
    size: int                        # bytes
    fs: str = ""                     # NTFS, FAT32, FAT16, FAT12, exFAT, ext, or "" for an unrecognised one
    label: str = ""
    in_table: bool = False
    note: str = ""
    active: bool = False             # MBR boot flag
    kind: str = ""                   # description from the table, e.g. "Basic data"
    certain: bool = True

    @property
    def end(self) -> int:
        return self.start + self.size


@dataclass
class Table:
    scheme: str = "none"             # MBR / GPT / none
    parts: list = field(default_factory=list)
    mbr: bytes = b""
    gpt_entries: list = field(default_factory=list)      # raw 128-byte records (including empty ones)
    gpt_guid: bytes = b""
    gpt_slots: int = 128
    problems: list = field(default_factory=list)


# ------------------------------------------------------------------ reading the table ----
def _gpt_header(raw: bytes):
    if len(raw) < 92 or raw[:8] != GPT_SIG:
        return None
    hsize = struct.unpack_from("<I", raw, 12)[0]
    if hsize < 92 or hsize > len(raw):
        return None
    crc = struct.unpack_from("<I", raw, 16)[0]
    body = bytearray(raw[:hsize])
    body[16:20] = bytes(4)
    return raw if zlib.crc32(bytes(body)) == crc else None


def _gpt_load(src, lba: int):
    hdr = _gpt_header(src.read(lba * SECTOR, SECTOR))
    if hdr is None:
        return None
    elba, num, esize, ecrc = struct.unpack_from("<QIII", hdr, 72)
    if esize != 128 or not 0 < num <= 4096:
        return None
    arr = src.read(elba * SECTOR, num * esize)
    if len(arr) < num * esize or zlib.crc32(arr) != ecrc:
        return None
    return hdr, [arr[i * esize:(i + 1) * esize] for i in range(num)]


def _gpt_part(e: bytes) -> Part | None:
    if len(e) < 128 or not any(e[:16]):
        return None
    first, last = struct.unpack_from("<QQ", e, 32)
    if last < first:
        return None
    kind = uuid.UUID(bytes_le=bytes(e[:16]))
    name = bytes(e[56:128]).decode("utf-16-le", "ignore").split("\x00")[0]
    desc = {GPT_BASIC: "Basic data", GPT_LINUX: "Linux", GPT_EFI: "EFI system"}.get(kind, str(kind))
    return Part(first * SECTOR, (last - first + 1) * SECTOR, label=name, in_table=True, kind=desc)


def read_table(src) -> Table:
    t = Table()
    sector0 = src.read(0, SECTOR)
    if len(sector0) < SECTOR or sector0[510:512] != b"\x55\xaa":
        t.problems.append("No valid MBR (the boot sector signature is missing).")
        t.mbr = b""
    else:
        t.mbr = sector0
    entries = []
    if t.mbr:
        for i in range(4):
            e = t.mbr[0x1BE + 16 * i:0x1CE + 16 * i]
            kind, lba, count = e[4], *struct.unpack_from("<II", e, 8)
            if kind and count:
                entries.append((kind, lba, count, e[0] == 0x80))
    if any(k == 0xEE for k, *_ in entries):
        t.scheme = "GPT"
        got = _gpt_load(src, 1)
        if got is None:
            got = _gpt_load(src, src.size // SECTOR - 1)
            t.problems.append("The primary GPT is damaged; the backup copy is used." if got
                              else "Both GPT copies are damaged.")
        if got:
            hdr, raw = got
            t.gpt_guid, t.gpt_entries, t.gpt_slots = bytes(hdr[56:72]), raw, len(raw)
            t.parts = [p for p in map(_gpt_part, raw) if p]
        return t
    if entries:
        t.scheme = "MBR"
        for kind, lba, count, active in entries:
            if kind in (0x05, 0x0F, 0x85):
                t.parts += _read_logicals(src, lba, lba)
                t.parts.append(Part(lba * SECTOR, count * SECTOR, kind="Extended", in_table=True))
            else:
                t.parts.append(Part(lba * SECTOR, count * SECTOR, label="", in_table=True, active=active,
                                    kind=MBR_TYPES.get(kind, f"type 0x{kind:02X}")))
    return t


def _read_logicals(src, first: int, base: int) -> list:
    out, lba = [], first
    for _ in range(128):
        ebr = src.read(lba * SECTOR, SECTOR)
        if len(ebr) < SECTOR or ebr[510:512] != b"\x55\xaa":
            break
        k1, s1, n1 = ebr[0x1BE + 4], *struct.unpack_from("<II", ebr, 0x1BE + 8)
        k2, s2, _ = ebr[0x1CE + 4], *struct.unpack_from("<II", ebr, 0x1CE + 8)
        if k1 and n1:
            out.append(Part((lba + s1) * SECTOR, n1 * SECTOR, in_table=True, kind="Logical " + MBR_TYPES.get(k1, "")))
        if not k2 or not s2:
            break
        lba = base + s2
    return out


# ------------------------------------------------------------------ finding lost partitions ----
def _pow2(n: int) -> bool:
    return n > 0 and n & (n - 1) == 0


def _clean_label(b: bytes) -> str:
    return b.decode("latin-1", "ignore").strip(" \x00")


def identify(src, pos: int, sector: bytes, disk_size: int) -> Part | None:
    """If `sector` (read at byte `pos`) is the first sector of a file system, describe the partition it opens."""
    if len(sector) < SECTOR:
        return None
    if sector[510:512] == b"\x55\xaa":
        if sector[3:11] == b"NTFS    ":
            return _ntfs(src, pos, sector, disk_size)
        if sector[3:11] == b"EXFAT   ":
            return _exfat(pos, sector, disk_size)
        if sector[0x52:0x5A] == b"FAT32   ":
            return _fat(pos, sector, disk_size, "FAT32", 0x47)
        if sector[0x36:0x3B] == b"FAT16" or sector[0x36:0x3B] == b"FAT12":
            return _fat(pos, sector, disk_size, sector[0x36:0x3B].decode(), 0x2B)
    return None


def _ntfs(src, pos, b, disk_size):
    bps, spc = struct.unpack_from("<H", b, 0x0B)[0], b[0x0D]
    total, mft = struct.unpack_from("<QQ", b, 0x28)[0], struct.unpack_from("<Q", b, 0x30)[0]
    if bps not in (512, 1024, 2048, 4096) or not _pow2(spc) or spc > 128 or total < 16:
        return None
    size = (total + 1) * bps                       # the backup boot sector sits one sector past `total`
    if mft * spc >= total:
        return None
    # The sector we hit is either the start of the volume or its backup copy in the last sector.
    for start, note in ((pos, ""), (pos - total * bps, "found from the backup boot sector")):
        if start >= 0 and start + size <= disk_size + bps and src.read(start + mft * spc * bps, 4) == b"FILE":
            return Part(start, size, "NTFS", note=note)
    if pos + size > disk_size + bps:
        return None
    return Part(pos, size, "NTFS", certain=False, note="boot sector only; the MFT was not found")


def _exfat(pos, b, disk_size):
    off, length = struct.unpack_from("<QQ", b, 0x40)
    shift = b[0x6C]
    if not 9 <= shift <= 12 or length < 16:
        return None
    size = length << shift
    return Part(pos, size, "exFAT") if pos + size <= disk_size + SECTOR else None


def _fat(pos, b, disk_size, fs, label_at):
    bps, spc, reserved, fats = struct.unpack_from("<HBHB", b, 0x0B)
    if bps not in (512, 1024, 2048, 4096) or not _pow2(spc) or reserved == 0 or fats not in (1, 2):
        return None
    total = struct.unpack_from("<H", b, 0x13)[0] or struct.unpack_from("<I", b, 0x20)[0]
    if total < 16:
        return None
    size = total * bps
    if pos + size > disk_size + SECTOR:
        return None
    return Part(pos, size, fs, label=_clean_label(b[label_at:label_at + 11]))


def _ext(pos, sb):
    """pos = where the superblock starts (1024 bytes into the partition)."""
    if len(sb) < 0x100 or struct.unpack_from("<H", sb, 0x38)[0] != 0xEF53:
        return None
    inodes, blocks, _, _, _, first_data, log_bs = struct.unpack_from("<IIIIIII", sb, 0)
    state, group = struct.unpack_from("<H", sb, 0x3A)[0], struct.unpack_from("<H", sb, 0x5A)[0]
    if not inodes or not blocks or log_bs > 6 or first_data > 1 or group != 0 or not 1 <= state <= 7:
        return None
    size = blocks * (1024 << log_bs)
    return Part(pos - 1024, size, "ext", label=_clean_label(sb[0x78:0x88])) if pos >= 1024 else None


def _positions_quick(disk_size: int):
    """Where partitions usually start: 1 MiB boundaries and the old cylinder-aligned sector 63 (+ n*16065)."""
    seen = set()
    n = 0
    while n * MIB < disk_size:
        seen.add(n * MIB)
        n += 1
    c = 0
    while (63 + 16065 * c) * SECTOR < disk_size:
        seen.add((63 + 16065 * c) * SECTOR)
        c += 1
    return sorted(seen)


def find_lost(src, full: bool = False, known=None, cancel: threading.Event | None = None,
              progress=None) -> list[Part]:
    """Search `src` (a whole disk) for partitions. Quick mode looks only where partitions normally start;
    full mode checks every sector. Returns every partition found; `in_table` is set for those already listed
    in `known` (the table's partitions)."""
    known_starts = {p.start for p in (known or [])}
    found: list[Part] = []
    size = src.size
    skip_until = 0

    def accept(part: Part | None) -> bool:
        nonlocal skip_until
        if part is None or part.size <= 0 or any(p.start == part.start for p in found):
            return False
        part.in_table = part.start in known_starts
        found.append(part)
        skip_until = part.end
        return True

    if not full:
        todo = _positions_quick(size)
        for i, pos in enumerate(todo):
            if cancel is not None and cancel.is_set():
                break
            if pos < skip_until:
                continue
            sec = src.read(pos, SECTOR)
            if not accept(identify(src, pos, sec, size)):
                accept(_ext(pos + 1024, src.read(pos + 1024, SECTOR)))
            if progress and i % 256 == 0:
                progress(pos, size, len(found))
        return _finish(found)

    pos = 0
    while pos < size:
        if cancel is not None and cancel.is_set():
            break
        buf = src.read(pos, CHUNK + 2 * SECTOR)
        if not buf:
            break
        for off in range(0, min(CHUNK, len(buf)), SECTOR):
            at = pos + off
            if at < skip_until:
                continue
            sec = buf[off:off + SECTOR]
            if sec[510:512] == b"\x55\xaa" and (sec[3:11] in (b"NTFS    ", b"EXFAT   ")
                                                  or sec[0x52:0x5A] == b"FAT32   " or sec[0x36:0x38] == b"FA"):
                accept(identify(src, at, sec, size))
            elif len(sec) >= 0x3A and sec[0x38:0x3A] == b"\x53\xef" and at >= 1024:
                accept(_ext(at, buf[off:off + 1024] if off + 1024 <= len(buf) else src.read(at, 1024)))
        pos += CHUNK
        if progress:
            progress(min(pos, size), size, len(found))
    return _finish(found)


def _finish(found: list) -> list:
    """Drop duplicates found via a backup boot sector and anything nested inside a more certain partition."""
    found.sort(key=lambda p: (p.start, not p.certain))
    out = []
    for p in found:
        if any(o.start < p.start < o.end for o in out):
            continue
        out.append(p)
    return out


def recoverable(found: list, table: Table) -> list:
    """The found partitions that the table does not list and that do not overlap one it does."""
    keep = []
    for p in found:
        if p.in_table:
            continue
        if any(p.start < t.end and t.start < p.end for t in table.parts):
            p.note = (p.note + "; overlaps an existing partition").strip("; ")
            continue
        keep.append(p)
    return keep


# ------------------------------------------------------------------ restoring ----
def _mbr_entry(p: Part, active: bool) -> bytes:
    kind = MBR_TYPE_FOR_FS.get(p.fs)
    if kind is None:
        raise PartError("Cannot restore a partition of unknown type.")
    start, count = p.start // SECTOR, p.size // SECTOR
    if start >= 1 << 32 or count >= 1 << 32:
        raise PartError("This partition is too big or too far into the disk for an MBR table.")
    return struct.pack("<B3sB3sII", 0x80 if active else 0, b"\xfe\xff\xff", kind, b"\xfe\xff\xff", start, count)


def _crc(data: bytes) -> int:
    return zlib.crc32(data) & 0xFFFFFFFF


def _gpt_entry(p: Part) -> bytes:
    kind = {"ext": GPT_LINUX}.get(p.fs, GPT_BASIC)
    name = (p.label or "Recovered").encode("utf-16-le")[:72]
    first, last = p.start // SECTOR, p.end // SECTOR - 1
    return (kind.bytes_le + uuid.uuid4().bytes_le + struct.pack("<QQQ", first, last, 0)
            + name.ljust(72, b"\x00"))


def _gpt_header_bytes(my: int, alt: int, total: int, guid: bytes, entries_lba: int, entries: bytes, slots: int) -> bytes:
    h = bytearray(SECTOR)
    h[0:8] = GPT_SIG
    struct.pack_into("<IIIIQQQQ", h, 8, 0x00010000, 92, 0, 0, my, alt, 34, total - 34)
    h[56:72] = guid
    struct.pack_into("<QIII", h, 72, entries_lba, slots, 128, _crc(entries))
    struct.pack_into("<I", h, 16, _crc(bytes(h[:92])))
    return bytes(h)


def plan_restore(table: Table, disk_size: int, new: list, active_first: bool = False) -> tuple[str, list]:
    """Work out the bytes that add `new` partitions to the table. Returns (scheme, [(byte offset, bytes)]).
    Raises PartError if it cannot be done safely. Touches nothing."""
    if not new:
        raise PartError("Nothing to restore.")
    for i, p in enumerate(new):
        if p.start % SECTOR or p.size % SECTOR or p.start < 0 or p.end > disk_size:
            raise PartError("A partition does not fit on this disk.")
        for q in list(table.parts) + new[:i]:
            if p.start < q.end and q.start < p.end:
                raise PartError("A partition overlaps one that is already in the table.")
    total = disk_size // SECTOR
    scheme = table.scheme
    if scheme == "none":
        scheme = "GPT" if disk_size > 2 * 1024 ** 4 or len(new) > 4 else "MBR"
    if scheme == "MBR":
        if any(p.start < SECTOR for p in new):
            raise PartError("A partition cannot start inside the first sector.")
        base = bytearray(table.mbr if table.mbr else bytes(SECTOR))
        if not table.mbr:
            base[0x1B8:0x1BC] = os.urandom(4)
        slots = [i for i in range(4) if not (base[0x1BE + 16 * i + 4] and any(base[0x1BE + 16 * i + 8:0x1BE + 16 * i + 16]))]
        if len(slots) < len(new):
            raise PartError("The MBR has no free primary entries for these partitions.")
        for n, (slot, p) in enumerate(zip(slots, new)):
            base[0x1BE + 16 * slot:0x1CE + 16 * slot] = _mbr_entry(p, active_first and n == 0)
        base[510:512] = b"\x55\xaa"
        return "MBR", [(0, bytes(base))]
    if total < 2048:
        raise PartError("The disk is too small for a GPT.")
    if any(p.start < 34 * SECTOR or p.end > (total - 33) * SECTOR for p in new):
        raise PartError("A partition lies outside the area a GPT disk can use.")
    raw = list(table.gpt_entries) or [bytes(128)] * 128
    free = [i for i, e in enumerate(raw) if not any(e[:16])]
    if len(free) < len(new):
        raise PartError("The GPT has no free entries for these partitions.")
    for slot, p in zip(free, new):
        raw[slot] = _gpt_entry(p).ljust(len(raw[slot]), b"\x00")
    arr = b"".join(raw)
    guid = table.gpt_guid or uuid.uuid4().bytes_le
    esectors = -(-len(arr) // SECTOR)
    padded = arr.ljust(esectors * SECTOR, b"\x00")
    prot = bytearray(SECTOR)
    prot[0x1BE:0x1CE] = struct.pack("<B3sB3sII", 0, b"\x00\x02\x00", 0xEE, b"\xff\xff\xff", 1, min(total - 1, 0xFFFFFFFF))
    prot[510:512] = b"\x55\xaa"
    primary = _gpt_header_bytes(1, total - 1, total, guid, 2, arr, len(raw))
    backup = _gpt_header_bytes(total - 1, 1, total, guid, total - 1 - esectors, arr, len(raw))
    return "GPT", [(0, bytes(prot)), (SECTOR, primary), (2 * SECTOR, padded),
                   ((total - 1 - esectors) * SECTOR, padded), ((total - 1) * SECTOR, backup)]


def write_at(path: str, offset: int, data: bytes) -> None:
    """Write whole sectors at `offset` of a disk or image."""
    if offset % SECTOR or len(data) % SECTOR:
        raise PartError("Writes must be whole sectors.")
    with open(path, "r+b", buffering=0) as f:
        f.seek(offset)
        f.write(data)
        f.flush()
        try:
            os.fsync(f.fileno())
        except OSError:
            pass


def _refresh(path: str) -> None:
    """Ask Windows to re-read the partition table of a physical disk."""
    if sys.platform != "win32" or not path.startswith("\\\\.\\PhysicalDrive"):
        return
    import ctypes
    import msvcrt
    from ctypes import wintypes
    with open(path, "rb", buffering=0) as f:
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        got = wintypes.DWORD(0)
        k32.DeviceIoControl(msvcrt.get_osfhandle(f.fileno()), 0x70140, None, 0, None, 0, ctypes.byref(got), None)


def apply_writes(path: str, writes: list, backup_dir: str) -> str:
    """Back up what is about to be replaced, write, read back and verify. Returns the backup folder."""
    stamp = os.path.join(backup_dir, "partition-backup-" + time.strftime("%Y%m%d-%H%M%S"))
    os.makedirs(stamp, exist_ok=True)
    manifest = []
    with open(path, "rb", buffering=0) as f:
        for i, (off, data) in enumerate(writes):
            f.seek(off)
            old = f.read(len(data))
            name = f"{i}_{off}.bin"
            with open(os.path.join(stamp, name), "wb") as o:
                o.write(old)
            manifest.append({"offset": off, "length": len(data), "file": name})
    with open(os.path.join(stamp, "manifest.json"), "w", encoding="utf-8") as m:
        json.dump({"device": path, "writes": manifest}, m, indent=1)
    for off, data in writes:
        write_at(path, off, data)
    with open(path, "rb", buffering=0) as f:
        for off, data in writes:
            f.seek(off)
            if f.read(len(data)) != data:
                raise PartError(f"Verification failed at byte {off}. The original sectors are saved in {stamp}.")
    _refresh(path)
    return stamp


def undo_writes(backup_dir: str) -> None:
    """Put the sectors saved by apply_writes back."""
    with open(os.path.join(backup_dir, "manifest.json"), encoding="utf-8") as m:
        meta = json.load(m)
    for w in meta["writes"]:
        with open(os.path.join(backup_dir, w["file"]), "rb") as f:
            write_at(meta["device"], w["offset"], f.read())
    _refresh(meta["device"])
