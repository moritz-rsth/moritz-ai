"""House-style SVG diagrams for slide decks: blocks, tokens, arrows, labels.

Write one small Python file per diagram next to the deck, import this module,
and save the result into the deck's assets folder:

    import sys; sys.path.insert(0, "<skill-dir>/scripts")
    from diagram import Diagram

    d = Diagram(1400, 440, "Prefill reads the prompt at once, decode adds one token per pass")
    a = d.block(60, 170, 360, 110, "Prefill")
    b = d.block(560, 170, 360, 110, "Decode", accent=True)
    d.arrow_between(a, b)
    d.token(240, 340, "The Eiffel Tower")
    d.save("assets/prefill-decode.svg")

The deck source embeds it with <!--svg:prefill-decode.svg-->; build.py pastes the
raw SVG in, so the diagram uses the page's Geist font and stays sharp at any size.

Sizes are in viewBox units. Keep the viewBox around 1400 wide for a full-width
diagram (≈ 700 for one half of a two-column slide): then the default label sizes
render at ≥ 18 px on a 1920×1080 screen. Don't go below `SMALL`.
"""

from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path

# Palette: the template's CSS tokens, as literal colours (SVG files can't read CSS vars when opened alone).
INK = "#0d0d0d"
INK_2 = "#3a3a3a"
MUTED = "#7a7873"
LINE = "#e4e2dc"
CARD = "#ffffff"
FILL = "#f3f2ee"          # block background: one step darker than the slide
ACCENT = "#e0218a"
ACCENT_SOFT = "rgba(224,33,138,0.10)"
OK = "#1f9d55"
BAD = "#d64545"

FONT = "Geist, ui-sans-serif, system-ui, sans-serif"
MONO = "Geist Mono, ui-monospace, monospace"

# Label sizes in viewBox units (for a ~1400-wide viewBox).
TITLE = 30   # block names
LABEL = 24   # tokens, axis names, annotations
SMALL = 19   # the floor: dimensions, units, source notes


@dataclass
class Box:
    x: float
    y: float
    w: float
    h: float

    @property
    def cx(self) -> float:
        return self.x + self.w / 2

    @property
    def cy(self) -> float:
        return self.y + self.h / 2

    @property
    def top(self) -> float:
        return self.y

    @property
    def bottom(self) -> float:
        return self.y + self.h

    @property
    def left(self) -> float:
        return self.x

    @property
    def right(self) -> float:
        return self.x + self.w


def _f(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".")


class Diagram:
    def __init__(self, width: float, height: float, description: str):
        """`description` becomes the aria-label: say what the diagram shows, in one sentence."""
        self.w, self.h, self.desc = width, height, description
        self.parts: list[str] = []

    # ---- primitives -------------------------------------------------------

    def rect(self, x, y, w, h, *, fill=FILL, stroke=INK, width=1.5, rx=12, dashed=False) -> Box:
        dash = ' stroke-dasharray="8 6"' if dashed else ""
        self.parts.append(
            f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"{dash}/>'
        )
        return Box(x, y, w, h)

    def text(self, x, y, s, *, size=LABEL, weight=400, fill=INK, anchor="middle", mono=False, italic=False):
        """y is the baseline. For vertically centred text in a box use `label_in`."""
        fam = f' font-family="{MONO}"' if mono else ""
        it = ' font-style="italic"' if italic else ""
        self.parts.append(
            f'<text x="{_f(x)}" y="{_f(y)}" text-anchor="{anchor}"{fam} font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}"{it}>{escape(s)}</text>'
        )

    def label_in(self, box: Box, s, *, size=TITLE, weight=600, fill=INK, mono=False):
        self.text(box.cx, box.cy + size * 0.35, s, size=size, weight=weight, fill=fill, mono=mono)

    def line(self, x1, y1, x2, y2, *, color=MUTED, width=2, dashed=False):
        dash = ' stroke-dasharray="8 6"' if dashed else ""
        self.parts.append(
            f'<line x1="{_f(x1)}" y1="{_f(y1)}" x2="{_f(x2)}" y2="{_f(y2)}" stroke="{color}" stroke-width="{width}"{dash}/>'
        )

    def arrow(self, x1, y1, x2, y2, *, accent=False, width=2, head=10, dashed=False):
        """Straight arrow ending exactly at (x2, y2)."""
        import math

        color = ACCENT if accent else MUTED
        ang = math.atan2(y2 - y1, x2 - x1)
        # stop the shaft at the base of the head so the tip stays sharp
        bx, by = x2 - head * math.cos(ang), y2 - head * math.sin(ang)
        self.line(x1, y1, bx, by, color=color, width=width + (0.5 if accent else 0), dashed=dashed)
        lx, ly = bx + head * 0.6 * math.cos(ang + math.pi / 2), by + head * 0.6 * math.sin(ang + math.pi / 2)
        rx_, ry_ = bx + head * 0.6 * math.cos(ang - math.pi / 2), by + head * 0.6 * math.sin(ang - math.pi / 2)
        self.parts.append(f'<path d="M{_f(lx)} {_f(ly)} L{_f(x2)} {_f(y2)} L{_f(rx_)} {_f(ry_)} Z" fill="{color}"/>')

    def arrow_between(self, a: Box, b: Box, *, accent=False, gap=8):
        """Arrow from the edge of `a` to the facing edge of `b` (horizontal or vertical, whichever separates them)."""
        if b.left >= a.right:
            self.arrow(a.right + gap, a.cy, b.left - gap, b.cy, accent=accent)
        elif a.left >= b.right:
            self.arrow(a.left - gap, a.cy, b.right + gap, b.cy, accent=accent)
        elif b.top >= a.bottom:
            self.arrow(a.cx, a.bottom + gap, b.cx, b.top - gap, accent=accent)
        else:
            self.arrow(a.cx, a.top - gap, b.cx, b.bottom + gap, accent=accent)

    # ---- house components -------------------------------------------------

    def block(self, x, y, w, h, name, *, accent=False, muted=False, size=TITLE) -> Box:
        """A model component / process step: light fill, ink outline, bold name."""
        if accent:
            box = self.rect(x, y, w, h, fill=ACCENT_SOFT, stroke=ACCENT, width=2.5)
            self.label_in(box, name, size=size, fill=ACCENT)
        elif muted:
            box = self.rect(x, y, w, h, fill="none", stroke=MUTED, dashed=True)
            self.label_in(box, name, size=size, weight=500, fill=MUTED)
        else:
            box = self.rect(x, y, w, h)
            self.label_in(box, name, size=size)
        return box

    def token(self, cx, cy, s, *, accent=False, muted=False, size=LABEL, pad=16) -> Box:
        """A token / word / value chip, centred on (cx, cy). Width follows the text length."""
        w = max(len(s) * size * 0.62 + 2 * pad, size * 2.2)
        h = size * 1.7
        stroke = ACCENT if accent else LINE
        fill = ACCENT_SOFT if accent else CARD
        box = self.rect(cx - w / 2, cy - h / 2, w, h, fill=fill, stroke=stroke, rx=8)
        color = ACCENT if accent else (MUTED if muted else INK)
        self.text(cx, cy + size * 0.35, s, size=size, weight=600 if accent else 400, fill=color, mono=True)
        return box

    def tokens(self, cx, cy, words, *, gap=12, accent: set[int] = frozenset(), size=LABEL) -> list[Box]:
        """A centred row of tokens; `accent` holds the indices to highlight."""
        widths = [max(len(s) * size * 0.62 + 32, size * 2.2) for s in words]
        x = cx - (sum(widths) + gap * (len(words) - 1)) / 2
        out = []
        for i, (s, w) in enumerate(zip(words, widths)):
            out.append(self.token(x + w / 2, cy, s, accent=i in accent, size=size))
            x += w + gap
        return out

    def note(self, x, y, s, *, accent=False, anchor="middle"):
        """A short annotation (≤ 4 words) next to the thing it explains."""
        self.text(x, y, s, size=SMALL, fill=ACCENT if accent else MUTED, anchor=anchor)

    def group(self, x, y, w, h, label=None, *, repeat=None) -> Box:
        """Dashed frame around repeated parts (e.g. one Transformer layer), optional `×N` on the right."""
        box = self.rect(x, y, w, h, fill="none", stroke=MUTED, width=1.5, rx=16, dashed=True)
        if label:
            self.text(x + 14, y - 10, label, size=SMALL, fill=MUTED, anchor="start", mono=True)
        if repeat:
            self.text(x + w + 14, box.cy + SMALL * 0.35, repeat, size=LABEL, fill=MUTED, anchor="start", mono=True)
        return box

    # ---- output -----------------------------------------------------------

    def svg(self, css_class="diagram") -> str:
        return (
            f'<svg viewBox="0 0 {_f(self.w)} {_f(self.h)}" class="{css_class}" role="img" '
            f'aria-label="{escape(self.desc)}" font-family="{FONT}">' + "".join(self.parts) + "</svg>"
        )

    def save(self, path, css_class="diagram"):
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(self.svg(css_class))
        print(f"wrote {p}")


if __name__ == "__main__":
    # Demo: the decoder-only stack, current step highlighted.
    d = Diagram(700, 620, "Decoder-only Transformer: tokens are embedded, pass N identical layers of attention and MLP, then become next-token probabilities; attention is highlighted")
    emb = d.block(200, 470, 300, 70, "Embedding")
    layer = d.group(170, 175, 360, 250, "layer", repeat="× N")
    att = d.block(200, 320, 300, 70, "Attention", accent=True)
    mlp = d.block(200, 205, 300, 70, "MLP")
    out = d.block(200, 60, 300, 70, "Softmax")
    d.tokens(350, 585, ["The", "Eiffel", "Tower"], size=SMALL)
    d.arrow_between(emb, att)
    d.arrow_between(att, mlp)
    d.arrow_between(mlp, out)
    d.save("demo-decoder.svg")
