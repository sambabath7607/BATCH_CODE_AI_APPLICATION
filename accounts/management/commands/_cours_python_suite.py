"""Suite du cours complet de Python (chapitres 3 à 7) : texte repris du PDF « cours_python_2026 », pages 67 à 194.

Le texte est celui du PDF ; seules les erreurs techniques et quelques fautes de frappe évidentes sont corrigées.
Blocs : ```python (exemple complet, exécuté par les tests), ```code (extrait coloré, non exécuté),
```syntaxe (syntaxe colorée), ```tableau (tableau du PDF).
Une leçon est ("texte", titre, contenu) ou ("code", titre, consigne, code_de_depart, sortie_attendue).
"""

MODULES = []

# ---------------------------------------------------------------- 3. print, input, formatage, expressions (p. 67 à 97)
MODULES.append({
    "titre": "Afficher et saisir : print, input et formatage",
    "lecons": [
        ("texte", "La fonction print", """print : permet d'afficher une information ou la valeur d'une expression à l'écran.

Syntaxe :
```syntaxe
print( Texte )
print( Nombre )
print( Variable )
print( Expression )
print( Texte , Nbre , Variable , Expression )
```
Ex :
```python
print("Bonjour")        # texte
print(10)               # nombre
print(5 + 3)            # expression
print("Bonjour", 10, 5 + 3)
```"""),

        ("texte", "La fonction input", """input : permet à l'utilisateur de saisir les informations.
Pour chaque instruction input, la machine attend que l'utilisateur lui donne une information pour continuer l'exécution du programme.

Syntaxe :
```syntaxe
Nom_Variable = input("Texte")
```
Avec cette instruction, la valeur qui sera donnée sera toujours sous forme de chaîne de caractères (string). Impossible de faire des opérations entre les chaînes de caractères et les nombres.

Pour récupérer une valeur de type entier int ou de type flottant float :
Syntaxe :
```syntaxe
Nom_Variable = int(input("Texte"))
Nom_Variable = float(input("Texte"))
```"""),

        ("texte", "Le formatage en Python", """Les trois grandes familles de formatage en Python
1. f-strings (recommandé, moderne, lisible)
2. str.format() (classique, encore utilisé)
3. L'opérateur % (héritage, à éviter sauf cas spécifiques)

1. f-strings (recommandé, moderne, lisible)
Introduit en Python 3.6, c'est la méthode la plus propre et la plus utilisée aujourd'hui.
Syntaxe :
```syntaxe
f"texte1 {var1} texte2 {var2} texte3 {Expression} …"
```
Ex :
```python
nom = "Samba"
age = 24
print(f"Je m'appelle {nom} et j'ai {age} ans.")
# Je m'appelle Samba et j'ai 24 ans.
```

2. str.format() (classique, encore utilisé)
Plus ancien que les f-strings, mais toujours utile dans certains contextes.
Syntaxe :
```syntaxe
"texte1 {} texte2 {} …".format(var1, var2, Expression …)
```
Ex :
```python
nom = "Samba"
age = 24
print("Je m'appelle {} et j'ai {} ans".format(nom, age))
# Je m'appelle Samba et j'ai 24 ans
```

Les autres syntaxes de la méthode str.format()
1- Avec index
Syntaxe :
```syntaxe
"texte1 {index0} texte2 {index1} …".format(var0, var1, …)
```
Ex :
```python
nom = "Samba"
age = 24
print("Je m'appelle {0} et j'ai {1} ans".format(nom, age))
# Je m'appelle Samba et j'ai 24 ans
```
```tableau
Description             Code Python                                                         Résultat
Ordre normal            "Nom: {0} Prénom: {1} Âge: {2}".format("Dembele", "Samba", 20)      Nom: Dembele Prénom: Samba Âge: 20
Changement d'ordre      "Prénom: {1} Nom: {0} Âge: {2}".format("Dembele", "Samba", 20)      Prénom: Samba Nom: Dembele Âge: 20
Inversion complète      "Âge: {2} Nom: {0} Prénom: {1}".format("Dembele", "Samba", 20)      Âge: 20 Nom: Dembele Prénom: Samba
Répétition du nom       "Nom: {0} {0} Prénom: {1}".format("Dembele", "Samba")               Nom: Dembele Dembele Prénom: Samba
Répétition de l'âge     "Âge: {2} {2} {2}".format("Dembele", "Samba", 20)                   Âge: 20 20 20
Mélange ordre +         "Nom: {0} Âge: {2} Prénom: {1} Nom encore: {0}"                     Nom: Dembele Âge: 20 Prénom: Samba
répétition                  .format("Dembele", "Samba", 20)                                 Nom encore: Dembele
Utilisation partielle   "Nom: {0} Prénom: {1}".format("Dembele", "Samba", 20)               Nom: Dembele Prénom: Samba
```

2- Avec nom
Syntaxe :
```syntaxe
"texte1 {nom1} texte2 {nom2} texte3 {exp}".format(nom1=var0, nom2=var1, exp=Expression …)
```
Ex :
```python
nom = "Samba"
age = 24
print("Je m'appelle {name} et j'ai {age} ans".format(name=nom, age=age))
# Je m'appelle Samba et j'ai 24 ans
```
```tableau
Description             Code Python                                                                     Résultat
Ordre normal            "Nom: {nom} Prénom: {prenom} Âge: {age}".format(nom="Dembele",                  Nom: Dembele Prénom: Samba Âge: 20
                            prenom="Samba", age=20)
Changement d'ordre      "Prénom: {prenom} Nom: {nom} Âge: {age}".format(nom="Dembele",                  Prénom: Samba Nom: Dembele Âge: 20
                            prenom="Samba", age=20)
Inversion complète      "Âge: {age} Nom: {nom} Prénom: {prenom}".format(nom="Dembele",                  Âge: 20 Nom: Dembele Prénom: Samba
                            prenom="Samba", age=20)
Répétition du nom       "Nom: {nom} {nom} Prénom: {prenom}".format(nom="Dembele", prenom="Samba")       Nom: Dembele Dembele Prénom: Samba
Répétition de l'âge     "Âge: {age} {age} {age}".format(nom="Dembele", prenom="Samba", age=20)          Âge: 20 20 20
Mélange ordre +         "Nom: {nom} Âge: {age} Prénom: {prenom} Nom encore: {nom}"                      Nom: Dembele Âge: 20 Prénom: Samba
répétition                  .format(nom="Dembele", prenom="Samba", age=20)                              Nom encore: Dembele
Utilisation partielle   "Nom: {nom} Prénom: {prenom}".format(nom="Dembele", prenom="Samba", age=20)     Nom: Dembele Prénom: Samba
```

3. L'opérateur % (héritage, à éviter sauf cas spécifiques)
C'est l'ancienne méthode, inspirée du C.
Syntaxe :
```syntaxe
"texte1 %type" % (var1, var2, …)
```
Ex :
```python
nom = "Samba"
age = 24
print("Je m'appelle %s et j'ai %d ans" % (nom, age))
# Je m'appelle Samba et j'ai 24 ans
```

La mise en forme avec les f-strings
```tableau
Élément                 Syntaxe      Exemple               Résultat
Texte simple            {var}        f"{nom}"              Ali
Alignement gauche       {:<10}       f"{nom:<10}"          Ali
Alignement droite       {:>10}       f"{nom:>10}"                 Ali
Centrage                {:^10}       f"{nom:^10}"             Ali
Remplissage             {:*^10}      f"{nom:*^10}"         ***Ali****
Largeur                 {:10}        f"{nom:10}"           Ali
Décimales               {:.2f}       f"{17.456:.2f}"       17.46
Largeur + décimales     {:10.2f}     f"{17.456:10.2f}"          17.46
Signe + / -             {:+}         f"{5:+}"              +5
Zéros devant            {:05}        f"{42:05}"            00042
Séparateur milliers     {:,}         f"{1000000:,}"        1,000,000
Pourcentage             {:.2%}       f"{0.85:.2%}"         85.00%
Scientifique            {:.2e}       f"{123456:.2e}"       1.23e+05
Binaire                 {:b}         f"{255:b}"            11111111
Octal                   {:o}         f"{255:o}"            377
Hexadécimal             {:x}         f"{255:x}"            ff
Majuscule hex           {:X}         f"{255:X}"            FF
```"""),

        ("texte", "Les types d'expressions en Python", """Les types d'expressions en Python : les expressions arithmétiques, les expressions de comparaison, les expressions logiques, les expressions d'appartenance, les expressions d'identité.

Les expressions arithmétiques
```tableau
Opérateur   Exemple   Résultat   Description
+           5 + 3     8          Addition
-           5 - 3     2          Soustraction
*           5 * 3     15         Multiplication
/           5 / 2     2.5        Division réelle
//          5 // 2    2          Division entière
%           5 % 2     1          Modulo (reste)
**          2 ** 3    8          Puissance
```
```tableau
Opérateur   Exemple    Équivalent   Description
+=          x += 3     x = x + 3    Ajoute une valeur à la variable existante
-=          x -= 2     x = x - 2    Soustrait une valeur à la variable
*=          x *= 4     x = x * 4    Multiplie la variable par une valeur
/=          x /= 2     x = x / 2    Divise la variable par une valeur
//=         x //= 2    x = x // 2   Effectue une division entière puis affecte le résultat
%=          x %= 3     x = x % 3    Affecte le reste de la division (modulo)
**=         x **= 2    x = x ** 2   Élève la variable à la puissance indiquée
```

Les expressions de comparaison
```tableau
Opérateur   Exemple   Résultat   Description
==          5 == 5    True       Égal à
!=          5 != 3    True       Différent de
>           5 > 3     True       Supérieur à
<           5 < 3     False      Inférieur à
>=          5 >= 5    True       Supérieur ou égal
<=          5 <= 3    False      Inférieur ou égal
```

Les expressions logiques
```tableau
Opérateur   Exemple          Résultat   Description
and         True and False   False      ET logique
or          True or False    True       OU logique
not         not True         False      NON logique
```

Les expressions d'appartenance
```tableau
Opérateur   Exemple             Résultat   Description
in          'a' in 'chat'       True       Appartient
not in      'z' not in 'chat'   True       N'appartient pas
```

Les expressions d'identité
```tableau
Opérateur   Exemple      Résultat     Description
is          a is b       True/False   Même objet en mémoire
is not      a is not b   True/False   Objet différent
```

Les expressions pour les chaînes de caractères str
```tableau
Opérateur / Expression   Exemple         Résultat   Description
Concaténation            "Py" + "thon"   "Python"   Assemble deux chaînes
Répétition               "Hi" * 3        "HiHiHi"   Répète la chaîne
```"""),

        ("texte", "Exercice 1 : suivre les valeurs des variables (avec solution)", """Exo1
Remplissez le tableau en suivant la valeur de chaque variable après chaque instruction.
```tableau
Étape   Instruction   a   b   c   d   e   f
1       a = 2
2       b = a + 3
3       c = b * 2
4       d = c - a
5       e = d + b
6       f = e // 2
7       a = f + 1
8       c = c + e
9       f = f - b
10      e = a + d
```

Solution
```tableau
Étape   Instruction   a   b   c    d   e    f
1       a = 2         2   –   –    –   –    –
2       b = a + 3     2   5   –    –   –    –
3       c = b * 2     2   5   10   –   –    –
4       d = c - a     2   5   10   8   –    –
5       e = d + b     2   5   10   8   13   –
6       f = e // 2    2   5   10   8   13   6
7       a = f + 1     7   5   10   8   13   6
8       c = c + e     7   5   23   8   13   6
9       f = f - b     7   5   23   8   13   1
10      e = a + d     7   5   23   8   15   1
```"""),

        ("code", "Exo2 : l'aire du cercle",
         "Exo2 sur les bases en Python : créez un programme Python qui permet de calculer l'aire du cercle.\nIci, le rayon vaut 3 : calculez l'aire avec aire = 3.14 × rayon² et affichez-la avec 2 chiffres après la virgule.",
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
        ("Que donne \"Prénom: {1} Nom: {0}\".format(\"Dembele\", \"Samba\") ?", "Les index choisissent l'ordre des valeurs.",
         [("Prénom: Samba Nom: Dembele", True), ("Prénom: Dembele Nom: Samba", False), ("une erreur", False)]),
    ],
})

# ---------------------------------------------------------------- 4. conditions (p. 101 à 132)
MODULES.append({
    "titre": "Les conditions",
    "lecons": [
        ("texte", "Les structures conditionnelles", """Les structures conditionnelles en Python sont des mécanismes qui permettent à un programme de prendre des décisions en fonction de conditions.
Elles servent à dire au programme :
• si une condition est vraie, fais ceci
• sinon, fais autre chose

Les différents types des conditions en Python
En Python, il existe plusieurs types de conditions :
• condition simple : if
• condition multiple : if else ou if elif elif … else
• conditions imbriquées
• instruction match : match et case _
• et condition ternaire."""),

        ("texte", "Condition simple : if", """Une condition simple consiste à vérifier une seule situation. Le programme teste si une condition est vraie ou fausse, et exécute une action uniquement si elle est vraie. C'est la forme la plus basique de prise de décision en programmation. Si la condition n'est pas remplie, rien ne se passe et le programme continue normalement.

Syntaxe :
```syntaxe
if condition :
    instructions_1
    instructions_2
    instructions_3
    …
    instructions_n
```
Exemple 1 :
```python
age = 18
if age >= 18:
    print("Majeur")
```
Exemple 2 :
```python
temperature = 100
if temperature >= 100:
    print("l'eau bouillante")
```"""),

        ("texte", "Condition multiple : if else", """Lorsque, dans votre programme, vous avez besoin de vérifier deux conditions : si la première est vraie, on exécute une action, sinon on passe à une autre action. Dans ce cas, on utilise if et else.

Syntaxe :
```syntaxe
if condition :
    instructions_1
    …
    instructions_n
else :
    instructions_1
    …
    instructions_n
```
Exemple 1 :
```python
age = 18
if age > 18:
    print("Adulte")
else:
    print("Mineur")
```
Exemple 2 :
```python
temperature = 100
if temperature >= 100:
    print("l'eau bouillante")
else:
    print("l'eau froide")
```"""),

        ("texte", "Condition multiple : if elif elif … else", """Une condition multiple permet de tester plusieurs cas différents les uns après les autres. Le programme vérifie chaque condition dans l'ordre jusqu'à en trouver une qui est vraie, puis exécute le bloc correspondant. Cela permet de gérer plusieurs situations possibles avec des réponses différentes, comme classifier des valeurs ou des états.

Syntaxe :
```syntaxe
if condition :
    instructions_1
    …
    instructions_n
elif condition :
    instructions_1
    …
    instructions_n
else :
    instructions_1
    …
    instructions_n
```
Ex :
```python
age = 18
if age > 18:
    print("Adulte")
elif age == 18:
    print("Exactement 18 ans")
else:
    print("Mineur")
```
Ex :
```python
age = 18
if age > 18:
    print("Adulte")
elif age == 18:
    print("Exactement 18 ans")
elif age == 60:
    print("Vieux ou vieille")
elif age == 1:
    print("enfant")
else:
    print("bébé")
```"""),

        ("texte", "Conditions imbriquées", """Les conditions imbriquées sont des conditions placées à l'intérieur d'autres conditions. Cela signifie qu'une première condition doit être vraie avant d'en tester une deuxième. Ce type de structure est utile lorsqu'une décision dépend d'une autre décision préalable, mais il faut faire attention à ne pas trop compliquer le code.

Syntaxe : un exemple
```syntaxe
if condition :
    if condition :
        instruction
    else :
        instruction
else :
    instruction
```
```syntaxe
if condition :
    if condition :
        if condition :
            inst
        elif condition :
            if condition :
                inst
            ins-elif
        else :
            ins-else
    elif condition :
        ins-elif
    else :
        ins-else
elif condition :
    ins-elif
elif condition :
    ins-elif
…
else :
    inst
```
Ex :
```python
nombre = 10
if nombre > 0:
    print("Le nombre est positif")
    if nombre % 2 == 0:
        print("Le nombre est pair")
    else:
        print("Le nombre est impair")
else:
    print("Le nombre est négatif ou nul")
```"""),

        ("texte", "Condition ternaire : avec if et else", """La condition ternaire est une manière courte et rapide d'écrire une condition simple en une seule ligne. Elle permet de choisir entre deux valeurs selon qu'une condition est vraie ou fausse. Elle est très pratique pour rendre le code plus compact, mais peut devenir difficile à lire si elle est trop complexe.

Syntaxe :
```syntaxe
Variable = valeur_si_vrai if condition else valeur_si_faux
```
C'est l'équivalent de :
```syntaxe
if condition:
    variable = valeur_si_vrai
else:
    variable = valeur_si_faux
```
Ex :
```python
a = 100
b = 200
x = b if b > a else a
print(x)
```
Ex :
```python
age = 20
status = "majeur" if age >= 18 else "mineur"
print(status)
```"""),

        ("texte", "Condition match", """L'instruction match permet de comparer une valeur à plusieurs cas possibles de manière structurée. Elle est utilisée pour simplifier les situations où l'on doit vérifier une même variable contre plusieurs valeurs différentes. C'est une alternative plus lisible et organisée que les longues séries de conditions multiples.

Syntaxe 1 :
```syntaxe
match variable:
    case motif1:
        instructions
    case motif2:
        instructions
    case _:
        instructions par défaut (aucun motif ne correspond)
```
Ex :
```code
match jour:
    case 1:
        print("Lundi")
    case 2:
        print("Mardi")
    case 3:
        print("Mercredi")
    case 4:
        print("Jeudi")
    case 5:
        print("Vendredi")
    case 6:
        print("Samedi")
    case 7:
        print("Dimanche")
    case _:
        print("Jour invalide")
```

Syntaxe 2 : gérer plusieurs valeurs dans un même cas :
```syntaxe
match variable:
    case motif1 | motif2 | motif_n:
        instructions
    case motif1 | motif2 | motif_n:
        instructions
    case _:
        instructions par défaut (aucun motif ne correspond)
```
Ex :
```code
match note:
    case 10 | 11 | 12:
        print("Passable")
    case 13 | 14:
        print("Bien")
    case 15 | 16 | 17 | 18 | 19 | 20:
        print("Très bien")
    case _:
        print("Insuffisant")
```
N'oublie jamais les deux points ( : ) et la tabulation.
Avec match, l'underscore « _ » sert pour le cas où il n'y a pas d'option."""),

        ("texte", "Les exercices sur les conditions", """Exo1
Écris un programme en Python qui demande à l'utilisateur d'entrer un nombre et affiche « Positif » uniquement si ce nombre est supérieur à 0.

Exo2
Écris un programme en Python qui demande à l'utilisateur d'entrer son âge et affiche :
• « Majeur » si l'âge est supérieur ou égal à 18
• « Mineur » sinon

Exo3
Écris un programme en Python qui demande une note sur 20 puis affiche :
• « Excellent » si la note ≥ 16
• « Bien » si la note ≥ 14
• « Assez bien » si la note ≥ 12
• « Passable » si la note ≥ 10
• « Insuffisant » sinon

Exo4
Écris un programme en Python qui demande deux nombres a et b :
• affiche « a est positif » si a > 0
• puis (imbriqué dans le même test) si a > b, affiche « a est plus grand que b »

Exo5
Écris un programme en Python qui demande un nombre entier et stocke dans une variable parite :
• « pair » si le nombre est divisible par 2
• « impair » sinon
Puis affiche la variable."""),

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

# ---------------------------------------------------------------- 5. boucles (p. 135 à 153)
MODULES.append({
    "titre": "Les boucles",
    "lecons": [
        ("texte", "Les structures répétitives : for et while", """Structures répétitives ou boucles
Les structures répétitives sont des structures de contrôle qui permettent d'exécuter plusieurs fois une même séquence d'instructions.
Elles sont utilisées lorsque certaines actions doivent être répétées, soit un nombre de fois déterminé à l'avance, soit jusqu'à ce qu'une condition donnée soit satisfaite.
Les structures répétitives facilitent l'automatisation des tâches et l'organisation logique des programmes.

On distingue deux grandes boucles (structures répétitives) selon le cas : la boucle for et la boucle while.
• Quand le nombre de répétitions est connu, on utilise la boucle for. Elle est utilisée lorsque le nombre d'itérations est déterminé à l'avance.
• Quand le nombre de répétitions n'est pas connu, on utilise la boucle while. Elle est utilisée lorsque la répétition dépend d'une condition, et s'arrête dès que cette condition n'est plus vérifiée."""),

        ("texte", "La boucle for", """La boucle for est une structure répétitive utilisée lorsque le nombre de répétitions est connu à l'avance.
Syntaxe :
```syntaxe
for var in séquence :
    inst1
    …
    inst_n
```

Séquence
```tableau
Séquence               Définition
Chaîne de caractères   Séquence ordonnée de caractères
Range (intervalle)     Séquence d'entiers générée automatiquement
Liste                  Séquence ordonnée d'éléments modifiables
Tuple                  Séquence ordonnée d'éléments non modifiables
Dictionnaire           Collection de paires clé–valeur
Ensemble (set)         Collection d'éléments uniques
```

String ou chaîne de caractères
En Python, les chaînes de caractères sont des séquences qu'on peut parcourir directement.
Syntaxe :
```syntaxe
for var in string :
    instruction_1
    …
    instruction_n
```
Ex :
```python
for lettre in ' Texte ':
    print(lettre)
```
Ex : écris un programme Python qui permet d'afficher à l'écran chaque caractère du mot python.
```python
for lettre in 'python':
    print(lettre)
```"""),

        ("texte", "La fonction range", """En Python, pour connaître le nombre de répétitions, on utilise la fonction range.
Syntaxe :
```syntaxe
range(start, end, step)
```
```tableau
Élément   Rôle                   Explication
start     Valeur de départ       Indique le premier nombre de la séquence. Par défaut, c'est 0.
end       Valeur de fin          Indique la limite de la séquence (cette valeur n'est pas incluse)
step      Pas d'incrémentation   Définit l'écart entre deux valeurs successives. Par défaut, c'est 1
```
NB : la valeur de départ est égale à 0 si vous ne la précisez pas, et le pas est égal à 1 si vous ne le précisez pas.

Ex :
```tableau
Forme de range     Valeurs générées   Intervalle correspondant
range(5)           0, 1, 2, 3, 4      [0 , 5[
range(3, 8)        3, 4, 5, 6, 7      [3 , 8[
range(2, 10, 2)    2, 4, 6, 8         [2 , 10[ avec pas = 2
range(10, 2, -2)   10, 8, 6, 4        ]2 , 10] avec pas = −2
```
Syntaxe :
```syntaxe
for var in range(start, end, step) :
    instruction_1
    …
    instruction_n
```
Ex : écris un programme Python qui permet d'afficher à l'écran les nombres de 0 à 10 avec la fonction range.
```python
for nbre in range(0, 11, 1):
    print(nbre)
```"""),

        ("texte", "La boucle for imbriquée", """Une boucle for imbriquée est une structure répétitive dans laquelle une boucle for est placée à l'intérieur d'une autre boucle for.
Elle permet d'effectuer des itérations multiples et hiérarchisées, où chaque itération de la boucle externe déclenche l'exécution complète de la boucle interne.
Syntaxe :
```syntaxe
for var1 in séquence1 :
    for var2 in séquence2 :
        inst1
        …
        inst_n
```"""),

        ("texte", "La boucle while", """La boucle while est une structure répétitive utilisée lorsque le nombre de répétitions n'est pas connu à l'avance.
Elle permet d'exécuter une séquence d'instructions tant qu'une condition est vraie et s'arrête dès que cette condition devient fausse.
Syntaxe :
```syntaxe
while condition :
    inst1
    …
    inst_n
```
Ex :
```syntaxe
initialisation          (i = 10)
while condition :       (i != 0)
    print('bjr')
    inst1
    …
    inst_n
    incrémentation      (i -= 1)
```
```python
i = 10
while i != 0:
    print('bjr')
    i -= 1
```"""),

        ("texte", "Les structures de contrôle : break et continue", """break
break permet d'interrompre la boucle immédiatement, même si toutes les répétitions ne sont pas terminées.
Ex :
```python
for i in range(1, 10):
    if i == 5:
        break
    print(i)
```
Résultat : 1 2 3 4

continue
continue permet d'ignorer le reste du code dans la boucle et de passer directement à l'itération suivante.
Ex :
```python
for i in range(1, 6):
    if i == 3:
        continue
    print(i)
```
Résultat : 1 2 4 5"""),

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

# ---------------------------------------------------------------- 6. fonctions (p. 157 à 176)
MODULES.append({
    "titre": "Les fonctions",
    "lecons": [
        ("texte", "Qu'est-ce qu'une fonction en Python ?", """Boîte magique
• Ce qu'on met à l'intérieur s'appelle l'entrée.
• Dans la boîte, il y a une règle secrète. La boîte ne réfléchit pas, elle applique toujours la même règle.
• Après avoir appliqué la règle, la boîte donne un résultat. C'est ce qu'on appelle la sortie.

```tableau
                       Maths                       Programmation
Ce qu'on met           x                           paramètre
Règle                  la formule : calcul f(x)    instructions (le calcul de la fonction)
Ce qui sort            la valeur de f(x)           return
```

Qu'est-ce qu'une fonction en Python ?
Une fonction en Python est un bloc de code réutilisable qui exécute une tâche précise.
On utilise une fonction pour :
• éviter de répéter du code
• organiser son programme
• rendre son code plus clair et plus propre
• effectuer une action bien définie

Pour travailler avec les fonctions en Python, il faut :
• définir les fonctions ;
• ensuite, appeler les fonctions dans le programme principal (main)."""),

        ("texte", "Définition et appel de la fonction", """Définition de la fonction
```syntaxe
def Nom_de_la_fonction(arg1, arg2, …, arg_n) :
    Instruction_1
    Instruction_2
    …
    Instruction_n
    return resultat
```

Les 4 types de définition des fonctions
```syntaxe
# Sans arg sans return
def Nom_fonction() :
    Instruction_1

# Sans arg avec return
def Nom_de_la_fonction() :
    Instruction_1
    return resultat

# Avec arg sans return
def Nom_fonction(arg1, arg2, …, arg_n) :
    Instruction_1

# Avec arg avec return
def Nom_fonction(arg1, arg2, …, arg_n) :
    Instruction_1
    return resultat
```

Appel de la fonction
```syntaxe
# Sans arg sans return
Nom_fonction()

# Avec arg sans return
Nom_de_la_fonction(arg1, arg2, …, arg_n)

# Sans arg avec return
var = Nom_fonction()
print(Nom_fonction())

# Avec arg avec return
var = Nom_fonction(arg1, arg2, …, arg_n)
print(Nom_fonction(arg1, arg2, …, arg_n))
```"""),

        ("texte", "La portée des variables", """La portée des variables : la portée d'une variable est l'ensemble des règles qui déterminent où une variable peut être utilisée (accédée ou modifiée) dans un programme.
On a : la variable globale et la variable locale.

Globale
Une variable globale est une variable définie en dehors de toute fonction.
Caractéristiques :
• Accessible à l'intérieur et à l'extérieur des fonctions
• Existe pendant toute l'exécution du programme
• Peut être lue partout
Exemple :
```python
x = 10  # variable globale
def afficher():
    print(x)
```

Locale
Une variable locale est une variable définie à l'intérieur d'une fonction.
Caractéristiques :
• Accessible uniquement dans la fonction
• Inaccessible à l'extérieur
• Disparaît à la fin de l'exécution de la fonction
Exemple :
```python
def calcul():
    y = 5  # variable locale
```

Modification des variables
Modifier une variable locale : possible dans sa fonction uniquement.
Ce qui est impossible :
• Accéder à une variable locale depuis l'extérieur
• Utiliser un mot-clé pour rendre une variable locale accessible hors fonction
Ex :
```python
x = 0
def changer():
    x = 20
```

Modification de variable globale
Modifier une variable globale dans une fonction : impossible directement, possible avec le mot-clé global.
```python
x = 10
def changer():
    global x
    x = 20
```
Le mot-clé global — rôle :
• Permet de modifier une variable globale dans une fonction
• Ne sert pas à accéder à une variable
• Ne permet jamais d'accéder à une variable locale depuis l'extérieur"""),

        ("texte", "Les exercices sur les fonctions", """Exo1
Exercice : utiliser les quatre types de fonctions dans un même programme.
On veut écrire un programme qui utilise quatre fonctions différentes. Chaque fonction doit correspondre à l'un des quatre types suivants :
• fonction sans argument et sans valeur de retour
• fonction sans argument mais avec valeur de retour
• fonction avec argument et sans valeur de retour
• fonction avec argument et avec valeur de retour
Le programme doit respecter les consignes suivantes :
1- La première fonction doit afficher un message de bienvenue.
2- La deuxième fonction doit renvoyer un nombre choisi par toi.
3- La troisième fonction doit recevoir une information envoyée par l'utilisateur et l'afficher.
4- La quatrième fonction doit recevoir deux nombres et renvoyer un résultat obtenu à partir de ces deux nombres (addition, multiplication ou autre opération de ton choix).
5- Le programme principal doit appeler les quatre fonctions dans l'ordre et afficher les résultats nécessaires.

Exo2
On considère un programme composé de plusieurs fonctions. Pour chaque situation, indique si la variable est locale ou globale, et explique pourquoi.
• Une variable x est créée en dehors de toutes les fonctions. Une fonction lit sa valeur mais ne la modifie pas. La variable est-elle locale ou globale ?
• Une variable y est créée à l'intérieur d'une fonction et utilisée uniquement dans cette fonction. La variable est-elle locale ou globale ?
• Une variable z est créée en dehors des fonctions. À l'intérieur d'une fonction, on écrit global z puis on change sa valeur. La variable est-elle locale ou globale ?
• Une variable a est créée dans une fonction A. Une autre fonction B essaie d'utiliser a. La variable est-elle accessible ? Locale ou globale ?
• Une variable b est créée dans le programme principal. Une fonction crée une autre variable qui porte aussi le nom b. Les deux variables sont-elles les mêmes ? Locale ou globale ?"""),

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

# ---------------------------------------------------------------- 7. types d'arguments (p. 177 à 194)
MODULES.append({
    "titre": "Les types d'arguments",
    "lecons": [
        ("texte", "Les types d'arguments en Python", """Python offre plusieurs manières de définir des arguments dans une fonction. Chacun a un rôle précis et permet d'écrire du code plus flexible et plus propre.
1. Arguments positionnels (positional arguments)
2. Arguments nommés (keyword arguments)
3. Arguments avec valeur par défaut (default arguments)
4. Arguments variables positionnels : *args
5. Arguments variables nommés : **kwargs
6. Arguments uniquement nommés (avec *)
7. Arguments uniquement positionnels (avec /, Python 3.8+)"""),

        ("texte", "1. Arguments positionnels", """Ce sont les arguments classiques : l'ordre compte.
Ce sont les plus simples. Ils sont fournis à la fonction en respectant l'ordre dans lequel les paramètres sont définis.
Ex :
```python
def saluer(nom, age):
    print("Nom:", nom)
    print("Age:", age)

saluer("Samba", 18)
```

Exo — Arguments positionnels
Écris une fonction soustraction(a, b) qui retourne a - b, puis appelle-la."""),

        ("texte", "2. Arguments nommés", """On précise le nom du paramètre lors de l'appel.
L'ordre n'a plus d'importance.
Ex :
```python
def saluer(nom, age):
    print(f"bonjour {nom}, tu as {age} ans")

saluer(age=30, nom="Samba")
```

Exo — Arguments nommés
Écris une fonction afficher_personne(nom, age) qui affiche une phrase. Appelle-la en inversant l'ordre des arguments, mais en utilisant les noms."""),

        ("texte", "3. Arguments par défaut", """On donne une valeur par défaut dans la définition.
Ils deviennent optionnels lors de l'appel.
Ex :
```python
def saluer(nom, age=18):
    print(nom, age)

saluer("Samba")       # age = 18 (par défaut)
saluer("Samba", 20)   # age = 20
```
Si on ne donne pas l'argument, Python utilise la valeur par défaut.

Exo — Arguments avec valeur par défaut
Écris une fonction salut(nom="Invité") qui affiche « Bonjour » suivi du nom. Teste les deux appels :
```code
salut()
salut("Samba")
```"""),

        ("texte", "4. Arguments variables positionnels (*args)", """Permet de recevoir un nombre illimité d'arguments positionnels.
Ils arrivent sous forme de tuple.
Ex :
```python
def addition(*nombres):
    print(nombres)

addition(1, 2, 3, 4)   # appel de la fonction
```
Résultat :
```tableau
(1, 2, 3, 4)
```
*args devient un tuple.

Ex :
```python
def addition(*nombres):
    total = 0
    for n in nombres:
        total += n
    print(total)

addition(5, 10, 15)
```

Exo — Arguments variables positionnels (*args)
Écris une fonction produit(*nombres) qui multiplie tous les nombres reçus, puis teste-la."""),

        ("texte", "5. Arguments variables nommés (**kwargs)", """Permet de recevoir un nombre illimité d'arguments nommés.
Ils arrivent sous forme de dictionnaire.
Ex :
```python
def afficher_infos(**infos):
    print(infos)

afficher_infos(nom="Samba", age=18)
```

Exo — Arguments variables nommés (**kwargs)
Écris une fonction afficher_config(**options) qui affiche chaque option sous la forme clé : valeur.
```python
def afficher_infos(**infos):
    print(infos)
    for cle, valeur in infos.items():
        print(cle, ":", valeur)

afficher_infos(nom="Samba", age=30, ville="Laval")
```"""),

        ("texte", "6. Arguments uniquement nommés avec *", """Quand on met * tout seul dans la liste des paramètres d'une fonction, tous les paramètres qui viennent après doivent être passés avec leur nom lors de l'appel de la fonction.
On ne peut plus les donner seulement par position.
Ex :
```python
def ma_fonction(a, *, b):
    print(a, b)

ma_fonction(1, b=2)   # correct
# ma_fonction(1, 2)   erreur
```
NB : ne mélange pas def ma_fonction(*arg) et def ma_fonction(*, arg) :
• def ma_fonction(*arg) est utilisé pour un nombre d'arguments positionnels illimité ;
• def ma_fonction(*, arg) force à donner un nom aux arguments qui viennent après."""),

        ("texte", "7. Arguments uniquement positionnels avec / (Python 3.8+)", """Le symbole / sert à forcer les arguments positionnels seulement.
Tout ce qui est avant / doit être donné sans nom.
```python
def fonction(a, b, /):
    print(a, b)

fonction(1, 2)          # correct
# fonction(a=1, b=2)    erreur
```
Avant / → positionnel obligatoire."""),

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
