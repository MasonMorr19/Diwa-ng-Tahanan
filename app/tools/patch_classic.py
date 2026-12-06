#!/usr/bin/env python3
"""Make a vault-aware copy of tahanan-app.html (the six classic modules).

    python tools/patch_classic.py path/to/tahanan-app.html

Writes web/tahanan-app.html, which:
  * loads ../data/app_data.js, so the Palace Builder and Wheels use the vault's loci
    and the Chain uses the vault's chains/ notes when there are any;
  * saves to this browser's localStorage (the original expected Claude's artifact storage,
    so nothing was kept when the file was opened from disk).
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SHIM = """<script src="../data/app_data.js"></script>
<script>
/* Diwa ng Tahanan: local storage for the classic modules */
if (!window.storage) {
  window.storage = {
    get: async (k) => { const v = localStorage.getItem('tahanan:' + k); return v == null ? null : { key: k, value: v }; },
    set: async (k, v) => { localStorage.setItem('tahanan:' + k, v); return { key: k, value: v }; },
    delete: async (k) => { localStorage.removeItem('tahanan:' + k); return { key: k, deleted: true }; },
    list: async (p) => ({ keys: Object.keys(localStorage).filter((x) => x.startsWith('tahanan:' + (p || ''))).map((x) => x.slice(8)) }),
  };
}
window.TD = window.TAHANAN_DATA || null;
</script>
<style>.diwa-back{position:fixed;bottom:14px;left:14px;z-index:99;font:600 12px Inter,sans-serif;color:#0b111c;background:#c6a15b;padding:7px 12px;border-radius:999px;text-decoration:none}</style>
"""
REPL = [
    ("const LOCI = [", "const LOCI = (window.TD && TD.app.LOCI.length) ? TD.app.LOCI : ["),
    ("const PLACES = DATA.places;", "const PLACES = (window.TD && TD.app.PLACES.length) ? TD.app.PLACES : DATA.places;"),
    ("const DEFAULT_LINKS = [", "const DEFAULT_LINKS = (window.TD && TD.app.LINKS && TD.app.LINKS.length) ? TD.app.LINKS : ["),
]


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "web" / "tahanan-app.original.html")
    s = src.read_text(encoding="utf-8")
    if "Diwa ng Tahanan: local storage" in s:
        sys.exit("Already patched.")
    s = s.replace("<head>", "<head>\n" + SHIM, 1)
    for a, b in REPL:
        if a not in s:
            print("warning: did not find", a)
        s = s.replace(a, b, 1)
    s = s.replace("<body>", '<body>\n<a class="diwa-back" href="index.html">← Diwa ng Tahanan</a>', 1)
    out = HERE / "web" / "tahanan-app.html"
    out.write_text(s, encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
