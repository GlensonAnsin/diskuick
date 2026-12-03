import io
import os
import sqlite3
import struct
import sys
import tempfile
import threading
import unittest
import zipfile

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import carve  # noqa: E402
import rawdisk  # noqa: E402


def jpeg():
    return (b"\xff\xd8" + b"\xff\xe0" + struct.pack(">H", 16) + bytes(14)
            + b"\xff\xda" + struct.pack(">H", 8) + bytes(6) + b"\x12\x34\xff\x00\x56\xff\xd0\x78" + b"\xff\xd9")


def png():
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + b"\x00\x00\x00\x00"
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", bytes(13)) + chunk(b"IDAT", b"abc") + chunk(b"IEND", b"")


def gif():
    return (b"GIF89a" + struct.pack("<HHBBB", 1, 1, 0, 0, 0) + b"\x2c" + struct.pack("<HHHHB", 0, 0, 1, 1, 0)
            + b"\x02\x02\x44\x01\x00" + b"\x3b")


def pdf():
    return b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n%%EOF\n"


def docx():
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("[Content_Types].xml", "<x/>")
        z.writestr("word/document.xml", "<w/>" * 50)
    return b.getvalue()


def sqlite_db():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "a.db")
        con = sqlite3.connect(p)
        con.execute("create table t(x)")
        con.executemany("insert into t values (?)", [("row%d" % i,) for i in range(500)])
        con.commit()
        con.close()
        with open(p, "rb") as f:
            return f.read()


def mp4():
    ftyp = struct.pack(">I4s", 24, b"ftyp") + b"isom" + bytes(4) + b"isomiso2"
    mdat = struct.pack(">I4s", 1000, b"mdat") + bytes(992)
    moov = struct.pack(">I4s", 40, b"moov") + bytes(32)
    return ftyp + mdat + moov


def disk(items, size=64 * 1024):
    """items: [(sector_offset, bytes)] -> image bytes with zeros elsewhere."""
    img = bytearray(size)
    for sector, data in items:
        img[sector * 512:sector * 512 + len(data)] = data
    return bytes(img)


class Base(unittest.TestCase):
    def open(self, data):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        p = os.path.join(d.name, "d.img")
        with open(p, "wb") as f:
            f.write(data)
        s = rawdisk.Source(p)
        self.addCleanup(s.close)
        return s


class CarveTests(Base):
    FILES = [("jpg", jpeg), ("png", png), ("gif", gif), ("pdf", pdf), ("docx", docx),
             ("sqlite", sqlite_db), ("mp4", mp4)]

    def test_finds_each_type_with_exact_size(self):
        items, expect, sector = [], {}, 2
        for ext, make in self.FILES:
            data = make()
            items.append((sector, data))
            expect[sector * 512] = (len(data), ext)
            sector += len(data) // 512 + 2
        src = self.open(disk(items, size=sector * 512 + 4096))
        got = {c.offset: (c.size, c.ext) for c in carve.carve(src)}
        self.assertEqual(got, expect)

    def test_extracted_bytes_match(self):
        data = png()
        src = self.open(disk([(3, data)]))
        out = tempfile.TemporaryDirectory()
        self.addCleanup(out.cleanup)
        (c,) = carve.carve(src)
        with open(carve.extract(src, c, out.name), "rb") as f:
            self.assertEqual(f.read(), data)

    def test_ignores_headers_not_on_a_sector_boundary(self):
        img = bytearray(8192)
        img[1000:1000 + len(png())] = png()
        self.assertEqual(carve.carve(self.open(bytes(img))), [])

    def test_random_two_letter_headers_are_not_files(self):
        self.assertEqual(carve.carve(self.open(disk([(1, b"MZ" + bytes(200)), (3, b"BM" + bytes(100))]))), [])

    def test_a_truncated_file_is_not_reported(self):
        self.assertEqual(carve.carve(self.open(disk([(1, png()[:-20])], size=2048))), [])

    def test_skips_clusters_marked_in_use(self):
        src = self.open(disk([(4, png()), (10, jpeg())]))
        bitmap = bytearray(16)
        bitmap[0] |= 1 << 4                              # cluster 4 (sector 4 when cluster = 512) is in use
        got = carve.carve(src, bitmap=bytes(bitmap), cluster=512)
        self.assertEqual([c.ext for c in got], ["jpg"])

    def test_file_type_filter(self):
        src = self.open(disk([(1, png()), (5, jpeg())]))
        self.assertEqual([c.ext for c in carve.carve(src, types={"png"})], ["png"])

    def test_nested_header_inside_a_found_file_is_skipped(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("word/media.bin", bytes(3000))
        outer = buf.getvalue()
        src = self.open(disk([(1, outer), (3, png())], size=8192))   # the png starts inside the zip's data
        self.assertEqual([c.ext for c in carve.carve(src)], ["docx"])

    def test_cancel(self):
        ev = threading.Event()
        ev.set()
        self.assertEqual(carve.carve(self.open(disk([(1, png())])), cancel=ev), [])

    def test_progress_reports_found_count(self):
        seen = []
        carve.carve(self.open(disk([(1, png())])), progress=lambda d, t, n: seen.append((d, t, n)))
        self.assertEqual(seen[-1][2], 1)


if __name__ == "__main__":
    unittest.main()
