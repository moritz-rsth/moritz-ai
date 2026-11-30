"""Build a deck source into one self-contained HTML file.

    python build.py <deck-source.html> <assets-dir> <out.html>

Three passes, in order:

1. Diagrams: every <!--svg:name.svg--> is replaced by the raw contents of
   <assets-dir>/name.svg (inline, so the SVG uses the page's Geist font).
2. Math: if the source contains <span class="tex">/<span class="tex-d">, it is
   run through math.mjs (KaTeX, needs `npm i katex` once). Formulas become HTML
   and the KaTeX stylesheet + fonts are inlined at <!--KATEX_CSS-->.
3. Media: every {{name.ext}} token (src="{{a.jpg}}", data-src="{{b.mp4}}") is
   replaced with the base64 data URI of <assets-dir>/name.ext.

The result needs nothing but the Google Fonts stylesheet, which falls back to
system fonts offline. Keep the source and assets next to the output so the deck
can be edited and rebuilt; the output is what gets shared.
"""

import base64
import mimetypes
import re
import subprocess
import sys
import tempfile
from pathlib import Path

if len(sys.argv) != 4:
    sys.exit(__doc__)

src, assets, out = (Path(a) for a in sys.argv[1:])
HERE = Path(__file__).resolve().parent
TOKEN = re.compile(r"\{\{([\w.\-]+)\}\}")
SVG = re.compile(r"<!--svg:([\w.\-]+)-->")


def data_uri(name: str) -> str:
    path = assets / name
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


html = src.read_text()

# 1. inline SVG diagrams
svgs = sorted(set(SVG.findall(html)))
missing = [n for n in svgs if not (assets / n).exists()]
if missing:
    sys.exit(f"missing diagrams in {assets}: {missing}")
html = SVG.sub(lambda m: (assets / m.group(1)).read_text().strip(), html)

# 2. render LaTeX
n_tex = len(re.findall(r'<span class="tex(?:-d)?">', re.sub(r"<!--[\s\S]*?-->|<style[\s\S]*?</style>|<script[\s\S]*?</script>", "", html)))
if n_tex:
    with tempfile.TemporaryDirectory() as tmp:
        # write next to the source so math.mjs finds the deck folder's node_modules
        mid_in = src.parent / f".{src.stem}.math-in.html"
        mid_out = Path(tmp) / "math-out.html"
        mid_in.write_text(html)
        try:
            r = subprocess.run(["node", str(HERE / "math.mjs"), str(mid_in), str(mid_out)])
        finally:
            mid_in.unlink(missing_ok=True)
        if r.returncode:
            sys.exit("math rendering failed (see above)")
        html = mid_out.read_text()
else:
    html = html.replace("<!--KATEX_CSS-->", "")

# 3. inline media
used = sorted(set(TOKEN.findall(html)))
missing = [n for n in used if not (assets / n).exists()]
if missing:
    sys.exit(f"missing assets in {assets}: {missing}")
html = TOKEN.sub(lambda m: data_uri(m.group(1)), html)

out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(html)
print(f"wrote {out} ({out.stat().st_size / 1e6:.2f} MB · {len(svgs)} diagrams · {n_tex} formulas · {len(used)} media inlined)")
