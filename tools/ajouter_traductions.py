"""Ajoute des traductions anglaises au catalogue (locale/en/LC_MESSAGES/django.po) puis le compile.

Usage : python tools/ajouter_traductions.py traductions.json
        (fichier JSON : {"texte français": "English text", ...})

Les textes déjà traduits ne sont pas modifiés. Voir aussi tools/missing_messages.py (textes manquants).
"""
import json
import os
import sys

from babel.messages.mofile import write_mo
from babel.messages.pofile import read_po, write_po

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PO = os.path.join(ROOT, "locale", "en", "LC_MESSAGES", "django.po")


def main(path):
    with open(path, encoding="utf-8") as fh:
        new = json.load(fh)
    with open(PO, "rb") as fh:
        catalog = read_po(fh)
    added = 0
    for fr, en in new.items():
        message = catalog.get(fr)
        if message is not None and message.string:
            continue
        if message is not None:
            message.string = en
        else:
            catalog.add(fr, en)
        added += 1
    with open(PO, "wb") as fh:
        write_po(fh, catalog, width=0)
    with open(PO[:-3] + ".mo", "wb") as fh:
        write_mo(fh, catalog)
    print(f"{added} traduction(s) ajoutée(s) ; catalogue compilé.")


if __name__ == "__main__":
    main(sys.argv[1])
