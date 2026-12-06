#!/usr/bin/env python3
"""Install redirects for published news routes; never copy their content."""
import html
import sys
from pathlib import Path
from urllib.parse import quote

ORIGIN = "https://trading.hnghd.com"


def install(mirror: Path, public: Path):
    source = mirror / "news"
    destination = public / "news"
    if destination.exists() or destination.is_symlink():
        raise SystemExit("Personal Hugo build must not contain a news section")
    if not (public / "index.html").is_file():
        raise SystemExit("Personal Hugo build has no homepage")
    routes = sorted(source.rglob("index.html"))
    if len(routes) < 2 or source / "index.html" not in routes:
        raise SystemExit("Trading output must include the index and articles")
    for path in routes:
        if not path.is_file() or path.is_symlink():
            raise SystemExit("Unexpected trading article path")
        relative = path.relative_to(source)
        target = ORIGIN + "/news/" + "/".join(
            quote(part, safe="") for part in relative.parts[:-1]
        )
        if not target.endswith("/"):
            target += "/"
        url = html.escape(target, quote=True)
        output = destination / relative
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(
            '<!doctype html><html lang="zh-Hant"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<meta name="robots" content="noindex, follow">'
            '<title>市場新聞已搬遷 | Market News moved</title>'
            f'<link rel="canonical" href="{url}">'
            f'<meta http-equiv="refresh" content="0; url={url}">'
            f'<main><p>市場新聞已搬去交易站。<a href="{url}">前往市場新聞</a></p>'
            f'<p>Market News has moved. <a href="{url}">Continue to Market News</a>.</p></main></html>\n',
            encoding="utf-8",
        )
    print(f"Wrote {len(routes)} redirect-only news routes.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: redirect_personal_news.py TRADING_OUTPUT PERSONAL_OUTPUT")
    install(*(Path(arg) for arg in sys.argv[1:]))
