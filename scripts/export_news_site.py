#!/usr/bin/env python3
"""Copy the public news pages (and the few site assets they load) from a built
Hugo/Pages output into a separate directory for the trading.hnghd.com mirror.

Only already-public rendered files are copied; nothing from the private archive.
"""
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


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: export_news_site.py PAGES_OUTPUT DESTINATION")
    src, dst = (Path(a).resolve() for a in sys.argv[1:])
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
    pages = len(list((dst / "news").rglob("index.html")))
    if pages < 2:
        raise SystemExit("Too few news pages")
    print(f"Exported {pages} news pages plus shared assets.")


if __name__ == "__main__":
    main()
