"""Compile locale/*/LC_MESSAGES/django.po en django.mo sans l'outil `msgfmt` (utilise Babel).

Usage : python tools/compile_messages.py     (pip install babel)
Avec gettext installé, `python manage.py compilemessages` fait la même chose.
"""
import glob
import os

from babel.messages.mofile import write_mo
from babel.messages.pofile import read_po

root = os.path.join(os.path.dirname(__file__), "..", "locale")
for po_path in glob.glob(os.path.join(root, "*", "LC_MESSAGES", "django.po")):
    with open(po_path, "rb") as fh:
        catalog = read_po(fh)
    mo_path = po_path[:-3] + ".mo"
    with open(mo_path, "wb") as fh:
        write_mo(fh, catalog)
    translated = sum(1 for m in catalog if m.id and m.string)
    print(f"{po_path}: {translated} textes traduits → {os.path.basename(mo_path)}")
