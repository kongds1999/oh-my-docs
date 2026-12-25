#!/usr/bin/env python3
"""Force Mintlify client navigation to revalidate GitHub Pages HTML.

GitHub Pages caches each URL for 10 minutes. A full reload requests the page
URL, while in-app navigation requests the same page with `?_mint_nav=1`.
Those are separate cache entries, so a refresh can show the new article and
the next client-side visit can restore the previous HTML. Marking only the
navigation fetches as `no-cache` makes the browser revalidate them.
"""
from __future__ import annotations

import sys
from pathlib import Path

SNIPPET = """
<!-- nav-revalidate: github pages client navigation -->
<script>
(function () {
  var orig = window.fetch;
  if (!orig || window.__navRevalidate) return;
  window.__navRevalidate = true;
  window.fetch = function (input, init) {
    try {
      var url = typeof input === "string" ? input : (input && input.url) || "";
      if (url.indexOf("_mint_nav=1") !== -1) {
        if (typeof Request !== "undefined" && input instanceof Request) {
          input = new Request(input, { cache: "no-cache" });
        } else {
          init = init ? Object.assign({}, init) : {};
          init.cache = "no-cache";
        }
      }
    } catch (e) {}
    return orig.call(this, input, init);
  };
})();
</script>
"""

MARKER = "<!-- nav-revalidate: github pages client navigation -->"


def inject_file(path: Path) -> bool:
    text = path.read_text(encoding="utf-8", errors="surrogateescape")
    if MARKER in text:
        return False
    lower = text.lower()
    idx = lower.find("<head>")
    if idx != -1:
        insert_at = idx + len("<head>")
        path.write_text(text[:insert_at] + SNIPPET + text[insert_at:], encoding="utf-8", errors="surrogateescape")
        return True
    idx = lower.find("<head ")
    if idx != -1:
        insert_at = lower.find(">", idx)
        if insert_at != -1:
            path.write_text(text[: insert_at + 1] + SNIPPET + text[insert_at + 1 :], encoding="utf-8", errors="surrogateescape")
            return True
    return False


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: inject-nav-revalidate.py <site-dir>", file=sys.stderr)
        return 2
    root = Path(sys.argv[1])
    if not root.is_dir():
        print(f"not a directory: {root}", file=sys.stderr)
        return 1
    changed = 0
    skipped = 0
    for path in root.rglob("*.html"):
        if inject_file(path):
            changed += 1
        elif MARKER not in path.read_text(encoding="utf-8", errors="surrogateescape"):
            skipped += 1
            print(f"no head tag: {path.relative_to(root)}")
    print(f"injected navigation revalidation into {changed} html files under {root}")
    return 1 if skipped else 0


if __name__ == "__main__":
    raise SystemExit(main())
