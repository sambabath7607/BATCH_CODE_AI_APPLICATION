"""Début du cours complet de Python (chapitres 1 et 2), tiré du PDF « cours_python_2026 », pages 5 à 65.

Même format que _cours_python_suite : chaque notion suit « Définition », « Syntaxe », puis « Exemple : » et
« Résultat : » (vérifiés par les tests).
"""

MODULES = []

# ---------------------------------------------------------------- 1. introduction
MODULES.append({
    "titre": "Introduction à Python",
    "lecons": [
        ("texte", "Qu'est-ce que Python ?", """Définition
Python est un langage de programmation interprété, polyvalent et orienté objet. Il est reconnu pour sa syntaxe claire et intuitive : le code est facile à lire, et le développeur peut se concentrer sur la logique plutôt que sur la complexité de la syntaxe.

Caractéristiques principales
• Langage interprété : pas de compilation préalable, le code peut être exécuté directement.
• Multi-paradigme : Python supporte la programmation impérative, fonctionnelle, orientée objet, et plus.
• Typage dynamique : les variables n'ont pas besoin d'être déclarées avec un type précis.
• Extensible et portable : Python fonctionne sur de nombreuses plateformes et peut s'intégrer à d'autres langages (comme C ou Java).
• Grande communauté : un immense écosystème de bibliothèques (NumPy, Pandas, TensorFlow, Flask, etc.).

Syntaxe
Un programme Python est une suite d'instructions, une par ligne, exécutées de haut en bas.
instruction_1
instruction_2

Exemple :
print("Bonjour, Python !")
print(2 + 3)
Résultat :
Bonjour, Python !
5"""),

        ("texte", "Pourquoi apprendre Python ?", """Définition
Python est l'un des langages les plus utilisés au monde, pour cinq raisons principales.

1. Python est un langage interprété
Avec des langages comme C, C++, Rust, Go, Swift, Java, Kotlin, Fortran ou Ada, il faut écrire les instructions, puis compiler, puis exécuter le code. Avec Python, pas besoin de compiler : on écrit, on lance, et on voit les résultats instantanément.

2. La simplicité de la syntaxe
Afficher « Hello World » tient en une seule ligne, sans point-virgule ni accolades.
Syntaxe
print("texte")
Exemple :
print("Hello World")
Résultat :
Hello World

3. Une polyvalence incroyable
Python est utilisé en développement web (Django, Flask), en intelligence artificielle (apprentissage automatique, traitement du langage, vision par ordinateur), en analyse de données, en automatisation, dans les jeux vidéo, et même pour piloter des robots.

4. Le domaine scientifique
• Mathématiques : calculs numériques, algèbre, statistiques (NumPy, SymPy).
• Chimie : analyser des données d'expériences, simuler des réactions (Pandas, Matplotlib, RDKit, PySCF).
• Astronomie et astrophysique : Astropy.
• Biologie et génétique : lire et analyser des séquences ADN (Biopython).

5. Multi-paradigme
Python permet la programmation impérative, la programmation fonctionnelle et la programmation orientée objet."""),
    ],
    "quiz": [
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
    ],
})

# ---------------------------------------------------------------- 2. données et variables
MODULES.append({
    "titre": "Données et variables",
    "lecons": [
        ("texte", "Les données et leurs types", """1. Qu'est-ce qu'une donnée ?
Définition
Une donnée est une valeur brute que l'on manipule dans un programme : un nombre, un texte, un booléen (vrai ou faux), etc.

2. Les types de données de base
Définition
• int : nombre entier (5, -3, 42)
• float : nombre à virgule (3.14, 0.0, -12.5)
• str : chaîne de caractères, du texte ("Bonjour", 'Python')
• bool : booléen, True ou False
• NoneType : absence de valeur, None
Syntaxe
type(valeur)       # donne le type d'une valeur
Exemple :
print(type(42))
print(type(3.14))
print(type("Bonjour"))
print(type(True))
print(type(None))
Résultat :
<class 'int'>
<class 'float'>
<class 'str'>
<class 'bool'>
<class 'NoneType'>

3. Différence entre donnée et variable
Définition
Une donnée est une valeur brute, comme "Bonjour" ou 42. Une variable est un nom (comme message ou age) qu'on utilise pour stocker cette donnée en mémoire : la donnée est le contenu, la variable est le contenant, une boîte étiquetée.
Syntaxe
nom_variable = donnée
Exemple :
nombre = 42
print(42)
print(nombre)
Résultat :
42
42"""),

        ("texte", "Déclarer et affecter une variable", """1. Déclarer une variable
Définition
En Python, on n'a pas besoin de préciser le type (int, float, bool, str) comme dans d'autres langages : on nomme la variable, on met un signe =, et on lui donne une valeur. Python s'occupe du type.
Syntaxe
nom_variable = valeur
Exemple :
age = 20
temperature = 36.5
prix = 1999.99
actif = True
print(age, temperature, prix, actif)
Résultat :
20 36.5 1999.99 True

2. L'affectation
Définition
L'affectation, c'est donner une valeur à une variable avec l'opérateur =. Attention : ce n'est pas une égalité mathématique. « = » signifie : « prends ce qui est à droite et place-le dans la variable à gauche ».
Syntaxe
variable = valeur
variable1, variable2, variable3 = valeur1, valeur2, valeur3     # affectation multiple
variable1 = variable2 = variable3 = valeur                        # affectation en chaîne
Exemple :
a, b, c = 10, 20, 30
print(a, b, c)
x = y = z = 100
print(x, y, z)
Résultat :
10 20 30
100 100 100

3. Utiliser une variable
Définition
On utilise une variable quand on se sert de sa valeur pour faire quelque chose : un calcul, un affichage…
Syntaxe
nouvelle_variable = expression avec des variables
Exemple :
prix = 5000
quantite = 3
total = prix * quantite
print(total)
Résultat :
15000"""),

        ("texte", "Les opérateurs d'affectation", """Définition
En plus de « = », Python propose des opérateurs qui modifient une variable existante en une seule écriture.

Syntaxe
x = 5      attribue une valeur
x += 3     équivaut à x = x + 3
x -= 2     équivaut à x = x - 2
x *= 4     équivaut à x = x * 4
x /= 2     équivaut à x = x / 2
x //= 2    équivaut à x = x // 2 (division entière)
x %= 3     équivaut à x = x % 3 (reste de la division)

Exemple :
score = 10
score += 5
print(score)
score -= 3
print(score)
score *= 2
print(score)
Résultat :
15
12
24

Exemple :
x = 17
x //= 5
print(x)
y = 17
y %= 5
print(y)
Résultat :
3
2"""),

        ("texte", "Règles de nommage des variables", """Définition
Le nom d'une variable doit respecter des règles :
• il commence par une lettre (a–z, A–Z) ou par un tiret bas _ ;
• il contient ensuite des lettres, des chiffres (0–9) et des tirets bas ;
• la casse compte : nom et Nom sont deux variables différentes ;
• il ne commence pas par un chiffre ;
• il ne contient ni espace, ni tiret (-), ni caractère spécial comme @ ou ! ;
• il évite les mots réservés et les noms déjà utilisés par Python : def, for, print, input…

Syntaxe
nom_valide = valeur        # lettres, chiffres, _ ; ne commence pas par un chiffre
Noms valides : age, prix_total, _compteur, note2
Noms invalides : 2note, prix-total, mon age

Exemple :
nom = "Samba"
Nom = "Awa"
prix_total = 25
note2 = 18
print(nom, Nom, prix_total, note2)
Résultat :
Samba Awa 25 18"""),

        ("texte", "Commentaires et chaînes de caractères", """1. Les commentaires
Définition
Un commentaire est un texte ignoré par Python : il sert à expliquer le code.
Syntaxe
# commentaire sur une seule ligne
\"\"\"commentaire
sur plusieurs lignes\"\"\"
Exemple :
# ce commentaire n'est pas exécuté
print("Bonjour")  # un commentaire en fin de ligne
Résultat :
Bonjour

2. Les chaînes de caractères
Définition
Une chaîne de caractères (str) est du texte placé entre guillemets. Tout ce qui est entre les guillemets est du texte, y compris les nombres : "42" est un texte, 42 est un nombre.
Syntaxe
"votre texte"
'votre texte'
\"\"\"votre texte\"\"\"
'''votre texte'''
Pour mettre un guillemet à l'intérieur, on le précède d'une barre oblique inversée \\ ou on utilise l'autre type de guillemets.
Exemple :
print("double")
print('simple')
print("l'école")
print('l\\'école')
print(type("42"), type(42))
Résultat :
double
simple
l'école
l'école
<class 'str'> <class 'int'>"""),

        ("code", "Exercice : calculer un prix total",
         "Un article coûte 5000 et on en achète 3.\nComplétez le programme pour qu'il affiche le prix total.",
         "prix = 5000\nquantite = 3\n# calculez le total puis affichez-le\n",
         "15000"),
    ],
    "quiz": [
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
    ],
    "devoir": ("Devoir : vos premières variables", """Écrivez un petit programme qui :
1. crée une variable nom (texte), une variable age (entier) et une variable taille (nombre à virgule) ;
2. ajoute 1 à age avec l'opérateur += ;
3. affiche les trois variables avec print.

Ajoutez un commentaire # au-dessus de chaque étape pour expliquer ce qu'elle fait."""),
})
