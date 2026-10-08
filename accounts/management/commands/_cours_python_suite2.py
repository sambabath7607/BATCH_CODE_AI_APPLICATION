"""Suite du cours complet de Python : listes, matrices, tuples, ensembles et dictionnaires (même format que _cours_python_suite).

Chaque structure suit l'ordre du PDF : définition, création, accès, opérations, fonctions et méthodes, parcourir.
Chaque bloc « Exemple : » suivi de « Résultat : » est exécuté par les tests.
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
• Les éléments peuvent être de types différents.
• Une liste peut contenir des valeurs identiques.

Exemple :
fruits = ["pomme", "banane", "ananas", 1, 2, 3.14, 6.5, True]
print(fruits)
print(type(fruits))
Résultat :
['pomme', 'banane', 'ananas', 1, 2, 3.14, 6.5, True]
<class 'list'>

Exemple : des valeurs identiques sont permises
Exemple :
notes = [12, 15, 12, 18, 12]
print(notes)
print(len(notes))
Résultat :
[12, 15, 12, 18, 12]
5"""),

        ("texte", "2. Création d'une liste", """Méthode 1 : avec des crochets
Syntaxe : nom_liste = [val1, val2, val3]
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

Méthode 2 : avec la fonction list()
Syntaxe : nom_liste = list(séquence)
Exemple :
print(list((10, 2, 30, 17)))
print(list("pomme"))
Résultat :
[10, 2, 30, 17]
['p', 'o', 'm', 'm', 'e']

Avec une chaîne, chaque caractère devient un élément.

Méthode 3 : avec list() et range()
Syntaxe : nom_liste = list(range(start, end, step))
Exemple :
print(list(range(5, 16)))
print(list(range(0, 20, 5)))
Résultat :
[5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
[0, 5, 10, 15]"""),

        ("texte", "3. Accès aux éléments d'une liste", """Les indices commencent à 0. On peut aussi compter à partir de la fin avec des indices négatifs.

L = ["pomme", 5, "banane", True, 3.14, 2]
indices positifs :   0     1     2      3     4    5
indices négatifs :  -6    -5    -4     -3    -2   -1

1. Afficher toute la liste, ou un élément
Syntaxe : print(nom_liste) · print(nom_liste[indice])
Exemple :
L = ["pomme", 5, "banane", True, 3.14, 2]
print(L)
print(L[0])
print(L[2])
print(L[-4])
print(L[-1])
Résultat :
['pomme', 5, 'banane', True, 3.14, 2]
pomme
banane
banane
2

2. Modifier un élément
Syntaxe : nom_liste[indice] = valeur
Exemple :
L = ["pomme", 5, "banane"]
L[1] = 10
L[-1] = "kiwi"
print(L)
Résultat :
['pomme', 10, 'kiwi']

3. Le découpage (slicing)
Syntaxe : nom_liste[début : fin : pas]
• début : inclus, 0 par défaut ; fin : EXCLUE, la taille de la liste par défaut ; pas : 1 par défaut.
Exemple :
L = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
print(L[5:])
print(L[:4])
print(L[2:6])
print(L[::2])
Résultat :
[5, 6, 7, 8, 9]
[0, 1, 2, 3]
[2, 3, 4, 5]
[0, 2, 4, 6, 8]

Avec un pas négatif, on parcourt de droite à gauche.
Exemple :
L = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
print(L[::-1])
print(L[5::-1])
print(L[8:3:-2])
Résultat :
[9, 8, 7, 6, 5, 4, 3, 2, 1, 0]
[5, 4, 3, 2, 1, 0]
[8, 6, 4]

4. Affecter les éléments à des variables
Exemple :
L = ["samba", 24, 1.80]
nom = L[0]
nom, age, taille = L
print(nom, age, taille)
print(L[0:2])
Résultat :
samba 24 1.8
['samba', 24]"""),

        ("texte", "4. Opérations sur les listes", """1. Opérations arithmétiques (elles créent une nouvelle liste)
Exemple :
print([1, 2] + [3, 4])
print([1, 2] * 2)
Résultat :
[1, 2, 3, 4]
[1, 2, 1, 2]

Les listes ne supportent pas -, / ni %.

2. Opérations de comparaison
• == : même longueur, mêmes éléments, même ordre.
• <, > : Python compare élément par élément ; au premier élément différent, il décide.
Exemple :
print([1, 2] == [1, 2])
print([1, 2] == [2, 1])
print([1, 2] != [2, 1])
print([1, 2] < [1, 5])
print([2, 0] > [1, 9])
Résultat :
True
False
True
True
True

3. Opérations d'appartenance
Exemple :
print(2 in [1, 2, 3])
print(5 not in [1, 2, 3])
Résultat :
True
True"""),

        ("texte", "5. Fonctions et méthodes : la différence", """Une fonction est indépendante : elle n'appartient à aucun objet.
Syntaxe : nom_fonction(arguments)          ex. len(L), sum(L), sorted(L)

Une méthode est attachée à un objet d'un type précis (liste, chaîne, dictionnaire…).
Syntaxe : objet.nom_methode(arguments)     ex. L.append(5), L.sort()

Qui modifie l'objet ?
• Les fonctions ne modifient jamais l'objet : elles renvoient une nouvelle valeur.
• Sur un objet modifiable (list, dict, set), certaines méthodes le modifient directement.
• Sur un objet non modifiable (str, tuple, int, float), aucune méthode ne peut le modifier.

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

Exemple avec une chaîne (non modifiable) :
Exemple :
mot = "python"
grand = mot.upper()
print(grand, mot)
Résultat :
PYTHON python"""),

        ("texte", "6. Méthodes pour ajouter et supprimer", """1. Ajouter
• append(x) : ajoute x à la fin, toujours comme UN seul élément.
Exemple :
L = [1, 2]
L.append(3)
L.append([4, 5])
print(L)
Résultat :
[1, 2, 3, [4, 5]]

• insert(i, x) : insère x à la position i sans rien remplacer.
Exemple :
nombres = [1, 2, 4, 5]
nombres.insert(2, 3)
print(nombres)
Résultat :
[1, 2, 3, 4, 5]

• extend(séquence) : ajoute un par un les éléments d'une autre séquence.
Exemple :
L = [1, 2]
L.extend([3, 4])
L.extend("ab")
print(L)
Résultat :
[1, 2, 3, 4, 'a', 'b']

2. Supprimer
• remove(x) : supprime la PREMIÈRE occurrence de la valeur x (erreur si x n'existe pas).
Exemple :
nombres = [1, 2, 3, 2, 4]
nombres.remove(2)
print(nombres)
Résultat :
[1, 3, 2, 4]

• pop(i) : supprime l'élément d'indice i et le renvoie ; sans indice, le dernier.
Exemple :
L = [10, 20, 30, 40]
dernier = L.pop()
premier = L.pop(0)
print(dernier, premier, L)
Résultat :
40 10 [20, 30]

• clear() : vide toute la liste · del : supprime un élément ou une plage (ce n'est ni une fonction, ni une méthode).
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

        ("texte", "7. Fonctions et méthodes pour compter, trier, chercher et copier", """1. Compter et calculer : len(), sum(), max(), min()
Exemple :
L = [100, 200, 500]
print(len(L), sum(L), max(L), min(L))
Résultat :
3 800 500 100

2. Trier et inverser : sort(), sorted(), reverse()
Les paramètres de sort() et sorted() : key (la règle de tri) et reverse (True pour l'ordre décroissant).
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
print(sorted(mots))
print(sorted(mots, key=str.lower))
print(sorted(mots, key=len))
mots.reverse()
print(mots)
Résultat :
['Ananas', 'banane', 'kiwi']
['Ananas', 'banane', 'kiwi']
['kiwi', 'banane', 'Ananas']
['kiwi', 'Ananas', 'banane']

3. Chercher : index(), count(), in, not in
Exemple :
L = [100, 200, 500, 100, 100]
print(L.index(500))
print(L.count(100))
print(300 in L)
Résultat :
2
3
False

4. Copier : copy(), list(), [:]
Attention : copie = L ne copie pas, les deux noms désignent la MÊME liste.
Exemple :
L = [1, 2, 3]
meme = L
copie = L.copy()
L.append(4)
print(meme)
print(copie)
Résultat :
[1, 2, 3, 4]
[1, 2, 3]

Pour une liste imbriquée, utilisez copy.deepcopy()."""),

        ("texte", "8. Parcourir et saisir une liste", """1. Parcourir avec for
Exemple :
fruits = ["pomme", "kiwi", "mangue"]
for fruit in fruits:
    print(fruit)
Résultat :
pomme
kiwi
mangue

2. Parcourir avec for et range (par les indices)
Exemple :
fruits = ["pomme", "kiwi", "mangue"]
for i in range(len(fruits)):
    print("élément", i, ":", fruits[i])
Résultat :
élément 0 : pomme
élément 1 : kiwi
élément 2 : mangue

3. Parcourir avec enumerate (indice et valeur ensemble)
Exemple :
fruits = ["pomme", "kiwi"]
for i, fruit in enumerate(fruits):
    print(i, fruit)
Résultat :
0 pomme
1 kiwi

4. Parcourir deux listes en parallèle avec zip
Exemple :
noms = ["Awa", "Samba"]
ages = [20, 24]
for nom, age in zip(noms, ages):
    print(nom, age)
Résultat :
Awa 20
Samba 24

5. Saisir les éléments au clavier
liste = []
n = int(input("Combien d'éléments ? "))
for i in range(n):
    liste.append(int(input("Élément : ")))
print(liste)"""),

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

Syntaxe : nom_liste = [val1, [val1, val2], [val1, val2], val2]
Exemple :
L = ["pomme", ["orange", 300, False], 5, True, [["fraise", 200], 3.14]]
print(L)
print(len(L))
Résultat :
['pomme', ['orange', 300, False], 5, True, [['fraise', 200], 3.14]]
5

La liste principale a 5 éléments : deux d'entre eux sont des listes.

Une matrice (liste 2D) est une liste principale qui contient plusieurs sous-listes de même taille. Chaque sous-liste est une ligne, et chaque position dans la ligne est une colonne.
Exemple :
matrice = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
for ligne in matrice:
    print(ligne)
Résultat :
[1, 2, 3]
[4, 5, 6]
[7, 8, 9]"""),

        ("texte", "2. Accès aux éléments d'une liste imbriquée", """Syntaxe
nom_liste[indice]                → une ligne (une sous-liste)
nom_liste[ligne][colonne]        → un élément (2 dimensions)
nom_liste[a][b][c]               → un élément (3 dimensions)

Exemple :
L = ["pomme", ["orange", 300, False], 5, True, [["fraise", 200], 3.14]]
print(L[0])
print(L[1])
print(L[1][0])
print(L[4][0][0])
print(L[-1][-1])
Résultat :
pomme
['orange', 300, False]
orange
fraise
3.14

Exemple avec une matrice :
Exemple :
matrice = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
print(matrice[0])
print(matrice[1][2])
print(matrice[-1][0])
Résultat :
[1, 2, 3]
6
7

Modifier une ligne ou un élément
Exemple :
matrice = [[1, 2, 3], [4, 5, 6]]
matrice[0] = [10, 20, 30]
matrice[1][2] = 60
print(matrice)
Résultat :
[[10, 20, 30], [4, 5, 60]]

Le découpage marche à chaque niveau.
Exemple :
matrice = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
print(matrice[0:2])
print(matrice[2][1:])
Résultat :
[[1, 2, 3], [4, 5, 6]]
[8, 9]"""),

        ("texte", "3. Opérations, fonctions et méthodes sur les matrices", """1. Méthodes sur les lignes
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
Exemple :
A = [[3, 1, 2], [4, 5, 6]]
A[0].sort()
A[1].append(7)
print(A)
Résultat :
[[1, 2, 3], [4, 5, 6, 7]]

3. Fonctions utiles
Exemple :
A = [[1, 2, 3], [4, 5, 6]]
print(len(A))
print(len(A[0]))
print(sum(sum(ligne) for ligne in A))
print(max(max(ligne) for ligne in A))
Résultat :
2
3
21
6

4. Appartenance : attention au piège
in teste les éléments de la liste principale, c'est-à-dire les lignes.
Exemple :
A = [[1, 2], [3, 4]]
print([1, 2] in A)
print(2 in A)
print(any(2 in ligne for ligne in A))
Résultat :
True
False
True"""),

        ("texte", "4. Parcourir et saisir une matrice", """On distingue deux niveaux : les lignes (les sous-listes) et les éléments dans chaque ligne.

1. Afficher les lignes
Exemple :
matrice = [[1, 2, 3], [4, 5, 6]]
for ligne in matrice:
    print(ligne)
Résultat :
[1, 2, 3]
[4, 5, 6]

2. Afficher chaque élément avec deux boucles
Exemple :
matrice = [[1, 2, 3], [4, 5, 6]]
for ligne in matrice:
    for element in ligne:
        print(element, end=" ")
    print()
Résultat :
1 2 3
4 5 6

3. Avec les indices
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

4. Saisir une matrice au clavier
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

Exemple :
fruits = ("pomme", "banane", "ananas", 1, 2, 3.14, True)
print(fruits)
print(type(fruits))
Résultat :
('pomme', 'banane', 'ananas', 1, 2, 3.14, True)
<class 'tuple'>"""),

        ("texte", "2. Création d'un tuple", """Méthode 1 : avec des parenthèses
Exemple :
t1 = ()
t2 = (1, 2, 3)
t3 = ("pomme", 1 + 3, 5.5)
print(t1, t2, t3)
Résultat :
() (1, 2, 3) ('pomme', 4, 5.5)

Attention : pour un seul élément, la virgule est obligatoire.
Exemple :
a = (5)
b = (5,)
print(type(a), type(b))
Résultat :
<class 'int'> <class 'tuple'>

Méthode 2 : avec la fonction tuple()
Exemple :
print(tuple([10, 2, 30]))
print(tuple("kiwi"))
Résultat :
(10, 2, 30)
('k', 'i', 'w', 'i')

Méthode 3 : avec tuple() et range()
Exemple :
print(tuple(range(5, 11)))
Résultat :
(5, 6, 7, 8, 9, 10)"""),

        ("texte", "3. Accès aux éléments d'un tuple", """L'accès fonctionne comme pour les listes : indices positifs, négatifs et découpage.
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

Mais on ne peut PAS modifier un élément : T[0] = "kiwi" provoque une erreur TypeError.
Pour « modifier », on passe par une liste, puis on recrée un tuple.
Exemple :
T = ("pomme", 5, "banane")
L = list(T)
L[0] = "kiwi"
T = tuple(L)
print(T)
Résultat :
('kiwi', 5, 'banane')

Affectation multiple (très utilisée avec les tuples)
Exemple :
nom, age, taille = ("samba", 24, 1.80)
print(nom, age, taille)
Résultat :
samba 24 1.8"""),

        ("texte", "4. Opérations sur les tuples", """Les opérations créent toujours un NOUVEAU tuple.

1. Opérations arithmétiques
Exemple :
print((1, 2) + (3, 4))
print((1, 2) * 2)
Résultat :
(1, 2, 3, 4)
(1, 2, 1, 2)

2. Comparaisons : comme pour les listes, élément par élément
Exemple :
print((1, 2) == (1, 2))
print((1, 2) == (2, 1))
print((1, 2) < (1, 5))
Résultat :
True
False
True

3. Appartenance
Exemple :
print(2 in (1, 2, 3))
print(5 not in (1, 2, 3))
Résultat :
True
True"""),

        ("texte", "5. Fonctions et méthodes des tuples", """Comme un tuple est immuable, il n'a que deux méthodes : index() et count().
Exemple :
T = (100, 200, 500, 100, 100)
print(T.index(500))
print(T.count(100))
Résultat :
2
3

Les fonctions marchent aussi : elles ne modifient rien.
Exemple :
T = (100, 200, 500)
print(len(T), sum(T), max(T), min(T))
Résultat :
3 800 500 100

sorted() renvoie toujours une LISTE ; pour obtenir un tuple trié, on reconvertit.
Exemple :
T = (3, 1, 2)
print(sorted(T))
print(tuple(sorted(T)))
print(T[::-1])
print(T)
Résultat :
[1, 2, 3]
(1, 2, 3)
(2, 1, 3)
(3, 1, 2)

Ce qui n'existe PAS sur un tuple : append, insert, remove, pop, sort, reverse, clear, copy."""),

        ("texte", "6. Parcourir un tuple et tuples 2D", """1. Parcourir
Exemple :
T = ("Awa", "Samba", "Moussa")
for nom in T:
    print(nom)
for i, nom in enumerate(T):
    print(i, nom)
Résultat :
Awa
Samba
Moussa
0 Awa
1 Samba
2 Moussa

2. Saisir un tuple au clavier : on remplit d'abord une liste, puis on la convertit
elements = []
n = int(input("Combien d'éléments ? "))
for i in range(n):
    elements.append(input(f"Élément {i + 1} : "))
T = tuple(elements)

3. Tuple imbriqué / tuple 2D
Exemple :
matrice = ((1, 2, 3), (4, 5, 6), (7, 8, 9))
print(matrice[1])
print(matrice[1][2])
for ligne in matrice:
    for element in ligne:
        print(element, end=" ")
    print()
Résultat :
(4, 5, 6)
6
1 2 3
4 5 6
7 8 9"""),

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
• On peut ajouter ou supprimer des éléments, mais les éléments eux-mêmes doivent être immuables (nombres, chaînes, tuples…).

Exemple :
E = {3, 1, 2, 2, 3}
print(len(E))
print(sorted(E))
print(type(E))
Résultat :
3
[1, 2, 3]
<class 'set'>

Les doublons ont disparu. Dans ce cours, on affiche souvent sorted(E) : l'ordre d'affichage d'un ensemble n'est pas garanti."""),

        ("texte", "2. Création d'un ensemble", """Méthode 1 : avec des accolades
Exemple :
E1 = {1, 2, 3}
print(sorted(E1))
Résultat :
[1, 2, 3]

Méthode 2 : avec la fonction set()
Attention : {} crée un DICTIONNAIRE vide. Pour un ensemble vide, on écrit set().
Exemple :
vide = set()
pas_un_set = {}
print(type(vide), type(pas_un_set))
print(sorted(set([10, 2, 30, 10])))
print(sorted(set("pomme")))
Résultat :
<class 'set'> <class 'dict'>
[2, 10, 30]
['e', 'm', 'o', 'p']

Méthode 3 : avec set() et range()
Exemple :
print(sorted(set(range(5, 10))))
Résultat :
[5, 6, 7, 8, 9]"""),

        ("texte", "3. Accès aux éléments d'un ensemble", """Un ensemble n'a pas d'indice : E[0] provoque une erreur TypeError.
On accède aux éléments de deux façons.

1. Vérifier la présence d'un élément avec in et not in
Exemple :
E = {10, 20, 30}
print(20 in E)
print(50 not in E)
Résultat :
True
True

2. Parcourir l'ensemble avec une boucle for
Exemple :
E = {30, 10, 20}
for element in sorted(E):
    print(element)
Résultat :
10
20
30"""),

        ("texte", "4. Fonctions et méthodes des ensembles", """1. Ajouter : add() et update()
Exemple :
E = {1, 2}
E.add(3)
E.add(2)
E.update([4, 5], (6,))
print(sorted(E))
Résultat :
[1, 2, 3, 4, 5, 6]

add(2) n'a rien changé : 2 était déjà dans l'ensemble.

2. Supprimer : remove(), discard(), pop(), clear()
• remove(x) provoque une erreur si x n'existe pas ; discard(x) non.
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

pop() supprime et renvoie un élément quelconque : on ne choisit pas lequel.

3. Fonctions : len(), sum(), max(), min()
Exemple :
E = {10, 20, 30, 40, 50}
print(len(E), sum(E), max(E), min(E))
Résultat :
5 150 50 10

4. Copier : copy() · Ensemble non modifiable : frozenset()
Exemple :
E = {1, 2}
F = frozenset(E)
C = E.copy()
E.add(3)
print(sorted(C), sorted(F))
Résultat :
[1, 2] [1, 2]

Un frozenset n'a ni add(), ni remove() : on ne peut plus le modifier."""),

        ("texte", "5. Opérations d'ensembles", """Ce sont les opérations des mathématiques.

1. Union (| ou union) : tous les éléments des deux ensembles
2. Intersection (& ou intersection) : les éléments communs
3. Différence (- ou difference) : les éléments du premier qui ne sont pas dans le second
4. Différence symétrique (^ ou symmetric_difference) : les éléments qui sont dans un seul des deux

Exemple :
E1 = {1, 2, 3, 4}
E2 = {3, 4, 5}
print(sorted(E1 | E2))
print(sorted(E1 & E2))
print(sorted(E1 - E2))
print(sorted(E1 ^ E2))
print(sorted(E1.union(E2)))
Résultat :
[1, 2, 3, 4, 5]
[3, 4]
[1, 2]
[1, 2, 5]
[1, 2, 3, 4, 5]

Les versions |=, &=, -=, ^= modifient le premier ensemble directement.
Exemple :
E = {1, 2, 3}
E |= {9}
print(sorted(E))
Résultat :
[1, 2, 3, 9]

5. Sous-ensemble, sur-ensemble, égalité, disjonction
Exemple :
A = {1, 2}
B = {1, 2, 3}
print(A <= B, A.issubset(B))
print(A < B)
print(B >= A, B.issuperset(A))
print(A == {2, 1})
print(A.isdisjoint({7, 8}))
Résultat :
True True
True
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
• Chaque clé est unique ; les valeurs peuvent se répéter et être de n'importe quel type.
• Il est modifiable, et l'ordre d'insertion est conservé.

Exemple :
personne = {"nom": "Samba", "age": 24, "pays": "Canada"}
print(personne)
print(type(personne))
Résultat :
{'nom': 'Samba', 'age': 24, 'pays': 'Canada'}
<class 'dict'>

Si une clé est écrite deux fois, la dernière valeur l'emporte.
Exemple :
d = {"a": 1, "a": 2}
print(d)
Résultat :
{'a': 2}"""),

        ("texte", "2. Création d'un dictionnaire", """Méthode 1 : avec des accolades
Exemple :
d1 = {}
d2 = {"pomme": 150, "banane": 202}
print(d1, d2)
Résultat :
{} {'pomme': 150, 'banane': 202}

Méthode 2 : avec la fonction dict()
Exemple :
print(dict(nom="Samba", age=24))
print(dict([("nom", "Samba"), ("age", 24)]))
Résultat :
{'nom': 'Samba', 'age': 24}
{'nom': 'Samba', 'age': 24}

Méthode 3 : avec dict() et zip(), à partir de deux listes
Exemple :
cles = ["nom", "age"]
valeurs = ["Samba", 24]
print(dict(zip(cles, valeurs)))
Résultat :
{'nom': 'Samba', 'age': 24}

Méthode 4 : avec fromkeys(), toutes les clés avec la même valeur
Exemple :
print(dict.fromkeys(["a", "b", "c"], 0))
Résultat :
{'a': 0, 'b': 0, 'c': 0}"""),

        ("texte", "3. Accès aux éléments d'un dictionnaire", """1. Accéder à une valeur par sa clé
nom_dict[clé] provoque une erreur KeyError si la clé n'existe pas ; get() renvoie une valeur par défaut à la place.
Exemple :
personne = {"nom": "Samba", "age": 24}
print(personne["nom"])
print(personne.get("age"))
print(personne.get("ville", "inconnue"))
Résultat :
Samba
24
inconnue

2. Toutes les clés, toutes les valeurs, toutes les paires
Exemple :
personne = {"nom": "Samba", "age": 24}
print(list(personne.keys()))
print(list(personne.values()))
print(list(personne.items()))
Résultat :
['nom', 'age']
['Samba', 24]
[('nom', 'Samba'), ('age', 24)]

3. Modifier ou ajouter
Si la clé existe, sa valeur est remplacée ; sinon, la paire est ajoutée.
Exemple :
personne = {"nom": "Samba", "age": 24}
personne["age"] = 25
personne["ville"] = "Laval"
print(personne)
Résultat :
{'nom': 'Samba', 'age': 25, 'ville': 'Laval'}"""),

        ("texte", "4. Méthodes pour ajouter et supprimer", """1. update() : ajoute ou remplace plusieurs paires
Exemple :
d = {"nom": "Samba", "age": 24}
d.update({"age": 30, "ville": "Laval"})
print(d)
Résultat :
{'nom': 'Samba', 'age': 30, 'ville': 'Laval'}

2. setdefault() : renvoie la valeur de la clé ; si la clé n'existe pas, l'ajoute avec la valeur donnée (None par défaut)
Exemple :
D = {"langage": "python"}
print(D.setdefault("langage", "java"))
print(D.setdefault("version", "3.12"))
print(D)
Résultat :
python
3.12
{'langage': 'python', 'version': '3.12'}

3. pop() : supprime une clé et renvoie sa valeur (avec un message par défaut si elle n'existe pas)
Exemple :
d = {"nom": "Samba", "age": 24}
print(d.pop("age"))
print(d.pop("ville", "absente"))
print(d)
Résultat :
24
absente
{'nom': 'Samba'}

4. popitem() : supprime la DERNIÈRE paire ajoutée et la renvoie sous forme de tuple
Exemple :
d = {"a": 1, "b": 2, "c": 3}
print(d.popitem())
print(d)
Résultat :
('c', 3)
{'a': 1, 'b': 2}

5. clear() vide le dictionnaire · del supprime la paire d'une clé
Exemple :
d = {"a": 1, "b": 2}
del d["a"]
print(d)
d.clear()
print(d)
Résultat :
{'b': 2}
{}"""),

        ("texte", "5. Opérations : compter, trier, copier", """1. Compter : len()
Exemple :
notes = {"Awa": 15, "Samba": 12, "Moussa": 18}
print(len(notes))
Résultat :
3

2. Trier : sorted() renvoie une liste triée
Exemple :
notes = {"Awa": 15, "Samba": 12, "Moussa": 18}
print(sorted(notes))
print(sorted(notes.values()))
print(sorted(notes.items(), key=lambda paire: paire[1], reverse=True))
Résultat :
['Awa', 'Moussa', 'Samba']
[12, 15, 18]
[('Moussa', 18), ('Awa', 15), ('Samba', 12)]

3. Appartenance : in teste les CLÉS
Exemple :
notes = {"Awa": 15}
print("Awa" in notes)
print(15 in notes)
print(15 in notes.values())
Résultat :
True
False
True

4. Copier : copy()
Exemple :
d = {"a": 1}
copie = d.copy()
d["b"] = 2
print(copie)
Résultat :
{'a': 1}"""),

        ("texte", "6. Parcourir un dictionnaire", """1. Parcourir les clés
Exemple :
notes = {"Awa": 15, "Samba": 12}
for nom in notes:
    print(nom)
Résultat :
Awa
Samba

2. Parcourir les valeurs
Exemple :
notes = {"Awa": 15, "Samba": 12}
for note in notes.values():
    print(note)
Résultat :
15
12

3. Parcourir les clés et les valeurs
Exemple :
notes = {"Awa": 15, "Samba": 12}
for nom, note in notes.items():
    print(nom, ":", note)
Résultat :
Awa : 15
Samba : 12"""),

        ("texte", "7. Les dictionnaires imbriqués (2D)", """Définition
Un dictionnaire imbriqué contient d'autres dictionnaires. Chaque sous-dictionnaire, repéré par une clé, joue le rôle d'une « ligne ».

Création
Exemple :
boutique = {
    "P001": {"nom": "T-shirt", "prix": 5000, "stock": 20},
    "P002": {"nom": "Jean", "prix": 12000, "stock": 10},
}
print(len(boutique))
Résultat :
2

Accès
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

Ajouter, modifier, supprimer
Exemple :
boutique = {"P001": {"nom": "T-shirt", "stock": 20}}
boutique["P002"] = {"nom": "Basket", "stock": 5}
boutique["P001"]["stock"] = 18
del boutique["P002"]
print(boutique)
Résultat :
{'P001': {'nom': 'T-shirt', 'stock': 18}}

Parcourir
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
