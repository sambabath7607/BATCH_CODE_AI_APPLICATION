"""Suite du cours complet de Python : listes, matrices, tuples, ensembles et dictionnaires (même format que _cours_python_suite).

Chaque structure suit l'ordre du PDF : définition, création, accès, opérations, fonctions et méthodes, parcourir ;
chaque notion suit « Définition », « Syntaxe », puis « Exemple : » et « Résultat : » (vérifiés par les tests).
"""

MODULES = []

# ---------------------------------------------------------------- listes
MODULES.append({
    "titre": "Les listes",
    "lecons": [
        ("texte", "1. Définition d'une liste", """Définition
Une liste est une structure de données qui regroupe plusieurs éléments dans une seule variable.
• Les éléments sont placés entre crochets [ ] et séparés par des virgules.
• Sa taille n'est pas fixe : on peut ajouter ou supprimer des éléments à tout moment.
• Les éléments peuvent être de types différents, et la liste peut contenir des valeurs identiques.

Syntaxe
nom_liste = [element1, element2, element3]

Exemple :
fruits = ["pomme", "banane", "ananas", 1, 2, 3.14, 6.5, True]
print(fruits)
print(type(fruits))
Résultat :
['pomme', 'banane', 'ananas', 1, 2, 3.14, 6.5, True]
<class 'list'>

Exemple :
notes = [12, 15, 12, 18, 12]
print(notes)
print(len(notes))
Résultat :
[12, 15, 12, 18, 12]
5"""),

        ("texte", "2. Création d'une liste", """Définition
On peut créer une liste de trois façons : avec des crochets, avec la fonction list(), ou avec list() et range().

1. Avec des crochets
Syntaxe
nom_liste = []                       # liste vide
nom_liste = [val1, val2, val3]
Exemple :
liste_1 = []
liste_2 = [1, 2, 3]
liste_3 = ["pomme", "banane", 1 + 3, 5.5, True]
print(liste_1)
print(liste_2)
print(liste_3)
Résultat :
[]
[1, 2, 3]
['pomme', 'banane', 4, 5.5, True]

2. Avec la fonction list()
Syntaxe
nom_liste = list(séquence)
Exemple :
print(list((10, 2, 30, 17)))
print(list("pomme"))
Résultat :
[10, 2, 30, 17]
['p', 'o', 'm', 'm', 'e']

Avec une chaîne, chaque caractère devient un élément.

3. Avec list() et range()
Syntaxe
nom_liste = list(range(start, end, step))
Exemple :
print(list(range(5, 16)))
print(list(range(0, 20, 5)))
Résultat :
[5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
[0, 5, 10, 15]"""),

        ("texte", "3. Accès aux éléments d'une liste", """Définition
Chaque élément a une position, son indice. Les indices commencent à 0 ; on peut aussi compter à partir de la fin avec des indices négatifs (-1 est le dernier).
L = ["pomme", 5, "banane", True, 3.14, 2]
indices positifs :   0     1     2      3     4    5
indices négatifs :  -6    -5    -4     -3    -2   -1

1. Afficher un élément
Syntaxe
nom_liste[indice]
Exemple :
L = ["pomme", 5, "banane", True, 3.14, 2]
print(L[0])
print(L[2])
print(L[-4])
print(L[-1])
Résultat :
pomme
banane
banane
2

2. Modifier un élément
Syntaxe
nom_liste[indice] = valeur
Exemple :
L = ["pomme", 5, "banane"]
L[1] = 10
L[-1] = "kiwi"
print(L)
Résultat :
['pomme', 10, 'kiwi']

3. Le découpage (slicing)
Syntaxe
nom_liste[début : fin : pas]
début : inclus, 0 par défaut · fin : EXCLUE, la taille de la liste par défaut · pas : 1 par défaut ; un pas négatif parcourt de droite à gauche
Exemple :
L = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
print(L[5:])
print(L[:4])
print(L[2:6])
print(L[::2])
print(L[::-1])
print(L[8:3:-2])
Résultat :
[5, 6, 7, 8, 9]
[0, 1, 2, 3]
[2, 3, 4, 5]
[0, 2, 4, 6, 8]
[9, 8, 7, 6, 5, 4, 3, 2, 1, 0]
[8, 6, 4]

4. Affecter les éléments à des variables
Syntaxe
variable = nom_liste[indice]
variable1, variable2, variable3 = nom_liste      (autant de variables que d'éléments)
Exemple :
L = ["samba", 24, 1.80]
nom, age, taille = L
print(nom, age, taille)
Résultat :
samba 24 1.8"""),

        ("texte", "4. Opérations sur les listes", """Définition
Les opérations sur les listes sont de trois types : arithmétiques (+ et *), de comparaison (==, !=, <, >…) et d'appartenance (in, not in). Les opérations arithmétiques créent une nouvelle liste.

1. Opérations arithmétiques
Syntaxe
liste1 + liste2      (concaténation)
liste * nombre       (répétition)
Exemple :
print([1, 2] + [3, 4])
print([1, 2] * 2)
Résultat :
[1, 2, 3, 4]
[1, 2, 1, 2]

Les listes ne supportent pas -, / ni %.

2. Opérations de comparaison
Syntaxe
liste1 == liste2    liste1 != liste2    liste1 < liste2    liste1 > liste2
== : même longueur, mêmes éléments, même ordre. < et > : comparaison élément par élément ; le premier élément différent décide.
Exemple :
print([1, 2] == [1, 2])
print([1, 2] == [2, 1])
print([1, 2] < [1, 5])
print([2, 0] > [1, 9])
Résultat :
True
False
True
True

3. Opérations d'appartenance
Syntaxe
element in liste    element not in liste
Exemple :
print(2 in [1, 2, 3])
print(5 not in [1, 2, 3])
Résultat :
True
True"""),

        ("texte", "5. Fonctions et méthodes : la différence", """Définition
• Une fonction est indépendante : elle n'appartient à aucun objet. Elle ne modifie jamais l'objet qu'on lui donne : elle renvoie une nouvelle valeur.
• Une méthode est attachée à un objet d'un type précis (liste, chaîne, dictionnaire…). Sur un objet modifiable (list, dict, set), certaines méthodes le modifient directement ; sur un objet non modifiable (str, tuple, int, float), aucune méthode ne peut le modifier.

Syntaxe
nom_fonction(objet, arguments)       ex. len(L), sum(L), sorted(L)
objet.nom_methode(arguments)         ex. L.append(5), L.sort()

Exemple :
L = [3, 1, 2]
triee = sorted(L)
print(triee, L)
L.sort()
print(L)
Résultat :
[1, 2, 3] [3, 1, 2]
[1, 2, 3]

sorted() (fonction) a laissé L intacte ; sort() (méthode) a modifié L.

Exemple :
mot = "python"
grand = mot.upper()
print(grand, mot)
Résultat :
PYTHON python"""),

        ("texte", "6. Méthodes pour ajouter et supprimer", """1. append()
Définition
append ajoute un élément à la fin de la liste, toujours comme UN seul élément (même si c'est une liste).
Syntaxe
nom_liste.append(element)
Exemple :
L = [1, 2]
L.append(3)
L.append([4, 5])
print(L)
Résultat :
[1, 2, 3, [4, 5]]

2. insert()
Définition
insert insère un élément à une position précise, sans remplacer l'élément existant.
Syntaxe
nom_liste.insert(indice, element)
Exemple :
nombres = [1, 2, 4, 5]
nombres.insert(2, 3)
print(nombres)
Résultat :
[1, 2, 3, 4, 5]

3. extend()
Définition
extend ajoute un par un les éléments d'une autre séquence (liste, tuple, chaîne…).
Syntaxe
nom_liste.extend(séquence)
Exemple :
L = [1, 2]
L.extend([3, 4])
L.extend("ab")
print(L)
Résultat :
[1, 2, 3, 4, 'a', 'b']

4. remove()
Définition
remove supprime la PREMIÈRE occurrence d'une valeur (erreur si la valeur n'existe pas).
Syntaxe
nom_liste.remove(valeur)
Exemple :
nombres = [1, 2, 3, 2, 4]
nombres.remove(2)
print(nombres)
Résultat :
[1, 3, 2, 4]

5. pop()
Définition
pop supprime l'élément d'un indice et le renvoie ; sans indice, elle supprime le dernier.
Syntaxe
nom_liste.pop()
nom_liste.pop(indice)
Exemple :
L = [10, 20, 30, 40]
dernier = L.pop()
premier = L.pop(0)
print(dernier, premier, L)
Résultat :
40 10 [20, 30]

6. clear() et del
Définition
clear vide toute la liste. del est une instruction (ni fonction, ni méthode) qui supprime un élément ou une plage.
Syntaxe
nom_liste.clear()
del nom_liste[indice]
del nom_liste[début:fin]
Exemple :
L = [0, 1, 2, 3, 4, 5]
del L[0]
print(L)
del L[1:3]
print(L)
L.clear()
print(L)
Résultat :
[1, 2, 3, 4, 5]
[1, 4, 5]
[]"""),

        ("texte", "7. Fonctions et méthodes pour compter, trier, chercher et copier", """1. len(), sum(), max(), min()
Définition
len donne le nombre d'éléments, sum la somme, max la plus grande valeur et min la plus petite.
Syntaxe
len(nom_liste)    sum(nom_liste)    max(nom_liste)    min(nom_liste)
Exemple :
L = [100, 200, 500]
print(len(L), sum(L), max(L), min(L))
Résultat :
3 800 500 100

2. sorted(), sort() et reverse()
Définition
sorted renvoie une NOUVELLE liste triée ; sort trie la liste elle-même ; reverse inverse l'ordre de la liste. Le paramètre key choisit la règle de tri (abs, len, str.lower…) et reverse=True trie dans l'ordre décroissant.
Syntaxe
sorted(nom_liste, key=..., reverse=...)
nom_liste.sort(key=..., reverse=...)
nom_liste.reverse()
Exemple :
L = [5, -8, 2, -1]
print(sorted(L))
print(sorted(L, reverse=True))
print(sorted(L, key=abs))
Résultat :
[-8, -1, 2, 5]
[5, 2, -1, -8]
[-1, 2, 5, -8]

Exemple :
mots = ["banane", "Ananas", "kiwi"]
print(sorted(mots, key=str.lower))
print(sorted(mots, key=len))
mots.reverse()
print(mots)
Résultat :
['Ananas', 'banane', 'kiwi']
['kiwi', 'banane', 'Ananas']
['kiwi', 'Ananas', 'banane']

3. index(), count(), in
Définition
index donne l'indice de la première occurrence d'un élément ; count compte ses occurrences ; in vérifie sa présence.
Syntaxe
nom_liste.index(element)    nom_liste.count(element)    element in nom_liste
Exemple :
L = [100, 200, 500, 100, 100]
print(L.index(500))
print(L.count(100))
print(300 in L)
Résultat :
2
3
False

4. copy(), list(), [:]
Définition
Ces trois écritures créent une copie indépendante de la liste. Attention : copie = L ne copie pas, les deux noms désignent la MÊME liste. Pour une liste imbriquée, utilisez copy.deepcopy().
Syntaxe
copie = nom_liste.copy()    copie = list(nom_liste)    copie = nom_liste[:]
Exemple :
L = [1, 2, 3]
meme = L
copie = L.copy()
L.append(4)
print(meme)
print(copie)
Résultat :
[1, 2, 3, 4]
[1, 2, 3]"""),

        ("texte", "8. Parcourir et saisir une liste", """Définition
Parcourir une liste, c'est passer sur chacun de ses éléments avec une boucle for : par les valeurs, par les indices (range), par les deux (enumerate), ou sur plusieurs listes en parallèle (zip).

Syntaxe
for element in nom_liste:
for i in range(len(nom_liste)):
for i, element in enumerate(nom_liste):
for a, b in zip(liste1, liste2):

Exemple :
fruits = ["pomme", "kiwi", "mangue"]
for fruit in fruits:
    print(fruit)
Résultat :
pomme
kiwi
mangue

Exemple :
fruits = ["pomme", "kiwi", "mangue"]
for i in range(len(fruits)):
    print("élément", i, ":", fruits[i])
Résultat :
élément 0 : pomme
élément 1 : kiwi
élément 2 : mangue

Exemple :
fruits = ["pomme", "kiwi"]
for i, fruit in enumerate(fruits):
    print(i, fruit)
Résultat :
0 pomme
1 kiwi

Exemple :
noms = ["Awa", "Samba"]
ages = [20, 24]
for nom, age in zip(noms, ages):
    print(nom, age)
Résultat :
Awa 20
Samba 24

Saisir les éléments au clavier
liste = []
n = int(input("Combien d'éléments ? "))
for i in range(n):
    liste.append(int(input("Élément : ")))"""),

        ("code", "Exercice : la moyenne des notes",
         "La liste notes contient 4 notes. Calculez la moyenne avec sum() et len(), puis affichez-la.",
         "notes = [12, 15, 9, 18]\n# calculez et affichez la moyenne\n",
         "13.5"),
    ],
    "quiz": [
        ("Quel est l'indice du premier élément d'une liste ?", "Les indices commencent à 0.",
         [("0", True), ("1", False), ("-1", False)]),
        ("Que renvoie L[-1] ?", "L'indice -1 désigne le dernier élément.",
         [("Le dernier élément", True), ("Le premier élément", False), ("Une erreur", False)]),
        ("Avec L = [0, 1, 2, 3, 4, 5], que donne L[1:4] ?", "Le début est inclus, la fin exclue.",
         [("[1, 2, 3]", True), ("[1, 2, 3, 4]", False), ("[0, 1, 2, 3]", False)]),
        ("Que devient L = [1, 2] après L.append([5, 6]) ?", "append ajoute toujours un seul élément, ici une liste.",
         [("[1, 2, [5, 6]]", True), ("[1, 2, 5, 6]", False), ("une erreur", False)]),
        ("Quelle différence entre sort() et sorted() ?", "sort() modifie la liste ; sorted() renvoie une nouvelle liste triée.",
         [("sort() modifie la liste, sorted() renvoie une nouvelle liste", True), ("Aucune différence", False),
          ("sorted() modifie la liste, sort() non", False)]),
        ("Que devient [1, 2, 3, 2] après remove(2) ?", "remove supprime seulement la première occurrence.",
         [("[1, 3, 2]", True), ("[1, 3]", False), ("[1, 2, 3]", False)]),
        ("Que donne [1, 2] * 2 ?", "* répète la liste.",
         [("[1, 2, 1, 2]", True), ("[2, 4]", False), ("une erreur", False)]),
        ("Après copie = L puis L.append(9), que contient copie ?", "copie = L ne copie pas : c'est la même liste.",
         [("Le 9 aussi : c'est la même liste", True), ("L'ancienne liste, sans le 9", False), ("Une liste vide", False)]),
    ],
})

# ---------------------------------------------------------------- listes imbriquées / 2D
MODULES.append({
    "titre": "Les listes imbriquées et les matrices",
    "lecons": [
        ("texte", "1. Définition et création d'une liste imbriquée", """Définition
Une liste imbriquée est une liste qui contient d'autres listes : un élément de la liste principale est lui-même une liste.
Une matrice (liste 2D) est une liste principale qui contient plusieurs sous-listes de même taille : chaque sous-liste est une ligne, chaque position dans la ligne est une colonne.

Syntaxe
nom_liste = [val1, [val1, val2], [val1, val2], val2]
matrice = [[ligne0_col0, ligne0_col1], [ligne1_col0, ligne1_col1]]

Exemple :
L = ["pomme", ["orange", 300, False], 5, True, [["fraise", 200], 3.14]]
print(len(L))
Résultat :
5

La liste principale a 5 éléments : deux d'entre eux sont des listes.

Exemple :
matrice = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
for ligne in matrice:
    print(ligne)
Résultat :
[1, 2, 3]
[4, 5, 6]
[7, 8, 9]"""),

        ("texte", "2. Accès aux éléments d'une liste imbriquée", """Définition
On accède à une sous-liste avec un indice, puis à un élément de cette sous-liste avec un second indice : un indice par niveau. Les indices négatifs et le découpage marchent à chaque niveau.

Syntaxe
nom_liste[indice]                → une ligne (une sous-liste)
nom_liste[ligne][colonne]        → un élément (2 dimensions)
nom_liste[a][b][c]               → un élément (3 dimensions)
nom_liste[ligne][colonne] = valeur

Exemple :
L = ["pomme", ["orange", 300, False], 5, True, [["fraise", 200], 3.14]]
print(L[1])
print(L[1][0])
print(L[4][0][0])
print(L[-1][-1])
Résultat :
['orange', 300, False]
orange
fraise
3.14

Exemple :
matrice = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
print(matrice[0])
print(matrice[1][2])
print(matrice[2][1:])
Résultat :
[1, 2, 3]
6
[8, 9]

Exemple :
matrice = [[1, 2, 3], [4, 5, 6]]
matrice[0] = [10, 20, 30]
matrice[1][2] = 60
print(matrice)
Résultat :
[[10, 20, 30], [4, 5, 60]]"""),

        ("texte", "3. Opérations, fonctions et méthodes sur les matrices", """1. Méthodes sur les lignes
Définition
Les méthodes de liste appliquées à la matrice agissent sur des lignes entières.
Syntaxe
matrice.append(nouvelle_ligne)    matrice.insert(indice, ligne)    matrice.pop(indice)
Exemple :
A = [[1, 2], [3, 4]]
A.append([5, 6])
A.insert(0, [0, 0])
print(A)
A.pop(0)
print(A)
Résultat :
[[0, 0], [1, 2], [3, 4], [5, 6]]
[[1, 2], [3, 4], [5, 6]]

2. Méthodes dans une ligne
Définition
Appliquées à une ligne (matrice[i]), les méthodes agissent sur les éléments de cette ligne.
Syntaxe
matrice[i].append(element)    matrice[i].sort()    matrice[i].pop()
Exemple :
A = [[3, 1, 2], [4, 5, 6]]
A[0].sort()
A[1].append(7)
print(A)
Résultat :
[[1, 2, 3], [4, 5, 6, 7]]

3. Fonctions utiles
Définition
len(matrice) donne le nombre de lignes, len(matrice[0]) le nombre de colonnes ; sum et max s'utilisent ligne par ligne.
Syntaxe
len(matrice)    len(matrice[0])    sum(sum(ligne) for ligne in matrice)    max(max(ligne) for ligne in matrice)
Exemple :
A = [[1, 2, 3], [4, 5, 6]]
print(len(A), len(A[0]))
print(sum(sum(ligne) for ligne in A))
print(max(max(ligne) for ligne in A))
Résultat :
2 3
21
6

4. Appartenance : attention au piège
Définition
in teste les éléments de la liste principale, c'est-à-dire les lignes. Pour chercher un élément, il faut regarder dans chaque ligne.
Syntaxe
ligne in matrice    any(element in ligne for ligne in matrice)
Exemple :
A = [[1, 2], [3, 4]]
print([1, 2] in A)
print(2 in A)
print(any(2 in ligne for ligne in A))
Résultat :
True
False
True"""),

        ("texte", "4. Parcourir et saisir une matrice", """Définition
On distingue deux niveaux : les lignes (les sous-listes) et les éléments dans chaque ligne. Pour afficher chaque élément, on utilise deux boucles imbriquées.

Syntaxe
for ligne in matrice:
    for element in ligne:
        instructions
for i in range(len(matrice)):
    for j in range(len(matrice[0])):
        instructions avec matrice[i][j]

Exemple :
matrice = [[1, 2, 3], [4, 5, 6]]
for ligne in matrice:
    for element in ligne:
        print(element, end=" ")
    print()
Résultat :
1 2 3
4 5 6

Exemple :
matrice = [[1, 2], [3, 4]]
for i in range(len(matrice)):
    for j in range(len(matrice[0])):
        print(f"[{i}][{j}] = {matrice[i][j]}")
Résultat :
[0][0] = 1
[0][1] = 2
[1][0] = 3
[1][1] = 4

Saisir une matrice au clavier
matrice = []
for i in range(lignes):
    ligne = []
    for j in range(colonnes):
        ligne.append(int(input(f"Valeur [{i}][{j}] : ")))
    matrice.append(ligne)"""),

        ("code", "Exercice : la somme d'une matrice",
         "Calculez la somme de tous les éléments de la matrice (avec deux boucles for ou avec sum), puis affichez-la.",
         "matrice = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]\n# calculez et affichez la somme de tous les éléments\n",
         "45"),
    ],
    "quiz": [
        ("Avec m = [[1, 2, 3], [4, 5, 6]], que vaut m[1][0] ?", "Ligne 1, colonne 0.",
         [("4", True), ("2", False), ("1", False)]),
        ("Que donne len(m) pour m = [[1, 2, 3], [4, 5, 6]] ?", "len donne le nombre de lignes.",
         [("2", True), ("3", False), ("6", False)]),
        ("Que vaut 2 in [[1, 2], [3, 4]] ?", "in teste les éléments de la liste principale, c'est-à-dire les lignes.",
         [("False", True), ("True", False), ("une erreur", False)]),
        ("Comment ajouter une ligne [7, 8] à la matrice m ?", "append ajoute la sous-liste comme nouvelle ligne.",
         [("m.append([7, 8])", True), ("m[0].append([7, 8])", False), ("m + 7 + 8", False)]),
        ("Avec L = [\"a\", [\"b\", [\"c\"]]], que vaut L[1][1][0] ?", "On descend de trois niveaux.",
         [("\"c\"", True), ("\"b\"", False), ("[\"c\"]", False)]),
    ],
})

# ---------------------------------------------------------------- tuples
MODULES.append({
    "titre": "Les tuples",
    "lecons": [
        ("texte", "1. Définition d'un tuple", """Définition
Un tuple regroupe plusieurs éléments dans une seule variable, comme une liste, mais :
• ses éléments sont placés entre parenthèses ( ) ;
• il est IMMUABLE : après sa création, on ne peut ni modifier, ni ajouter, ni supprimer d'éléments ;
• il peut contenir des types différents et des valeurs identiques.

Syntaxe
nom_tuple = (element1, element2, element3)

Exemple :
fruits = ("pomme", "banane", "ananas", 1, 2, 3.14, True)
print(fruits)
print(type(fruits))
Résultat :
('pomme', 'banane', 'ananas', 1, 2, 3.14, True)
<class 'tuple'>"""),

        ("texte", "2. Création d'un tuple", """Définition
On crée un tuple avec des parenthèses, avec la fonction tuple() ou avec tuple() et range(). Attention : pour un tuple d'un seul élément, la virgule est obligatoire.

1. Avec des parenthèses
Syntaxe
nom_tuple = ()                   # tuple vide
nom_tuple = (val1, val2, val3)
nom_tuple = (val1,)              # un seul élément
Exemple :
t1 = ()
t2 = (1, 2, 3)
t3 = ("pomme", 1 + 3, 5.5)
print(t1, t2, t3)
Résultat :
() (1, 2, 3) ('pomme', 4, 5.5)

Exemple :
a = (5)
b = (5,)
print(type(a), type(b))
Résultat :
<class 'int'> <class 'tuple'>

2. Avec la fonction tuple()
Syntaxe
nom_tuple = tuple(séquence)
Exemple :
print(tuple([10, 2, 30]))
print(tuple("kiwi"))
Résultat :
(10, 2, 30)
('k', 'i', 'w', 'i')

3. Avec tuple() et range()
Syntaxe
nom_tuple = tuple(range(start, end, step))
Exemple :
print(tuple(range(5, 11)))
Résultat :
(5, 6, 7, 8, 9, 10)"""),

        ("texte", "3. Accès aux éléments d'un tuple", """Définition
L'accès fonctionne comme pour les listes : indices positifs, négatifs et découpage. Mais on ne peut PAS modifier un élément : T[0] = "kiwi" provoque une erreur TypeError. Pour « modifier », on passe par une liste puis on recrée un tuple.

Syntaxe
nom_tuple[indice]
nom_tuple[début : fin : pas]
variable1, variable2 = nom_tuple

Exemple :
T = ("pomme", 5, "banane", True, 3.14, 2)
print(T[2])
print(T[-4])
print(T[1:3])
print(T[::-1])
Résultat :
banane
banane
(5, 'banane')
(2, 3.14, True, 'banane', 5, 'pomme')

Exemple :
T = ("pomme", 5, "banane")
L = list(T)
L[0] = "kiwi"
T = tuple(L)
print(T)
Résultat :
('kiwi', 5, 'banane')

Exemple :
nom, age, taille = ("samba", 24, 1.80)
print(nom, age, taille)
Résultat :
samba 24 1.8"""),

        ("texte", "4. Opérations sur les tuples", """Définition
Les opérations sont les mêmes que pour les listes : arithmétiques (+ et *), de comparaison et d'appartenance. Elles créent toujours un NOUVEAU tuple.

Syntaxe
tuple1 + tuple2    tuple * nombre
tuple1 == tuple2   tuple1 < tuple2
element in tuple   element not in tuple

Exemple :
print((1, 2) + (3, 4))
print((1, 2) * 2)
Résultat :
(1, 2, 3, 4)
(1, 2, 1, 2)

Exemple :
print((1, 2) == (1, 2))
print((1, 2) == (2, 1))
print((1, 2) < (1, 5))
Résultat :
True
False
True

Exemple :
print(2 in (1, 2, 3))
print(5 not in (1, 2, 3))
Résultat :
True
True"""),

        ("texte", "5. Fonctions et méthodes des tuples", """1. Les méthodes index() et count()
Définition
Comme un tuple est immuable, il n'a que deux méthodes : index (indice de la première occurrence) et count (nombre d'occurrences). Ce qui n'existe PAS sur un tuple : append, insert, remove, pop, sort, reverse, clear, copy.
Syntaxe
nom_tuple.index(element)    nom_tuple.count(element)
Exemple :
T = (100, 200, 500, 100, 100)
print(T.index(500))
print(T.count(100))
Résultat :
2
3

2. Les fonctions
Définition
Les fonctions len, sum, max, min et sorted marchent aussi : elles ne modifient rien. sorted renvoie toujours une LISTE.
Syntaxe
len(nom_tuple)    sum(nom_tuple)    max(nom_tuple)    min(nom_tuple)    sorted(nom_tuple)
Exemple :
T = (100, 200, 500)
print(len(T), sum(T), max(T), min(T))
Résultat :
3 800 500 100

Exemple :
T = (3, 1, 2)
print(sorted(T))
print(tuple(sorted(T)))
print(T[::-1])
Résultat :
[1, 2, 3]
(1, 2, 3)
(2, 1, 3)"""),

        ("texte", "6. Parcourir un tuple et tuples 2D", """Définition
On parcourt un tuple comme une liste, avec for, range, enumerate ou zip. Un tuple 2D est un tuple qui contient d'autres tuples (des lignes).

Syntaxe
for element in nom_tuple:
for i, element in enumerate(nom_tuple):
matrice = ((ligne0...), (ligne1...))
matrice[ligne][colonne]

Exemple :
T = ("Awa", "Samba", "Moussa")
for i, nom in enumerate(T):
    print(i, nom)
Résultat :
0 Awa
1 Samba
2 Moussa

Exemple :
matrice = ((1, 2, 3), (4, 5, 6), (7, 8, 9))
print(matrice[1][2])
for ligne in matrice:
    for element in ligne:
        print(element, end=" ")
    print()
Résultat :
6
1 2 3
4 5 6
7 8 9

Saisir un tuple au clavier : on remplit d'abord une liste, puis on la convertit
elements = []
n = int(input("Combien d'éléments ? "))
for i in range(n):
    elements.append(input(f"Élément {i + 1} : "))
T = tuple(elements)"""),

        ("code", "Exercice : compter dans un tuple",
         "Le tuple notes contient plusieurs notes. Affichez combien de fois la note 15 apparaît.",
         "notes = (12, 15, 9, 15, 18, 15)\n# affichez le nombre de 15\n",
         "3"),
    ],
    "quiz": [
        ("Que se passe-t-il avec T = (1, 2, 3) puis T[0] = 9 ?", "Un tuple est immuable : l'affectation provoque une erreur.",
         [("Une erreur (TypeError)", True), ("T devient (9, 2, 3)", False), ("Rien ne change, sans erreur", False)]),
        ("Comment écrire un tuple qui contient seulement le nombre 5 ?", "Sans virgule, (5) est simplement le nombre 5.",
         [("(5,)", True), ("(5)", False), ("[5]", False)]),
        ("Quelles méthodes possède un tuple ?", "Seulement index() et count().",
         [("index() et count()", True), ("append() et remove()", False), ("sort() et reverse()", False)]),
        ("Que renvoie sorted((3, 1, 2)) ?", "sorted renvoie toujours une liste.",
         [("[1, 2, 3]", True), ("(1, 2, 3)", False), ("une erreur", False)]),
        ("Que donne (1, 2) + (3,) ?", "+ crée un nouveau tuple en les assemblant.",
         [("(1, 2, 3)", True), ("(4, 2)", False), ("une erreur", False)]),
    ],
})

# ---------------------------------------------------------------- ensembles
MODULES.append({
    "titre": "Les ensembles (set)",
    "lecons": [
        ("texte", "1. Définition d'un ensemble", """Définition
Un ensemble (set) regroupe plusieurs éléments UNIQUES dans une seule variable.
• Les éléments sont placés entre accolades { } et séparés par des virgules.
• Les doublons sont automatiquement ignorés.
• Un ensemble n'a pas d'ordre ni d'indice.
• Les éléments doivent être immuables (nombres, chaînes, tuples…).
Dans ce cours, on affiche souvent sorted(E) : l'ordre d'affichage d'un ensemble n'est pas garanti.

Syntaxe
nom_ensemble = {element1, element2, element3}

Exemple :
E = {3, 1, 2, 2, 3}
print(len(E))
print(sorted(E))
print(type(E))
Résultat :
3
[1, 2, 3]
<class 'set'>"""),

        ("texte", "2. Création d'un ensemble", """Définition
On crée un ensemble avec des accolades, avec la fonction set(), ou avec set() et range(). Attention : {} crée un DICTIONNAIRE vide ; un ensemble vide s'écrit set().

Syntaxe
nom_ensemble = {val1, val2, val3}
nom_ensemble = set()                 # ensemble vide
nom_ensemble = set(séquence)
nom_ensemble = set(range(start, end, step))

Exemple :
vide = set()
pas_un_set = {}
print(type(vide), type(pas_un_set))
Résultat :
<class 'set'> <class 'dict'>

Exemple :
print(sorted({1, 2, 3}))
print(sorted(set([10, 2, 30, 10])))
print(sorted(set("pomme")))
print(sorted(set(range(5, 10))))
Résultat :
[1, 2, 3]
[2, 10, 30]
['e', 'm', 'o', 'p']
[5, 6, 7, 8, 9]"""),

        ("texte", "3. Accès aux éléments d'un ensemble", """Définition
Un ensemble n'a pas d'indice : E[0] provoque une erreur TypeError. On accède à ses éléments en vérifiant leur présence (in, not in) ou en le parcourant avec une boucle for.

Syntaxe
element in nom_ensemble
element not in nom_ensemble
for element in nom_ensemble:

Exemple :
E = {10, 20, 30}
print(20 in E)
print(50 not in E)
Résultat :
True
True

Exemple :
E = {30, 10, 20}
for element in sorted(E):
    print(element)
Résultat :
10
20
30"""),

        ("texte", "4. Fonctions et méthodes des ensembles", """1. Ajouter : add() et update()
Définition
add ajoute un élément ; update ajoute tous les éléments d'une ou plusieurs séquences. Ajouter un élément déjà présent ne change rien.
Syntaxe
nom_ensemble.add(element)
nom_ensemble.update(séquence1, séquence2)
Exemple :
E = {1, 2}
E.add(3)
E.add(2)
E.update([4, 5], (6,))
print(sorted(E))
Résultat :
[1, 2, 3, 4, 5, 6]

2. Supprimer : remove(), discard(), pop(), clear()
Définition
remove supprime un élément (erreur s'il n'existe pas) ; discard aussi, mais sans erreur ; pop supprime et renvoie un élément quelconque ; clear vide l'ensemble.
Syntaxe
nom_ensemble.remove(element)    nom_ensemble.discard(element)    nom_ensemble.pop()    nom_ensemble.clear()
Exemple :
E = {1, 2, 3}
E.remove(1)
E.discard(99)
print(sorted(E))
E.clear()
print(E)
Résultat :
[2, 3]
set()

3. Fonctions : len(), sum(), max(), min()
Définition
Elles donnent le nombre d'éléments, la somme, la plus grande et la plus petite valeur.
Syntaxe
len(nom_ensemble)    sum(nom_ensemble)    max(nom_ensemble)    min(nom_ensemble)
Exemple :
E = {10, 20, 30, 40, 50}
print(len(E), sum(E), max(E), min(E))
Résultat :
5 150 50 10

4. copy() et frozenset()
Définition
copy crée une copie indépendante ; frozenset crée un ensemble non modifiable (sans add ni remove).
Syntaxe
copie = nom_ensemble.copy()
fige = frozenset(nom_ensemble)
Exemple :
E = {1, 2}
F = frozenset(E)
C = E.copy()
E.add(3)
print(sorted(C), sorted(F))
Résultat :
[1, 2] [1, 2]"""),

        ("texte", "5. Opérations d'ensembles", """1. Union, intersection, différence, différence symétrique
Définition
• Union : tous les éléments des deux ensembles.
• Intersection : les éléments communs.
• Différence : les éléments du premier qui ne sont pas dans le second.
• Différence symétrique : les éléments qui sont dans un seul des deux.
Les versions |=, &=, -=, ^= modifient le premier ensemble directement.
Syntaxe
E1 | E2  ou  E1.union(E2)
E1 & E2  ou  E1.intersection(E2)
E1 - E2  ou  E1.difference(E2)
E1 ^ E2  ou  E1.symmetric_difference(E2)
Exemple :
E1 = {1, 2, 3, 4}
E2 = {3, 4, 5}
print(sorted(E1 | E2))
print(sorted(E1 & E2))
print(sorted(E1 - E2))
print(sorted(E1 ^ E2))
Résultat :
[1, 2, 3, 4, 5]
[3, 4]
[1, 2]
[1, 2, 5]

2. Sous-ensemble, sur-ensemble, égalité, disjonction
Définition
A est un sous-ensemble de B si tous les éléments de A sont dans B ; sous-ensemble propre (<) si B a au moins un élément en plus. Deux ensembles sont disjoints s'ils n'ont aucun élément commun.
Syntaxe
A <= B ou A.issubset(B)    A < B    A >= B ou A.issuperset(B)    A == B    A.isdisjoint(B)
Exemple :
A = {1, 2}
B = {1, 2, 3}
print(A <= B, A < B)
print(B >= A, B.issuperset(A))
print(A == {2, 1})
print(A.isdisjoint({7, 8}))
Résultat :
True True
True True
True
True"""),

        ("code", "Exercice : les éléments communs",
         "Affichez la liste triée des éléments communs aux deux ensembles (utilisez & puis sorted).",
         "E1 = {1, 2, 3, 4}\nE2 = {3, 4, 5}\n# affichez les éléments communs, triés\n",
         "[3, 4]"),
    ],
    "quiz": [
        ("Que contient set([1, 1, 2, 2, 3]) ?", "Un ensemble ne garde pas les doublons.",
         [("{1, 2, 3}", True), ("{1, 1, 2, 2, 3}", False), ("[1, 2, 3]", False)]),
        ("Comment créer un ensemble vide ?", "{} crée un dictionnaire vide ; il faut set().",
         [("set()", True), ("{}", False), ("[]", False)]),
        ("Quelle différence entre remove() et discard() ?", "remove provoque une erreur si l'élément est absent, discard non.",
         [("remove() fait une erreur si l'élément n'existe pas, discard() non", True), ("Aucune", False),
          ("discard() vide tout l'ensemble", False)]),
        ("Que donne {1, 2, 3} & {2, 3, 4} ?", "& donne l'intersection, les éléments communs.",
         [("{2, 3}", True), ("{1, 2, 3, 4}", False), ("{1, 4}", False)]),
        ("Que donne {1, 2, 3} - {2, 3, 4} ?", "La différence garde les éléments du premier qui ne sont pas dans le second.",
         [("{1}", True), ("{4}", False), ("{1, 4}", False)]),
        ("Peut-on écrire E[0] sur un ensemble ?", "Un ensemble n'a pas d'indice.",
         [("Non, un ensemble n'a pas d'indice", True), ("Oui, comme une liste", False), ("Oui, mais seulement E[0]", False)]),
    ],
})

# ---------------------------------------------------------------- dictionnaires
MODULES.append({
    "titre": "Les dictionnaires",
    "lecons": [
        ("texte", "1. Définition d'un dictionnaire", """Définition
Un dictionnaire stocke des informations sous forme de paires clé : valeur.
• Les éléments sont placés entre accolades { } ; chaque clé est associée à une valeur.
• Chaque clé est unique (si une clé est écrite deux fois, la dernière valeur l'emporte) ; les valeurs peuvent se répéter.
• Il est modifiable, et l'ordre d'insertion est conservé.

Syntaxe
nom_dict = {cle1: valeur1, cle2: valeur2}

Exemple :
personne = {"nom": "Samba", "age": 24, "pays": "Canada"}
print(personne)
print(type(personne))
Résultat :
{'nom': 'Samba', 'age': 24, 'pays': 'Canada'}
<class 'dict'>

Exemple :
d = {"a": 1, "a": 2}
print(d)
Résultat :
{'a': 2}"""),

        ("texte", "2. Création d'un dictionnaire", """Définition
On crée un dictionnaire avec des accolades, avec la fonction dict(), avec dict() et zip() à partir de deux listes, ou avec fromkeys() pour donner la même valeur à plusieurs clés.

Syntaxe
nom_dict = {}                                  # dictionnaire vide
nom_dict = {cle1: val1, cle2: val2}
nom_dict = dict(cle1=val1, cle2=val2)
nom_dict = dict([(cle1, val1), (cle2, val2)])
nom_dict = dict(zip(liste_cles, liste_valeurs))
nom_dict = dict.fromkeys(liste_cles, valeur)

Exemple :
print({})
print({"pomme": 150, "banane": 202})
print(dict(nom="Samba", age=24))
print(dict([("nom", "Samba"), ("age", 24)]))
Résultat :
{}
{'pomme': 150, 'banane': 202}
{'nom': 'Samba', 'age': 24}
{'nom': 'Samba', 'age': 24}

Exemple :
cles = ["nom", "age"]
valeurs = ["Samba", 24]
print(dict(zip(cles, valeurs)))
print(dict.fromkeys(["a", "b", "c"], 0))
Résultat :
{'nom': 'Samba', 'age': 24}
{'a': 0, 'b': 0, 'c': 0}"""),

        ("texte", "3. Accès aux éléments d'un dictionnaire", """Définition
On accède à une valeur par sa clé. Avec les crochets, une clé absente provoque une erreur KeyError ; get() renvoie une valeur par défaut à la place. keys(), values() et items() donnent toutes les clés, toutes les valeurs ou toutes les paires. Affecter une clé la modifie si elle existe, et l'ajoute sinon.

Syntaxe
nom_dict[cle]
nom_dict.get(cle, valeur_par_defaut)
nom_dict.keys()    nom_dict.values()    nom_dict.items()
nom_dict[cle] = valeur

Exemple :
personne = {"nom": "Samba", "age": 24}
print(personne["nom"])
print(personne.get("age"))
print(personne.get("ville", "inconnue"))
Résultat :
Samba
24
inconnue

Exemple :
personne = {"nom": "Samba", "age": 24}
print(list(personne.keys()))
print(list(personne.values()))
print(list(personne.items()))
Résultat :
['nom', 'age']
['Samba', 24]
[('nom', 'Samba'), ('age', 24)]

Exemple :
personne = {"nom": "Samba", "age": 24}
personne["age"] = 25
personne["ville"] = "Laval"
print(personne)
Résultat :
{'nom': 'Samba', 'age': 25, 'ville': 'Laval'}"""),

        ("texte", "4. Méthodes pour ajouter et supprimer", """1. update()
Définition
update ajoute ou remplace plusieurs paires d'un coup.
Syntaxe
nom_dict.update({cle: valeur})
nom_dict.update(autre_dict)
Exemple :
d = {"nom": "Samba", "age": 24}
d.update({"age": 30, "ville": "Laval"})
print(d)
Résultat :
{'nom': 'Samba', 'age': 30, 'ville': 'Laval'}

2. setdefault()
Définition
setdefault renvoie la valeur d'une clé ; si la clé n'existe pas, il l'ajoute avec la valeur donnée (None par défaut).
Syntaxe
nom_dict.setdefault(cle, valeur_par_defaut)
Exemple :
D = {"langage": "python"}
print(D.setdefault("langage", "java"))
print(D.setdefault("version", "3.12"))
print(D)
Résultat :
python
3.12
{'langage': 'python', 'version': '3.12'}

3. pop()
Définition
pop supprime une clé et renvoie sa valeur ; avec un second argument, elle renvoie ce message au lieu d'une erreur si la clé n'existe pas.
Syntaxe
nom_dict.pop(cle)
nom_dict.pop(cle, message_par_defaut)
Exemple :
d = {"nom": "Samba", "age": 24}
print(d.pop("age"))
print(d.pop("ville", "absente"))
print(d)
Résultat :
24
absente
{'nom': 'Samba'}

4. popitem()
Définition
popitem supprime la DERNIÈRE paire ajoutée et la renvoie sous forme de tuple (clé, valeur).
Syntaxe
nom_dict.popitem()
Exemple :
d = {"a": 1, "b": 2, "c": 3}
print(d.popitem())
print(d)
Résultat :
('c', 3)
{'a': 1, 'b': 2}

5. clear() et del
Définition
clear vide le dictionnaire ; del supprime la paire d'une clé.
Syntaxe
nom_dict.clear()
del nom_dict[cle]
Exemple :
d = {"a": 1, "b": 2}
del d["a"]
print(d)
d.clear()
print(d)
Résultat :
{'b': 2}
{}"""),

        ("texte", "5. Opérations : compter, trier, copier", """1. len()
Définition
len donne le nombre de paires du dictionnaire.
Syntaxe
len(nom_dict)
Exemple :
notes = {"Awa": 15, "Samba": 12, "Moussa": 18}
print(len(notes))
Résultat :
3

2. sorted()
Définition
sorted renvoie une liste triée : des clés, des valeurs, ou des paires selon une règle (key).
Syntaxe
sorted(nom_dict)
sorted(nom_dict.values())
sorted(nom_dict.items(), key=lambda paire: paire[1], reverse=True)
Exemple :
notes = {"Awa": 15, "Samba": 12, "Moussa": 18}
print(sorted(notes))
print(sorted(notes.values()))
print(sorted(notes.items(), key=lambda paire: paire[1], reverse=True))
Résultat :
['Awa', 'Moussa', 'Samba']
[12, 15, 18]
[('Moussa', 18), ('Awa', 15), ('Samba', 12)]

3. in
Définition
in teste les CLÉS du dictionnaire, pas les valeurs. Pour les valeurs, on utilise values().
Syntaxe
cle in nom_dict    valeur in nom_dict.values()
Exemple :
notes = {"Awa": 15}
print("Awa" in notes)
print(15 in notes)
print(15 in notes.values())
Résultat :
True
False
True

4. copy()
Définition
copy crée une copie indépendante du dictionnaire.
Syntaxe
copie = nom_dict.copy()
Exemple :
d = {"a": 1}
copie = d.copy()
d["b"] = 2
print(copie)
Résultat :
{'a': 1}"""),

        ("texte", "6. Parcourir un dictionnaire", """Définition
Une boucle for sur un dictionnaire parcourt ses clés. Pour les valeurs, on parcourt values() ; pour les deux à la fois, items().

Syntaxe
for cle in nom_dict:
for valeur in nom_dict.values():
for cle, valeur in nom_dict.items():

Exemple :
notes = {"Awa": 15, "Samba": 12}
for nom in notes:
    print(nom)
Résultat :
Awa
Samba

Exemple :
notes = {"Awa": 15, "Samba": 12}
for note in notes.values():
    print(note)
Résultat :
15
12

Exemple :
notes = {"Awa": 15, "Samba": 12}
for nom, note in notes.items():
    print(nom, ":", note)
Résultat :
Awa : 15
Samba : 12"""),

        ("texte", "7. Les dictionnaires imbriqués (2D)", """Définition
Un dictionnaire imbriqué contient d'autres dictionnaires. Chaque sous-dictionnaire, repéré par une clé, joue le rôle d'une « ligne ». On enchaîne les clés pour accéder à une information.

Syntaxe
nom_dict = {cle1: {sous_cle1: val1, sous_cle2: val2}, cle2: {...}}
nom_dict[cle][sous_cle]
nom_dict[cle][sous_cle] = valeur
for cle, sous_dict in nom_dict.items():
    for sous_cle, valeur in sous_dict.items():

Exemple :
boutique = {
    "P001": {"nom": "T-shirt", "prix": 5000, "stock": 20},
    "P002": {"nom": "Jean", "prix": 12000, "stock": 10},
}
print(boutique["P001"])
print(boutique["P001"]["prix"])
print(list(boutique["P002"].keys()))
Résultat :
{'nom': 'T-shirt', 'prix': 5000, 'stock': 20}
5000
['nom', 'prix', 'stock']

Exemple :
boutique = {"P001": {"nom": "T-shirt", "stock": 20}}
boutique["P002"] = {"nom": "Basket", "stock": 5}
boutique["P001"]["stock"] = 18
del boutique["P002"]
print(boutique)
Résultat :
{'P001': {'nom': 'T-shirt', 'stock': 18}}

Exemple :
etudiants = {
    "Alice": {"age": 22, "filiere": "Informatique"},
    "Bob": {"age": 24, "filiere": "Mathématiques"},
}
for nom, infos in etudiants.items():
    print(nom)
    for cle, valeur in infos.items():
        print("  ", cle, ":", valeur)
Résultat :
Alice
   age : 22
   filiere : Informatique
Bob
   age : 24
   filiere : Mathématiques"""),

        ("code", "Exercice : le stock total",
         "Calculez le nombre total d'articles en stock dans la boutique (la somme des valeurs « stock »), puis affichez-le.",
         "boutique = {\n    \"P001\": {\"nom\": \"T-shirt\", \"prix\": 5000, \"stock\": 20},\n    \"P002\": {\"nom\": \"Jean\", \"prix\": 12000, \"stock\": 10},\n    \"P003\": {\"nom\": \"Basket\", \"prix\": 25000, \"stock\": 5},\n}\n# calculez et affichez le stock total\n",
         "35"),
    ],
    "quiz": [
        ("Avec d = {\"a\": 1}, que renvoie d.get(\"b\", 0) ?", "get renvoie la valeur par défaut quand la clé n'existe pas.",
         [("0", True), ("None", False), ("une erreur KeyError", False)]),
        ("Que fait d[\"x\"] = 5 si la clé \"x\" n'existe pas ?", "Affecter une nouvelle clé l'ajoute au dictionnaire.",
         [("Il ajoute la paire \"x\": 5", True), ("Il provoque une erreur", False), ("Il ne fait rien", False)]),
        ("Que renvoie d.items() ?", "items donne les paires (clé, valeur).",
         [("Les paires (clé, valeur)", True), ("Seulement les clés", False), ("Seulement les valeurs", False)]),
        ("Que fait popitem() ?", "popitem supprime et renvoie la dernière paire ajoutée.",
         [("Supprime la dernière paire et la renvoie", True), ("Supprime une paire au hasard", False), ("Vide le dictionnaire", False)]),
        ("Peut-il y avoir deux fois la même clé dans un dictionnaire ?", "Les clés sont uniques : réaffecter une clé remplace sa valeur.",
         [("Non, chaque clé est unique", True), ("Oui, sans limite", False), ("Oui, mais seulement deux fois", False)]),
        ("Avec b = {\"P1\": {\"prix\": 10}}, comment lire le prix ?", "On enchaîne les clés : la ligne puis l'information.",
         [("b[\"P1\"][\"prix\"]", True), ("b[\"prix\"]", False), ("b.prix", False)]),
        ("Avec notes = {\"Awa\": 15}, que vaut 15 in notes ?", "in teste les clés, pas les valeurs.",
         [("False", True), ("True", False), ("une erreur", False)]),
    ],
    "devoir": ("Devoir : le suivi des commandes", """Vous suivez les commandes passées par différents clients. Chaque client a commandé des produits, avec une quantité et un prix unitaire.

1. Créez un dictionnaire imbriqué commandes : pour chaque client (la clé), un dictionnaire de produits ; pour chaque produit, la quantité et le prix unitaire.
2. Écrivez une fonction total_client(commandes, client) qui renvoie le montant total d'un client.
3. Parcourez le dictionnaire pour afficher, pour chaque client, son nom et son total.
4. Affichez le client qui a dépensé le plus.

Envoyez votre code complet, avec un commentaire # pour expliquer chaque partie."""),
})
