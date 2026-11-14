"""Crée static/img/og-image.png (1200 × 630) : l'image d'aperçu des liens partagés (LinkedIn, Facebook, X…).

Usage : python tools/make_og_image.py
Police : la première trouvée parmi les polices système courantes (sinon la police par défaut de Pillow).
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "static" / "img" / "og-image.png"
W, H = 1200, 630
DIVISIONS = [("Batch AI", (160, 123, 255)), ("Batch Software", (76, 155, 255)),
             ("Batch Automation", (53, 208, 127)), ("Batch Academy", (245, 185, 66))]
FONT_CANDIDATES = [
    "C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/Library/Fonts/Arial Bold.ttf",
]


def font(size):
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def main():
    img = Image.new("RGB", (W, H), (5, 9, 24))
    draw = ImageDraw.Draw(img)
    for y in range(H):  # dégradé bleu nuit
        t = y / H
        draw.line([(0, y), (W, y)], fill=(int(5 + 10 * t), int(9 + 20 * t), int(24 + 50 * (1 - t))))
    for x in range(0, W, 64):  # grille discrète
        draw.line([(x, 0), (x, H)], fill=(18, 28, 60))
    for y in range(0, H, 64):
        draw.line([(0, y), (W, y)], fill=(18, 28, 60))
    logo_path = ROOT / "static" / "img" / "icon-512.png"
    if logo_path.exists():
        logo = Image.open(logo_path).convert("RGBA").resize((150, 150))
        img.paste(logo, (80, 80), logo)
    draw.text((260, 105), "BATCH CODE IA", font=font(78), fill=(238, 242, 255))
    draw.text((262, 195), "AI • SOFTWARE • AUTOMATION • EDUCATION", font=font(30), fill=(154, 167, 208))
    draw.text((80, 300), "Agents IA, logiciels, automatisations", font=font(46), fill=(238, 242, 255))
    draw.text((80, 360), "et formations pour les entreprises.", font=font(46), fill=(238, 242, 255))
    x = 80
    for name, color in DIVISIONS:
        f = font(26)
        width = draw.textlength(name, font=f) + 48
        draw.rounded_rectangle([x, 480, x + width, 532], radius=26, fill=(14, 22, 52), outline=color, width=3)
        draw.ellipse([x + 16, 499, x + 30, 513], fill=color)
        draw.text((x + 38, 489), name, font=f, fill=color)
        x += width + 18
    draw.text((80, 568), "batchcodeia.com", font=font(26), fill=(125, 176, 255))
    img.save(OUT, optimize=True)
    print("Image créée :", OUT)


if __name__ == "__main__":
    main()
