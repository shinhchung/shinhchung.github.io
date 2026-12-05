#!/usr/bin/env python3
"""Copy the trusted, explicitly checked-out news archive into the Hugo build."""
import re
import shutil
import sys
from pathlib import Path

NAME = re.compile(r"(?:_index|\d{4}-\d{2}-\d{2}-(?:morning|evening)-brief)\.md")
ROOT = Path(__file__).resolve().parents[1]

def markdown(directory: Path):
    if directory.is_symlink() or not directory.is_dir():
        raise SystemExit("Required news directory is missing or is a symlink")
    files = {}
    for entry in directory.iterdir():
        if entry.is_symlink():
            raise SystemExit("Unexpected symbolic link in news directory")
        if entry.suffix == ".md":
            if not NAME.fullmatch(entry.name) or not entry.is_file():
                raise SystemExit("Unexpected news filename: " + entry.name)
            files[entry.name] = entry
    return files

def main():
    keep_legacy = len(sys.argv) == 3 and sys.argv[2] == "--retain-legacy-during-cutover"
    if len(sys.argv) != 2 and not keep_legacy:
        raise SystemExit("usage: sync_market_news.py ARCHIVE_CHECKOUT [--retain-legacy-during-cutover]")
    archive = Path(sys.argv[1]).resolve() / "content" / "news"
    destination = ROOT / "content" / "news"
    if archive == destination:
        raise SystemExit("The archive checkout must be separate from the Hugo source")
    sources = markdown(archive)
    local = markdown(destination)
    if "_index.md" not in sources or len(sources) < 2:
        raise SystemExit("Private news checkout is empty or missing its section index")
    missing = local.keys() - sources.keys()
    if missing:
        if not keep_legacy:
            raise SystemExit(f"Private archive lacks {len(missing)} legacy news files; not publishing")
        print(f"::warning::Kept {len(missing)} legacy-only news files during migration.")
    for filename, source in sources.items():
        target = destination / filename
        if target.exists() and source.read_bytes() == target.read_bytes():
            continue
        shutil.copy2(source, target)
    print(f"Copied {len(sources) - 1} news articles plus the section index.")

if __name__ == "__main__":
    main()
