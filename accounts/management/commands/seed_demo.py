import secrets

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import User
from courses.models import Category, Course, Lesson, Module
from learning.models import Choice, Question, Quiz


class Command(BaseCommand):
    help = "Crée des données de démonstration (catégories, professeur, étudiant, un cours publié). Rejouable."

    @transaction.atomic
    def handle(self, *args, **options):
        for name in ("Programmation", "Design", "Affaires", "Langues", "Sciences"):
            Category.objects.get_or_create(name=name)

        credentials = []
        users = {}
        for username, role, first in (("prof_demo", "instructor", "Camille"), ("etudiant_demo", "student", "Alex")):
            user = User.objects.filter(username=username).first()
            if user is None:
                password = secrets.token_urlsafe(10)
                user = User.objects.create_user(
                    username, f"{username}@example.com", password, role=role, first_name=first
                )
                credentials.append((username, password))
            users[username] = user

        teacher = users["prof_demo"]
        if not Course.objects.filter(instructor=teacher, title="Introduction à Python").exists():
            course = Course.objects.create(
                instructor=teacher, title="Introduction à Python", subtitle="Vos premiers programmes, pas à pas",
                category=Category.objects.get(name="Programmation"), level=Course.Level.BEGINNER, price=29,
                description="Un cours court pour écrire vos premiers programmes Python : variables, conditions et boucles.",
            )
            module = Module.objects.create(course=course, title="Les bases", order=1)
            intro = Lesson.objects.create(
                module=module, title="Bienvenue", kind=Lesson.Kind.TEXT, order=1, is_preview=True,
                content="Python est un langage lisible, utilisé pour le web, la science des données et l'automatisation.\n\n"
                        "Dans ce cours, vous allez écrire vos premières lignes de code.",
            )
            loops = Lesson.objects.create(
                module=module, title="Variables et boucles", kind=Lesson.Kind.TEXT, order=2, prerequisite=intro,
                content="Une variable stocke une valeur : age = 30.\n\nUne boucle for répète une action pour chaque élément d'une liste.",
            )
            exercise = Lesson.objects.create(
                module=module, title="Exercice : votre première boucle", kind=Lesson.Kind.CODE, order=3, prerequisite=loops,
                code_language="python",
                content="Complétez le programme pour qu'il affiche les nombres de 1 à 3, un par ligne.\n\nAstuce : range(1, 4) donne 1, 2 puis 3.",
                starter_code="for n in range(1, 4):\n    # écrivez ici ce qu'il faut afficher\n    pass\n",
                expected_output="1\n2\n3",
            )
            quiz_lesson = Lesson.objects.create(
                module=module, title="Quiz : les bases", kind=Lesson.Kind.QUIZ, order=4, prerequisite=exercise
            )
            quiz = Quiz.objects.create(lesson=quiz_lesson, title="Quiz : les bases", pass_mark=50)
            question = Question.objects.create(
                quiz=quiz, order=1, text="Que fait une boucle for ?",
                explanation="Elle répète un bloc de code pour chaque élément d'une séquence.",
            )
            Choice.objects.bulk_create([
                Choice(question=question, text="Elle répète une action pour chaque élément", is_correct=True),
                Choice(question=question, text="Elle supprime une variable", is_correct=False),
                Choice(question=question, text="Elle ferme le programme", is_correct=False),
            ])
            Lesson.objects.create(
                module=module, title="Devoir : votre première boucle", kind=Lesson.Kind.ASSIGNMENT, order=5,
                content="Écrivez en quelques lignes une boucle qui additionne les nombres de 1 à 10, et expliquez-la avec vos mots.",
            )
            course.is_published = True
            course.review_status = Course.Review.APPROVED
            course.save(update_fields=["is_published", "review_status"])
            from learning.models import LearningPath, PathCourse
            from marketplace.models import Coupon

            path = LearningPath.objects.create(
                title="Premiers pas en programmation", is_published=True,
                description="Un parcours pour démarrer, avec le cours d'exemple.",
            )
            PathCourse.objects.create(path=path, course=course, order=1)
            Coupon.objects.get_or_create(code="BIENVENUE10", defaults={"percent_off": 10})
            self.stdout.write("Cours de démonstration créé et publié (avec un parcours et le code promo BIENVENUE10).")

        for username, password in credentials:
            self.stdout.write(self.style.WARNING(f"Compte créé : {username} / {password}  (notez-le, il ne sera plus affiché)"))
        if not credentials:
            self.stdout.write("Comptes de démonstration déjà présents : mots de passe inchangés.")
        self.stdout.write(self.style.SUCCESS("Données de démonstration prêtes."))
