#!/usr/bin/env python3
"""
Moog One rear-I/O reference label: community recreation.

Generates a printable strip that sits on top of the Moog One's rear rail and
shows which jack is below each label (read from the player's seat; POWER is at
the player's left).

Layout was measured with a tape measure laid along an original label installed
on a Moog One (29.24 x 0.485 in; printed at 0.45 in tall with
the empty top band trimmed).  Positions are stored as tape readings and
scaled by --length-in, so the whole layout can be rescaled from one number.

Usage:
    python3 make_decal.py [--length-in 29.24] [--height-in 0.45]

Outputs go to ../output/.  Requires: fonttools, reportlab, pypdf.
"""
import argparse
import os
from io import BytesIO

from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from reportlab.pdfgen import canvas as rl_canvas
from pypdf import PdfWriter, PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "output"))
FONT_PATH = os.path.join(HERE, "fonts", "Jost-Medium.ttf")

MM_PER_IN = 25.4
PT_PER_MM = 72.0 / MM_PER_IN

# --------------------------------------------------------------------------
# Measured layout: tape-measure readings (inches) taken with a tape laid along
# an original label installed on a Moog One.  Each reading was interpolated
# between the nearest inch marks in close-up photos; overlapping photos were
# averaged.  POWER and ON/OFF were hidden under the tape and come from an
# earlier close-up, scaled from the MAIN OUT group next to them.
# --------------------------------------------------------------------------
TAPE_LEFT_END = 0.46      # left (POWER) end of label
TAPE_RIGHT_END = 29.70    # right (SUST) end of label
MEASURED_HEIGHT_IN = 0.485   # original label; sets text size and line weights
DEFAULT_HEIGHT_IN = 0.45     # printed strip: original with the empty top band trimmed

# Each group: header text, box edges (left, right) or None for loose labels,
# and labels [(text, tape reading)].  Labels are regularised to equal spacing
# within each group.
GROUPS = [
    dict(header=None, box=None, labels=[("POWER", 2.596)], loose=True),
    dict(header=None, box=None, labels=[("ON/OFF", 3.731)], loose=True),
    dict(header="MAIN OUT", box=(4.248, 5.974),
         labels=[("MAIN R", 4.716), ("MAIN L", 5.486)]),
    dict(header="SUB OUT", box=(5.974, 7.744),
         labels=[("SUB R", 6.485), ("SUB L", 7.287)]),
    dict(header="INSERT", box=(8.013, 11.518),
         labels=[("4", 8.457), ("3", 9.298), ("2", 10.156), ("1", 11.044)]),
    dict(header="EXT INPUT", box=(11.754, 14.420),
         labels=[("LINE", 12.181), ("XLR", 13.096), ("TRIM", 13.950)]),
    dict(header="CV OUT", box=(14.466, 17.868),
         labels=[("4", 14.997), ("3", 15.770), ("2", 16.560), ("1", 17.365)]),
    dict(header="CV IN", box=(17.868, 19.589),
         labels=[("2", 18.350), ("1", 19.145)]),
    dict(header="MIDI", box=(20.200, 22.963),
         labels=[("OUT", 20.595), ("THRU", 21.582), ("IN", 22.568)]),
    dict(header="COMM", box=(23.346, 26.058),
         labels=[("USB", 23.844), ("DRIVE", 24.692), ("LAN", 25.572)]),
    dict(header="PEDALS", box=(26.568, 29.118),
         labels=[("EXP 2", 27.044), ("EXP 1", 27.855), ("SUST", 28.639)]),
]
REF_LEFT_END, REF_RIGHT_END = TAPE_LEFT_END, TAPE_RIGHT_END

# Vertical layout as fractions of the original label height (0 = rear edge,
# 1 = player edge).  Content is anchored to the player edge; a shorter strip
# just trims the empty band along the rear edge.
V_LINE = 0.370
V_LOOSE_BASE, V_LOOSE_CAP = V_LINE + 0.075, 0.150   # POWER, ON/OFF: same line as headers
V_HEAD_CAP = 0.150
V_LABEL_BASE, V_LABEL_CAP = 0.743, 0.185
V_STROKE = 0.022
V_HEAD_GAP = 0.20          # gap between header text and bracket line

THEMES = {
    "dark":  dict(bg=(0x46, 0x46, 0x48), ink=(0xEC, 0xEC, 0xEC), outline=None),
    "light": dict(bg=(0xFF, 0xFF, 0xFF), ink=(0x10, 0x10, 0x10), outline=(0x99, 0x99, 0x99)),
}


# --------------------------------------------------------------------------
# Text -> outlines
# --------------------------------------------------------------------------
class _Rec(BasePen):
    def __init__(self, gs):
        super().__init__(gs)
        self.ops = []
        self._cur = (0, 0)

    def _moveTo(self, p):
        self.ops.append(("M", p)); self._cur = p

    def _lineTo(self, p):
        self.ops.append(("L", p)); self._cur = p

    def _curveToOne(self, a, b, c):
        self.ops.append(("C", a, b, c)); self._cur = c

    def _qCurveToOne(self, q, p):
        p0 = self._cur
        c1 = (p0[0] + 2 / 3 * (q[0] - p0[0]), p0[1] + 2 / 3 * (q[1] - p0[1]))
        c2 = (p[0] + 2 / 3 * (q[0] - p[0]), p[1] + 2 / 3 * (q[1] - p[1]))
        self.ops.append(("C", c1, c2, p)); self._cur = p

    def _closePath(self):
        self.ops.append(("Z",))


class Font:
    def __init__(self, path):
        self.tt = TTFont(path)
        self.upm = self.tt["head"].unitsPerEm
        self.cap = self.tt["OS/2"].sCapHeight
        self.gs = self.tt.getGlyphSet()
        self.cmap = self.tt.getBestCmap()
        self.hmtx = self.tt["hmtx"]
        self._cache = {}

    def _glyph(self, ch):
        name = self.cmap[ord(ch)]
        if name not in self._cache:
            pen = _Rec(self.gs)
            self.gs[name].draw(pen)
            self._cache[name] = (pen.ops, self.hmtx[name][0])
        return self._cache[name]

    def width(self, text, cap_mm, track=0.0):
        s = cap_mm / self.cap
        w = sum(self._glyph(c)[1] for c in text) * s
        return w + track * cap_mm * (len(text) - 1)

    def outline(self, text, cx, base, cap_mm, track=0.0):
        """Ops in mm for text centred at cx with baseline at y=base (y down)."""
        s = cap_mm / self.cap
        x = cx - self.width(text, cap_mm, track) / 2
        out = []
        for c in text:
            ops, adv = self._glyph(c)
            for op in ops:
                if op[0] == "Z":
                    out.append(op)
                else:
                    out.append((op[0],) + tuple((x + px * s, base - py * s) for px, py in op[1:]))
            x += adv * s + track * cap_mm
        return out


# --------------------------------------------------------------------------
# Layout -> primitives (mm, origin at label's top-left, y down)
# --------------------------------------------------------------------------
def build_layout(length_mm, height_mm, font):
    k = length_mm / (REF_RIGHT_END - REF_LEFT_END)
    X = lambda u: (u - REF_LEFT_END) * k
    # Text and lines are sized from the original label height (scaled with
    # length); the strip itself is height_mm, trimmed from the rear edge.
    H = MEASURED_HEIGHT_IN * MM_PER_IN * k / MM_PER_IN
    trim = H - height_mm
    stroke = V_STROKE * H
    prims, occupied, table = [], [], []
    track = 0.04

    for g in GROUPS:
        pos = [X(p) for _, p in g["labels"]]
        n = len(pos)
        if n > 1:  # regularise to equal spacing (least squares)
            idx = list(range(n)); mi = sum(idx) / n; mp = sum(pos) / n
            pitch = sum((i - mi) * (p - mp) for i, p in zip(idx, pos)) / sum((i - mi) ** 2 for i in idx)
            pos = [mp + (i - mi) * pitch for i in idx]
        center = sum(pos) / n
        table += [(g["header"] or "", t, x) for (t, _), x in zip(g["labels"], pos)]

        if g.get("loose"):
            for (text, _), x in zip(g["labels"], pos):
                cap = V_LOOSE_CAP * H
                prims.append(("text", font.outline(text, x, V_LOOSE_BASE * H - trim, cap, track)))
                w = font.width(text, cap, track)
                occupied.append((x - w / 2, x + w / 2))
            continue

        for (text, _), x in zip(g["labels"], pos):
            prims.append(("text", font.outline(text, x, V_LABEL_BASE * H - trim, V_LABEL_CAP * H, track)))

        bl, br = X(g["box"][0]), X(g["box"][1])
        occupied.append((bl, br))
        hcap = V_HEAD_CAP * H
        hw = font.width(g["header"], hcap, track * 1.5)
        hbase = V_LINE * H + hcap / 2 - trim
        prims.append(("text", font.outline(g["header"], center, hbase, hcap, track * 1.5)))
        gap = V_HEAD_GAP * H
        yl = V_LINE * H - trim
        prims.append(("line", (bl, yl), (center - hw / 2 - gap, yl), stroke))
        prims.append(("line", (center + hw / 2 + gap, yl), (br, yl), stroke))
        for xv in (bl, br):
            prims.append(("vline", xv, yl - stroke / 2, stroke))   # to bottom edge (+bleed)
    return prims, occupied, table


def find_breaks(length_mm, occupied, max_seg):
    occ = sorted(occupied)
    gaps, cur = [], 0.0
    for a, b in occ:
        if a - cur > 4:
            gaps.append((cur + a) / 2)
        cur = max(cur, b)
    gaps = [g for g in gaps if 5 < g < length_mm - 5]
    from itertools import combinations
    for n in range(1, len(gaps) + 2):
        best = None
        for br in combinations(gaps, n - 1):
            edges = [0.0, *br, length_mm]
            segs = [b - a for a, b in zip(edges, edges[1:])]
            if max(segs) <= max_seg:
                score = (max(segs), sum(x * x for x in segs))
                if best is None or score < best[0]:
                    best = (score, edges)
        if best:
            return best[1]
    raise SystemExit("Could not split label into page-sized segments")


# --------------------------------------------------------------------------
# Renderers
# --------------------------------------------------------------------------
def _rgb(c):
    return "#%02x%02x%02x" % c


def write_svg(path, prims, L, H, theme):
    t = THEMES[theme]
    ink = _rgb(t["ink"])
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{L:.3f}mm" height="{H:.3f}mm" '
        f'viewBox="0 0 {L:.3f} {H:.3f}">',
        f'<title>Moog One rear I/O label ({L / MM_PER_IN:.2f} x {H / MM_PER_IN:.3f} in)</title>',
        f'<rect x="0" y="0" width="{L:.3f}" height="{H:.3f}" fill="{_rgb(t["bg"])}"'
        + (f' stroke="{_rgb(t["outline"])}" stroke-width="0.2"' if t["outline"] else "") + "/>",
        f'<g fill="{ink}" stroke="none">',
    ]
    for p in prims:
        if p[0] == "text":
            d = []
            for op in p[1]:
                if op[0] == "Z":
                    d.append("Z")
                else:
                    d.append(op[0] + " ".join(f"{x:.3f} {y:.3f}" for x, y in op[1:]))
            parts.append(f'<path d="{"".join(d)}"/>')
    parts.append("</g>")
    # bracket lines as filled rectangles (renders the same in every SVG tool)
    parts.append(f'<g fill="{ink}" stroke="none">')
    for p in prims:
        if p[0] == "line":
            (x1, y1), (x2, _), w = p[1], p[2], p[3]
            parts.append(f'<rect x="{x1:.3f}" y="{y1 - w / 2:.3f}" width="{x2 - x1:.3f}" height="{w:.3f}"/>')
        elif p[0] == "vline":
            x, y0, w = p[1], p[2], p[3]
            parts.append(f'<rect x="{x - w / 2:.3f}" y="{y0:.3f}" width="{w:.3f}" height="{H - y0:.3f}"/>')
    parts.append("</g></svg>")
    with open(path, "w") as f:
        f.write("\n".join(parts))


class PdfDraw:
    """Draws mm-based primitives onto a reportlab canvas (y down, origin top-left of page)."""

    def __init__(self, c, page_h_mm):
        self.c = c
        self.ph = page_h_mm

    def P(self, x, y):
        return x * PT_PER_MM, (self.ph - y) * PT_PER_MM

    def rect(self, x, y, w, h, fill=None, stroke=None, lw=0.2):
        c = self.c
        if fill: c.setFillColorRGB(*[v / 255 for v in fill])
        if stroke:
            c.setStrokeColorRGB(*[v / 255 for v in stroke]); c.setLineWidth(lw * PT_PER_MM)
        px, py = self.P(x, y + h)
        c.rect(px, py, w * PT_PER_MM, h * PT_PER_MM, stroke=1 if stroke else 0, fill=1 if fill else 0)

    def line(self, x1, y1, x2, y2, w, color):
        c = self.c
        c.setStrokeColorRGB(*[v / 255 for v in color]); c.setLineWidth(w * PT_PER_MM); c.setLineCap(0)
        c.line(*self.P(x1, y1), *self.P(x2, y2))

    def ops(self, ops, color, dx=0, dy=0):
        c = self.c
        p = c.beginPath()
        for op in ops:
            if op[0] == "M": p.moveTo(*self.P(op[1][0] + dx, op[1][1] + dy))
            elif op[0] == "L": p.lineTo(*self.P(op[1][0] + dx, op[1][1] + dy))
            elif op[0] == "C":
                a, b, d = [self.P(x + dx, y + dy) for x, y in op[1:]]
                p.curveTo(*a, *b, *d)
            elif op[0] == "Z": p.close()
        c.setFillColorRGB(*[v / 255 for v in color])
        c.drawPath(p, stroke=0, fill=1, fillMode=1)  # non-zero winding

    def text(self, font, s, cx, base, cap, color=(0, 0, 0), align="center"):
        w = font.width(s, cap)
        if align == "left": cx += w / 2
        elif align == "right": cx -= w / 2
        self.ops(font.outline(s, cx, base, cap), color)

    def strip(self, prims, theme, ox, oy, x0, x1, H, bleed):
        """Draw the label region x0..x1 at page position (ox, oy) = location of x0 / top edge."""
        t = THEMES[theme]
        c = self.c
        c.saveState()
        b = bleed if theme == "dark" else 0
        clip = c.beginPath()
        cx, cy = self.P(ox - b, oy + H + b)
        clip.rect(cx, cy, (x1 - x0 + 2 * b) * PT_PER_MM, (H + 2 * b) * PT_PER_MM)
        c.clipPath(clip, stroke=0, fill=0)
        self.rect(ox - b, oy - b, x1 - x0 + 2 * b, H + 2 * b, fill=t["bg"])
        dx, dy = ox - x0, oy
        for p in prims:
            if p[0] == "text":
                self.ops(p[1], t["ink"], dx, dy)
            elif p[0] == "line":
                (a, ya), (bb, yb), w = p[1], p[2], p[3]
                self.line(a + dx, ya + dy, bb + dx, yb + dy, w, t["ink"])
            elif p[0] == "vline":
                x, y0, w = p[1], p[2], p[3]
                self.line(x + dx, y0 + dy, x + dx, H + b + dy, w, t["ink"])
        c.restoreState()
        if t["outline"]:
            self.rect(ox, oy, x1 - x0, H, stroke=t["outline"], lw=0.15)

    def crop_marks(self, x, y, w, h, off=2.5, ln=3.5):
        k = (0, 0, 0)
        for cx in (x, x + w):
            for cy, sgn in ((y, -1), (y + h, 1)):
                self.line(cx, cy + sgn * off, cx, cy + sgn * (off + ln), 0.12, k)
        for cy in (y, y + h):
            for cx, sgn in ((x, -1), (x + w, 1)):
                self.line(cx + sgn * off, cy, cx + sgn * (off + ln), cy, 0.12, k)

    def calibration(self, font, x, y):
        k = (0, 0, 0)
        self.rect(x, y, MM_PER_IN, MM_PER_IN, stroke=k, lw=0.25)
        self.text(font, "1 INCH", x + MM_PER_IN / 2, y + MM_PER_IN / 2 + 1.2, 2.4, k)
        bx = x + MM_PER_IN + 8
        self.line(bx, y + MM_PER_IN, bx + 50, y + MM_PER_IN, 0.25, k)
        for i in range(0, 51, 5):
            tl = 4 if i % 10 == 0 else 2
            self.line(bx + i, y + MM_PER_IN, bx + i, y + MM_PER_IN - tl, 0.2, k)
        self.text(font, "50 MM", bx + 25, y + MM_PER_IN - 6, 2.4, k)


def note_lines(L, H):
    return [
        f"Label size: {L / MM_PER_IN:.2f} x {H / MM_PER_IN:.3f} in  ({L:.1f} x {H:.1f} mm).  "
        "Print at 100% / Actual Size - check the 1-inch square before cutting.",
        "Reads from the player's seat: POWER is on the left.  Place on the top of the rear rail "
        "so each label sits directly above its jack.",
    ]


def make_fullsize_pdf(path, prims, L, H, font, bleed=2.0):
    margin = 18.0
    pw, ph = L + 2 * margin, H + 2 * margin + 45
    buf = BytesIO()
    c = rl_canvas.Canvas(buf, pagesize=(pw * PT_PER_MM, ph * PT_PER_MM), invariant=1)
    c.setTitle("Moog One rear I/O label - full size")
    for theme in ("dark", "light"):
        d = PdfDraw(c, ph)
        d.strip(prims, theme, margin, margin, 0, L, H, bleed)
        d.crop_marks(margin, margin, L, H)
        y = margin + H + 10
        for ln in note_lines(L, H):
            d.text(font, ln.upper(), margin, y, 2.2, (0, 0, 0), align="left"); y += 5
        if theme == "dark":
            d.text(font, "FOR PRINT SHOPS: THE DARK BACKGROUND EXTENDS 2 MM PAST THE CROP MARKS (BLEED). "
                   "TRIM ON THE CROP MARKS.", margin, y, 2.2, (0, 0, 0), align="left"); y += 5
        d.text(font, f"{'STANDARD' if theme == 'dark' else 'INK-SAVER'} VERSION - COMMUNITY RECREATION, "
               "NOT AFFILIATED WITH MOOG MUSIC OR ANY RETAILER",
               margin, y, 2.2, (0x66, 0x66, 0x66), align="left")
        d.calibration(font, pw - margin - MM_PER_IN - 60, margin + H + 8)
        c.showPage()
    c.save()
    with open(path, "wb") as f:
        f.write(buf.getvalue())


def make_tiled_pdf(path, prims, L, H, font, paper, occupied, bleed=0.0):
    # Home printing: no bleed, so the dark strip ends exactly at the crop marks.
    pw, ph = {"letter": (11 * MM_PER_IN, 8.5 * MM_PER_IN), "a4": (297.0, 210.0)}[paper]
    margin = 10.0
    left = margin + 9           # room for piece number
    max_seg = pw - left - margin - 6
    edges = find_breaks(L, occupied, max_seg)
    nseg = len(edges) - 1
    buf = BytesIO()
    c = rl_canvas.Canvas(buf, pagesize=(pw * PT_PER_MM, ph * PT_PER_MM), invariant=1)
    c.setTitle(f"Moog One rear I/O label - {paper} tiles")
    row_h = H + 2 * bleed + 17
    for theme in ("dark", "light"):
        d = PdfDraw(c, ph)
        k = (0, 0, 0)
        y = margin + 4
        d.text(font, "MOOG ONE REAR I/O LABEL" + (" (INK-SAVER)" if theme == "light" else ""),
               margin, y, 3.5, k, align="left")
        y += 7
        for ln in note_lines(L, H):
            d.text(font, ln.upper(), margin, y, 2.1, (0x33, 0x33, 0x33), align="left"); y += 4.5
        d.text(font, f"CUT ON THE CROP MARKS AND BUTT THE {nseg} PIECES TOGETHER IN ORDER 1 TO {nseg}, "
               "LEFT TO RIGHT. JOINS FALL IN BLANK SPACE BETWEEN GROUPS.",
               margin, y, 2.1, (0x33, 0x33, 0x33), align="left")
        y = max(y + 6, margin + MM_PER_IN + 3)
        rows_fit = int((ph - margin - y) // row_h)
        if rows_fit < nseg:
            raise SystemExit("Segments do not fit on one page")
        for i in range(nseg):
            x0, x1 = edges[i], edges[i + 1]
            oy = y + i * row_h + 4
            d.text(font, str(i + 1), margin + 3, oy + H / 2 + 2.2, 4.4, k)
            d.strip(prims, theme, left, oy, x0, x1, H, bleed)
            d.crop_marks(left, oy, x1 - x0, H)
            cap = f"PIECE {i + 1} OF {nseg}   ({(x1 - x0) / MM_PER_IN:.2f} IN)"
            if i > 0: cap += f"   LEFT END JOINS PIECE {i}"
            if i < nseg - 1: cap += f"   RIGHT END JOINS PIECE {i + 2}"
            d.text(font, cap, left + 3, oy + H + bleed + 9.6, 2.0, (0x55, 0x55, 0x55), align="left")
        sx = pw - margin - MM_PER_IN
        d.rect(sx, margin, MM_PER_IN, MM_PER_IN, stroke=k, lw=0.25)
        d.text(font, "1 INCH", sx + MM_PER_IN / 2, margin + MM_PER_IN / 2 - 1.5, 2.4, k)
        d.text(font, "(25.4 MM)", sx + MM_PER_IN / 2, margin + MM_PER_IN / 2 + 2.5, 1.8, k)
        d.text(font, "CHECK SIZE", sx + MM_PER_IN / 2, margin + MM_PER_IN / 2 + 6.5, 1.8, k)
        c.showPage()
    c.save()
    with open(path, "wb") as f:
        f.write(buf.getvalue())
    return edges


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--length-in", type=float, default=29.24,
                    help="overall label length, POWER end to SUST end (inches)")
    ap.add_argument("--height-in", type=float, default=DEFAULT_HEIGHT_IN,
                    help="strip height (inches). Text size is fixed; changing this trims or adds "
                         "plain background along the rear (top) edge. The original is 0.485.")
    a = ap.parse_args()
    L = a.length_in * MM_PER_IN
    H = a.height_in * MM_PER_IN
    font = Font(FONT_PATH)
    prims, occupied, table = build_layout(L, H, font)
    os.makedirs(OUT, exist_ok=True)
    base = os.path.join(OUT, "moog-one-rear-io-label")
    write_svg(base + ".svg", prims, L, H, "dark")
    write_svg(base + "_ink-saver.svg", prims, L, H, "light")
    make_fullsize_pdf(base + "_full-size.pdf", prims, L, H, font)
    e1 = make_tiled_pdf(base + "_letter.pdf", prims, L, H, font, "letter", occupied)
    e2 = make_tiled_pdf(base + "_a4.pdf", prims, L, H, font, "a4", occupied)
    print(f"label {L:.1f} x {H:.1f} mm ({L / MM_PER_IN:.2f} x {H / MM_PER_IN:.3f} in)")
    print("letter joins (in):", [round(x / MM_PER_IN, 2) for x in e1])
    print("a4 joins (in):", [round(x / MM_PER_IN, 2) for x in e2])
    # positions table for the README / verification
    print("\nlabel centres from POWER end of label (in / mm):")
    for hdr, t, x in table:
        print(f"  {hdr:10s} {t:7s} {x / MM_PER_IN:6.2f}  {x:6.1f}")


if __name__ == "__main__":
    main()
