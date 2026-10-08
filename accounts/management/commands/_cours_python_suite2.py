"""Suite du cours complet de Python : listes, matrices, tuples, ensembles et dictionnaires (même format que _cours_python_suite)."""

MODULES = []

# ---------------------------------------------------------------- listes
MODULES.append({
    "titre": "Les listes",
    "lecons": [
        ("texte", "Qu'est-ce qu'une liste ?", """Une liste est une structure de données qui regroupe plusieurs éléments dans une seule variable.
• Les éléments sont placés entre crochets [ ] et séparés par des virgules.
• Sa taille n'est pas fixe : on peut ajouter ou supprimer des éléments à tout moment.
• Les éléments peuvent être de types différents.
• Une liste peut contenir des valeurs identiques.

fruits = ["pomme", "banane", "ananas", 1, 2, 3.14, 6.5, True]

Trois façons de créer une liste :
1. Avec des crochets
liste_1 = []                       # liste vide
liste_2 = [1, 2, 3]
2. Avec la fonction list()
liste_3 = list((10, 2, 30, 17))
list("pomme")                      # ['p', 'o', 'm', 'm', 'e'] : chaque caractère devient un élément
3. Avec list() et range()
L = list(range(5, 16))             # [5, 6, 7, …, 15]"""),

        ("texte", "Accès, index et modification", """Afficher toute la liste : print(nom_liste)
Afficher un élément : print(nom_liste[indice])
Modifier un élément : nom_liste[indice] = valeur

Les indices commencent à 0. On peut aussi compter à partir de la fin avec des indices négatifs :

L = ["pomme", 5, "banane", True, 3.14, 2]
indices positifs :   0     1     2      3     4    5
indices négatifs :  -6    -5    -4     -3    -2   -1

print(L[2])     # banane
print(L[-4])    # banane aussi
L[1] = 10       # remplace 5 par 10"""),

        ("texte", "Le découpage (slicing)", """Le découpage récupère une partie de la liste.

Syntaxe : nom_liste[début : fin : pas]
• début : inclus, 0 par défaut ;
• fin : EXCLUE, la taille de la liste par défaut ;
• pas : 1 par défaut.

L = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
L[:]        # toute la liste
L[5:]       # [5, 6, 7, 8, 9]
L[:4]       # [0, 1, 2, 3]
L[2:6]      # [2, 3, 4, 5]
L[::2]      # [0, 2, 4, 6, 8]

Avec un pas négatif, on parcourt de droite à gauche :
L[::-1]     # [9, 8, 7, …, 0] : la liste à l'envers
L[5::-1]    # [5, 4, 3, 2, 1, 0]"""),

        ("texte", "Opérations sur les listes", """Opérations arithmétiques (elles créent une nouvelle liste)
[1, 2] + [3, 4]   → [1, 2, 3, 4]   (concaténation)
[1, 2] * 2        → [1, 2, 1, 2]   (répétition)
Les listes ne supportent pas -, / ni %.

Comparaisons
[1, 2] == [1, 2] → True : même longueur, mêmes éléments, même ordre
[1, 2] == [2, 1] → False
[1, 2] < [1, 5]  → True : Python compare élément par élément ; au premier élément différent, 2 < 5

Appartenance
2 in [1, 2, 3]       → True
5 not in [1, 2, 3]   → True

Affecter les éléments à des variables
L = ["samba", 24, 1.80]
nom = L[0]                     # par indice
nom, age, taille = L           # affectation multiple : autant de variables que d'éléments
debut = L[0:2]                 # par découpage"""),

        ("texte", "Fonction ou méthode ?", """Une fonction est indépendante : elle n'appartient à aucun objet.
Syntaxe : nom_fonction(arguments)          ex. len(L), sum(L), sorted(L)

Une méthode est attachée à un objet d'un type précis (liste, chaîne, dictionnaire…).
Syntaxe : objet.nom_methode(arguments)     ex. L.append(5), L.sort()

Qui modifie l'objet ?
• Les fonctions ne modifient jamais l'objet : elles renvoient une nouvelle valeur.
• Sur un objet modifiable (list, dict, set), certaines méthodes le modifient directement (append, sort…).
• Sur un objet non modifiable (str, tuple, int, float), aucune méthode ne peut le modifier : elles renvoient toujours une nouvelle valeur."""),

        ("texte", "Ajouter et supprimer des éléments", """Ajouter
• L.append(x) : ajoute x à la fin, toujours comme UN seul élément (même si x est une liste).
• L.insert(i, x) : insère x à la position i sans rien remplacer.
  nombres = [1, 2, 4, 5] ; nombres.insert(2, 3) donne [1, 2, 3, 4, 5]
• L.extend(sequence) : ajoute un par un les éléments d'une autre séquence.
  L = [1, 2] ; L.extend([3, 4]) donne [1, 2, 3, 4]

Supprimer
• L.remove(x) : supprime la PREMIÈRE occurrence de la valeur x (erreur si x n'existe pas).
  nombres = [1, 2, 3, 2, 4] ; nombres.remove(2) donne [1, 3, 2, 4]
• L.pop(i) : supprime l'élément d'indice i et le renvoie ; sans indice, supprime le dernier.
• L.clear() : vide toute la liste.
• del L[i] ou del L[début:fin] : instruction (ni fonction, ni méthode) qui supprime un élément ou une plage."""),

        ("texte", "Compter, trier et chercher", """Fonctions
len(L) : nombre d'éléments          len([100, 200, 500]) → 3
sum(L) : somme                      sum([100, 200, 500]) → 800
max(L) / min(L) : plus grande / plus petite valeur
sorted(L) : renvoie une NOUVELLE liste triée, sans modifier L

Méthodes (elles modifient la liste)
L.reverse() : inverse l'ordre              [1, 2, 3] devient [3, 2, 1]
L.sort() : trie la liste elle-même

Les paramètres de sort() et sorted() :
• key : la règle de tri. key=abs (ignore le signe), key=str.lower (ignore les majuscules), key=len (trie par longueur)
• reverse : False par défaut (du plus petit au plus grand) ; reverse=True pour l'ordre inverse

Rechercher
L.index(x) : indice de la première occurrence de x
L.count(x) : nombre d'occurrences de x     [100, 200, 100].count(100) → 2
x in L / x not in L : vérifier la présence"""),

        ("texte", "Copier, parcourir et saisir une liste", """Copier une liste (pour obtenir une liste indépendante)
copie = L.copy()
copie = list(L)
copie = L[:]
Attention : copie = L ne copie pas, les deux noms désignent la MÊME liste. Pour une liste imbriquée, utilisez copy.deepcopy().

Parcourir
for element in L:                        # les valeurs
    print(element)
for i in range(len(L)):                  # les indices
    print(i, L[i])
for i, element in enumerate(L):          # indice et valeur ensemble
    print(i, element)
for a, b in zip(liste1, liste2):         # deux listes en parallèle
    print(a, b)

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
    ],
})

# ---------------------------------------------------------------- listes imbriquées / 2D
MODULES.append({
    "titre": "Les listes imbriquées et les matrices",
    "lecons": [
        ("texte", "Les listes imbriquées", """Une liste imbriquée est une liste qui contient d'autres listes : un élément de la liste principale est lui-même une liste.

L = ["pomme", ["orange", 300, False], 5, True, [["fraise", 200], 3.14]]

Accès
L[0]          → "pomme"
L[1]          → ["orange", 300, False]  (une sous-liste)
L[1][0]       → "orange"
L[4][0][0]    → "fraise"   (trois niveaux)

Les indices négatifs et le découpage marchent à chaque niveau :
L[-1]         → [["fraise", 200], 3.14]
L[1][-1]      → False
L[1][0:2]     → ["orange", 300]

Modifier : L[1][1] = 400"""),

        ("texte", "Les matrices (listes 2D)", """Une liste à deux dimensions est une liste principale qui contient plusieurs sous-listes de même taille. Chaque sous-liste est une ligne, et chaque position dans la ligne est une colonne.

matrice = [[1, 2, 3],
           [4, 5, 6],
           [7, 8, 9]]

matrice[0]       → [1, 2, 3]  (la ligne 0)
matrice[1][2]    → 6          (ligne 1, colonne 2)
matrice[2][0] = 70            (modifier un élément)

Méthodes sur les lignes
matrice.append([10, 11, 12])     ajouter une ligne
matrice.insert(1, [0, 0, 0])     insérer une ligne
matrice.pop(0)                   supprimer une ligne
Méthodes dans une ligne
matrice[0].append(5) · matrice[1].pop() · matrice[0].sort()

Fonctions utiles
len(matrice)                          nombre de lignes
len(matrice[0])                       nombre de colonnes
sum(sum(ligne) for ligne in matrice)  somme de tous les éléments
max(max(ligne) for ligne in matrice)  plus grande valeur

Piège : 2 in matrice donne False, car on teste les lignes. Pour chercher un élément : any(2 in ligne for ligne in matrice)."""),

        ("texte", "Parcourir et saisir une matrice", """On distingue deux niveaux : les lignes (les sous-listes) et les éléments dans chaque ligne.

Afficher les lignes
for ligne in matrice:
    print(ligne)

Afficher chaque élément
for ligne in matrice:
    for element in ligne:
        print(element, end=" ")
    print()

Avec les indices
for i in range(len(matrice)):
    for j in range(len(matrice[0])):
        print(matrice[i][j], end=" ")
    print()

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
        ("texte", "Qu'est-ce qu'un tuple ?", """Un tuple regroupe plusieurs éléments dans une seule variable, comme une liste, mais :
• ses éléments sont placés entre parenthèses ( ) ;
• il est IMMUABLE : après sa création, on ne peut ni modifier, ni ajouter, ni supprimer d'éléments ;
• il peut contenir des types différents et des valeurs identiques.

fruits = ("pomme", "banane", "ananas", 1, 2, 3.14, True)

Créer un tuple
t1 = ()                         # tuple vide
t2 = (1, 2, 3)
t3 = tuple([10, 2, 30])         # avec la fonction tuple()
t4 = tuple(range(5, 16))        # (5, 6, …, 15)
t5 = (5,)                       # un seul élément : la virgule est obligatoire, (5) n'est qu'un nombre"""),

        ("texte", "Accès, découpage et opérations", """L'accès fonctionne comme pour les listes :
T = ("pomme", 5, "banane", True, 3.14, 2)
T[2]      → "banane"
T[-4]     → "banane"
T[1:3]    → (5, "banane")
T[::-1]   → le tuple à l'envers

Mais on ne peut PAS modifier un élément :
T[0] = "kiwi"    # TypeError : un tuple ne supporte pas l'affectation
Pour « modifier », on crée un nouveau tuple, ou on passe par une liste : L = list(T), on modifie L, puis T = tuple(L).

Opérations (elles créent un nouveau tuple)
(1, 2) + (3, 4) → (1, 2, 3, 4)
(1, 2) * 2      → (1, 2, 1, 2)
Comparaisons ==, !=, <, > : comme pour les listes, élément par élément
2 in (1, 2, 3) → True

Affectation multiple (très utilisée avec les tuples)
nom, age, taille = ("samba", 24, 1.80)"""),

        ("texte", "Fonctions et méthodes des tuples", """Comme un tuple est immuable, il a très peu de méthodes : seulement index() et count().

T.index(x) : indice de la première occurrence de x
T.count(x) : nombre d'occurrences de x
(100, 200, 500, 100, 100).count(100) → 3

Les fonctions marchent aussi (elles ne modifient rien) :
len(T), sum(T), max(T), min(T)
sorted(T) : renvoie une LISTE triée (le tuple reste inchangé)

Ce qui n'existe PAS sur un tuple : append, insert, remove, pop, sort, reverse, clear, copy.
Pour obtenir un tuple trié : tuple(sorted(T)). À l'envers : T[::-1].

Copier un tuple est rarement utile puisqu'il ne peut pas changer : copie = T suffit."""),

        ("texte", "Parcourir, saisir et tuples 2D", """Parcourir
for element in T:
    print(element)
for i in range(len(T)):
    print(i, T[i])
for i, element in enumerate(T):
    print(i, element)
for a, b in zip(T1, T2):
    print(a, b)

Saisir un tuple au clavier : on remplit d'abord une liste, puis on la convertit
elements = []
n = int(input("Combien d'éléments ? "))
for i in range(n):
    elements.append(input(f"Élément {i + 1} : "))
T = tuple(elements)

Tuple imbriqué / tuple 2D
matrice = ((1, 2, 3), (4, 5, 6), (7, 8, 9))
matrice[1][2]  → 6
for ligne in matrice:
    for element in ligne:
        print(element, end=" ")
    print()"""),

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
        ("texte", "Qu'est-ce qu'un ensemble ?", """Un ensemble (set) regroupe plusieurs éléments UNIQUES dans une seule variable.
• Les éléments sont placés entre accolades { } et séparés par des virgules.
• Les doublons sont automatiquement ignorés.
• Un ensemble n'a pas d'ordre ni d'indice : E[0] provoque une erreur.
• On peut ajouter ou supprimer des éléments, mais les éléments eux-mêmes doivent être immuables (nombres, chaînes, tuples…).

E = {1, 2, 2, 3}       # donne {1, 2, 3}

Créer un ensemble
E1 = {1, 2, 3}
E2 = set()                    # ensemble vide : attention, {} crée un DICTIONNAIRE vide
E3 = set([10, 2, 30, 10])     # {10, 2, 30}
E4 = set("pomme")             # {'p', 'o', 'm', 'e'} : chaque caractère unique
E5 = set(range(5, 16))

Afficher : print(E), ou une boucle for element in E (l'ordre n'est pas garanti)."""),

        ("texte", "Ajouter, supprimer et autres fonctions", """Ajouter
E.add(x) : ajoute un élément
E.update(autre) : ajoute tous les éléments d'un autre ensemble, d'une liste ou d'un tuple

Supprimer
E.remove(x) : supprime x ; ERREUR si x n'existe pas
E.discard(x) : supprime x ; pas d'erreur si x n'existe pas
E.pop() : supprime et renvoie un élément quelconque (on ne choisit pas lequel)
E.clear() : vide l'ensemble

Fonctions
E = {10, 20, 30, 40, 50}
len(E) → 5 · sum(E) → 150 · max(E) → 50 · min(E) → 10
x in E / x not in E

Copier : copie = E.copy()
Ensemble non modifiable : F = frozenset(E). On ne peut plus rien y ajouter ni supprimer."""),

        ("texte", "Les opérations d'ensembles", """E1 = {1, 2, 3, 4}   E2 = {3, 4, 5}

Union : tous les éléments des deux ensembles
E1 | E2  ou  E1.union(E2)                         → {1, 2, 3, 4, 5}

Intersection : les éléments communs
E1 & E2  ou  E1.intersection(E2)                  → {3, 4}

Différence : les éléments de E1 qui ne sont pas dans E2
E1 - E2  ou  E1.difference(E2)                    → {1, 2}

Différence symétrique : les éléments qui sont dans un seul des deux
E1 ^ E2  ou  E1.symmetric_difference(E2)          → {1, 2, 5}

Versions qui modifient E1 directement : |=, &=, -=, ^=
(ou update, intersection_update, difference_update, symmetric_difference_update)

Comparaisons
E1 <= E2 ou E1.issubset(E2) : E1 est un sous-ensemble de E2
E1 < E2 : sous-ensemble propre (E2 a au moins un élément en plus)
E1 >= E2 ou E1.issuperset(E2) : E1 est un sur-ensemble de E2
E1 == E2 : mêmes éléments
E1.isdisjoint(E2) : True si aucun élément commun"""),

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
        ("texte", "Qu'est-ce qu'un dictionnaire ?", """Un dictionnaire stocke des informations sous forme de paires clé : valeur.
• Les éléments sont placés entre accolades { }, chaque clé est associée à une valeur.
• Chaque clé est unique ; les valeurs peuvent se répéter et être de n'importe quel type.
• Il est modifiable, et l'ordre d'insertion est conservé.

personne = {"nom": "Samba", "age": 24, "pays": "Canada"}

Créer un dictionnaire
d1 = {}                                          # vide
d2 = dict(nom="Samba", age=24)                   # avec dict()
d3 = dict([("nom", "Samba"), ("age", 24)])       # à partir de paires
d4 = dict(zip(["nom", "age"], ["Samba", 24]))    # à partir de deux listes
d5 = dict.fromkeys(["a", "b", "c"], 0)           # {"a": 0, "b": 0, "c": 0}"""),

        ("texte", "Accéder et modifier", """Afficher tout : print(personne)

Accéder à une valeur par sa clé
personne["nom"]                  → "Samba" (erreur KeyError si la clé n'existe pas)
personne.get("ville", "inconnue") → "inconnue" : get renvoie une valeur par défaut au lieu d'une erreur

Toutes les clés, valeurs ou paires
personne.keys()     → les clés
personne.values()   → les valeurs
personne.items()    → les paires (clé, valeur)

Modifier ou ajouter
personne["age"] = 25          # la clé existe : la valeur est remplacée
personne["ville"] = "Laval"   # la clé n'existe pas : elle est ajoutée"""),

        ("texte", "Ajouter et supprimer", """Ajouter ou mettre à jour
d.update({"age": 30, "ville": "Laval"})  : ajoute ou remplace plusieurs paires
d.update(autre_dictionnaire)
d.setdefault("langage", "python")        : renvoie la valeur de la clé ; si elle n'existe pas, l'ajoute avec cette valeur
  D = {"langage": "python"}
  D.setdefault("langage", "java")        → "python" (la clé existait, rien ne change)
  D.setdefault("version")                → ajoute "version": None

Supprimer
d.pop("age")                       : supprime la clé et renvoie sa valeur
d.pop("age", "absent")             : renvoie "absent" au lieu d'une erreur si la clé n'existe pas
d.popitem()                        : supprime la DERNIÈRE paire ajoutée et la renvoie sous forme de tuple
d.clear()                          : vide le dictionnaire
del d["age"]                       : supprime la paire de cette clé"""),

        ("texte", "Trier, copier et parcourir", """Fonctions
len(d)                    : nombre de paires
sorted(d)                 : liste des clés triées
sorted(d.values())        : liste des valeurs triées
sorted(d.items(), key=lambda paire: paire[1])   : paires triées par valeur
Ajoutez reverse=True pour l'ordre décroissant.

Copier : copie = d.copy()

Parcourir
for cle in d:                       # les clés
    print(cle)
for valeur in d.values():           # les valeurs
    print(valeur)
for cle, valeur in d.items():       # les deux
    print(cle, ":", valeur)"""),

        ("texte", "Les dictionnaires imbriqués (2D)", """Un dictionnaire imbriqué contient d'autres dictionnaires. Chaque sous-dictionnaire, repéré par une clé, joue le rôle d'une « ligne ».

boutique = {
    "P001": {"nom": "T-shirt", "prix": 5000, "stock": 20},
    "P002": {"nom": "Jean", "prix": 12000, "stock": 10},
}

Accès
boutique["P001"]              → {"nom": "T-shirt", "prix": 5000, "stock": 20}
boutique["P001"]["prix"]      → 5000
boutique["P001"].keys()       → les sous-clés

Ajouter et modifier
boutique["P003"] = {"nom": "Basket", "prix": 25000, "stock": 5}   # nouvelle ligne
boutique["P001"]["stock"] = 18                                    # modifier une information
del boutique["P002"]                                              # supprimer une ligne

Parcourir
for code, produit in boutique.items():
    print(code)
    for cle, valeur in produit.items():
        print("  ", cle, ":", valeur)"""),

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
    ],
    "devoir": ("Devoir final : le suivi des commandes", """Vous suivez les commandes passées par différents clients. Chaque client a commandé des produits, avec une quantité et un prix unitaire.

1. Créez un dictionnaire imbriqué commandes : pour chaque client (la clé), un dictionnaire de produits ; pour chaque produit, la quantité et le prix unitaire.
2. Écrivez une fonction total_client(commandes, client) qui renvoie le montant total d'un client.
3. Parcourez le dictionnaire pour afficher, pour chaque client, son nom et son total.
4. Affichez le client qui a dépensé le plus.

Envoyez votre code complet, avec un commentaire # pour expliquer chaque partie."""),
})
