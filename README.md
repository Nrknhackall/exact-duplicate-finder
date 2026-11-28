# Exact Duplicate Finder

Find byte-for-byte duplicate files under a directory. Files are grouped by size first and then compared by streamed SHA-256. Symlinks are skipped, file contents are never changed, and nothing is deleted.

```powershell
python exact_duplicate_finder.py C:\data\photos
```

Output is JSON containing duplicate path groups and any read errors. Requires Python 3.10+ and the standard library only. Exit status is 0 on a complete scan, 1 when file errors occurred, and 2 when the root is not a directory.

Run tests with `python -m unittest discover -s tests -v`.
