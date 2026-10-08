"""Chaque bloc « Exemple : … Résultat : … » des cours est exécuté : le résultat écrit doit être celui que Python affiche."""
import contextlib
import io

from django.test import SimpleTestCase

from accounts.management.commands._cours_python_debut import MODULES as DEBUT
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
        for module in DEBUT + SUITE_1 + SUITE_2 + POO:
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

    def test_every_lesson_has_definition_syntax_and_example(self):
        """Comme dans le PDF : chaque leçon présente une définition, une syntaxe et au moins un exemple."""
        for module in DEBUT + SUITE_1 + SUITE_2 + POO:
            for lecon in module["lecons"]:
                if lecon[0] != "texte":
                    continue
                lignes = [l.strip() for l in lecon[2].split("\n")]
                with self.subTest(chapitre=module["titre"], lecon=lecon[1]):
                    self.assertTrue(any(l.startswith("Définition") for l in lignes), "Définition manquante")
                    self.assertTrue(any(l.startswith("Syntaxe") for l in lignes), "Syntaxe manquante")
                    self.assertTrue(exemples(lecon[2]), "aucun bloc Exemple / Résultat")
