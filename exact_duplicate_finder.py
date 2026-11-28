"""Find byte-for-byte duplicate files without modifying the scanned tree."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

CHUNK_SIZE = 1024 * 1024


def _digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(CHUNK_SIZE), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def find_duplicates(root: Path) -> tuple[list[list[str]], list[str]]:
    if not root.is_dir():
        raise ValueError(f"not a directory: {root}")
    by_size: dict[int, list[Path]] = defaultdict(list)
    issues: list[str] = []
    for current, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = [name for name in dirs if not (Path(current) / name).is_symlink()]
        for name in files:
            path = Path(current) / name
            if path.is_symlink():
                continue
            try:
                if path.is_file():
                    by_size[path.stat().st_size].append(path)
            except OSError as exc:
                issues.append(f"{path}: {exc}")
    by_hash: dict[str, list[Path]] = defaultdict(list)
    for candidates in by_size.values():
        if len(candidates) < 2:
            continue
        for path in candidates:
            try:
                by_hash[_digest(path)].append(path)
            except OSError as exc:
                issues.append(f"{path}: {exc}")
    groups = [sorted(str(path) for path in paths) for paths in by_hash.values() if len(paths) > 1]
    groups.sort(key=lambda group: tuple(group))
    return groups, issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Find exact duplicate files by SHA-256, without deleting anything")
    parser.add_argument("directory", type=Path)
    args = parser.parse_args(argv)
    try:
        groups, issues = find_duplicates(args.directory)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({"duplicate_groups": groups, "issues": issues}, ensure_ascii=False, indent=2))
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
