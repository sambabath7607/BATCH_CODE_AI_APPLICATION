"""Génère static/img/hero-poster.webp : la première image de la scène 3D de l'accueil.

Usage : lancer le site (python manage.py runserver 127.0.0.1:8765), puis
    python tools/make_poster.py http://127.0.0.1:8765
Nécessite playwright et Pillow. Voir frontend/hero3d.src.js (paramètre ?poster).
"""
import base64
import io
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8765"
out = Path(__file__).resolve().parent.parent / "static" / "img" / "hero-poster.webp"
with sync_playwright() as p:
    browser = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.goto(base + "/?poster", wait_until="load")
    page.wait_for_function("window.__poster", timeout=60000)
    data = page.evaluate("window.__poster")
    browser.close()
img = Image.open(io.BytesIO(base64.b64decode(data.split(",", 1)[1]))).convert("RGBA")
img.save(out, "WEBP", quality=70, method=6)
print(out, img.size, out.stat().st_size, "octets")
