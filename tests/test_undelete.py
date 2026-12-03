import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import ntfs_image  # noqa: E402
import rawdisk  # noqa: E402
import undelete  # noqa: E402


class Image:
    def __init__(self, data):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "disk.img")
        with open(self.path, "wb") as f:
            f.write(data)
        self.src = rawdisk.Source(self.path)

    def close(self):
        self.src.close()
        self.dir.cleanup()


class ScanTests(unittest.TestCase):
    def setUp(self):
        self.img = Image(ntfs_image.build())
        self.addCleanup(self.img.close)

    def by_name(self, result):
        return {f.name: f for f in result.files}

    def test_lists_only_deleted_files(self):
        r = undelete.scan(self.img.src)
        self.assertEqual(set(self.by_name(r)), {"gone.txt", "tiny.txt", "reused.bin", "half.bin", "inold.txt"})

    def test_include_live_adds_existing_files(self):
        r = undelete.scan(self.img.src, include_live=True)
        names = self.by_name(r)
        self.assertIn("live.txt", names)
        self.assertFalse(names["live.txt"].deleted)

    def test_paths_follow_live_and_deleted_folders(self):
        names = self.by_name(undelete.scan(self.img.src))
        self.assertEqual(names["gone.txt"].path, "\\docs")
        self.assertEqual(names["tiny.txt"].path, "\\")
        self.assertEqual(names["inold.txt"].path, "\\olddir")

    def test_grades_by_how_much_was_overwritten(self):
        names = self.by_name(undelete.scan(self.img.src))
        self.assertEqual(names["gone.txt"].state, "good")
        self.assertEqual(names["tiny.txt"].state, "good")
        self.assertEqual(names["reused.bin"].state, "lost")
        self.assertEqual(names["half.bin"].state, "partial")
        self.assertEqual(names["half.bin"].free_pct, 50)

    def test_boot_sector_backup_is_used_when_the_first_one_is_wiped(self):
        self.img.close()
        self.img = Image(ntfs_image.build(wipe_boot=True))
        self.addCleanup(self.img.close)
        self.assertIn("gone.txt", self.by_name(undelete.scan(self.img.src)))

    def test_not_ntfs_is_reported(self):
        self.img.close()
        self.img = Image(bytes(4096))
        self.addCleanup(self.img.close)
        with self.assertRaises(undelete.MftError):
            undelete.scan(self.img.src)

    def test_cancel_stops_the_scan(self):
        import threading
        ev = threading.Event()
        ev.set()
        self.assertEqual(undelete.scan(self.img.src, cancel=ev).files, [])

    def test_wiped_data_is_detected(self):
        self.img.close()
        self.img = Image(ntfs_image.build(wipe_data=True))
        self.addCleanup(self.img.close)
        r = undelete.scan(self.img.src)
        f = self.by_name(r)["gone.txt"]
        self.assertTrue(undelete.looks_wiped(self.img.src, r.boot, f))


class RecoverTests(unittest.TestCase):
    def setUp(self):
        self.img = Image(ntfs_image.build())
        self.addCleanup(self.img.close)
        self.out = tempfile.TemporaryDirectory()
        self.addCleanup(self.out.cleanup)
        self.result = undelete.scan(self.img.src)
        self.files = {f.name: f for f in self.result.files}

    def test_recovers_exact_bytes_and_clips_to_file_size(self):
        p = undelete.recover(self.img.src, self.result, self.files["gone.txt"], self.out.name)
        with open(p, "rb") as f:
            self.assertEqual(f.read(), ntfs_image.DATA)

    def test_recovers_small_resident_file(self):
        p = undelete.recover(self.img.src, self.result, self.files["tiny.txt"], self.out.name)
        with open(p, "rb") as f:
            self.assertEqual(f.read(), b"xxxxx")

    def test_never_overwrites_an_existing_file(self):
        a = undelete.recover(self.img.src, self.result, self.files["gone.txt"], self.out.name)
        b = undelete.recover(self.img.src, self.result, self.files["gone.txt"], self.out.name)
        self.assertNotEqual(a, b)
        self.assertTrue(os.path.exists(a) and os.path.exists(b))

    def test_can_keep_the_folder_tree(self):
        p = undelete.recover(self.img.src, self.result, self.files["gone.txt"], self.out.name, keep_tree=True)
        self.assertEqual(os.path.dirname(p), os.path.join(self.out.name, "docs"))

    def test_source_image_is_untouched(self):
        def image():
            with open(self.img.path, "rb") as fh:
                return fh.read()
        before = image()
        for f in self.result.files:
            undelete.recover(self.img.src, self.result, f, self.out.name)
        self.assertEqual(image(), before)


class HelperTests(unittest.TestCase):
    def test_used_clusters_counts_bits_across_bytes(self):
        bm = bytes([0b11110000, 0b00001111, 0])
        self.assertEqual(undelete.used_clusters(bm, 4, 8), 8)
        self.assertEqual(undelete.used_clusters(bm, 0, 4), 0)
        self.assertEqual(undelete.used_clusters(bm, 2, 4), 2)

    def test_sparse_and_short_reads_become_zeros(self):
        class S:
            def read(self, pos, n):
                return b"\x01" * min(n, 4)
        out = undelete.read_runs(S(), [(None, 1), (3, 1)], 8, 4, 12)
        self.assertEqual(out, bytes(4) + b"\x01" * 4 + bytes(4))

    def test_safe_name(self):
        self.assertEqual(undelete.safe_name('a<b>:c?.txt'), "a_b__c_.txt")
        self.assertEqual(undelete.safe_name("CON.txt"), "_CON.txt")
        self.assertEqual(undelete.safe_name("..."), "file")

    def test_destination_on_the_scanned_drive_is_refused(self):
        self.assertTrue(undelete.destination_problem("C:\\recovered", "\\\\.\\C:"))
        self.assertEqual(undelete.destination_problem("D:\\recovered", "\\\\.\\C:"), "")
        self.assertEqual(undelete.destination_problem("C:\\recovered", "\\\\.\\PhysicalDrive0"), "")


if __name__ == "__main__":
    unittest.main()
