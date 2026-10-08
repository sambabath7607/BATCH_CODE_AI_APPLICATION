from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Max

from accounts.management.commands._cours_python_suite import MODULES as SUITE_1
from accounts.management.commands._cours_python_suite2 import MODULES as SUITE_2
from accounts.models import User
from courses.models import Category, Course, Lesson, Module
from learning.models import Choice, Question, Quiz

SUITE = SUITE_1 + SUITE_2
DESCRIPTION = ("Le cours complet de Python, chapitre par chapitre : introduction, données et variables, print et input, "
               "conditions, boucles, fonctions et arguments, listes et matrices, tuples, ensembles et dictionnaires. "
               "Avec des exercices de code, un quiz par chapitre et des devoirs.")

TITLE = "Python : les bases (extrait du cours complet)"

INTRO_DEFINITION = """Python est un langage de programmation interprété, polyvalent et orienté objet. Il est reconnu pour sa syntaxe claire et intuitive : le code est facile à lire, et le développeur peut se concentrer sur la logique plutôt que sur la complexité de la syntaxe.

Caractéristiques principales

• Langage interprété : pas de compilation préalable, le code peut être exécuté directement.
• Multi-paradigme : Python supporte la programmation impérative, fonctionnelle, orientée objet, et plus.
• Typage dynamique : les variables n'ont pas besoin d'être déclarées avec un type précis.
• Extensible et portable : Python fonctionne sur de nombreuses plateformes et peut s'intégrer à d'autres langages (comme C ou Java).
• Grande communauté : un immense écosystème avec des milliers de bibliothèques (NumPy, Pandas, TensorFlow, Flask, etc.)."""

INTRO_POURQUOI = """1. Python est un langage interprété
Avec des langages comme C, C++, Rust, Go, Swift, Java, Kotlin, Fortran ou Ada, il faut écrire les instructions, puis compiler, puis exécuter le code.
Avec Python, pas besoin de compiler : on écrit, on lance, et on voit les résultats instantanément.

2. La simplicité de la syntaxe
La syntaxe de Python est très simple et facile à comprendre. Par exemple, afficher « Hello World » tient en une seule ligne :
print("Hello World")

3. Une polyvalence incroyable
Python est utilisé en développement web, intelligence artificielle, analyse de données, automatisation, jeux vidéo, et même pour piloter des robots. Une seule langue, une infinité d'usages !
• Web : créer des sites dynamiques avec Django ou Flask, gérer les bases de données (SQLite, PostgreSQL), les formulaires, les utilisateurs, développer des API.
• Intelligence artificielle : manipulation des données, apprentissage automatique, apprentissage profond, traitement du langage naturel, vision par ordinateur.
• Jeux : programmer la logique du jeu et tester les idées rapidement.

4. Le domaine scientifique
• Mathématiques : calculs numériques, algèbre, statistiques (NumPy, SymPy).
• Chimie : analyser des données d'expériences, simuler des réactions (Pandas, Matplotlib, RDKit, PySCF).
• Astronomie et astrophysique : Astropy.
• Biologie et génétique : lire et analyser des séquences ADN (Biopython).

5. Multi-paradigme
Python permet la programmation impérative, la programmation fonctionnelle et la programmation orientée objet."""

DONNEES = """1. Qu'est-ce qu'une donnée ?
Une donnée est une valeur brute que l'on manipule dans un programme informatique. Elle peut être un nombre, une phrase (texte), un booléen (vrai ou faux), etc.
Exemples : le nombre 255, le texte "bonjour", le booléen True.

2. Les types de données de base en Python
• int : nombre entier, par exemple 5, -3, 42
• float : nombre à virgule, par exemple 3.14, 0.0, -12.5
• str : chaîne de caractères (texte), par exemple "Bonjour", 'Python'
• bool : booléen (vrai ou faux) : True, False
• NoneType : absence de valeur : None

3. Différence entre donnée et variable
Une donnée est une valeur brute, comme "Bonjour" ou 42.
Une variable est un nom (comme message ou age) qu'on utilise pour stocker cette donnée en mémoire.

nombre = 42
Ici, nombre est la variable et 42 est la donnée.

En d'autres termes : la donnée, c'est le contenu (25 ou "Python") ; la variable, c'est le contenant, une boîte étiquetée qui garde cette donnée."""

VARIABLES = """Déclarer une variable
En Python, la syntaxe pour créer une variable est extrêmement simple. Tu n'as pas besoin de préciser le type (int, float, bool, str) comme dans d'autres langages : tu nommes ta variable, tu mets un signe égal =, et tu lui donnes une valeur. Python s'occupe du type pour nous.

Syntaxe : nom_variable = valeur

age = 20
temperature = 36.5
prix = 1999.99
actif = True

L'affectation
L'affectation, c'est l'action de donner une valeur à une variable. On utilise l'opérateur « = ».
Attention : ce n'est pas une égalité mathématique. En Python, « = » signifie : « prends ce qui est à droite et place-le dans la variable à gauche ».

nom = "python"
age = 20

L'affectation multiple
a, b, c = 10, 20, 30
Ici, a reçoit 10, b reçoit 20 et c reçoit 30.

L'affectation en chaîne
x = y = z = 100
Ici, x, y et z reçoivent tous 100.

Utiliser une variable
On utilise une variable quand on s'en sert pour faire quelque chose :

prix = 5000
quantite = 3
total = prix * quantite
print(total)"""

OPERATEURS = """En plus de « = », Python propose des opérateurs qui modifient une variable existante :

• =   x = 5     : attribue une valeur à la variable
• +=  x += 3    : équivaut à x = x + 3 (ajoute une valeur)
• -=  x -= 2    : équivaut à x = x - 2 (soustrait une valeur)
• *=  x *= 4    : équivaut à x = x * 4 (multiplie)
• /=  x /= 2    : équivaut à x = x / 2 (divise)
• //= x //= 2   : équivaut à x = x // 2 (division entière)
• %=  x %= 3    : équivaut à x = x % 3 (reste de la division)

Exemple :
score = 10
score += 5
print(score)   # affiche 15"""

NOMMAGE = """Règles de nommage des variables en Python

• Le nom doit commencer par une lettre (a–z, A–Z) ou par un underscore _.
• Il peut ensuite contenir des lettres, des chiffres (0–9) et des underscores.
• La casse est prise en compte : nom et Nom sont deux variables différentes.
• Il ne peut pas commencer par un chiffre.
• Il ne doit pas contenir d'espaces, de tirets (-) ni de caractères spéciaux comme @ ou !.
• Évitez les mots réservés et les noms déjà utilisés par Python : def, try, for, print, input…

Exemples valides : age, prix_total, _compteur, note2
Exemples invalides : 2note, prix-total, mon age"""

COMMENTAIRES = """Les commentaires
Un commentaire est un texte ignoré par Python : il sert à expliquer le code.
• Pour une seule ligne, on utilise # :
# ceci est un commentaire
• Pour plusieurs lignes, on utilise trois guillemets, simples ou doubles :
\"\"\"votre commentaire
sur plusieurs lignes\"\"\"

Les chaînes de caractères
Il existe 4 manières d'écrire une chaîne de caractères (str) en Python :
"votre texte"
'votre texte'
\"\"\"votre texte\"\"\"
'''votre texte'''

Important : tout ce qui est entre les guillemets est considéré comme du texte, y compris les nombres. "42" est un texte, 42 est un nombre.

Pour mettre un guillemet à l'intérieur du texte, on le précède d'une barre oblique inversée :
'l\\'école'"""

QUIZ_INTRO = [
    ("Python est un langage…", "Python exécute le code directement, sans étape de compilation préalable.",
     [("interprété", True), ("compilé obligatoirement avant chaque exécution", False), ("réservé au développement web", False)]),
    ("Que veut dire « typage dynamique » ?", "On ne déclare pas le type : Python le déduit de la valeur.",
     [("On n'a pas besoin de déclarer le type des variables", True), ("Les variables changent de nom toutes seules", False),
      ("Il faut écrire int ou str devant chaque variable", False)]),
    ("Quel framework Python sert à créer des sites web ?", "Django et Flask sont deux frameworks web en Python.",
     [("Django", True), ("Biopython", False), ("Astropy", False)]),
    ("Python est multi-paradigme. Lequel de ces styles de programmation supporte-t-il ?",
     "Python supporte la programmation impérative, fonctionnelle et orientée objet.",
     [("Orienté objet", True), ("Aucun : un seul style est possible", False), ("Seulement l'assembleur", False)]),
]

QUIZ_VARIABLES = [
    ("Quel est le type de la valeur 3.14 ?", "Un nombre à virgule est un float.",
     [("float", True), ("int", False), ("str", False)]),
    ("Quel est le type de la valeur \"42\" (avec les guillemets) ?", "Entre guillemets, c'est du texte, même si ce sont des chiffres.",
     [("str", True), ("int", False), ("bool", False)]),
    ("Après a, b, c = 10, 20, 30, que vaut b ?", "L'affectation multiple donne les valeurs dans l'ordre : b reçoit 20.",
     [("20", True), ("10", False), ("30", False)]),
    ("Après x = 5 puis x += 3, que vaut x ?", "x += 3 équivaut à x = x + 3, donc 5 + 3 = 8.",
     [("8", True), ("3", False), ("53", False)]),
    ("Quel nom de variable est valide ?", "Un nom ne peut pas commencer par un chiffre ni contenir de tiret ou d'espace.",
     [("prix_total", True), ("2prix", False), ("prix-total", False)]),
    ("Comment écrire un commentaire sur une seule ligne ?", "Le # commente tout ce qui suit sur la ligne.",
     [("# mon commentaire", True), ("// mon commentaire", False), ("<!-- mon commentaire -->", False)]),
]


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
                _, titre, consigne, depart, attendu = lecon
                previous = Lesson.objects.create(module=module, title=titre, kind=Lesson.Kind.CODE, order=order,
                                                 prerequisite=previous, code_language="python", content=consigne,
                                                 starter_code=depart, expected_output=attendu)
        order += 1
        titre_quiz = f"Quiz : {chapitre['titre'][0].lower()}{chapitre['titre'][1:]}"
        previous = Lesson.objects.create(module=module, title=titre_quiz, kind=Lesson.Kind.QUIZ, order=order,
                                         prerequisite=previous)
        _quiz(previous, titre_quiz, chapitre["quiz"])
        if "devoir" in chapitre:
            order += 1
            titre, consigne = chapitre["devoir"]
            previous = Lesson.objects.create(module=module, title=titre, kind=Lesson.Kind.ASSIGNMENT, order=order,
                                             prerequisite=previous, content=consigne)
        added += 1
    return added


class Command(BaseCommand):
    help = ("Crée le cours de Python (gratuit) tiré du cours complet : leçons, exercices, quiz et devoirs. "
            "Rejouable : si le cours existe, seuls les chapitres manquants sont ajoutés.")

    def add_arguments(self, parser):
        parser.add_argument("--owner", help="Nom d'utilisateur du propriétaire du cours (par défaut : le premier super-utilisateur)")
        parser.add_argument("--reinitialiser", action="store_true",
                            help="Recrée les chapitres 3 et suivants avec le contenu actuel. Attention : la progression, "
                                 "les quiz et les devoirs des élèves dans ces chapitres sont supprimés.")

    @transaction.atomic
    def handle(self, *args, **options):
        course = Course.objects.filter(title=TITLE).first()
        if course is None:
            course = self._create_course(options)
            if course is None:
                return
        elif options["reinitialiser"]:
            supprimes = course.modules.filter(order__gt=2).count()
            course.modules.filter(order__gt=2).delete()
            self.stdout.write(f"{supprimes} chapitre(s) supprimé(s) pour être recréés.")
        added = _add_suite(course)
        if added:
            course.description = DESCRIPTION
            course.subtitle = "Le cours complet, de l'introduction aux dictionnaires"
            course.save(update_fields=["description", "subtitle"])
        lessons = Lesson.objects.filter(module__course=course)
        self.stdout.write(self.style.SUCCESS(
            f"Cours « {TITLE} » : {added} chapitre(s) ajouté(s). Total : {course.modules.count()} chapitres, "
            f"{lessons.count()} leçons dont {lessons.filter(kind=Lesson.Kind.QUIZ).count()} quiz, "
            f"{lessons.filter(kind=Lesson.Kind.CODE).count()} exercices et "
            f"{lessons.filter(kind=Lesson.Kind.ASSIGNMENT).count()} devoirs."
        ))

    def _create_course(self, options):
        """Crée le cours et ses deux premiers chapitres (introduction, données et variables)."""
        if options["owner"]:
            owner = User.objects.get(username=options["owner"])
        else:
            owner = User.objects.filter(is_superuser=True).order_by("pk").first()
        if owner is None:
            self.stderr.write("Aucun super-utilisateur : créez-en un (python manage.py createsuperuser) ou passez --owner.")
            return None

        course = Course.objects.create(
            instructor=owner, title=TITLE, subtitle="Introduction, données et variables",
            category=Category.objects.get_or_create(name="Programmation")[0], level=Course.Level.BEGINNER, price=0,
            description="Les premiers chapitres du cours complet de Python : ce qu'est Python, pourquoi l'apprendre, "
                        "les types de données, les variables, les opérateurs d'affectation, les règles de nommage, "
                        "les commentaires et les chaînes de caractères. Avec un exercice, deux quiz et un devoir.",
        )

        intro = Module.objects.create(course=course, title="Introduction à Python", order=1)
        l1 = Lesson.objects.create(module=intro, title="Qu'est-ce que Python ?", kind=Lesson.Kind.TEXT, order=1,
                                   is_preview=True, content=INTRO_DEFINITION)
        l2 = Lesson.objects.create(module=intro, title="Pourquoi apprendre Python ?", kind=Lesson.Kind.TEXT, order=2,
                                   prerequisite=l1, content=INTRO_POURQUOI)
        q1 = Lesson.objects.create(module=intro, title="Quiz : introduction à Python", kind=Lesson.Kind.QUIZ, order=3,
                                   prerequisite=l2)
        _quiz(q1, "Quiz : introduction à Python", QUIZ_INTRO)

        bases = Module.objects.create(course=course, title="Données et variables", order=2)
        previous = q1
        lessons = [
            ("Les données et leurs types", DONNEES),
            ("Déclarer et affecter une variable", VARIABLES),
            ("Les opérateurs d'affectation", OPERATEURS),
            ("Règles de nommage des variables", NOMMAGE),
            ("Commentaires et chaînes de caractères", COMMENTAIRES),
        ]
        for order, (title, content) in enumerate(lessons, 1):
            previous = Lesson.objects.create(module=bases, title=title, kind=Lesson.Kind.TEXT, order=order,
                                             prerequisite=previous, content=content)
        exercise = Lesson.objects.create(
            module=bases, title="Exercice : calculer un prix total", kind=Lesson.Kind.CODE, order=6, prerequisite=previous,
            code_language="python",
            content="Un article coûte 5000 et on en achète 3.\nComplétez le programme pour qu'il affiche le prix total.",
            starter_code="prix = 5000\nquantite = 3\n# calculez le total puis affichez-le\n",
            expected_output="15000",
        )
        q2 = Lesson.objects.create(module=bases, title="Quiz : données et variables", kind=Lesson.Kind.QUIZ, order=7,
                                   prerequisite=exercise)
        _quiz(q2, "Quiz : données et variables", QUIZ_VARIABLES)
        Lesson.objects.create(
            module=bases, title="Devoir : vos premières variables", kind=Lesson.Kind.ASSIGNMENT, order=8, prerequisite=q2,
            content="Écrivez un petit programme qui :\n"
                    "1. crée une variable nom (texte), une variable age (entier) et une variable taille (nombre à virgule) ;\n"
                    "2. ajoute 1 à age avec l'opérateur += ;\n"
                    "3. affiche les trois variables avec print.\n\n"
                    "Ajoutez un commentaire # au-dessus de chaque étape pour expliquer ce qu'elle fait.",
        )

        course.is_published = True
        course.review_status = Course.Review.APPROVED
        course.save(update_fields=["is_published", "review_status"])
        self.stdout.write(f"Cours créé et publié (propriétaire : {owner.username}, gratuit).")
        return course
