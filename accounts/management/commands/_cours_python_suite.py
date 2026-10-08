"""Suite du cours complet de Python (chapitres 3 et suivants), tirée du PDF « cours_python_2026 ».

Chaque module : un titre, des leçons, puis un quiz. Une leçon est un tuple :
  ("texte", titre, contenu)
  ("code", titre, consigne, code_de_depart, sortie_attendue)
Un quiz est une liste de (question, explication, [(choix, correct), ...]).
"""

MODULES = []

# ---------------------------------------------------------------- 3. print, input, formatage
MODULES.append({
    "titre": "Afficher et saisir : print, input et formatage",
    "lecons": [
        ("texte", "La fonction print", """print permet d'afficher une information ou la valeur d'une expression à l'écran.

Syntaxe :
print(texte)
print(nombre)
print(variable)
print(expression)
print(texte, nombre, variable, expression)

Exemples :
print("Bonjour")          # un texte
print(10)                 # un nombre
print(5 + 3)              # une expression : affiche 8
print("Bonjour", 10, 5 + 3)   # plusieurs valeurs séparées par une virgule : Bonjour 10 8"""),

        ("texte", "La fonction input", """input permet à l'utilisateur de saisir une information.

Syntaxe : nom_variable = input("Texte affiché")

À chaque input, le programme s'arrête et attend que l'utilisateur tape une valeur, puis continue.

Important : la valeur saisie est TOUJOURS une chaîne de caractères (str), même si l'utilisateur tape un nombre.

Pour récupérer un nombre, on convertit la saisie :
age = int(input("Votre âge : "))          # nombre entier
taille = float(input("Votre taille : "))  # nombre à virgule"""),

        ("texte", "Le formatage des chaînes", """Il existe trois grandes façons d'insérer des valeurs dans un texte.

1. Les f-strings (recommandées, modernes et lisibles, depuis Python 3.6)
nom = "Samba"
age = 24
print(f"Je m'appelle {nom} et j'ai {age} ans.")

2. La méthode str.format() (classique, encore utilisée)
print("Je m'appelle {} et j'ai {} ans.".format(nom, age))
Avec des index : "Prénom : {1} Nom : {0}".format("Dembele", "Samba")  → Prénom : Samba Nom : Dembele
Avec des noms : "Je m'appelle {name}".format(name=nom)

3. L'opérateur % (ancienne méthode inspirée du C, à éviter sauf cas particulier)
print("Je m'appelle %s et j'ai %d ans." % (nom, age))

Mise en forme avec les f-strings :
• f"{nom:<10}" : texte aligné à gauche sur 10 caractères
• f"{nom:>10}" : aligné à droite
• f"{nom:^10}" : centré
• f"{nom:*^10}" : centré et complété par des *
• f"{prix:.2f}" : nombre avec 2 chiffres après la virgule"""),

        ("texte", "Les types d'expressions", """Expressions arithmétiques
+ addition (5 + 3 = 8) · - soustraction · * multiplication · / division réelle (5 / 2 = 2.5)
// division entière (5 // 2 = 2) · % modulo, le reste (5 % 2 = 1) · ** puissance (2 ** 3 = 8)

Expressions de comparaison (le résultat est True ou False)
== égal · != différent · > supérieur · < inférieur · >= supérieur ou égal · <= inférieur ou égal

Expressions logiques
and : ET (True and False → False) · or : OU (True or False → True) · not : NON (not True → False)

Expressions d'appartenance
'a' in 'chat' → True · 'z' not in 'chat' → True

Expressions d'identité
a is b : True si a et b sont le même objet en mémoire · a is not b

Expressions sur les chaînes
"Py" + "thon" → "Python" (concaténation) · "Hi" * 3 → "HiHiHi" (répétition)"""),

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
    ],
})

# ---------------------------------------------------------------- 4. conditions
MODULES.append({
    "titre": "Les conditions",
    "lecons": [
        ("texte", "La condition simple : if", """Les structures conditionnelles permettent à un programme de prendre des décisions : si une condition est vraie, fais ceci ; sinon, fais autre chose.

En Python, il existe : la condition simple (if), les conditions multiples (if / else, if / elif / else), les conditions imbriquées, la condition ternaire et l'instruction match.

La condition simple vérifie une seule situation : si elle est vraie, le bloc s'exécute ; sinon, rien ne se passe et le programme continue.

Syntaxe :
if condition:
    instruction_1
    instruction_2

Exemple :
age = 18
if age >= 18:
    print("Majeur")

N'oubliez jamais les deux-points ( : ) et le décalage (l'indentation) des instructions du bloc."""),

        ("texte", "if / else et if / elif / else", """if / else : deux cas possibles. Si la condition est vraie, on exécute le premier bloc, sinon le second.

temperature = 100
if temperature >= 100:
    print("L'eau bout")
else:
    print("L'eau est froide")

if / elif / else : plusieurs cas testés dans l'ordre. Python exécute le premier bloc dont la condition est vraie, puis ignore les autres.

age = 18
if age > 18:
    print("Adulte")
elif age == 18:
    print("Exactement 18 ans")
else:
    print("Mineur")

On peut mettre autant de elif que nécessaire. Le else final est facultatif : il traite tous les cas restants."""),

        ("texte", "Les conditions imbriquées", """Une condition imbriquée est une condition placée à l'intérieur d'une autre : la deuxième n'est testée que si la première est vraie.

nombre = 10
if nombre > 0:
    print("Le nombre est positif")
    if nombre % 2 == 0:
        print("Le nombre est pair")
    else:
        print("Le nombre est impair")
else:
    print("Le nombre est négatif ou nul")

C'est utile quand une décision dépend d'une autre, mais attention à ne pas trop imbriquer : le code devient vite difficile à lire."""),

        ("texte", "La condition ternaire", """La condition ternaire écrit un if / else simple sur une seule ligne, pour choisir entre deux valeurs.

Syntaxe :
variable = valeur_si_vrai if condition else valeur_si_faux

C'est l'équivalent de :
if condition:
    variable = valeur_si_vrai
else:
    variable = valeur_si_faux

Exemples :
a = 100
b = 200
x = b if b > a else a      # x vaut 200

age = 20
statut = "majeur" if age >= 18 else "mineur"
print(statut)              # majeur

Pratique pour un code compact, mais à éviter quand la condition devient compliquée."""),

        ("texte", "L'instruction match", """match compare une valeur à plusieurs cas possibles, de façon plus lisible qu'une longue suite de elif.

Syntaxe :
match variable:
    case motif1:
        instructions
    case motif2:
        instructions
    case _:
        instructions par défaut (aucun motif ne correspond)

Exemple :
match jour:
    case 1:
        print("Lundi")
    case 2:
        print("Mardi")
    case _:
        print("Jour invalide")

Plusieurs valeurs dans un même cas, avec | :
match note:
    case 10 | 11 | 12:
        print("Passable")
    case 13 | 14:
        print("Bien")
    case _:
        print("Autre")

Le tiret bas _ sert pour le cas où aucune option ne correspond."""),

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
    ],
})

# ---------------------------------------------------------------- 5. boucles
MODULES.append({
    "titre": "Les boucles",
    "lecons": [
        ("texte", "for ou while ?", """Les structures répétitives (boucles) exécutent plusieurs fois une même suite d'instructions.

• Quand le nombre de répétitions est connu à l'avance : on utilise la boucle for.
• Quand il n'est pas connu, et que la répétition dépend d'une condition : on utilise la boucle while, qui s'arrête dès que la condition devient fausse."""),

        ("texte", "La boucle for et range", """Syntaxe :
for variable in séquence:
    instructions

Une séquence peut être une chaîne de caractères, un range, une liste, un tuple, un dictionnaire…

Parcourir une chaîne :
for lettre in "python":
    print(lettre)

La fonction range(start, end, step) génère une suite d'entiers :
• start : valeur de départ (0 par défaut)
• end : valeur de fin, EXCLUE
• step : le pas (1 par défaut)

range(5)          → 0, 1, 2, 3, 4
range(3, 8)       → 3, 4, 5, 6, 7
range(2, 10, 2)   → 2, 4, 6, 8
range(10, 2, -2)  → 10, 8, 6, 4

Afficher les nombres de 0 à 10 :
for nombre in range(0, 11):
    print(nombre)"""),

        ("texte", "Les boucles for imbriquées", """Une boucle for imbriquée est une boucle placée à l'intérieur d'une autre. À chaque tour de la boucle externe, la boucle interne s'exécute entièrement.

for i in range(1, 4):
    for j in range(1, 4):
        print(i, "x", j, "=", i * j)

Ici, la boucle externe fait 3 tours, et pour chacun la boucle interne en fait 3 : 9 affichages au total. On s'en sert par exemple pour les tables de multiplication ou pour parcourir une matrice."""),

        ("texte", "La boucle while", """La boucle while répète ses instructions tant qu'une condition est vraie, et s'arrête dès qu'elle devient fausse.

Syntaxe :
while condition:
    instructions

Une boucle while a presque toujours trois éléments :
i = 10               # 1. initialisation
while i != 0:        # 2. condition
    print("bonjour")
    i -= 1           # 3. modification de la variable (sinon la boucle ne s'arrête jamais)

Attention : si la condition reste toujours vraie, on obtient une boucle infinie."""),

        ("texte", "break et continue", """break interrompt la boucle immédiatement, même si toutes les répétitions ne sont pas terminées.

for i in range(1, 10):
    if i == 5:
        break
    print(i)
# affiche 1 2 3 4

continue ignore la fin du tour en cours et passe directement au tour suivant.

for i in range(1, 6):
    if i == 3:
        continue
    print(i)
# affiche 1 2 4 5"""),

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
        ("texte", "Qu'est-ce qu'une fonction ?", """Imaginez une boîte magique :
• ce qu'on met dedans s'appelle l'entrée ;
• à l'intérieur, il y a une règle, toujours la même ;
• ce qui sort, après application de la règle, s'appelle la sortie.

En mathématiques : on donne x, la formule calcule f(x), et la boîte renvoie la valeur de f(x).
En programmation : on donne des paramètres, les instructions de la fonction s'exécutent, et return renvoie le résultat.

Une fonction est un bloc de code réutilisable qui exécute une tâche précise. Elle sert à :
• éviter de répéter du code ;
• organiser son programme ;
• rendre le code plus clair ;
• effectuer une action bien définie.

Pour travailler avec les fonctions, il faut d'abord les définir, puis les appeler."""),

        ("texte", "Définir et appeler une fonction", """Définition :
def nom_fonction(arg1, arg2):
    instructions
    return resultat

Il existe 4 types de fonctions :
1. sans argument, sans return        def dire_bonjour():  print("Bonjour")
2. sans argument, avec return        def pi():  return 3.14
3. avec arguments, sans return       def afficher(nom):  print(nom)
4. avec arguments, avec return       def addition(a, b):  return a + b

Appel :
dire_bonjour()                   # fonction sans return : on l'appelle simplement
resultat = addition(2, 3)        # fonction avec return : on récupère la valeur
print(addition(2, 3))            # ou on l'affiche directement

return renvoie une valeur à l'endroit où la fonction a été appelée et termine la fonction."""),

        ("texte", "La portée des variables", """La portée d'une variable indique où elle peut être utilisée. On distingue les variables globales et locales.

Variable globale : définie en dehors de toute fonction.
• lisible partout, dans et hors des fonctions ;
• existe pendant toute l'exécution du programme.

x = 10            # globale
def afficher():
    print(x)      # on peut la lire

Variable locale : définie à l'intérieur d'une fonction.
• utilisable seulement dans cette fonction ;
• disparaît à la fin de l'exécution de la fonction.

def calcul():
    y = 5         # locale
# print(y) ici provoquerait une erreur

Modifier une variable globale dans une fonction : impossible directement, il faut le mot-clé global.
x = 10
def changer():
    global x
    x = 20
changer()
print(x)          # 20"""),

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
    ],
})

# ---------------------------------------------------------------- 7. types d'arguments
MODULES.append({
    "titre": "Les types d'arguments",
    "lecons": [
        ("texte", "Positionnels, nommés et par défaut", """1. Arguments positionnels : l'ordre compte.
def saluer(nom, age):
    print("Nom :", nom, "- Âge :", age)
saluer("Samba", 18)

2. Arguments nommés : on précise le nom du paramètre à l'appel, l'ordre n'a plus d'importance.
saluer(age=30, nom="Samba")

3. Arguments avec valeur par défaut : ils deviennent facultatifs.
def saluer(nom, age=18):
    print(nom, age)
saluer("Samba")        # age vaut 18 (valeur par défaut)
saluer("Samba", 20)    # age vaut 20"""),

        ("texte", "*args et **kwargs", """4. Nombre illimité d'arguments positionnels : *args
Ils arrivent sous forme de tuple.
def addition(*nombres):
    total = 0
    for n in nombres:
        total += n
    print(total)
addition(5, 10, 15)     # 30

5. Nombre illimité d'arguments nommés : **kwargs
Ils arrivent sous forme de dictionnaire.
def afficher_infos(**infos):
    for cle, valeur in infos.items():
        print(cle, ":", valeur)
afficher_infos(nom="Samba", age=30, ville="Laval")"""),

        ("texte", "Arguments uniquement nommés (*) ou uniquement positionnels (/)", """6. Arguments uniquement nommés avec * seul
Tous les paramètres placés après * doivent être donnés avec leur nom.
def ma_fonction(a, *, b):
    print(a, b)
ma_fonction(1, b=2)    # correct
ma_fonction(1, 2)      # erreur

Ne confondez pas :
• def f(*args) : accepte un nombre illimité d'arguments positionnels ;
• def f(*, arg) : oblige à nommer les arguments qui suivent.

7. Arguments uniquement positionnels avec / (depuis Python 3.8)
Tout ce qui est avant / doit être donné sans nom.
def fonction(a, b, /):
    print(a, b)
fonction(1, 2)          # correct
fonction(a=1, b=2)      # erreur"""),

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
