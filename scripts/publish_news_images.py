#!/usr/bin/env python3
"""Stage only approved-path raster images referenced by rendered public news."""
import re
import shutil
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

PREFIX = "/news/images/"
ASSET = re.compile(r"\d{4}-\d{2}-\d{2}-(?:morning|evening)-brief/[a-z0-9][a-z0-9-]{0,79}\.(?:png|jpe?g|webp)")
MAX_BYTES = 3 * 1024 * 1024

class PublicImages(HTMLParser):
    def __init__(self, page, found):
        super().__init__(convert_charrefs=True)
        self.page = page
        self.found = found

    def handle_starttag(self, tag, attributes):
        if tag != "img":
            return
        attrs = dict(attributes)
        url = urlsplit(attrs.get("src") or "")
        if url.netloc or url.scheme or not url.path.startswith(PREFIX):
            return
        rel = url.path[len(PREFIX):]
        if not ASSET.fullmatch(rel):
            raise SystemExit(f"{self.page}: invalid news-image path")
        if not (attrs.get("alt") or "").strip():
            raise SystemExit(f"{self.page}: a managed news image needs alt text")
        self.found.add(rel)

def verified_source(root: Path, rel: str):
    group, name = rel.split("/")
    folder, source = root / group, root / group / name
    if root.is_symlink() or folder.is_symlink() or source.is_symlink() or not source.is_file():
        raise SystemExit(f"Missing or unsafe news image: {rel}")
    size = source.stat().st_size
    if size < 12 or size > MAX_BYTES:
        raise SystemExit(f"News image must be between 12 bytes and 3 MB: {rel}")
    with source.open("rb") as f:
        head = f.read(12)
    ext = source.suffix
    ok = (ext == ".png" and head.startswith(b"\x89PNG\r\n\x1a\n")) or (
        ext in {".jpg", ".jpeg"} and head.startswith(b"\xff\xd8\xff")) or (
        ext == ".webp" and head[:4] == b"RIFF" and head[8:12] == b"WEBP")
    if not ok:
        raise SystemExit(f"News image bytes do not match their extension: {rel}")
    return source

def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: publish_news_images.py ARCHIVE_CHECKOUT HUGO_OUTPUT")
    checkout = Path(sys.argv[1]).resolve()
    archive = checkout / "content" / "news" / "images"
    if any(p.is_symlink() for p in (checkout / "content", checkout / "content" / "news", archive)):
        raise SystemExit("News image source must not traverse a symbolic link")
    output = Path(sys.argv[2]).resolve() / "news"
    if not (output / "index.html").is_file():
        raise SystemExit("Expected news index was not produced by Hugo")
    found = set()
    for page in output.rglob("*.html"):
        PublicImages(page.relative_to(output), found).feed(page.read_text(encoding="utf-8"))
    sources = {rel: verified_source(archive, rel) for rel in sorted(found)}
    for rel, source in sources.items():
        target = output / "images" / rel
        if target.is_symlink() or target.parent.is_symlink() or target.parent.parent.is_symlink():
            raise SystemExit(f"Unsafe output destination for {rel}")
        if target.exists() and (not target.is_file() or target.read_bytes() != source.read_bytes()):
            raise SystemExit(f"News image would replace a different website asset: {rel}")
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            shutil.copy2(source, target)
    print(f"Published {len(sources)} referenced news images. Unreferenced archive files were not copied.")

if __name__ == "__main__":
    main()
