"""Chaque bloc « Exemple : … Résultat : … » des cours est exécuté : le résultat écrit doit être celui que Python affiche."""
import contextlib
import io

from django.test import SimpleTestCase

from accounts.management.commands._cours_python_poo import MODULES as POO
from accounts.management.commands._cours_python_suite import MODULES as SUITE_1
from accounts.management.commands._cours_python_suite2 import MODULES as SUITE_2


def exemples(contenu):
    """Renvoie les (code, résultat attendu) d'un contenu de leçon. Un bloc finit à la première ligne vide."""
    lignes, blocs, i = contenu.split("\n"), [], 0
    while i < len(lignes):
        if lignes[i].strip() == "Exemple :":
            j = i + 1
            while j < len(lignes) and lignes[j].strip() != "Résultat :":
                j += 1
            k = j + 1
            while k < len(lignes) and lignes[k].strip():
                k += 1
            blocs.append(("\n".join(lignes[i + 1:j]), "\n".join(lignes[j + 1:k])))
            i = k
        else:
            i += 1
    return blocs


class ExemplesDesCoursTests(SimpleTestCase):
    def test_every_example_prints_its_announced_result(self):
        total = 0
        for module in SUITE_1 + SUITE_2 + POO:
            for lecon in module["lecons"]:
                if lecon[0] != "texte":
                    continue
                for code, attendu in exemples(lecon[2]):
                    total += 1
                    sortie = io.StringIO()
                    with self.subTest(lecon=lecon[1], code=code[:60]):
                        with contextlib.redirect_stdout(sortie):
                            exec(code, {})
                        obtenu = "\n".join(l.rstrip() for l in sortie.getvalue().rstrip("\n").split("\n"))
                        self.assertEqual(obtenu, "\n".join(l.rstrip() for l in attendu.split("\n")))
        self.assertGreater(total, 50)
