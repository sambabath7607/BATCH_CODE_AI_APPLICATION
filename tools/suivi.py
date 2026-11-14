"""Suivi du chantier : lit SUIVI.md, vérifie les preuves et rappelle ce qui reste à faire.

Usage :
    python tools/suivi.py            # tableau d'avancement + prochains points + preuves manquantes
    python tools/suivi.py --hook     # utilisé par le crochet « Stop » de Claude Code (.claude/settings.json)

Un point coché « [x] » dont un fichier de preuve n'existe pas est signalé comme un oubli.
Tant que « Statut : en cours » et qu'il reste des points, le crochet empêche Claude de s'arrêter
et lui rappelle les prochains points, dans l'ordre des phases.
"""
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SUIVI = RACINE / "SUIVI.md"
LIGNE = re.compile(r"^- \[(?P<fait>[ xX])\] (?P<id>[A-Z]\d*\.\d+) (?P<texte>.*?)(?: → preuve: (?P<preuves>.+))?$")


def lire():
    texte = SUIVI.read_text(encoding="utf-8")
    statut = "en cours" if re.search(r"^Statut : en cours", texte, re.M) else "terminé"
    phase, points = "", []
    for ligne in texte.splitlines():
        if ligne.startswith("## "):
            phase = ligne[3:].strip()
            continue
        m = LIGNE.match(ligne.strip())
        if not m:
            continue
        preuves = [p.strip() for p in (m["preuves"] or "").split(",") if p.strip()]
        manquantes = [p for p in preuves if not (RACINE / p).exists()]
        points.append({
            "phase": phase, "id": m["id"], "texte": m["texte"], "fait": m["fait"] in "xX",
            "preuves": preuves, "manquantes": manquantes,
        })
    return statut, points


def rapport(points):
    lignes, phases = [], {}
    for p in points:
        phases.setdefault(p["phase"], []).append(p)
    lignes.append(f"{'Phase':<60} {'Fait':>9}")
    for nom, pts in phases.items():
        faits = sum(p["fait"] for p in pts)
        marque = "✅" if faits == len(pts) else ("🟡" if faits else "⬜")
        lignes.append(f"{marque} {nom[:57]:<58} {faits:>3}/{len(pts):<3}")
    total = sum(p["fait"] for p in points)
    lignes.append(f"\nTotal : {total}/{len(points)} points")
    return "\n".join(lignes)


def oublis(points):
    """Points cochés sans preuve, puis points non cochés d'une phase alors qu'une phase suivante a commencé."""
    messages = [f"{p['id']} est coché mais la preuve manque : {', '.join(p['manquantes'])}"
                for p in points if p["fait"] and p["manquantes"]]
    phases = list(dict.fromkeys(p["phase"] for p in points))
    for i, nom in enumerate(phases):
        restants = [p for p in points if p["phase"] == nom and not p["fait"]]
        plus_loin = any(p["fait"] for p in points if p["phase"] in phases[i + 1:])
        if restants and plus_loin:
            messages += [f"{p['id']} oublié dans « {nom} » : {p['texte']}" for p in restants]
    return messages


def main():
    statut, points = lire()
    restants = [p for p in points if not p["fait"]]
    alertes = oublis(points)
    if "--hook" in sys.argv:
        try:
            entree = json.load(sys.stdin)
        except ValueError:
            entree = {}
        if statut != "en cours" or entree.get("stop_hook_active"):
            return 0
        if not restants and not alertes:
            return 0
        prochains = "\n".join(f"- {p['id']} {p['texte']}" for p in restants[:6])
        raison = "Agent de suivi — le chantier n'est pas terminé (SUIVI.md).\n"
        if alertes:
            raison += "OUBLIS :\n" + "\n".join(f"- {a}" for a in alertes[:10]) + "\n"
        raison += f"Reste {len(restants)} point(s). Prochains, dans l'ordre :\n{prochains}\n"
        raison += "Continuez, ou expliquez au propriétaire pourquoi vous devez vous arrêter."
        print(json.dumps({"decision": "block", "reason": raison}, ensure_ascii=False))
        return 0
    print(f"Statut : {statut}\n")
    print(rapport(points))
    if alertes:
        print("\nOUBLIS :")
        print("\n".join(f"  - {a}" for a in alertes))
    if restants:
        print("\nProchains points :")
        print("\n".join(f"  - {p['id']} {p['texte']}" for p in restants[:8]))
    return 1 if alertes else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
