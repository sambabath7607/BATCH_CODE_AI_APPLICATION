"""Régénère static/img/logo.svg et favicon.svg à partir des vrais contours de Poppins ExtraBold.

Utilisation (depuis la racine du projet) :  pip install fonttools brotli && python frontend/make_logo.py
"""
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

GAP = 7  # espace entre le B et le C (positif = ils se touchent à peine)

font = TTFont("static/fonts/poppins-latin-800-normal.woff2")
gs = font.getGlyphSet()
cmap = font.getBestCmap()


def bounds(ch):
    name = cmap[ord(ch)]
    bp = BoundsPen(gs)
    gs[name].draw(bp)
    return name, bp.bounds


nameB, bB = bounds("B")
nameC, bC = bounds("C")
S = 100.0 / (bB[3] - bB[1])  # hauteur de capitale = 100 unités


def outline(name, dx):
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    gs[name].draw(TransformPen(pen, (S, 0, 0, -S, dx, bB[3] * S)))
    return pen.getCommands()


bw = (bB[2] - bB[0]) * S
dxB = -bB[0] * S + 4
dxC = dxB + bw + GAP - bC[0] * S
pathB, pathC = outline(nameB, dxB), outline(nameC, dxC)
total_w = dxC + bC[2] * S + 26

# centre approximatif du contre-poinçon inférieur du B, où s'affiche le symbole </>
cx, cy, r = dxB + bB[0] * S + bw * 0.46, 73, 9.5
chev = (
    f'<polyline points="{cx - r * .55:.1f},{cy - 6.5:.1f} {cx - r * 1.05:.1f},{cy:.1f} {cx - r * .55:.1f},{cy + 6.5:.1f}"/>'
    f'<polyline points="{cx + r * .55:.1f},{cy - 6.5:.1f} {cx + r * 1.05:.1f},{cy:.1f} {cx + r * .55:.1f},{cy + 6.5:.1f}"/>'
    f'<line x1="{cx + 2.2:.1f}" y1="{cy - 8:.1f}" x2="{cx - 2.2:.1f}" y2="{cy + 8:.1f}"/>'
)

logo = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -14 {total_w:.0f} 124" role="img" aria-label="Batch Code IA">
  <defs>
    <linearGradient id="bc-b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3b8bff"/><stop offset="1" stop-color="#1250dc"/></linearGradient>
    <linearGradient id="bc-c" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2bb868"/><stop offset="1" stop-color="#5de596"/></linearGradient>
  </defs>
  <path fill="url(#bc-b)" d="{pathB}"/>
  <g fill="none" stroke="#ffffff" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round">{chev}</g>
  <path fill="url(#bc-c)" d="{pathC}"/>
  <g fill="#3b8bff"><rect x="{total_w - 24:.0f}" y="-6" width="7" height="7"/><rect x="{total_w - 12:.0f}" y="3" width="6" height="6"/></g>
  <g fill="#35d07f"><rect x="{total_w - 14:.0f}" y="-10" width="6" height="6"/><rect x="{total_w - 20:.0f}" y="8" width="5" height="5"/></g>
</svg>
'''
open("static/img/logo.svg", "w", encoding="utf-8").write(logo)

scale = 52 / total_w
favicon = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="14" fill="#060b1f"/>
  <g transform="translate(6 {32 - 50 * scale:.1f}) scale({scale:.3f})">
    <defs>
      <linearGradient id="fb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3b8bff"/><stop offset="1" stop-color="#1250dc"/></linearGradient>
      <linearGradient id="fc" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2bb868"/><stop offset="1" stop-color="#5de596"/></linearGradient>
    </defs>
    <path fill="url(#fb)" d="{pathB}"/>
    <path fill="url(#fc)" d="{pathC}"/>
  </g>
</svg>
'''
open("static/img/favicon.svg", "w", encoding="utf-8").write(favicon)
print(f"logo {total_w:.0f} x 124 — ok")
