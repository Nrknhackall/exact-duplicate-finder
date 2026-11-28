import tempfile
import unittest
from pathlib import Path

from exact_duplicate_finder import find_duplicates


class DuplicateFinderTests(unittest.TestCase):
    def test_finds_same_bytes_in_nested_paths(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "one.bin").write_bytes(b"same bytes")
            (root / "nested").mkdir()
            (root / "nested" / "two.bin").write_bytes(b"same bytes")
            groups, issues = find_duplicates(root)
            self.assertFalse(issues)
            self.assertEqual(len(groups), 1)
            self.assertEqual(len(groups[0]), 2)

    def test_same_size_different_contents_not_duplicate(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "a").write_bytes(b"abcd")
            (root / "b").write_bytes(b"abce")
            groups, _ = find_duplicates(root)
            self.assertEqual(groups, [])

    def test_unique_size_skips_hash_group(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "a").write_bytes(b"one")
            (root / "b").write_bytes(b"different length")
            self.assertEqual(find_duplicates(root), ([], []))

    def test_empty_files_are_duplicates(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "a").touch()
            (root / "b").touch()
            groups, _ = find_duplicates(root)
            self.assertEqual(len(groups), 1)

    def test_non_directory_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "not a directory"):
                find_duplicates(Path(temp) / "missing")


if __name__ == "__main__":
    unittest.main()
