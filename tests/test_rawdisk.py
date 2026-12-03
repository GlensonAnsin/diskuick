import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import rawdisk  # noqa: E402

DATA = bytes(i % 251 for i in range(20000))


class SourceTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.path = os.path.join(d.name, "d.img")
        with open(self.path, "wb") as f:
            f.write(DATA)
        self.src = rawdisk.Source(self.path)
        self.addCleanup(self.src.close)

    def test_unaligned_reads_return_the_exact_bytes(self):
        for pos, n in ((0, 10), (5, 4096), (4095, 3), (4090, 9000), (19990, 10)):
            self.assertEqual(self.src.read(pos, n), DATA[pos:pos + n], (pos, n))

    def test_reads_past_the_end_are_short_or_empty(self):
        self.assertEqual(self.src.read(19990, 100), DATA[19990:])
        self.assertEqual(self.src.read(20000, 10), b"")
        self.assertEqual(self.src.read(-1, 10), b"")
        self.assertEqual(self.src.read(0, 0), b"")

    def test_window_is_relative_and_clipped(self):
        w = self.src.window(1000, 3000)
        self.assertEqual(w.size, 3000)
        self.assertEqual(w.read(0, 20), DATA[1000:1020])
        self.assertEqual(w.read(2990, 100), DATA[3990:4000])
        w.close()

    def test_window_past_the_end_has_no_size(self):
        w = self.src.window(30000)
        self.addCleanup(w.close)
        self.assertEqual(w.size, 0)

    def test_missing_file_is_a_disk_error(self):
        with self.assertRaises(rawdisk.DiskError):
            rawdisk.Source(self.path + ".nope")

    def test_source_has_no_way_to_write(self):
        self.assertFalse(hasattr(self.src, "write"))

    def test_volume_path(self):
        self.assertEqual(rawdisk.volume_path("c:"), "\\\\.\\C:")
        self.assertEqual(rawdisk.volume_path("D"), "\\\\.\\D:")


if __name__ == "__main__":
    unittest.main()
