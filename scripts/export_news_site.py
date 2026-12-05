#!/usr/bin/env python3
"""Copy the public news pages (and the few site assets they load) from a built
Hugo/Pages output into a separate directory for the trading.hnghd.com mirror.

Only already-public rendered files are copied; nothing from the private archive.
"""
import re
import shutil
import sys
from pathlib import Path

DIRS = ["news", "assets/css"]
FILES = ["js/fuse.basic.min.js", "hnghd-logo.png", "favicon.svg", "index.json"]
OPTIONAL = ["safari-pinned-tab.svg", "og-default.jpg"]
README = """# news-site (generated, do not edit)

Rendered public copy of https://me.hnghd.com/news/ plus the assets those pages load.
Written by the `publish-news-site` job of `.github/workflows/deploy.yml` from the same
Pages artifact; the VPS syncs it anonymously to https://trading.hnghd.com/news/.
"""


def no_links(path: Path):
    for p in [path, *path.rglob("*")]:
        if p.is_symlink():
            raise SystemExit(f"Refusing symbolic link: {p}")


def news_sitemap(src: Path, dst: Path, public_base: str):
    """Write news/sitemap.xml with only the news URLs, re-hosted on public_base."""
    xml = (src / "sitemap.xml").read_text(encoding="utf-8")
    urls = []
    for block in re.findall(r"<url>.*?</url>", xml, re.S):
        loc = re.search(r"<loc>([^<]+)</loc>", block).group(1)
        m = re.match(r"https?://[^/]+(/news/.*)$", loc)
        if m:
            urls.append(block.replace(loc, public_base.rstrip("/") + m.group(1)))
    if not urls:
        raise SystemExit("No news URLs found for the news sitemap")
    (dst / "news" / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="utf-8" standalone="yes"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n",
        encoding="utf-8")
    print(f"Wrote news sitemap with {len(urls)} URLs.")


def main():
    args = sys.argv[1:]
    public_base = None
    if len(args) == 4 and args[2] == "--news-sitemap":
        public_base = args[3]
        args = args[:2]
    if len(args) != 2:
        raise SystemExit("usage: export_news_site.py PAGES_OUTPUT DESTINATION [--news-sitemap https://host]")
    src, dst = (Path(a).resolve() for a in args)
    if dst.exists() and any(dst.iterdir()):
        raise SystemExit("Destination must be empty")
    if not (src / "news" / "index.html").is_file():
        raise SystemExit("Pages output has no news/index.html")
    dst.mkdir(parents=True, exist_ok=True)
    for d in DIRS:
        no_links(src / d)
        shutil.copytree(src / d, dst / d)
    for f in FILES + [o for o in OPTIONAL if (src / o).is_file()]:
        s = src / f
        if s.is_symlink() or not s.is_file():
            raise SystemExit(f"Missing or unsafe file: {f}")
        (dst / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(s, dst / f)
    (dst / "README.md").write_text(README, encoding="utf-8")
    if public_base:
        news_sitemap(src, dst, public_base)
    pages = len(list((dst / "news").rglob("index.html")))
    if pages < 2:
        raise SystemExit("Too few news pages")
    print(f"Exported {pages} news pages plus shared assets.")


if __name__ == "__main__":
    main()
