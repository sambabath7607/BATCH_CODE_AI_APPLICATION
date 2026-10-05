"""Génère les logos PNG des modes sombre et clair à partir de frontend/logo-source.png.

Utilisation (depuis la racine du projet) :  python frontend/logo_modes.py
  - static/img/logo-dark.png  : logo d'origine (fond bleu nuit), recadré et agrandi
  - static/img/logo-light.png : même logo sur fond blanc, textes blancs passés en bleu nuit
"""
from PIL import Image, ImageFilter

SCALE = 4  # agrandissement pour rester net sur les écrans haute résolution
MARGIN = 6  # marge autour du dessin, en pixels de l'image source
INK = (17, 26, 58)  # couleur des textes blancs en mode clair
LIGHT_BG = (255, 255, 255)

rgba = Image.open("frontend/logo-source.png").convert("RGBA")

# Couleur de fond : la plus fréquente parmi les pixels opaques très sombres.
dark = [p[:3] for p in rgba.getdata() if p[3] == 255 and sum(p[:3]) < 60]
BG = max(set(dark), key=dark.count)
# Les coins transparents de l'image d'origine prennent la couleur du fond.
src = Image.alpha_composite(Image.new("RGBA", rgba.size, BG + (255,)), rgba).convert("RGB")

# Recadrage au plus près du dessin.
mask = src.point(lambda v: 255 if v > 70 else 0).convert("L")
x0, y0, x1, y1 = mask.getbbox()
box = (max(0, x0 - MARGIN), max(0, y0 - MARGIN), min(src.width, x1 + MARGIN), min(src.height, y1 + MARGIN))
crop = src.crop(box)
big = crop.resize((crop.width * SCALE, crop.height * SCALE), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2)
)
big.save("static/img/logo-dark.png", optimize=True)

# Case verte « IA » : zone à ne pas recolorer (repérée par ses pixels verts saturés, côté droit).
w, h = big.size
px = big.load()
greens = [(x, y) for x in range(w * 3 // 4, w) for y in range(h) if px[x, y][1] > 90 and px[x, y][1] - px[x, y][0] > 40]
ia_box = (min(x for x, _ in greens), min(y for _, y in greens), max(x for x, _ in greens), max(y for _, y in greens))


def in_ia(x, y):
    return ia_box[0] <= x <= ia_box[2] and ia_box[1] <= y <= ia_box[3]


light = Image.new("RGB", big.size, LIGHT_BG)
out = light.load()
for y in range(h):
    for x in range(w):
        p = px[x, y]
        # Opacité : distance au fond (les bords lissés sont partiellement transparents).
        d = max(abs(p[i] - BG[i]) for i in range(3))
        a = min(1.0, d / 90)
        if a == 0:
            continue
        # Couleur du dessin sans le fond sombre mélangé sur les bords.
        f = [min(255, max(0, round(BG[i] + (p[i] - BG[i]) / a))) for i in range(3)]
        if not in_ia(x, y) and max(f) - min(f) < 60 and sum(f) / 3 > 90:
            f = INK  # blanc / gris clair → bleu nuit
        out[x, y] = tuple(round(a * f[i] + (1 - a) * LIGHT_BG[i]) for i in range(3))
light.save("static/img/logo-light.png", optimize=True)
print("logo-dark.png / logo-light.png :", big.size, "fond", BG, "case IA", ia_box)
