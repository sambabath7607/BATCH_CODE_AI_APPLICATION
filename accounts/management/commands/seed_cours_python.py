from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Max

from accounts.management.commands._cours_python_debut import MODULES as DEBUT
from accounts.management.commands._cours_python_suite import MODULES as SUITE_1
from accounts.management.commands._cours_python_suite2 import MODULES as SUITE_2
from accounts.models import User
from courses.models import Category, Course, Lesson, Module
from learning.models import Choice, Question, Quiz

SUITE = DEBUT + SUITE_1 + SUITE_2
TITLE = "Python : les bases · Cours complet de Python"
ANCIENS_TITRES = ["Python : les bases (extrait du cours complet)"]  # un cours déjà créé sous ce nom est renommé
DESCRIPTION = ("Le cours complet de Python, chapitre par chapitre : introduction, données et variables, print et input, "
               "conditions, boucles, fonctions et arguments, listes et matrices, tuples, ensembles et dictionnaires. "
               "Chaque notion suit le même plan : définition, syntaxe, exemples. "
               "Avec des exercices de code, un quiz par chapitre et des devoirs.")


def _quiz(lesson, title, questions):
    quiz = Quiz.objects.create(lesson=lesson, title=title, pass_mark=60)
    for order, (text, explanation, choices) in enumerate(questions, 1):
        question = Question.objects.create(quiz=quiz, order=order, text=text, explanation=explanation)
        Choice.objects.bulk_create([Choice(question=question, text=t, is_correct=ok) for t, ok in choices])


def _add_suite(course, suite=SUITE):
    """Ajoute à la fin du cours les chapitres de suite qui manquent encore. Retourne le nombre de chapitres ajoutés."""
    existing = set(course.modules.values_list("title", flat=True))
    previous = Lesson.objects.filter(module__course=course).order_by("module__order", "order").last()
    next_order = (course.modules.aggregate(m=Max("order"))["m"] or 0) + 1
    added = 0
    for chapitre in suite:
        if chapitre["titre"] in existing:
            continue
        module = Module.objects.create(course=course, title=chapitre["titre"], order=next_order)
        next_order += 1
        order = 0
        for lecon in chapitre["lecons"]:
            order += 1
            if lecon[0] == "texte":
                _, titre, contenu = lecon
                previous = Lesson.objects.create(module=module, title=titre, kind=Lesson.Kind.TEXT, order=order,
                                                 prerequisite=previous, content=contenu)
            else:
                # facultatif après « attendu » : le langage (python par défaut) et le contexte (page HTML d'un exercice CSS)
                _, titre, consigne, depart, attendu, *reste = lecon
                langage, contexte = (list(reste) + ["python", ""][len(reste):])[:2]
                previous = Lesson.objects.create(module=module, title=titre, kind=Lesson.Kind.CODE, order=order,
                                                 prerequisite=previous, code_language=langage, content=consigne,
                                                 starter_code=depart, expected_output=attendu, code_context=contexte)
        if chapitre.get("quiz"):  # facultatif : un support sans quiz (ex. cours Django) n'en reçoit pas d'inventé
            order += 1
            titre_quiz = chapitre.get("titre_quiz") or f"Quiz : {chapitre['titre'][0].lower()}{chapitre['titre'][1:]}"
            previous = Lesson.objects.create(module=module, title=titre_quiz, kind=Lesson.Kind.QUIZ, order=order,
                                             prerequisite=previous)
            _quiz(previous, titre_quiz, chapitre["quiz"])
        if "devoir" in chapitre:
            order += 1
            titre, consigne = chapitre["devoir"]
            previous = Lesson.objects.create(module=module, title=titre, kind=Lesson.Kind.ASSIGNMENT, order=order,
                                             prerequisite=previous, content=consigne)
        added += 1
    # la toute première leçon est en aperçu gratuit
    first = Lesson.objects.filter(module__course=course).order_by("module__order", "order").first()
    if first and not first.is_preview:
        first.is_preview = True
        first.save(update_fields=["is_preview"])
    return added


class Command(BaseCommand):
    help = ("Crée le cours de Python (gratuit) tiré du cours complet : leçons, exercices, quiz et devoirs. "
            "Rejouable : si le cours existe, seuls les chapitres manquants sont ajoutés.")

    def add_arguments(self, parser):
        parser.add_argument("--owner", help="Nom d'utilisateur du propriétaire du cours (par défaut : le premier super-utilisateur)")
        parser.add_argument("--reinitialiser", action="store_true",
                            help="Recrée tous les chapitres avec le contenu actuel. Attention : la progression, "
                                 "les quiz et les devoirs des élèves dans ce cours sont supprimés (les inscriptions restent).")

    @transaction.atomic
    def handle(self, *args, **options):
        course = Course.objects.filter(title=TITLE).first()
        if course is None:
            course = Course.objects.filter(title__in=ANCIENS_TITRES).first()
            if course is not None:  # même cours, nouveau titre (l'adresse de la page ne change pas)
                course.title = TITLE
                course.save(update_fields=["title"])
                self.stdout.write(f"Cours renommé en « {TITLE} ».")
        if course is None:
            if options["owner"]:
                owner = User.objects.get(username=options["owner"])
            else:
                owner = User.objects.filter(is_superuser=True).order_by("pk").first()
            if owner is None:
                self.stderr.write("Aucun super-utilisateur : créez-en un (python manage.py createsuperuser) ou passez --owner.")
                return
            course = Course.objects.create(
                instructor=owner, title=TITLE, subtitle="Le cours complet, de l'introduction aux dictionnaires",
                category=Category.objects.get_or_create(name="Programmation")[0], level=Course.Level.BEGINNER, price=0,
                description=DESCRIPTION,
            )
        elif options["reinitialiser"]:
            supprimes = course.modules.count()
            course.modules.all().delete()
            self.stdout.write(f"{supprimes} chapitre(s) supprimé(s) pour être recréés.")
        added = _add_suite(course)
        if added:
            course.description = DESCRIPTION
            course.subtitle = "Le cours complet, de l'introduction aux dictionnaires"
            course.save(update_fields=["description", "subtitle"])
        if not course.is_published:
            course.is_published = True
            course.review_status = Course.Review.APPROVED
            course.save(update_fields=["is_published", "review_status"])
        lessons = Lesson.objects.filter(module__course=course)
        self.stdout.write(self.style.SUCCESS(
            f"Cours « {TITLE} » : {added} chapitre(s) ajouté(s). Total : {course.modules.count()} chapitres, "
            f"{lessons.count()} leçons dont {lessons.filter(kind=Lesson.Kind.QUIZ).count()} quiz, "
            f"{lessons.filter(kind=Lesson.Kind.CODE).count()} exercices et "
            f"{lessons.filter(kind=Lesson.Kind.ASSIGNMENT).count()} devoirs."
        ))
