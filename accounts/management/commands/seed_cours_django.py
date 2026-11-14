import re

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.management.commands._cours_django_1 import MODULES as PARTIE_1
from accounts.management.commands._cours_django_2 import MODULES as PARTIE_2
from accounts.management.commands._cours_django_3 import CHAPITRES as BASES
from accounts.management.commands._cours_django_4 import CHAPITRES as FIN
from accounts.management.commands._cours_django_pratique import DEVOIRS, EXERCICES
from accounts.management.commands._cours_django_quiz import QUIZ
from accounts.management.commands.seed_cours_python import _add_suite
from accounts.models import User
from courses.models import Category, Course, Lesson

assert len(QUIZ) == len(PARTIE_1 + PARTIE_2), "un quiz par chapitre"


def _nom(titre):
    """« Django 7 · Les vues basées sur les classes (CBV) » → « Les vues basées sur les classes (CBV) »."""
    return titre.split(" · ", 1)[-1]


# Les 12 chapitres d'origine, avec leurs exercices, quiz et devoirs (numérotés selon leur place d'origine).
ORIGINE = [
    dict(nom=_nom(chapitre["titre"]), lecons=chapitre["lecons"] + EXERCICES.get(i, []), quiz=QUIZ[i],
         **({"devoir": DEVOIRS[i]} if i in DEVOIRS else {}))
    for i, chapitre in enumerate(PARTIE_1 + PARTIE_2)
]
# L'ordre de la formation : les bases (projet, vues, templates, modèles, relations), les formulaires, les CBV, l'ORM,
# l'authentification, puis les astuces, les fichiers et la mise en ligne.
ORDRE = ORIGINE[:2] + BASES + ORIGINE[2:] + FIN
# Chaque chapitre : ses leçons, ses exercices, puis son quiz (« Quiz : Les formulaires… ») et, s'il y en a un, son devoir.
SUITE = [
    dict(titre=f"Django {n} · {c['nom']}", lecons=c["lecons"] + c.get("exercices", []), quiz=c["quiz"],
         titre_quiz="Quiz : " + c["nom"], **({"devoir": c["devoir"]} if "devoir" in c else {}))
    for n, c in enumerate(ORDRE, 1)
]
TITLE = "Django : des bases jusqu'à la mise en ligne sur un serveur"
ANCIENS_TITRES = ["Django : du projet à l'authentification"]  # une formation déjà créée sous ce nom est renommée
SUBTITLE = "Vues, templates, modèles, formulaires, authentification, fichiers et mise en ligne"
DESCRIPTION = ("La formation Django complète, des bases jusqu'à la mise en ligne : mise en place du projet (environnement "
               "virtuel, pip, startproject, runserver), vues, URL et templates (héritage, filtres, fichiers statiques), "
               "modèles, migrations et administration, relations entre modèles (ForeignKey, ManyToMany, OneToOne), "
               "formulaires HTML, forms.Form et ModelForm, champs, widgets et validateurs, vues basées sur les classes, "
               "l'ORM et le QuerySet, l'authentification (connexion, mots de passe, inscription), les astuces du "
               "quotidien (messages, pagination, permissions, tests), les fichiers (images, vidéos, PDF, Word, Excel, "
               "PowerPoint) et la mise en ligne sur un serveur (gunicorn, Nginx, HTTPS). Un quiz à la fin de chaque "
               "chapitre, des exercices de code, et des devoirs corrigés par le professeur pour construire et publier "
               "un blog complet. Prérequis : les bases de Python.")


CHAPITRE_DE_LA_COMMANDE = re.compile(r"^Django \d+ · ")    # « Django 7 · Les vues… »


def _ranger(course):
    """Met les chapitres dans l'ordre de SUITE sans rien supprimer : la progression des élèves est conservée.

    Un chapitre existant est reconnu par son nom (après « · ») : il reçoit son nouveau numéro et sa nouvelle place.
    Les chapitres ajoutés à la main par le professeur restent à la fin. Chaque leçon a ensuite pour prérequis
    la leçon qui la précède dans le nouvel ordre."""
    place = {_nom(c["titre"]): (n, c["titre"]) for n, c in enumerate(SUITE, 1)}
    modules = list(course.modules.order_by("order", "id"))
    suivant = len(SUITE) + 1
    for module in modules:
        if _nom(module.title) in place:
            module.order, module.title = place[_nom(module.title)]
        else:
            module.order, suivant = suivant, suivant + 1
        module.save(update_fields=["order", "title"])
    precedente = None
    for lesson in Lesson.objects.filter(module__course=course).order_by("module__order", "order", "id"):
        if lesson.prerequisite_id != (precedente.pk if precedente else None):
            lesson.prerequisite = precedente
            lesson.save(update_fields=["prerequisite"])
        precedente = lesson


class Command(BaseCommand):
    help = ("Crée la formation Django (gratuite). Rejouable : si la formation existe, les chapitres manquants sont "
            "ajoutés à leur place, sans toucher à la progression des élèves.")

    def add_arguments(self, parser):
        parser.add_argument("--owner", help="Nom d'utilisateur du propriétaire (par défaut : le premier super-utilisateur)")
        parser.add_argument("--reinitialiser", action="store_true",
                            help="Recrée les chapitres de la formation (« Django N · … ») avec le contenu actuel. Les "
                                 "chapitres ajoutés à la main sont gardés. Attention : la progression des élèves dans ces "
                                 "chapitres est supprimée (les inscriptions restent).")

    @transaction.atomic
    def handle(self, *args, **options):
        course = Course.objects.filter(title=TITLE).first()
        if course is None:
            course = Course.objects.filter(title__in=ANCIENS_TITRES).first()
            if course is not None:  # même formation, nouveau titre (l'adresse de la page ne change pas)
                course.title, course.subtitle, course.description = TITLE, SUBTITLE, DESCRIPTION
                course.save(update_fields=["title", "subtitle", "description"])
                self.stdout.write(f"Formation renommée en « {TITLE} ».")
        if course is None:
            if options["owner"]:
                owner = User.objects.get(username=options["owner"])
            else:
                owner = User.objects.filter(is_superuser=True).order_by("pk").first()
            if owner is None:
                self.stderr.write("Aucun super-utilisateur : créez-en un (python manage.py createsuperuser) ou passez --owner.")
                return
            course = Course.objects.create(
                instructor=owner, title=TITLE, subtitle=SUBTITLE, description=DESCRIPTION,
                category=Category.objects.get_or_create(name="Programmation")[0], level=Course.Level.INTERMEDIATE, price=0,
            )
        elif options["reinitialiser"]:
            # seulement les chapitres créés par cette commande : un chapitre ajouté à la main (sans « Django N · ») reste
            crees = [m.pk for m in course.modules.all() if CHAPITRE_DE_LA_COMMANDE.match(m.title)]
            course.modules.filter(pk__in=crees).delete()
            self.stdout.write(f"{len(crees)} chapitre(s) supprimé(s) pour être recréés ; "
                              f"{course.modules.count()} chapitre(s) ajouté(s) à la main gardé(s).")
        _ranger(course)  # renumérote les chapitres existants avant de chercher ceux qui manquent
        added = _add_suite(course, SUITE)
        _ranger(course)  # place les chapitres ajoutés au bon endroit
        if not course.is_published:
            course.is_published = True
            course.review_status = Course.Review.APPROVED
            course.save(update_fields=["is_published", "review_status"])
        lessons = Lesson.objects.filter(module__course=course)
        self.stdout.write(self.style.SUCCESS(
            f"Formation « {TITLE} » : {added} chapitre(s) ajouté(s). "
            f"Total : {course.modules.count()} chapitres, {lessons.count()} leçons dont "
            f"{lessons.filter(kind=Lesson.Kind.QUIZ).count()} quiz, {lessons.filter(kind=Lesson.Kind.CODE).count()} exercices "
            f"et {lessons.filter(kind=Lesson.Kind.ASSIGNMENT).count()} devoirs."
        ))
