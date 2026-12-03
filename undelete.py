"""Undelete for NTFS: list files whose MFT record was freed and copy their data back out.

Read-only on the source. When a file is deleted NTFS only marks its MFT record as unused and frees its
clusters; the data stays until something is written over it (and on an SSD until TRIM wipes it). So a
found file is graded by checking its clusters against the volume bitmap:
  good     every cluster is still free, the data is probably intact
  partial  some clusters have since been given to other files
  lost     all clusters are reused, or the record is inconsistent
"""
import os
import re
import struct
import threading
from dataclasses import dataclass

from mftscan import MASK48, Boot, MftError, apply_fixups, mft_extents, parse_runs, u16, u32, u64

CHUNK = 4 * 1024 * 1024
FILETIME_EPOCH = 116444736000000000
FIRST_USER_RECORD = 24
ROOT_RECORD = 5
BITMAP_RECORD = 6
ATTR_COMPRESSED, ATTR_ENCRYPTED = 0x0001, 0x4000


@dataclass
class Found:
    record: int
    name: str
    parent: int
    size: int
    deleted: bool
    mtime: float
    runs: list
    resident: bytes | None
    problem: str = ""        # "compressed", "encrypted" or "no data" when the data cannot be rebuilt
    path: str = ""
    state: str = ""          # good / partial / lost / unsupported / unknown
    free_pct: int = 0


@dataclass
class Scan:
    boot: Boot
    files: list
    dirs: dict
    bitmap: bytes | None
    clusters: int


def filetime(value: int) -> float:
    return max(0.0, (value - FILETIME_EPOCH) / 1e7)


def read_runs(src, runs, cluster: int, offset: int, n: int) -> bytes:
    """Bytes [offset, offset+n) of a file made of `runs`. Sparse and unreadable parts come back as zeros."""
    out = bytearray()
    pos = 0
    for lcn, count in runs:
        if n <= 0:
            break
        span = count * cluster
        if offset < pos + span:
            s = max(offset, pos) - pos
            take = min(span - s, n)
            if lcn is None:
                out += bytes(take)
            else:
                got = src.read(lcn * cluster + s, take)
                out += got
                if len(got) < take:
                    out += bytes(take - len(got))
            offset += take
            n -= take
        pos += span
    return bytes(out)


class Rec:
    __slots__ = ("flags", "base", "name", "parent", "fsize", "mtime", "runs", "resident",
                 "data_size", "problem", "has_list")

    def __init__(self):
        self.flags = self.base = self.parent = self.fsize = 0
        self.name = None
        self.mtime = 0.0
        self.runs = []
        self.resident = None
        self.data_size = None
        self.problem = ""
        self.has_list = False


def parse_record(raw: bytes, rl: int) -> Rec | None:
    if raw[:4] != b"FILE":
        return None
    rec = bytearray(raw)
    if not apply_fixups(rec):
        return None
    r = Rec()
    r.flags = u16(rec, 0x16)[0]
    r.base = u64(rec, 0x20)[0] & MASK48
    ns_cur = 9
    off = u16(rec, 0x14)[0]
    while off + 8 <= rl:
        atype = u32(rec, off)[0]
        if atype == 0xFFFFFFFF:
            break
        alen = u32(rec, off + 4)[0]
        if alen < 8 or off + alen > rl:
            break
        nonres = rec[off + 8]
        if atype == 0x30 and nonres == 0:
            c = off + u16(rec, off + 0x14)[0]
            if c + 0x42 <= rl:
                ns = rec[c + 0x41]
                if r.name is None or (ns_cur == 2 and ns != 2):          # prefer the long name over 8.3
                    ns_cur = ns
                    r.parent = u64(rec, c)[0] & MASK48
                    r.mtime = filetime(u64(rec, c + 0x10)[0])
                    r.fsize = u64(rec, c + 0x30)[0]
                    r.name = rec[c + 0x42:c + 0x42 + 2 * rec[c + 0x40]].decode("utf-16-le", "replace")
        elif atype == 0x20:
            r.has_list = True
        elif atype == 0x80 and rec[off + 9] == 0:                         # the unnamed data stream
            if nonres == 0:
                size, start = u32(rec, off + 0x10)[0], off + u16(rec, off + 0x14)[0]
                r.resident = bytes(rec[start:start + size])
                r.data_size = size
            elif u64(rec, off + 0x10)[0] == 0:                            # first extent only
                aflags = u16(rec, off + 0x0C)[0]
                if aflags & ATTR_ENCRYPTED:
                    r.problem = "encrypted"
                elif aflags & ATTR_COMPRESSED:
                    r.problem = "compressed"
                r.data_size = u64(rec, off + 0x30)[0]
                r.runs = parse_runs(bytes(rec[off + u16(rec, off + 0x20)[0]:off + alen]))
        off += alen
    return r


def open_boot(src) -> Boot:
    """The NTFS boot sector, from the start of the volume or (if that was wiped) from its backup at the end."""
    last = None
    for pos in [0] + [src.size - 512 * k for k in (1, 2, 3) if src.size > 512 * k]:
        try:
            return Boot(src.read(pos, 512))
        except (MftError, struct.error) as e:
            last = e
    raise MftError(str(last) if last else "not an NTFS volume")


def _mft_runs(src, boot: Boot):
    rec0 = src.read(boot.mft_lcn * boot.cluster, boot.record)
    if len(rec0) < boot.record:
        raise MftError("cannot read the MFT")
    return mft_extents(rec0, boot)


def load_bitmap(src, boot: Boot, runs, mft_size: int) -> bytes | None:
    raw = read_runs(src, runs, boot.cluster, BITMAP_RECORD * boot.record, boot.record)
    r = parse_record(raw, boot.record)
    if r is None or not r.runs or not r.data_size:
        return None
    return read_runs(src, r.runs, boot.cluster, 0, r.data_size)


def volume_bitmap(src):
    """(bitmap, cluster size) of an NTFS volume, or None if it cannot be read (used to skip files still in use)."""
    try:
        boot = open_boot(src)
        runs, size = _mft_runs(src, boot)
        bitmap = load_bitmap(src, boot, runs, size)
    except (MftError, OSError, struct.error):
        return None
    return (bitmap, boot.cluster) if bitmap else None


def path_of(dirs: dict, parent: int) -> str:
    parts, hops = [], 0
    while parent != ROOT_RECORD and hops < 64:
        d = dirs.get(parent)
        if d is None:
            parts.append("?")
            break
        parts.append(d[1])
        parent = d[0]
        hops += 1
    return "\\" + "\\".join(reversed(parts))


def used_clusters(bitmap: bytes, lcn: int, count: int) -> int:
    """How many of clusters [lcn, lcn+count) the volume bitmap says are in use."""
    b0, b1 = lcn >> 3, (lcn + count - 1) >> 3
    chunk = int.from_bytes(bitmap[b0:b1 + 1], "little") >> (lcn & 7)
    return (chunk & ((1 << count) - 1)).bit_count()


def assess(f: Found, bitmap: bytes | None, clusters: int, cluster: int) -> None:
    if f.problem and f.problem != "no data":
        f.state = "unsupported"
        return
    if f.resident is not None:
        f.state, f.free_pct = "good", 100
        return
    if not f.runs or f.problem:
        f.state = "lost"
        return
    total = used = 0
    for lcn, count in f.runs:
        if lcn is None:
            total += count
            continue
        if lcn + count > clusters:
            f.state = "lost"
            return
        total += count
        if bitmap is not None:
            used += used_clusters(bitmap, lcn, count)
    if total * cluster < f.size or total == 0:
        f.state = "lost"
    elif bitmap is None:
        f.state = "unknown"
    else:
        f.free_pct = (total - used) * 100 // total
        f.state = "good" if used == 0 else ("lost" if used == total else "partial")


def scan(src, include_live: bool = False, cancel: threading.Event | None = None, progress=None) -> Scan:
    """List deleted files (and, with include_live, the files that still exist) on an NTFS volume."""
    boot = open_boot(src)
    runs, mft_size = _mft_runs(src, boot)
    rl, cluster = boot.record, boot.cluster
    clusters = (src.size // cluster) or 1
    dirs, files = {}, []
    step = CHUNK - CHUNK % rl
    for first in range(0, mft_size, step):
        if cancel is not None and cancel.is_set():
            break
        buf = read_runs(src, runs, cluster, first, min(step, mft_size - first))
        for k in range(len(buf) // rl):
            idx = (first // rl) + k
            r = parse_record(buf[k * rl:(k + 1) * rl], rl)
            if r is None or r.base or r.name is None:
                continue
            if r.flags & 2:
                dirs[idx] = (r.parent, r.name)
                continue
            if idx < FIRST_USER_RECORD or (r.flags & 1 and not include_live):
                continue
            size = r.data_size if r.data_size is not None else r.fsize
            if not size:
                continue
            problem = r.problem or ("" if r.data_size is not None else "no data")
            files.append(Found(idx, r.name, r.parent, size, not r.flags & 1, r.mtime, r.runs,
                               r.resident, problem))
        if progress:
            progress(min(first + step, mft_size), mft_size, len(files))
    bitmap = load_bitmap(src, boot, runs, mft_size)
    for f in files:
        f.path = path_of(dirs, f.parent)
        assess(f, bitmap, clusters, cluster)
    return Scan(boot, files, dirs, bitmap, clusters)


def looks_wiped(src, boot: Boot, f: Found) -> bool:
    """True if the start of the file now reads as all zeros (typical after an SSD ran TRIM on it)."""
    if f.resident is not None or not f.runs:
        return False
    head = read_runs(src, f.runs, boot.cluster, 0, min(4096, f.size))
    return bool(head) and not any(head)


_BAD = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def safe_name(name: str) -> str:
    name = _BAD.sub("_", name).strip(" .") or "file"
    stem = name.split(".")[0].upper()
    return "_" + name if stem in {"CON", "PRN", "AUX", "NUL"} or re.fullmatch(r"(COM|LPT)\d", stem) else name


def free_name(directory: str, name: str) -> str:
    base, ext = os.path.splitext(name)
    candidate, n = os.path.join(directory, name), 1
    while os.path.exists(candidate):
        n += 1
        candidate = os.path.join(directory, f"{base} ({n}){ext}")
    return candidate


def destination_problem(dest: str, source_path: str) -> str:
    """Why `dest` is a bad place to save recovered files, or "". Saving onto the drive being recovered can
    overwrite the very data you are trying to get back."""
    m = re.fullmatch(r"\\\\\.\\([A-Za-z]):", source_path)
    if m and os.path.splitdrive(os.path.abspath(dest))[0].upper() == m.group(1).upper() + ":":
        return f"Save to a different drive than {m.group(1).upper()}: it is the one being recovered."
    return ""


def recover(src, scan_result: Scan, f: Found, dest_dir: str, keep_tree: bool = False) -> str:
    """Copy one found file to dest_dir and return the path written. Raises OSError if it cannot be saved."""
    folder = dest_dir
    if keep_tree:
        folder = os.path.join(dest_dir, *[safe_name(p) for p in f.path.split("\\") if p])
    os.makedirs(folder, exist_ok=True)
    out = free_name(folder, safe_name(f.name))
    cluster = scan_result.boot.cluster
    try:
        with open(out, "wb") as fh:
            if f.resident is not None:
                fh.write(f.resident[:f.size])
            else:
                done = 0
                while done < f.size:
                    n = min(CHUNK, f.size - done)
                    fh.write(read_runs(src, f.runs, cluster, done, n))
                    done += n
    except OSError:
        try:
            os.remove(out)
        except OSError:
            pass
        raise
    if f.mtime:
        try:
            os.utime(out, (f.mtime, f.mtime))
        except OSError:
            pass
    return out
