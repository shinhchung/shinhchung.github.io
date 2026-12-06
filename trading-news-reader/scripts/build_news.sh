#!/usr/bin/env bash
# Local build only. Requires Hugo 0.160+ and Python 3. Does not publish anything.
set -euo pipefail
if [[ $# != 2 ]]; then
  echo "Usage: HUGO_BIN=hugo bash scripts/build_news.sh ARCHIVE_CHECKOUT NEW_OUTPUT_DIR" >&2; exit 2
fi
src="$(realpath -e -- "$1")"
out="$(realpath -m -- "$2")"
here="$(cd -- "$(dirname -- "$0")/.." && pwd)"
[[ ! -e "$out" && ! -L "$out" ]] || { echo "Choose a new output directory" >&2; exit 2; }
[[ -f "$src/content/news/_index.md" ]] || { echo "Archive news index missing" >&2; exit 2; }
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
mkdir -p "$work/project/content/news"
cp -R -- "$here/hugo.toml" "$here/layouts" "$here/static" "$work/project/"
python3 - "$src" "$work/project" <<'PY'
import re
import shutil
import sys
from pathlib import Path
src, dst = map(Path, sys.argv[1:])
news = src / "content" / "news"
if any(p.is_symlink() for p in (src / "content", news)):
    raise SystemExit("Unexpected news source symlink")
for x in news.iterdir():
    if x.is_symlink(): raise SystemExit("Unexpected symlink in news")
    if x.suffix != ".md": continue
    if not x.is_file() or not re.fullmatch(r"(?:_index|\d{4}-\d{2}-\d{2}-(?:morning|evening)-brief)\.md", x.name):
        raise SystemExit("Unexpected news Markdown filename")
    shutil.copyfile(x, dst / "content" / "news" / x.name)
PY
"${HUGO_BIN:-hugo}" --source "$work/project" --destination "$work/public" --minify
python3 "$here/scripts/publish_news_images.py" "$src" "$work/public"
test -f "$work/public/news/index.html" && test -f "$work/public/news/assets/news-v2.css"
mkdir -- "$out"
cp -R -- "$work/public/news" "$out/"
printf 'Built only %s/news/\n' "$out"
