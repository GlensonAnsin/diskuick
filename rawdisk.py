"""Read-only random access to a disk image, a volume (\\\\.\\C:) or a whole physical disk (\\\\.\\PhysicalDriveN).

Raw Windows devices only accept reads whose offset and length are multiples of the sector size, so every
read is widened to ALIGN bytes and trimmed afterwards. Nothing in this module ever writes to a device.
"""
import ctypes
import os
import sys
from ctypes import wintypes

ALIGN = 4096
IOCTL_DISK_GET_LENGTH_INFO = 0x7405C
PHYSICAL_PREFIX = "\\\\.\\PhysicalDrive"


class DiskError(OSError):
    pass


def _device_size(f) -> int:
    """Size in bytes of an open raw device, or 0 if it cannot be asked."""
    if sys.platform != "win32":
        return 0
    import msvcrt
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.DeviceIoControl.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD,
                                    wintypes.LPVOID, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD),
                                    wintypes.LPVOID]
    k32.DeviceIoControl.restype = wintypes.BOOL
    out, got = ctypes.c_longlong(0), wintypes.DWORD(0)
    ok = k32.DeviceIoControl(msvcrt.get_osfhandle(f.fileno()), IOCTL_DISK_GET_LENGTH_INFO, None, 0,
                             ctypes.byref(out), 8, ctypes.byref(got), None)
    return out.value if ok else 0


class Source:
    """A read-only window onto `path`, starting `offset` bytes in and `length` bytes long (default: to the end)."""

    def __init__(self, path: str, offset: int = 0, length: int | None = None):
        self.path = path
        try:
            self._f = open(path, "rb", buffering=0)
        except PermissionError as e:
            raise DiskError("Access denied. Run Diskuick as administrator to read raw disks.") from e
        except OSError as e:
            raise DiskError(f"Cannot open {path}: {e}") from e
        total = _device_size(self._f) if path.startswith("\\\\.\\") else 0
        if not total:
            try:
                total = os.path.getsize(path)
            except OSError:
                total = 0
        if not total:
            self._f.seek(0, os.SEEK_END)
            total = self._f.tell()
        self.offset = offset
        self.size = max(0, (total - offset) if length is None else min(length, total - offset))

    def read(self, pos: int, n: int) -> bytes:
        """Up to n bytes at `pos` (relative to this window). Short or empty at the end or on a read error."""
        if n <= 0 or pos < 0 or pos >= self.size:
            return b""
        n = min(n, self.size - pos)
        start = self.offset + pos
        a = start // ALIGN * ALIGN
        end = -(-(start + n) // ALIGN) * ALIGN
        try:
            self._f.seek(a)
            data = self._f.read(end - a)
        except OSError:
            return b""
        return data[start - a:start - a + n]

    def window(self, offset: int, length: int | None = None) -> "Source":
        """A second reader over part of this one (used to open a partition inside a disk)."""
        return Source(self.path, self.offset + offset,
                      self.size - offset if length is None else min(length, self.size - offset))

    def close(self) -> None:
        self._f.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def physical_disks(limit: int = 32) -> list[tuple[str, int]]:
    """[(device path, size in bytes)] for each physical disk that can be opened. Needs administrator rights."""
    out = []
    if sys.platform != "win32":
        return out
    for n in range(limit):
        path = f"\\\\.\\PhysicalDrive{n}"
        try:
            with Source(path) as s:
                if s.size:
                    out.append((path, s.size))
        except DiskError:
            continue
    return out


def volume_path(letter: str) -> str:
    return f"\\\\.\\{letter.rstrip(':\\/')[:1].upper()}:"
