"""Suite du cours complet de Python (chapitres 3 à 7), tirée du PDF « cours_python_2026 ».

Chaque module : un titre, des leçons, puis un quiz. Une leçon est un tuple :
  ("texte", titre, contenu)
  ("code", titre, consigne, code_de_depart, sortie_attendue)
Un quiz est une liste de (question, explication, [(choix, correct), ...]).

Dans les contenus, chaque bloc « Exemple : » suivi de « Résultat : » est exécuté par les tests :
le résultat écrit doit être exactement ce que Python affiche.
"""

MODULES = []

# ---------------------------------------------------------------- 3. print, input, formatage
MODULES.append({
    "titre": "Afficher et saisir : print, input et formatage",
    "lecons": [
        ("texte", "La fonction print", """Définition
print permet d'afficher une information ou la valeur d'une expression à l'écran.

Syntaxe
print(texte)
print(nombre)
print(variable)
print(expression)
print(texte, nombre, variable, expression)

Exemple :
print("Bonjour")
print(10)
print(5 + 3)
Résultat :
Bonjour
10
8

Plusieurs valeurs dans un même print sont séparées par un espace.
Exemple :
age = 24
print("Bonjour", "Samba", "tu as", age, "ans")
Résultat :
Bonjour Samba tu as 24 ans

Le paramètre sep change le séparateur, et end change ce qui est affiché à la fin (un retour à la ligne par défaut).
Exemple :
print("2026", "10", "07", sep="-")
print("A", end=" ")
print("B")
Résultat :
2026-10-07
A B"""),

        ("texte", "La fonction input", """Définition
input permet à l'utilisateur de saisir une information au clavier.

Syntaxe
nom_variable = input("Texte affiché")

À chaque input, le programme s'arrête et attend que l'utilisateur tape une valeur puis appuie sur Entrée.

Important : la valeur saisie est TOUJOURS une chaîne de caractères (str), même si l'utilisateur tape un nombre.

Exemple de saisie
nom = input("Votre nom : ")        # l'utilisateur tape : Samba
print("Bonjour", nom)              # affiche : Bonjour Samba

Pour récupérer un nombre, on convertit la saisie :
age = int(input("Votre âge : "))           # nombre entier
taille = float(input("Votre taille : "))   # nombre à virgule

Pourquoi convertir ? Voici ce qui se passe avec deux textes au lieu de deux nombres.
Exemple :
a = "5"
b = "3"
print(a + b)
print(int(a) + int(b))
Résultat :
53
8"""),

        ("texte", "Le formatage des chaînes", """Définition
Formater, c'est insérer des valeurs dans un texte. Il existe trois méthodes.

1. Les f-strings (recommandées, modernes et lisibles)
Syntaxe : f"texte {variable} texte {expression}"
Exemple :
nom = "Samba"
age = 24
print(f"Je m'appelle {nom} et j'ai {age} ans.")
print(f"Dans 10 ans, j'aurai {age + 10} ans.")
Résultat :
Je m'appelle Samba et j'ai 24 ans.
Dans 10 ans, j'aurai 34 ans.

2. La méthode str.format() (classique, encore utilisée)
Syntaxe : "texte {} texte {}".format(valeur1, valeur2)
Exemple :
print("Je m'appelle {} et j'ai {} ans.".format("Samba", 24))
print("Prénom : {1} Nom : {0}".format("Dembele", "Samba"))
print("Je m'appelle {nom}".format(nom="Samba"))
Résultat :
Je m'appelle Samba et j'ai 24 ans.
Prénom : Samba Nom : Dembele
Je m'appelle Samba

3. L'opérateur % (ancienne méthode, à éviter sauf cas particulier)
Exemple :
print("Je m'appelle %s et j'ai %d ans." % ("Samba", 24))
Résultat :
Je m'appelle Samba et j'ai 24 ans.

Mise en forme avec les f-strings
:<10 aligne à gauche, :>10 à droite, :^10 centre (sur 10 caractères) ; :*^10 remplit avec des * ; :.2f garde 2 chiffres après la virgule.
Exemple :
nom = "Ali"
print(f"[{nom:<6}]")
print(f"[{nom:>6}]")
print(f"[{nom:*^9}]")
print(f"{3.14159:.2f}")
Résultat :
[Ali   ]
[   Ali]
[***Ali***]
3.14"""),

        ("texte", "Les types d'expressions", """Définition
Une expression est un calcul ou une comparaison que Python évalue pour produire une valeur.

1. Expressions arithmétiques
+ addition · - soustraction · * multiplication · / division réelle · // division entière · % reste · ** puissance
Exemple :
print(5 + 3, 5 - 3, 5 * 3)
print(5 / 2, 5 // 2, 5 % 2)
print(2 ** 3)
Résultat :
8 2 15
2.5 2 1
8

2. Expressions de comparaison (le résultat est True ou False)
== égal · != différent · > · < · >= · <=
Exemple :
print(5 == 5, 5 != 3, 5 > 3, 5 < 3, 5 >= 5, 5 <= 3)
Résultat :
True True True False True False

3. Expressions logiques
and : vrai si les deux sont vrais · or : vrai si au moins un est vrai · not : inverse
Exemple :
print(True and False, True or False, not True)
Résultat :
False True False

4. Expressions d'appartenance
Exemple :
print("a" in "chat", "z" not in "chat")
Résultat :
True True

5. Expressions d'identité : is vérifie si deux noms désignent le même objet en mémoire
Exemple :
a = [1, 2]
b = a
c = [1, 2]
print(a is b, a is c, a == c)
Résultat :
True False True

6. Expressions sur les chaînes
Exemple :
print("Py" + "thon")
print("Hi" * 3)
Résultat :
Python
HiHiHi"""),

        ("code", "Exercice : l'aire du cercle",
         "Calculez l'aire d'un cercle de rayon 3 avec la formule aire = 3.14 × rayon².\nAffichez le résultat avec 2 chiffres après la virgule.",
         "rayon = 3\n# calculez l'aire puis affichez-la avec 2 chiffres après la virgule\n",
         "28.26"),
    ],
    "quiz": [
        ("Quel est le type de la valeur renvoyée par input() ?", "input renvoie toujours une chaîne : il faut convertir avec int() ou float().",
         [("str (texte)", True), ("int (entier)", False), ("float (nombre à virgule)", False)]),
        ("Que vaut 7 // 2 ?", "// est la division entière : 7 // 2 = 3.",
         [("3", True), ("3.5", False), ("1", False)]),
        ("Que vaut 7 % 2 ?", "% donne le reste de la division : 7 = 2 × 3 + 1.",
         [("1", True), ("3", False), ("3.5", False)]),
        ("Quelle est la méthode de formatage recommandée aujourd'hui ?", "Les f-strings sont les plus lisibles et les plus utilisées.",
         [("Les f-strings : f\"Bonjour {nom}\"", True), ("L'opérateur %", False), ("La concaténation obligatoire avec +", False)]),
        ("Que vaut l'expression True and False ?", "and est vrai seulement si les deux côtés sont vrais.",
         [("False", True), ("True", False), ("None", False)]),
        ("Que donne \"Hi\" * 3 ?", "Multiplier une chaîne par un entier la répète.",
         [("HiHiHi", True), ("Hi3", False), ("une erreur", False)]),
        ("Avec a = \"5\" et b = \"3\", que donne a + b ?", "Ce sont deux textes : + les assemble.",
         [("53", True), ("8", False), ("une erreur", False)]),
    ],
})

# ---------------------------------------------------------------- 4. conditions
MODULES.append({
    "titre": "Les conditions",
    "lecons": [
        ("texte", "La condition simple : if", """Définition
Les structures conditionnelles permettent à un programme de prendre des décisions : si une condition est vraie, fais ceci ; sinon, fais autre chose.
En Python, il existe : la condition simple (if), les conditions multiples (if / else, if / elif / else), les conditions imbriquées, la condition ternaire et l'instruction match.

La condition simple vérifie une seule situation : si elle est vraie, le bloc s'exécute ; sinon, rien ne se passe.

Syntaxe
if condition:
    instruction_1
    instruction_2

N'oubliez jamais les deux-points ( : ) et le décalage (l'indentation) des instructions.

Exemple :
age = 18
if age >= 18:
    print("Majeur")
Résultat :
Majeur

Exemple :
temperature = 100
if temperature >= 100:
    print("L'eau bout")
print("Fin du programme")
Résultat :
L'eau bout
Fin du programme

Si la condition est fausse, le bloc est ignoré.
Exemple :
age = 15
if age >= 18:
    print("Majeur")
print("Fin")
Résultat :
Fin"""),

        ("texte", "if / else et if / elif / else", """1. if / else : deux cas possibles
Syntaxe
if condition:
    instructions si vrai
else:
    instructions si faux

Exemple :
temperature = 20
if temperature >= 100:
    print("L'eau bout")
else:
    print("L'eau est froide")
Résultat :
L'eau est froide

2. if / elif / else : plusieurs cas testés dans l'ordre
Python exécute le premier bloc dont la condition est vraie, puis ignore les autres.
Syntaxe
if condition_1:
    instructions
elif condition_2:
    instructions
else:
    instructions

Exemple :
age = 18
if age > 18:
    print("Adulte")
elif age == 18:
    print("Exactement 18 ans")
else:
    print("Mineur")
Résultat :
Exactement 18 ans

Exemple :
note = 14
if note >= 16:
    print("Très bien")
elif note >= 12:
    print("Bien")
elif note >= 10:
    print("Passable")
else:
    print("Insuffisant")
Résultat :
Bien"""),

        ("texte", "Les conditions imbriquées", """Définition
Une condition imbriquée est une condition placée à l'intérieur d'une autre : la deuxième n'est testée que si la première est vraie.

Syntaxe
if condition_1:
    if condition_2:
        instructions
    else:
        instructions
else:
    instructions

Exemple :
nombre = 10
if nombre > 0:
    print("Le nombre est positif")
    if nombre % 2 == 0:
        print("Le nombre est pair")
    else:
        print("Le nombre est impair")
else:
    print("Le nombre est négatif ou nul")
Résultat :
Le nombre est positif
Le nombre est pair

Exemple :
nombre = -4
if nombre > 0:
    if nombre % 2 == 0:
        print("positif et pair")
else:
    print("négatif ou nul")
Résultat :
négatif ou nul

Attention à ne pas trop imbriquer : le code devient vite difficile à lire."""),

        ("texte", "La condition ternaire", """Définition
La condition ternaire écrit un if / else simple sur une seule ligne, pour choisir entre deux valeurs.

Syntaxe
variable = valeur_si_vrai if condition else valeur_si_faux

C'est l'équivalent de :
if condition:
    variable = valeur_si_vrai
else:
    variable = valeur_si_faux

Exemple :
a = 100
b = 200
x = b if b > a else a
print(x)
Résultat :
200

Exemple :
age = 20
statut = "majeur" if age >= 18 else "mineur"
print(statut)
Résultat :
majeur

Exemple :
nombre = 7
print("pair" if nombre % 2 == 0 else "impair")
Résultat :
impair"""),

        ("texte", "L'instruction match", """Définition
match compare une valeur à plusieurs cas possibles, de façon plus lisible qu'une longue suite de elif.

Syntaxe 1
match variable:
    case motif1:
        instructions
    case motif2:
        instructions
    case _:
        instructions par défaut (aucun motif ne correspond)

Exemple :
jour = 3
match jour:
    case 1:
        print("Lundi")
    case 2:
        print("Mardi")
    case 3:
        print("Mercredi")
    case _:
        print("Jour invalide")
Résultat :
Mercredi

Syntaxe 2 : plusieurs valeurs dans un même cas, séparées par |
Exemple :
note = 14
match note:
    case 10 | 11 | 12:
        print("Passable")
    case 13 | 14:
        print("Bien")
    case 15 | 16 | 17 | 18 | 19 | 20:
        print("Très bien")
    case _:
        print("Insuffisant")
Résultat :
Bien

Le tiret bas _ sert pour le cas où aucune option ne correspond.
Exemple :
jour = 9
match jour:
    case 1:
        print("Lundi")
    case _:
        print("Jour invalide")
Résultat :
Jour invalide"""),

        ("code", "Exercice : pair ou impair",
         "La variable nombre vaut 7. Utilisez une condition pour afficher « pair » si le nombre est divisible par 2, et « impair » sinon.",
         "nombre = 7\n# affichez pair ou impair\n",
         "impair"),
    ],
    "quiz": [
        ("Quel mot-clé teste un cas supplémentaire après un if ?", "elif (contraction de else if) teste un nouveau cas.",
         [("elif", True), ("elseif", False), ("case", False)]),
        ("Que se passe-t-il si la condition d'un if seul est fausse ?", "Sans else, le bloc est simplement ignoré.",
         [("Rien : le programme continue", True), ("Une erreur s'affiche", False), ("Le programme s'arrête", False)]),
        ("Que vaut x après : x = \"oui\" if 3 > 5 else \"non\" ?", "3 > 5 est faux, donc on prend la valeur après else.",
         [("\"non\"", True), ("\"oui\"", False), ("None", False)]),
        ("Dans un match, à quoi sert case _ ?", "_ attrape toutes les valeurs qui ne correspondent à aucun autre cas.",
         [("Au cas par défaut, quand rien ne correspond", True), ("À ignorer la variable", False), ("À arrêter le programme", False)]),
        ("Que faut-il toujours écrire à la fin de la ligne if condition ?", "Les deux-points ouvrent le bloc, qui doit être indenté.",
         [("Les deux-points :", True), ("Un point-virgule ;", False), ("Rien", False)]),
        ("Comment écrire plusieurs valeurs dans un même case ?", "Le symbole | signifie « ou » dans un motif.",
         [("case 1 | 2 | 3:", True), ("case 1, 2, 3:", False), ("case 1 or 2 or 3:", False)]),
        ("Avec note = 11, quel bloc s'exécute : if note >= 16 / elif note >= 12 / elif note >= 10 / else ?", "Python s'arrête au premier cas vrai : 11 >= 10.",
         [("Le troisième (note >= 10)", True), ("Le deuxième (note >= 12)", False), ("Le else", False)]),
    ],
})

# ---------------------------------------------------------------- 5. boucles
MODULES.append({
    "titre": "Les boucles",
    "lecons": [
        ("texte", "for ou while ?", """Définition
Les structures répétitives (boucles) exécutent plusieurs fois une même suite d'instructions.

• Quand le nombre de répétitions est connu à l'avance : on utilise la boucle for.
• Quand il n'est pas connu, et que la répétition dépend d'une condition : on utilise la boucle while, qui s'arrête dès que la condition devient fausse.

Exemple : afficher 3 fois « Bonjour » (nombre connu : for)
Exemple :
for i in range(3):
    print("Bonjour")
Résultat :
Bonjour
Bonjour
Bonjour

Exemple : diviser par 2 tant que le nombre est plus grand que 1 (nombre de tours inconnu : while)
Exemple :
n = 20
while n > 1:
    n = n // 2
    print(n)
Résultat :
10
5
2
1"""),

        ("texte", "La boucle for et range", """Syntaxe
for variable in séquence:
    instructions

Une séquence peut être une chaîne de caractères, un range, une liste, un tuple, un dictionnaire…

1. Parcourir une chaîne
Exemple :
for lettre in "python":
    print(lettre)
Résultat :
p
y
t
h
o
n

2. La fonction range(start, end, step)
• start : valeur de départ (0 par défaut)
• end : valeur de fin, EXCLUE
• step : le pas (1 par défaut)
Exemple :
print(list(range(5)))
print(list(range(3, 8)))
print(list(range(2, 10, 2)))
print(list(range(10, 2, -2)))
Résultat :
[0, 1, 2, 3, 4]
[3, 4, 5, 6, 7]
[2, 4, 6, 8]
[10, 8, 6, 4]

3. for avec range : afficher les nombres de 0 à 10
Exemple :
for nombre in range(0, 11):
    print(nombre, end=" ")
Résultat :
0 1 2 3 4 5 6 7 8 9 10"""),

        ("texte", "Les boucles for imbriquées", """Définition
Une boucle for imbriquée est une boucle placée à l'intérieur d'une autre. À chaque tour de la boucle externe, la boucle interne s'exécute entièrement.

Syntaxe
for variable_1 in séquence_1:
    for variable_2 in séquence_2:
        instructions

Exemple :
for i in range(1, 4):
    for j in range(1, 4):
        print(i * j, end=" ")
    print()
Résultat :
1 2 3
2 4 6
3 6 9

Exemple : la table de multiplication de 7
Exemple :
for i in range(1, 4):
    print(f"7 x {i} = {7 * i}")
Résultat :
7 x 1 = 7
7 x 2 = 14
7 x 3 = 21"""),

        ("texte", "La boucle while", """Définition
La boucle while répète ses instructions tant qu'une condition est vraie, et s'arrête dès qu'elle devient fausse.

Syntaxe
initialisation
while condition:
    instructions
    modification de la variable

Exemple :
i = 3
while i != 0:
    print("bonjour", i)
    i -= 1
Résultat :
bonjour 3
bonjour 2
bonjour 1

Exemple : compter jusqu'à ce que la somme dépasse 10
Exemple :
total = 0
n = 0
while total <= 10:
    n += 1
    total += n
print(n, total)
Résultat :
5 15

Attention : si la condition reste toujours vraie, on obtient une boucle infinie (oubli de i -= 1, par exemple)."""),

        ("texte", "break et continue", """1. break : interrompre la boucle immédiatement
Exemple :
for i in range(1, 10):
    if i == 5:
        break
    print(i)
Résultat :
1
2
3
4

2. continue : ignorer la fin du tour en cours et passer au tour suivant
Exemple :
for i in range(1, 6):
    if i == 3:
        continue
    print(i)
Résultat :
1
2
4
5

Exemple : afficher seulement les nombres impairs de 1 à 9
Exemple :
for i in range(1, 10):
    if i % 2 == 0:
        continue
    print(i, end=" ")
Résultat :
1 3 5 7 9"""),

        ("code", "Exercice : la somme de 1 à 10",
         "Avec une boucle for et range, calculez la somme des nombres de 1 à 10, puis affichez-la.",
         "total = 0\n# ajoutez chaque nombre de 1 à 10 à total, puis affichez total\n",
         "55"),
    ],
    "quiz": [
        ("Quelles valeurs donne range(3, 7) ?", "La valeur de fin est exclue.",
         [("3, 4, 5, 6", True), ("3, 4, 5, 6, 7", False), ("4, 5, 6, 7", False)]),
        ("Quelle boucle choisir quand on ne connaît pas le nombre de répétitions ?", "while répète tant qu'une condition est vraie.",
         [("while", True), ("for avec range", False), ("match", False)]),
        ("Que fait break ?", "break sort de la boucle tout de suite.",
         [("Il arrête la boucle immédiatement", True), ("Il passe au tour suivant", False), ("Il recommence la boucle", False)]),
        ("Que fait continue ?", "continue saute la fin du tour et passe au suivant.",
         [("Il passe directement au tour suivant", True), ("Il arrête la boucle", False), ("Il affiche la valeur", False)]),
        ("Que se passe-t-il si la condition d'un while ne devient jamais fausse ?", "La boucle ne s'arrête jamais.",
         [("Une boucle infinie", True), ("La boucle ne s'exécute pas", False), ("Python corrige tout seul", False)]),
        ("Quelles valeurs donne range(10, 2, -2) ?", "Avec un pas négatif, on descend, et 2 est exclu.",
         [("10, 8, 6, 4", True), ("10, 8, 6, 4, 2", False), ("2, 4, 6, 8", False)]),
    ],
})

# ---------------------------------------------------------------- 6. fonctions
MODULES.append({
    "titre": "Les fonctions",
    "lecons": [
        ("texte", "Qu'est-ce qu'une fonction ?", """Définition
Imaginez une boîte magique :
• ce qu'on met dedans s'appelle l'entrée ;
• à l'intérieur, il y a une règle, toujours la même ;
• ce qui sort, après application de la règle, s'appelle la sortie.

En mathématiques : on donne x, la formule calcule f(x), et la boîte renvoie la valeur de f(x).
En programmation : on donne des paramètres, les instructions de la fonction s'exécutent, et return renvoie le résultat.

Une fonction est un bloc de code réutilisable qui exécute une tâche précise. Elle sert à éviter de répéter du code, organiser son programme, rendre le code plus clair et effectuer une action bien définie.

Pour travailler avec les fonctions, il faut d'abord les définir, puis les appeler.

Exemple : la fonction f(x) = 2x + 1 en Python
Exemple :
def f(x):
    return 2 * x + 1
print(f(3))
print(f(10))
Résultat :
7
21"""),

        ("texte", "Définir et appeler une fonction", """Syntaxe de la définition
def nom_fonction(arg1, arg2):
    instructions
    return resultat

Il existe 4 types de fonctions.

1. Sans argument, sans return
Exemple :
def dire_bonjour():
    print("Bonjour")
dire_bonjour()
Résultat :
Bonjour

2. Sans argument, avec return
Exemple :
def valeur_pi():
    return 3.14
p = valeur_pi()
print(p)
Résultat :
3.14

3. Avec arguments, sans return
Exemple :
def saluer(nom):
    print("Bonjour", nom)
saluer("Samba")
Résultat :
Bonjour Samba

4. Avec arguments, avec return
Exemple :
def addition(a, b):
    return a + b
resultat = addition(2, 3)
print(resultat)
print(addition(10, 5))
Résultat :
5
15

return renvoie une valeur à l'endroit où la fonction a été appelée et termine la fonction. Une fonction sans return renvoie None.
Exemple :
def rien():
    x = 1
print(rien())
Résultat :
None"""),

        ("texte", "La portée des variables", """Définition
La portée d'une variable indique où elle peut être utilisée. On distingue les variables globales et locales.

1. Variable globale : définie en dehors de toute fonction, lisible partout.
Exemple :
x = 10
def afficher():
    print(x)
afficher()
Résultat :
10

2. Variable locale : définie dans une fonction, utilisable seulement dans cette fonction.
Exemple :
def calcul():
    y = 5
    print(y)
calcul()
Résultat :
5

Ici, écrire print(y) en dehors de la fonction provoquerait une erreur NameError.

3. Modifier une variable locale ne change pas la variable globale du même nom.
Exemple :
x = 0
def changer():
    x = 20
changer()
print(x)
Résultat :
0

4. Pour modifier une variable globale dans une fonction, il faut le mot-clé global.
Exemple :
x = 10
def changer():
    global x
    x = 20
changer()
print(x)
Résultat :
20"""),

        ("code", "Exercice : la fonction carré",
         "Écrivez une fonction carre(x) qui renvoie x × x avec return.\nAffichez ensuite le résultat de carre(7).",
         "def carre(x):\n    # renvoyez x multiplié par lui-même\n    pass\n\nprint(carre(7))\n",
         "49"),
    ],
    "quiz": [
        ("Quel mot-clé sert à définir une fonction ?", "def (pour define) commence la définition d'une fonction.",
         [("def", True), ("function", False), ("func", False)]),
        ("À quoi sert return ?", "return renvoie une valeur à l'appelant et termine la fonction.",
         [("À renvoyer une valeur et terminer la fonction", True), ("À afficher une valeur", False), ("À recommencer la fonction", False)]),
        ("Une variable créée dans une fonction est…", "Elle est locale : elle n'existe que dans la fonction.",
         [("locale", True), ("globale", False), ("visible partout", False)]),
        ("Comment modifier une variable globale x dans une fonction ?", "Il faut déclarer global x au début de la fonction.",
         [("Avec global x dans la fonction", True), ("C'est impossible", False), ("Avec return x", False)]),
        ("Que renvoie une fonction sans return ?", "Sans return, une fonction renvoie None.",
         [("None", True), ("0", False), ("une erreur", False)]),
        ("Avec def f(x): return 2 * x + 1, que vaut f(3) ?", "2 × 3 + 1 = 7.",
         [("7", True), ("6", False), ("5", False)]),
    ],
})

# ---------------------------------------------------------------- 7. types d'arguments
MODULES.append({
    "titre": "Les types d'arguments",
    "lecons": [
        ("texte", "Positionnels, nommés et par défaut", """Définition
Python offre plusieurs manières de définir et de donner les arguments d'une fonction.

1. Arguments positionnels : l'ordre compte.
Exemple :
def saluer(nom, age):
    print("Nom :", nom, "- Âge :", age)
saluer("Samba", 18)
Résultat :
Nom : Samba - Âge : 18

2. Arguments nommés : on précise le nom du paramètre à l'appel, l'ordre n'a plus d'importance.
Exemple :
def saluer(nom, age):
    print(f"Bonjour {nom}, tu as {age} ans")
saluer(age=30, nom="Samba")
Résultat :
Bonjour Samba, tu as 30 ans

3. Arguments avec valeur par défaut : ils deviennent facultatifs.
Exemple :
def saluer(nom, age=18):
    print(nom, age)
saluer("Samba")
saluer("Samba", 20)
Résultat :
Samba 18
Samba 20"""),

        ("texte", "*args et **kwargs", """4. Nombre illimité d'arguments positionnels : *args
Ils arrivent sous forme de tuple.
Exemple :
def voir(*nombres):
    print(nombres)
voir(1, 2, 3, 4)
Résultat :
(1, 2, 3, 4)

Exemple :
def addition(*nombres):
    total = 0
    for n in nombres:
        total += n
    return total
print(addition(5, 10, 15))
print(addition(1, 2))
Résultat :
30
3

5. Nombre illimité d'arguments nommés : **kwargs
Ils arrivent sous forme de dictionnaire.
Exemple :
def afficher_infos(**infos):
    print(infos)
afficher_infos(nom="Samba", age=18)
Résultat :
{'nom': 'Samba', 'age': 18}

Exemple :
def afficher_infos(**infos):
    for cle, valeur in infos.items():
        print(cle, ":", valeur)
afficher_infos(nom="Samba", ville="Laval")
Résultat :
nom : Samba
ville : Laval"""),

        ("texte", "Arguments uniquement nommés (*) ou uniquement positionnels (/)", """6. Arguments uniquement nommés avec * seul
Tous les paramètres placés après * doivent être donnés avec leur nom.
Exemple :
def ma_fonction(a, *, b):
    print(a, b)
ma_fonction(1, b=2)
Résultat :
1 2

ma_fonction(1, 2) provoquerait une erreur TypeError.

Ne confondez pas :
• def f(*args) : accepte un nombre illimité d'arguments positionnels ;
• def f(*, arg) : oblige à nommer les arguments qui suivent.

7. Arguments uniquement positionnels avec / (depuis Python 3.8)
Tout ce qui est avant / doit être donné sans nom.
Exemple :
def fonction(a, b, /):
    print(a, b)
fonction(1, 2)
Résultat :
1 2

fonction(a=1, b=2) provoquerait une erreur TypeError."""),

        ("code", "Exercice : le produit de plusieurs nombres",
         "Écrivez une fonction produit(*nombres) qui renvoie le produit de tous les nombres reçus.\nAffichez ensuite produit(2, 3, 4).",
         "def produit(*nombres):\n    resultat = 1\n    # multipliez resultat par chaque nombre\n    return resultat\n\nprint(produit(2, 3, 4))\n",
         "24"),
    ],
    "quiz": [
        ("Sous quelle forme une fonction reçoit-elle *args ?", "Les arguments positionnels supplémentaires sont regroupés dans un tuple.",
         [("Un tuple", True), ("Un dictionnaire", False), ("Une liste", False)]),
        ("Sous quelle forme une fonction reçoit-elle **kwargs ?", "Les arguments nommés supplémentaires sont regroupés dans un dictionnaire.",
         [("Un dictionnaire", True), ("Un tuple", False), ("Une chaîne", False)]),
        ("Avec def saluer(nom, age=18), que vaut age pour saluer(\"Awa\") ?", "Sans valeur donnée, la valeur par défaut est utilisée.",
         [("18", True), ("None", False), ("une erreur", False)]),
        ("Avec def f(a, *, b), quel appel est correct ?", "Après * seul, b doit être nommé.",
         [("f(1, b=2)", True), ("f(1, 2)", False), ("f(a=1, 2)", False)]),
        ("Avec def f(a, b, /), quel appel provoque une erreur ?", "Avant /, les arguments ne peuvent pas être nommés.",
         [("f(a=1, b=2)", True), ("f(1, 2)", False), ("f(5, 6)", False)]),
    ],
})
