"""Replace only trading news pages after checking URL compatibility."""
import shutil
import sys
from pathlib import Path


def validate_tree(root):
    if root.is_symlink() or not root.is_dir():
        raise SystemExit(f"Expected a real directory: {root}")
    for path in root.rglob("*"):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise SystemExit(f"Unsupported news path: {path}")


dst, candidate = (Path(arg) / "news" for arg in sys.argv[1:])
validate_tree(dst)
validate_tree(candidate)
paths = lambda root: {p.relative_to(root) for p in root.rglob("index.html")}
old, new = paths(dst), paths(candidate)
if old != new or len(new) < 2:
    raise SystemExit(
        f"News route mismatch: missing {sorted(old-new)!r}; extra {sorted(new-old)!r}"
    )
for name in ("assets/news-v2.js", "assets/news-v2.css"):
    if not (candidate / name).is_file() or (candidate / name).stat().st_size == 0:
        raise SystemExit(f"Missing reader asset: {name}")

# Keep existing non-page compatibility assets and paths from the Pages export.
# This only runs in the unpublished build workspace; a failure cannot deploy.
shutil.copytree(candidate, dst, dirs_exist_ok=True)
readme = dst.parent / "README.md"
readme.write_text(
    "# news-site (generated, do not edit)\n\n"
    "Trading uses the standalone Quantum Blazar reader rendered from the same "
    "pinned private news archive. The personal Pages site has only redirect stubs. "
    "The VPS syncs this branch anonymously.\n",
    encoding="utf-8",
)
print(f"Trading reader replaced {len(new)} pages without changing their URLs.")
