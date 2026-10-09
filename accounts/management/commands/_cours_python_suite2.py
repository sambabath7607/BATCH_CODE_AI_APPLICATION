"""Suite du cours complet de Python : listes, listes imbriquées, tuples, ensembles, dictionnaires.
Texte repris du PDF « cours_python_2026 », pages 202 à 640 ; seules les erreurs techniques et quelques fautes
de frappe évidentes sont corrigées. Blocs : ```python (exemple exécuté par les tests), ```code (extrait non
exécuté), ```syntaxe, ```tableau.
"""

MODULES = []

TRI_NOMBRES = """```tableau
Objectif du tri                      Paramètre key                      Explication
Valeur normale                       key = None                         Tri classique
Valeur absolue                       key = abs                          Ignore les signes (-)
Opposé                               key = lambda x: -x                 Inverse le sens du tri
Distance par rapport à 0             key = abs                          Même que valeur absolue
Distance par rapport à un nombre N   key = lambda x: abs(x - N)         Tri selon la proximité
Partie entière                       key = int                          Ignore les décimales
Partie décimale                      key = lambda x: x - int(x)         Trie selon les décimales
Carré du nombre                      key = lambda x: x**2               Trie selon la puissance
Racine carrée                        key = lambda x: x**0.5             Trie selon la racine
Reste de division (modulo)           key = lambda x: x % n              Trie selon le reste
Parité (pair / impair)               key = lambda x: x % 2              Pairs avant impairs
Négatif → Positif                    key = lambda x: x < 0              Positifs d'abord
Positif → Négatif                    key = lambda x: x >= 0             Négatifs d'abord
Plus proche de la moyenne            key = lambda x: abs(x - moyenne)   Distance à la moyenne
Logarithme                           key = math.log                     Trie selon croissance
Sinus                                key = math.sin                     Trie selon valeur trigonométrique
```"""

TRI_TEXTES = """```tableau
Objectif du tri                     Paramètre key                                         Explication
Ordre alphabétique                  key = None                                            Tri normal
Insensible à la casse               key = str.lower                                       Ignore maj/min
Majuscules d'abord                  key = str.islower                                     Trie selon casse
Longueur du mot                     key = len                                             Du plus court au plus long
Dernière lettre                     key = lambda x: x[-1]                                 Trie selon fin du mot
Première lettre                     key = lambda x: x[0]                                  Trie selon début
Ordre inverse alphabétique          key = lambda x: x[::-1]                               Inverse le mot
Nombre de lettres                   key = len                                             Même que longueur
Nombre de voyelles                  key = lambda x: sum(c in "aeiou" for c in x.lower())  Trie selon voyelles
Nombre de consonnes                 key = lambda x: sum(c not in "aeiou" for c in x.lower())  Trie selon consonnes
Mot le plus proche d'un mot donné   key = lambda x: abs(len(x) - len("mot"))              Distance de taille
Mot commençant par voyelle          key = lambda x: x[0].lower() in "aeiou"               Voyelles d'abord
Mot finissant par voyelle           key = lambda x: x[-1].lower() in "aeiou"              Selon terminaison
Nombre de majuscules                key = lambda x: sum(c.isupper() for c in x)           Trie selon MAJ
Nombre de minuscules                key = lambda x: sum(c.islower() for c in x)           Trie selon min
Nombre de chiffres                  key = lambda x: sum(c.isdigit() for c in x)           Trie selon chiffres
Ordre Unicode                       key = ord                                             Selon code ASCII
```"""

REVERSE = """Le paramètre reverse
Le paramètre reverse indique simplement dans quel sens la liste doit être triée. Par défaut, Python trie du plus petit au plus grand, mais reverse permet d'inverser cet ordre, du plus grand au plus petit.
Rôle du paramètre reverse : reverse est un paramètre booléen (il accepte True ou False) :
• reverse=False → tri croissant (ordre normal)
• reverse=True → tri décroissant (ordre inversé)
C'est tout : il ne change pas le critère de tri, seulement le sens."""

DECOUPAGE = """Les différentes syntaxes du découpage

Pas positif — sens gauche → droite
Syntaxe 1 : pas positif sans indice, ou avec tous les indices (début, fin et pas)
```syntaxe
{n}[ indice_début : indice_fin : pas ]
{n}[ : : ]
{n}[ : ]
```
indice_début par défaut = 0 · indice_fin par défaut = taille · pas par défaut = 1

Syntaxe 2 : indice_début précisé
```syntaxe
{n}[ indice_début : ]   ou   {n}[ indice_début : : ]
```
Syntaxe 3 : indice_fin précisé (l'indice de début, 0 par défaut, est inclus ; l'indice de fin est exclu)
```syntaxe
{n}[ : indice_fin ]   ou   {n}[ : indice_fin : ]
```
Syntaxe 4 : indice_début et indice_fin précisés (l'indice de fin est exclu)
```syntaxe
{n}[ indice_début : indice_fin ]   ou   {n}[ indice_début : indice_fin : ]
```

Pas négatif — sens droite → gauche
Syntaxe 1 : pas négatif sans indice, ou avec tous les indices
```syntaxe
{n}[ indice_début : indice_fin : - pas ]
{n}[ : : - pas ]
```
indice_début par défaut = dernier élément (inclus) · indice_fin par défaut = avant le début, -len - 1 (exclu)
Syntaxe 2 : indice_début précisé
```syntaxe
{n}[ indice_début : : - pas ]
```
Syntaxe 3 : indice_fin précisé (l'indice de fin est exclu)
```syntaxe
{n}[ : indice_fin : - pas ]
```"""

# ---------------------------------------------------------------- listes (p. 202 à 298)
MODULES.append({
    "titre": "Les listes",
    "lecons": [
        ("texte", "C'est quoi une liste ?", """Une liste en Python est une structure de données qui regroupe plusieurs éléments dans une seule variable. Les éléments sont placés entre crochets [ ] et séparés par des virgules ,. Sa taille n'est pas fixe, on peut ajouter ou supprimer des éléments à tout moment. Les éléments peuvent être de différents types et il est possible d'avoir des valeurs identiques dans une même liste. Chaque élément est repéré par un indice qui commence à 0, et le dernier élément a pour indice le nombre d'éléments moins un (n-1).

La visualisation qu'on a vue pour l'explication se traduit en programmation par :
```python
liste = ["pomme", "banane", "ananas", 1, 2, 3.14, 6.5, True]
#           0        1         2      3  4   5     6     7
```"""),

        ("texte", "Création d'une liste", """Création d'une liste en Python

Méthode 1
Syntaxe :
```syntaxe
Nom_liste = [ val1 , val2 , val3 , … , val_n ]
```
Ex :
```python
Liste_1 = []   # une liste vide
Liste_2 = [1, 2, 3]
Liste_3 = ["pomme", "banane", 1 + 3, 5.5, True]
```

Méthode 2 : en utilisant la fonction list()
Syntaxe :
```syntaxe
Nom_liste = list( ( val1 , val2 , val3 , … , val_n ) )
```
Ex :
```python
Liste_1 = list(())   # une liste vide
Liste_2 = list((10, 2, 30, 17))
Liste_3 = list(("pomme", "banane", 1 + 3, 5.5, True))
Liste_4 = list(("pomme"))   # ['p', 'o', 'm', 'm', 'e']
```

Méthode 3 : en utilisant la fonction list() et range()
Syntaxe :
```syntaxe
Nom_liste = list( range(start , end , step) )
```
Ex :
```python
L = list(range(5, 16))
print(L)   # [5, 6, 7, …, 15]
```"""),

        ("texte", "Accès et affichage d'une liste", """Affichage d'une liste : ici on affiche tous les éléments
Syntaxe :
```syntaxe
print( Nom_liste )
```
Pour afficher un élément de la liste
Syntaxe :
```syntaxe
print( Nom_liste[ indice ] )
```
Pour modifier un élément de la liste
Syntaxe :
```syntaxe
Nom_liste[ indice ] = valeur
```

Indexation en Python
```tableau
Indexation positive    0       1        2    3    4      5
                       pomme   banane   5    2    3,14   True
Indexation négative    -6      -5       -4   -3   -2     -1
```
Accéder aux éléments d'une liste par index
Syntaxe :
```syntaxe
Nom_liste[ indice ]       # indexation positive
Nom_liste[ - indice ]     # indexation négative
```
Ex : L est notre liste. Pour afficher la banane, on a deux options :
```python
L = ["pomme", "banane", 5, 2, 3.14, True]
print(L[1])    # option 1, indice positif : banane
print(L[-5])   # option 2, indice négatif : banane
```"""),

        ("texte", "Le découpage (slicing) d'une liste", """Accéder aux éléments par la méthode de découpage ou slicing
Syntaxe :
```syntaxe
Nom_liste[ indice_début : indice_fin : pas ]
```
NB :
• indice_début par défaut = 0
• indice_fin par défaut = taille de la liste (nombre d'éléments)
• pas par défaut = 1

""" + DECOUPAGE.replace("{n}", "Nom_liste") + """

Ex :
```python
Liste = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
print(Liste[5:])          # [5, 6, 7, 8, 9]   (= Liste[5:10:1])
print(Liste[:5])          # [0, 1, 2, 3, 4]   (= Liste[0:5:1])
print(Liste[0:5])         # [0, 1, 2, 3, 4]
print(Liste[5::-1])       # [5, 4, 3, 2, 1, 0]
print(Liste[:5:-1])       # [9, 8, 7, 6]
```"""),

        ("texte", "Opérations sur les listes", """1- Les opérations arithmétiques
```tableau
Opération       Symbole   Exemple             Résultat
Concaténation   +         [1, 2] + [3, 4]     [1, 2, 3, 4]
Répétition      *         [1, 2] * 2          [1, 2, 1, 2]
```
NB : les listes ne supportent pas -, /, %, etc.

2- Les opérations de comparaison
Égalité ==
[1, 2] == [1, 2] est True si :
• les deux listes ont la même longueur
• les éléments sont identiques
• dans le même ordre
Faux si : [1, 2] == [2, 1]   # False (ordre différent ou taille différente)

Différence !=
[1, 2] != [2, 1] est True si les listes sont différentes (différence de valeur, d'ordre ou de taille).

Inférieur <
Python compare élément par élément de gauche à droite. True si, au premier élément différent, l'élément de la première liste est plus petit.
Ex : [1, 2] < [1, 5]   # True, car 1 == 1 → on continue, puis 2 < 5 → donc True

Supérieur >
True si, au premier élément différent, l'élément de la première liste est plus grand.

```tableau
Opération    Symbole   Exemple             Résultat
Égalité      ==        [1, 2] == [1, 2]    True
Différence   !=        [1, 2] != [2, 1]    True
Inférieur    <         [1, 2] < [1, 3]     True
Supérieur    >         [2, 0] > [1, 9]     True
≤            <=        [1, 2] <= [1, 2]    True
≥            >=        [2, 1] >= [1, 9]    True
```

3- Les opérations d'appartenance
```tableau
Opération          Symbole   Exemple              Résultat
Appartient         in        2 in [1, 2, 3]       True
N'appartient pas   not in    5 not in [1, 2, 3]   True
```"""),

        ("texte", "Affecter les éléments d'une liste à des variables", """Comment affecter les éléments d'une liste à des variables

Méthode 1 : affectation par index ou indice
```python
L = ["samba", 24, 1.80]
Nom = L[0]
DateN = L[1]
Taille = L[2]
```

Affectation multiple
Syntaxe :
```syntaxe
variable1, variable2, variable… = Nom_liste
```
Ex :
```python
L = ["samba", 24, 1.80]
Nom, DateN, Taille = L
# Ici : Nom = samba, DateN = 24, Taille = 1.80
```

Affectation par découpage : utilisée pour récupérer une plage
Syntaxe :
```syntaxe
Var = Nom_liste[ start : end : step ]
```"""),

        ("texte", "Fonction et méthode", """1) Qu'est-ce qu'une fonction ?
Une fonction est un outil indépendant, qui n'appartient à aucun objet. Elle est définie en dehors des listes, des chaînes, etc.
Syntaxe :
```syntaxe
Nom_fonction( arg1, arg2, … )
```

2) Qu'est-ce qu'une méthode ?
Une méthode est une fonction attachée à un objet. Elle appartient à un type précis : liste, chaîne, dictionnaire, etc.
Syntaxe :
```syntaxe
objet.Nom_méthode( arg1, arg2, … )
```

Est-ce que les fonctions et les méthodes peuvent modifier l'objet ?
Les fonctions ne modifient jamais l'objet, même s'il est modifiable ou non.
```tableau
Type d'objet   Peut être modifié ?   Les fonctions modifient ?
list           Oui                   Non
dict           Oui                   Non
set            Oui                   Non
int            Non                   Non
float          Non                   Non
str            Non                   Non
tuple          Non                   Non
```
Qu'est-ce qu'une fonction fait exactement ? Une fonction :
• prend des valeurs en entrée
• calcule quelque chose
• retourne une nouvelle valeur
• ne modifie jamais l'objet passé en argument
Même si l'objet est modifiable (comme une liste), la fonction ne le modifie pas. La nouvelle valeur retournée doit toujours être affichée ou affectée à une variable, sinon vous allez perdre le résultat.

Les méthodes ne peuvent pas modifier directement les objets, sauf si on a des objets modifiables comme les listes, les dictionnaires, les ensembles.
```tableau
Type d'objet   Peut être modifié ?   Les méthodes modifient ?
list           Oui                   Oui (ex : append, sort)
dict           Oui                   Oui
set            Oui                   Oui
int            Non                   Non
float          Non                   Non
str            Non                   Non
tuple          Non                   Non
```
Quel est exactement le comportement d'une méthode ?
• Si l'objet est modifiable (list, dict, set…) : certaines méthodes modifient l'objet, d'autres retournent une nouvelle valeur.
• Si l'objet est non modifiable (str, tuple, int…) : aucune méthode ne peut modifier l'objet, elles retournent toujours une nouvelle valeur.
• Si la méthode retourne une valeur : tu dois afficher ou affecter le résultat, sinon tu le perds.
• Si la méthode modifie l'objet : tu n'as pas besoin d'affecter quoi que ce soit.

Méthodes et fonctions des listes en Python
```tableau
Création   Ajout      Suppression   Opérations   Recherche   Duplication
[ ]        append()   remove()      +            index()     copy()
list()     insert()   pop()         *            count()     list()
range()    extend()   clear()       len()        in          [ : ]
                      del           min()        not in
                                    max()
                                    sum()
                                    sorted()
                                    sort()
                                    reverse()
```"""),

        ("texte", "Création et ajout : [ ], list(), append(), insert(), extend()", """Création
La liste vide :
```syntaxe
Nom_liste = [ ]
```
La fonction list :
```syntaxe
Nom_liste = list( ( val1 , val2 , val3 , … , val_n ) )
```
La fonction list avec la fonction range() :
```syntaxe
Nom_liste = list( range(start , stop , step) )
```

Ajout

La méthode append()
Elle permet d'ajouter un élément à la fin de la liste, toujours comme un élément unique, même si cet élément est une séquence (liste, tuple, chaîne, set…).
Syntaxe :
```syntaxe
Nom_liste.append( element )
```

La méthode insert()
Elle permet d'insérer un élément à une position précise dans une liste sans remplacer l'élément existant.
Syntaxe :
```syntaxe
Nom_liste.insert( indice , element )
```
```python
nombres = [1, 2, 4, 5]
nombres.insert(2, 3)
print(nombres)   # résultat = [1, 2, 3, 4, 5]
```

La méthode extend()
La méthode extend() en Python sert à ajouter plusieurs éléments à la fin d'une liste en une seule opération. Elle prend un itérable (liste, tuple, chaîne, set…) et ajoute chacun de ses éléments un par un.
Syntaxe :
```syntaxe
Nom_liste.extend( Séquence )
```"""),

        ("texte", "Suppression : remove(), pop(), clear(), del", """La méthode remove()
La méthode remove() en Python supprime la première occurrence d'une valeur dans une liste. Elle ne supprime pas par indice, mais par valeur, et elle modifie la liste directement.
Syntaxe :
```syntaxe
Nom_liste.remove( element )
```
NB : si l'élément n'existe pas dans la liste, remove() déclenche une erreur ValueError.
Ex : supprimer une valeur existante
```python
nombres = [1, 2, 3, 2, 4]
nombres.remove(2)
print(nombres)
```
Résultat : [1, 3, 2, 4]. Seule la première occurrence de 2 est supprimée.

La méthode pop()
La méthode pop() permet de supprimer un élément d'une liste en fonction de son indice et renvoie cet élément. Si l'indice n'est pas donné, la méthode pop() supprime le dernier élément. C'est la seule méthode de liste qui supprime et retourne la valeur supprimée.
Syntaxe :
```syntaxe
Nom_liste.pop( indice )
```

La méthode clear()
La méthode clear() permet de supprimer tous les éléments de la liste.
Syntaxe :
```syntaxe
Nom_liste.clear()
```

L'instruction del
del : ce n'est pas une fonction ni une méthode. Il permet de supprimer un élément par son indice ou de supprimer une plage.
Syntaxe 1 :
```syntaxe
del Nom_liste[ indice ]
```
Syntaxe 2 :
```syntaxe
del Nom_liste[ Plage ]
del Nom_liste[ indice_début : indice_fin : pas ]
```"""),

        ("texte", "Opérations : +, *, len(), sum(), max(), min(), reverse(), sort(), sorted()", """Les opérateurs + et *
• + crée une nouvelle liste en faisant la concaténation entre 2 listes
• * crée une nouvelle liste en faisant la duplication
```tableau
Concaténation   +   [1, 2] + [3, 4]   [1, 2, 3, 4]
Répétition      *   [1, 2] * 2        [1, 2, 1, 2]
```

La fonction len()
Elle permet de compter le nombre d'éléments dans une liste.
Syntaxe :
```syntaxe
len( Nom_liste )
```
Ex :
```python
Liste = [100, 200, 500]
print(len(Liste))   # résultat = 3
```

La fonction sum()
La fonction sum() permet de faire la somme de tous les éléments de la liste.
Syntaxe :
```syntaxe
sum( Nom_liste )
```
Ex :
```python
Liste = [100, 200, 500]
print(sum(Liste))   # résultat = 800
```

La fonction max() et min()
La fonction max() permet de retrouver la valeur maximale de la liste ; la fonction min() permet de retrouver la valeur minimale de la liste.
Syntaxes :
```syntaxe
max( Nom_liste )
min( Nom_liste )
```
Ex :
```python
Liste = [100, 200, 500]
print(max(Liste))   # résultat = 500
print(min(Liste))   # résultat = 100
```

La méthode reverse()
La méthode reverse() permet d'inverser l'ordre des éléments de la liste.
Syntaxe :
```syntaxe
Nom_liste.reverse()
```
Ex :
```python
Liste = [1, 2, 3, 4, 5, 6]
Liste.reverse()
print(Liste)   # résultat [6, 5, 4, 3, 2, 1]
```

La méthode sort()
La méthode sort() permet de trier les éléments de la liste.
Syntaxe :
```syntaxe
Nom_liste.sort( key = … , reverse = … )
```
Les paramètres key et reverse sont optionnels. Par défaut : key = None, reverse = False.

La fonction sorted()
La fonction sorted() permet de trier les éléments d'une liste sans modifier la liste d'origine.
Syntaxe :
```syntaxe
Nom_variable = sorted( liste_origine , key = … , reverse = … )
```
Les paramètres key et reverse sont optionnels. Par défaut : key = None, reverse = False."""),

        ("texte", "Les paramètres key et reverse", """Le paramètre key
Le paramètre key permet de trier les éléments d'une liste selon un critère particulier, c'est-à-dire selon une règle de tri que tu choisis toi-même. C'est exactement son rôle : forcer la méthode sort() à utiliser un critère spécifique, au lieu d'utiliser la valeur brute de chaque élément.
Syntaxe :
```syntaxe
Nom_liste.sort( key = critère , reverse = … )
```

Ex : critères de tri des nombres avec key
""" + TRI_NOMBRES + """

Ex : critères de tri des chaînes (string) avec key
""" + TRI_TEXTES + """

""" + REVERSE),

        ("texte", "Recherche : index(), count(), in, not in", """La méthode index()
La méthode index() est une méthode des listes qui recherche un élément dans la liste et renvoie l'indice de sa première occurrence.
Syntaxe :
```syntaxe
Nom_liste.index( élément , indice_debut , indice_fin )
```
Les paramètres indice_debut et indice_fin sont optionnels :
• indice_debut = indice où commencer la recherche (par défaut 0)
• indice_fin = indice où arrêter la recherche (par défaut len(liste))

La méthode count()
La méthode count() permet de compter le nombre d'occurrences d'un élément de la liste.
Syntaxe :
```syntaxe
Nom_liste.count( element )
```
Ex :
```python
Liste = [100, 200, 500, 100, 100]
print(Liste.count(100))   # résultat 3
```

Vérifier l'appartenance d'un élément : in, not in
Les opérateurs in et not in permettent de vérifier si un élément existe dans la liste ou pas.
Syntaxe :
```syntaxe
Nom_variable = element in liste
Nom_variable = element not in liste
```"""),

        ("texte", "Duplication : copy(), list(), [ : ]", """copy() · list() · [ : ] · deepcopy pour les listes imbriquées

La méthode copy()
La méthode copy() permet de copier une liste.
Syntaxe :
```syntaxe
Nom_variable = Nom_liste.copy()
```

La fonction list()
La fonction list() permet de créer une nouvelle liste à partir d'une séquence. Lorsqu'on lui donne une liste, elle en fait une copie.
Syntaxe :
```syntaxe
Nom_variable = list( séquence )
```
Exemples de séquences : liste, tuple, chaîne de caractères, range, etc.

Le découpage [ : ]
Le slicing [ : ] permet de copier tous les éléments ou une plage d'une liste pour créer une nouvelle liste identique.
Syntaxe :
```syntaxe
Nom_variable = Nom_liste[ : ]
```"""),

        ("texte", "Parcourir et saisir une liste", """Parcourir une liste avec la boucle for
Syntaxe :
```syntaxe
for variable in Nom_liste :
    print( variable )      # pour afficher à chaque itération
```

Parcourir une liste avec la boucle for et range
Syntaxe :
```syntaxe
for variable in range( len( Nom_liste ) ) :
    print( "message" , Nom_liste[ variable ] )
```

Parcourir une liste avec la boucle for et enumerate
enumerate() est une fonction qui permet de parcourir une liste (ou toute séquence) en récupérant à la fois l'indice et la valeur à chaque itération. Elle renvoie des couples (indice, élément).
Syntaxe :
```syntaxe
for indice , variable in enumerate( Nom_liste , start = … ) :
    print( "message" , indice , variable )
```
start = … choisit un indice de départ (optionnel).

Parcourir une liste avec la boucle for et zip
zip() permet de parcourir plusieurs listes en parallèle en regroupant leurs éléments position par position. Elle renvoie des paires, triplets, etc., selon le nombre de listes fournies.
Syntaxe :
```syntaxe
for variable1 , variable2 , … in zip( liste1 , liste2 , … ) :
    print( variable1 , variable2 , … )
```

Saisir une liste
Comment donner la possibilité à l'utilisateur de saisir les éléments d'une liste :
• déclarer d'abord une liste vide : Nom_liste = [ ]
• demander à l'utilisateur de donner un élément : élément = input() (ajouter int ou float pour un nombre)
• ajouter l'élément à la liste : Nom_liste.append( élément )
Ex :
```code
liste = []
print("donner l'élément", end=" ")
element = int(input())
liste.append(element)
# Pour optimiser les 2 dernières lignes :
liste.append(int(input()))
```

Pour saisir les éléments d'une liste avec la boucle for
```code
liste = []
n = int(input("Combien d'éléments ? "))
for variable in range(n):
    print("donner l'élément", end=" ")
    liste.append(int(input()))
```"""),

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

# ---------------------------------------------------------------- listes imbriquées / 2D (p. 301 à 355)
MODULES.append({
    "titre": "Les listes imbriquées et les matrices",
    "lecons": [
        ("texte", "C'est quoi une liste imbriquée ?", """Une liste imbriquée en Python est une liste qui contient d'autres listes, c'est-à-dire qu'un élément de la liste principale est une liste aussi.
Les éléments sont placés entre crochets [ ] et séparés par des virgules ,

Création d'une liste imbriquée Python
Syntaxe :
```syntaxe
Nom_liste = [ val1 , [ val1 , val2, … , val_n ] , [ val1, … , val_n ] , val2 , val3 ]
```
Exemple :
```python
matrice = [[1, 2, 3],
           [4, 5, 6],
           [7, 8, 9]]
```"""),

        ("texte", "Accès et affichage d'une liste imbriquée", """Affichage d'une liste 2D : ici on affiche tous les éléments
Syntaxe :
```syntaxe
print( Nom_liste )
```
Pour afficher une ligne d'une liste 2D
Syntaxe :
```syntaxe
print( Nom_liste[ indice ] )
```
Pour afficher un élément de la sous-liste
```syntaxe
print( Nom_liste[ ligne ][ colonne ] )          # pour 2 dimensions
print( Nom_liste[ a ][ b ][ c ] )               # pour 3 dimensions
print( Nom_liste[ a ][ b ][ c ][ d ] )          # pour 4 dimensions
```
Pour modifier une ligne de la liste imbriquée
```syntaxe
Nom_liste[ indice ] = valeur   ou   [ val1 , val2 , … , val_n ]
```
Pour modifier un élément de la ligne d'une matrice
```syntaxe
Nom_liste[ ligne ][ colonne ] = valeur
```
NB : si la matrice a une dimension supérieure à 2 :
```syntaxe
Nom_liste[ a ][ b ][ c ][ d ][ … ] = valeur   ou   [ val1 , val2 , … , val_n ]
```

Accéder aux lignes d'une liste imbriquée par index
```syntaxe
Nom_liste[ indice ]        # indexation positive
Nom_liste[ - indice ]      # indexation négative
```
Accéder aux éléments d'une liste imbriquée par index
```syntaxe
Nom_liste[ ligne ][ colonne ]          # indexation positive
Nom_liste[ - ligne ][ - colonne ]      # indexation négative
```
Le dernier crochet correspond toujours à la colonne de l'élément.

Ex : L est notre liste
```python
L = ["pomme", ["orange", 300], 5, 2, [["fraise", 200], 3.14, False], True]
print(L[0])           # pomme
print(L[-6])          # pomme
print(L[1][0])        # orange
print(L[-5][-2])      # orange
print(L[4][0][0])     # fraise
print(L[-2][-3][-2])  # fraise
```

Accéder aux éléments d'une liste imbriquée par la méthode de découpage ou slicing
```syntaxe
Nom_liste[ indice_début : indice_fin : pas ]
```
Accéder aux éléments d'une sous-liste par la méthode de découpage ou slicing
```syntaxe
Nom_liste[ indice_de_la_sous_liste ][ indice_début : indice_fin : pas ]
```
NB : indice_début par défaut = 0 · indice_fin par défaut = taille de la liste · pas par défaut = 1

""" + DECOUPAGE.replace("{n}", "Nom_liste") + """

Ex :
```python
Liste = [0, 1, 2, 3, 4, [5, 6, 7, 8], 9]
print(Liste[5:])     # [[5, 6, 7, 8], 9]
Liste = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, [100, 200, 300], 100]
print(Liste[0:5])    # [0, 1, 2, 3, 4]
```"""),

        ("texte", "La liste à deux dimensions (matrice 2D)", """Une liste à deux dimensions est une structure composée d'une liste principale qui contient plusieurs sous-listes.
Chaque sous-liste correspond à une « ligne », et chaque élément dans ces sous-listes correspond à une « colonne ».
Les sous-listes peuvent avoir la même longueur (structure régulière) ou des longueurs différentes (structure irrégulière).

Création d'une liste 2D en Python
Syntaxe : une matrice de n lignes et de m colonnes
```syntaxe
Nom_liste = [ [ val_00 , val_01 , … , val_0m ] ,
              [ val_10 , val_11 , … , val_1m ] ,
              ....
              [ val_n0 , val_n1 , … , val_nm ] ]
```
Exemple :
```python
matrice = [[1, 2, 3],
           [4, 5, 6],
           [7, 8, 9]]
```"""),

        ("texte", "Opérations, fonctions et méthodes sur les listes 2D", """1- Les opérations d'accès sur les listes 2D
```tableau
Type d'opération   Exemple   Résultat   Remarque
Accès à élément    A[1][2]   élément    Base essentielle
Accès ligne        A[0]      liste      Très utilisé
```
2- Les opérations arithmétiques sur les listes 2D
```tableau
Type d'opération   Exemple   Résultat        Remarque
(+)                A + B     concaténation   pas une vraie addition
(*)                A * 2     répétition      pas mathématique
```
3- Les opérations d'appartenance sur les listes 2D
```tableau
Type d'opération         Exemple                  Résultat     Remarque
Appartenance (in)        [1,2] in A               True/False   vérifie une ligne
Appartenance élément     2 in A                   False        piège
Appartenance correcte    any(2 in l for l in A)   True/False   très utile
```
4- Les opérations de comparaison sur les listes 2D
```tableau
Type d'opération   Exemple   Résultat     Remarque
Comparaison (==)   A == B    True/False   automatique
Différence (!=)    A != B    True/False   utile
Comparaison < >    A < B     True/False   rare
```

1. Méthodes sur la liste 2D (les lignes)
```tableau
Méthode     Exemple              Description
append()    A.append([1,2])      Ajouter une ligne
extend()    A.extend([[3,4]])    Ajouter plusieurs lignes
insert()    A.insert(1, [0,0])   Insérer une ligne
remove()    A.remove([1,2])      Supprimer une ligne
pop()       A.pop(0)             Supprimer une ligne par index
clear()     A.clear()            Vider la liste
sort()      A.sort()             Trier les lignes
reverse()   A.reverse()          Inverser les lignes
copy()      A.copy()             Copie superficielle
```
2. Méthodes sur les sous-listes
```tableau
Méthode    Exemple          Description
append()   A[0].append(5)   Ajouter un élément dans une ligne
pop()      A[1].pop()       Supprimer un élément
sort()     A[0].sort()      Trier une ligne
remove()   A[0].remove(2)   Supprimer un élément
```
3. Les fonctions sur les listes 2D
```tableau
Fonction      Exemple                     Utilisation
len()         len(A)                      nombre de lignes
len()         len(A[0])                   nombre de colonnes
sum()         sum(sum(l) for l in A)      somme totale
max()         max(max(l) for l in A)      valeur max
min()         min(min(l) for l in A)      valeur min
any()         any(2 in l for l in A)      appartenance
all()         all(len(l)==3 for l in A)   condition globale
sorted()      sorted(A)                   tri sans modifier
enumerate()   for i,l in enumerate(A)     index + valeur
zip()         zip(*A)                     colonnes (transposition)
```"""),

        ("texte", "Parcourir et saisir une liste 2D", """Pour parcourir les éléments d'une liste à 2 dimensions, on distingue 2 niveaux : les lignes (qui sont les sous-listes) et les éléments à l'intérieur de ces lignes.

Parcourir une liste 2D avec la boucle for — afficher les lignes
```syntaxe
for ligne in Nom_liste :
    print( ligne )
```
Parcourir une liste 2D avec la boucle for et range — afficher les lignes en utilisant les indices
```syntaxe
for i in range( len( Nom_liste ) ) :
    print( Nom_liste[ i ] )
```
Afficher les éléments de chaque ligne avec la boucle for
```syntaxe
for ligne in Nom_liste :
    for element in ligne :
        print( element , end=" " )
    print()
```
Afficher les éléments de chaque ligne avec des indices
```syntaxe
for i in range( len( Nom_liste ) ) :
    for j in range( len( Nom_liste[0] ) ) :
        print( Nom_liste[ i ][ j ] , end=" " )
    print()
```

Saisir une liste 2D
Pour saisir les éléments d'une liste 2D avec la boucle for :
```code
matrice = []
for i in range(lignes):
    ligne = []
    for j in range(colonnes):
        valeur = int(input(f"Valeur [{i}][{j}] : "))
        ligne.append(valeur)
    matrice.append(ligne)
print(matrice)
```"""),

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

# ---------------------------------------------------------------- tuples (p. 359 à 484)
MODULES.append({
    "titre": "Les tuples",
    "lecons": [
        ("texte", "C'est quoi un tuple ?", """Un tuple en Python est une structure de données qui permet de regrouper plusieurs éléments dans une seule variable. Les éléments sont généralement placés entre parenthèses ( ) et séparés par des virgules.
Contrairement à une liste, un tuple est immuable, c'est-à-dire que ses éléments ne peuvent pas être modifiés, ajoutés ou supprimés après sa création. Sa taille est donc fixe.
Un tuple peut contenir plusieurs types de données, et il est possible d'avoir des valeurs identiques dans un même tuple.

La visualisation se traduit en programmation par :
```python
T = ("pomme", "banane", "ananas", 1, 2, 3.14, 6.5, True)
#       0        1         2      3  4   5     6     7
```"""),

        ("texte", "Création d'un tuple", """Création d'un tuple en Python

Méthode 1
Syntaxe :
```syntaxe
Nom_tuple = ( val1 , val2 , val3 , … , val_n )
```
Ex :
```python
tuple_1 = ()   # un tuple vide
tuple_2 = (1, 2, 3)
tuple_3 = ("pomme", "banane", 1 + 3, 5.5, True)
```

Méthode 2 : en utilisant la fonction tuple()
Syntaxe :
```syntaxe
Nom_tuple = tuple( ( val1 , val2 , val3 , … , val_n ) )
```
Ex :
```python
tuple_1 = tuple(())   # un tuple vide
tuple_2 = tuple((10, 2, 30, 17))
tuple_3 = tuple(("pomme", "banane", 1 + 3, 5.5, True))
tuple_4 = tuple(("pomme"))   # ('p', 'o', 'm', 'm', 'e')
```

Méthode 3 : en utilisant la fonction tuple() et range()
Syntaxe :
```syntaxe
Nom_tuple = tuple( range(start , end , step) )
```
Ex :
```python
T = tuple(range(5, 16))
print(T)   # (5, 6, 7, …, 15)
```"""),

        ("texte", "Accès et affichage d'un tuple", """Affichage d'un tuple : ici on affiche tous les éléments
Syntaxe :
```syntaxe
print( Nom_tuple )
```
Pour afficher un élément du tuple
Syntaxe :
```syntaxe
print( Nom_tuple[ indice ] )
```
Pour modifier un élément du tuple
Un tuple est immuable : on ne peut pas modifier ses éléments. L'écriture Nom_tuple[ indice ] = valeur provoque une erreur TypeError.

Indexation en Python
```tableau
Indexation positive    0       1        2    3    4      5
                       pomme   banane   5    2    3,14   True
Indexation négative    -6      -5       -4   -3   -2     -1
```
Accéder aux éléments d'un tuple par index
```syntaxe
Nom_tuple[ indice ]       # indexation positive
Nom_tuple[ - indice ]     # indexation négative
```
Ex : T est notre tuple. Pour afficher la banane, on a deux options :
```python
T = ("pomme", "banane", 5, 2, 3.14, True)
print(T[1])    # option 1, indice positif : banane
print(T[-5])   # option 2, indice négatif : banane
```

Accéder aux éléments par la méthode de découpage ou slicing
```syntaxe
Nom_tuple[ indice_début : indice_fin : pas ]
```
NB : indice_début par défaut = 0 · indice_fin par défaut = taille du tuple · pas par défaut = 1

""" + DECOUPAGE.replace("{n}", "Nom_tuple") + """

Ex :
```python
T = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9)
print(T[:5])      # (0, 1, 2, 3, 4)   (= T[0:5:1])
print(T[5::-1])   # (5, 4, 3, 2, 1, 0)
print(T[:5:-1])   # (9, 8, 7, 6)
```"""),

        ("texte", "Opérations sur les tuples", """1- Les opérations arithmétiques
```tableau
Opération       Symbole   Exemple             Résultat
Concaténation   +         (1, 2) + (3, 4)     (1, 2, 3, 4)
Répétition      *         (1, 2) * 2          (1, 2, 1, 2)
```
NB : les tuples ne supportent pas -, /, %, etc.
```code
print(a - b)   # Erreur
print(a / 2)   # Erreur
print(a % 2)   # Erreur
```

2- Les opérations de comparaison
Égalité == : (1, 2) == (1, 2) est True si les deux tuples ont la même longueur, les éléments sont identiques, dans le même ordre. (1, 2) == (2, 1) est False (ordre différent ou taille différente).
Différence != : (1, 2) != (2, 1) est True si les tuples sont différents (valeur, ordre ou taille).
Inférieur < : Python compare élément par élément de gauche à droite ; True si, au premier élément différent, l'élément du premier tuple est plus petit. Ex : (1, 2) < (1, 5) # True, car 1 == 1 → on continue, puis 2 < 5.
Supérieur > : True si, au premier élément différent, l'élément du premier tuple est plus grand.
```tableau
Opération    Symbole   Exemple             Résultat
Égalité      ==        (1, 2) == (1, 2)    True
Différence   !=        (1, 2) != (2, 1)    True
Inférieur    <         (1, 2) < (1, 3)     True
Supérieur    >         (2, 0) > (1, 9)     True
≤            <=        (1, 2) <= (1, 2)    True
≥            >=        (2, 1) >= (1, 9)    True
```

3- Les opérations d'appartenance
```tableau
Opération          Symbole   Exemple              Résultat
Appartient         in        2 in (1, 2, 3)       True
N'appartient pas   not in    5 not in (1, 2, 3)   True
```

Affecter les éléments d'un tuple à des variables
Méthode 1 : affectation par index
```python
T = ("samba", 24, 1.80)
Nom = T[0]
DateN = T[1]
Taille = T[2]
```
Affectation multiple
```syntaxe
variable1, variable2, variable… = Nom_tuple
```
```python
T = ("samba", 24, 1.80)
Nom, DateN, Taille = T
# Ici : Nom = samba, DateN = 24, Taille = 1.80
```
Affectation par découpage : utilisée pour récupérer une plage
```syntaxe
Var = Nom_tuple[ start : end : step ]
```"""),

        ("texte", "Méthodes et fonctions sur le tuple", """Méthodes et fonctions sur le tuple en Python
```tableau
Création   Opérations   Recherche   Duplication
( )        +            index()     tuple()
tuple()    *            count()     [ : ]
range()    len()        in
           min()        not in
           max()
           sum()
           sorted()
```
Un tuple étant immuable, les méthodes qui modifient (reverse(), sort(), append(), remove(), clear()…) et la méthode copy() n'existent pas pour les tuples : les appeler provoque une erreur AttributeError.

Création
```syntaxe
Nom_tuple = ( )                                         # tuple vide
Nom_tuple = tuple( ( val1 , val2 , val3 , … , val_n ) ) # la fonction tuple
Nom_tuple = tuple( range(start , stop , step) )         # la fonction tuple avec range()
```

Les opérateurs + et *
• + crée un nouveau tuple en faisant la concaténation entre 2 tuples
• * crée un nouveau tuple en faisant la duplication

La fonction len()
Elle permet de compter le nombre d'éléments dans un tuple.
```syntaxe
len( Nom_tuple )
```
```python
T = (100, 200, 500)
print(len(T))   # résultat = 3
```
La fonction sum()
La fonction sum() permet de faire la somme de tous les éléments du tuple.
```syntaxe
sum( Nom_tuple )
```
```python
T = (100, 200, 500)
print(sum(T))   # résultat = 800
```
La fonction max() et min()
La fonction max() permet de retrouver la valeur maximale du tuple ; la fonction min() permet de retrouver la valeur minimale du tuple.
```syntaxe
max( Nom_tuple )
min( Nom_tuple )
```
```python
T = (100, 200, 500)
print(max(T))   # résultat = 500
print(min(T))   # résultat = 100
```
La fonction sorted()
La fonction sorted() permet de trier les éléments du tuple sans modifier le tuple d'origine. Elle renvoie une liste.
```syntaxe
Nom_variable = sorted( Nom_tuple , key = … , reverse = … )
```
Les paramètres key et reverse sont optionnels. Par défaut : key = None, reverse = False.

Le paramètre key
Le paramètre key permet de trier les éléments selon un critère particulier, c'est-à-dire selon une règle de tri que tu choisis toi-même.
Ex : critères de tri des nombres avec key
""" + TRI_NOMBRES + """
Ex : critères de tri des chaînes (string) avec key
""" + TRI_TEXTES + """

""" + REVERSE + """

La méthode index()
La méthode index() est une méthode de tuple qui recherche un élément dans le tuple et renvoie l'indice de sa première occurrence.
```syntaxe
Nom_tuple.index( élément , indice_debut , indice_fin )
```
Les paramètres indice_debut (par défaut 0) et indice_fin (par défaut len(tuple)) sont optionnels.

La méthode count()
La méthode count() permet de compter le nombre d'occurrences d'un élément du tuple.
```syntaxe
Nom_tuple.count( element )
```
```python
T = (100, 200, 500, 100, 100)
print(T.count(100))   # résultat 3
```
Vérifier l'appartenance d'un élément : in, not in
```syntaxe
Nom_variable = element in Nom_tuple
Nom_variable = element not in Nom_tuple
```

Duplication
La fonction tuple() permet de créer un nouveau tuple à partir d'une séquence (liste, tuple, chaîne de caractères, range, etc.).
```syntaxe
Nom_variable = tuple( séquence )
```
Le découpage [ : ] permet de copier tous les éléments ou une plage d'un tuple.
```syntaxe
Nom_variable = Nom_tuple[ : ]
```"""),

        ("texte", "Parcourir et saisir un tuple", """Parcourir un tuple avec la boucle for
```syntaxe
for variable in Nom_tuple :
    print( variable )
```
Parcourir un tuple avec la boucle for et range
```syntaxe
for variable in range( len( Nom_tuple ) ) :
    print( "message" , Nom_tuple[ variable ] )
```
Parcourir un tuple avec la boucle for et enumerate
enumerate() est une fonction qui permet de parcourir un tuple (ou toute séquence) en récupérant à la fois l'indice et la valeur à chaque itération. Elle renvoie des couples (indice, élément).
```syntaxe
for indice , variable in enumerate( Nom_tuple , start = … ) :
    print( "message" , indice , variable )
```
Parcourir un tuple avec la boucle for et zip
zip() permet de parcourir plusieurs tuples en parallèle en regroupant leurs éléments position par position.
```syntaxe
for variable1 , variable2 , … in zip( tuple1 , tuple2 , … ) :
    print( variable1 , variable2 , … )
```

Saisir un tuple
Comment donner la possibilité à l'utilisateur de saisir les éléments d'un tuple :
• déclarer d'abord un tuple vide : Nom_tuple = ( )
• demander à l'utilisateur de donner un élément : élément = input() (ajouter int ou float pour un nombre)
• ajouter l'élément au tuple : Nom_tuple += ( élément, )
Pour saisir les éléments d'un tuple avec la boucle for :
```code
nom_tuple = ()
nb = int(input("Combien d'éléments voulez-vous saisir ? : "))
for i in range(nb):
    element = input(f"Élément {i+1} : ")
    nom_tuple += (element,)
print("Tuple :", nom_tuple)
```"""),

        ("texte", "Les tuples imbriqués et les tuples 2D", """Un tuple imbriqué en Python est un tuple qui contient d'autres tuples, c'est-à-dire qu'un élément du tuple principal est un tuple aussi.
Les éléments sont placés entre parenthèses ( ) et séparés par des virgules ,

Création d'un tuple imbriqué Python
```syntaxe
Nom_tuple = ( val1 , ( val1 , val2, … , val_n ) , ( val1, … , val_n ) , val2 , val3 )
```

Accès et affichage d'un tuple imbriqué
```syntaxe
print( Nom_tuple )                              # tout le tuple
print( Nom_tuple[ indice ] )                    # une ligne d'un tuple 2D
print( Nom_tuple[ ligne ][ colonne ] )          # pour 2 dimensions
print( Nom_tuple[ a ][ b ][ c ] )               # pour 3 dimensions
print( Nom_tuple[ a ][ b ][ c ][ d ] )          # pour 4 dimensions
Nom_tuple[ - ligne ][ - colonne ]               # indexation négative
Nom_tuple[ indice_du_sous_tuple ][ indice_début : indice_fin : pas ]
```
Ex : T est notre tuple
```python
T = ("pomme", ("orange", 300), 5, 2, (("fraise", 200), 3.14, False), True)
print(T[0])           # pomme
print(T[-6])          # pomme
print(T[1][0])        # orange
print(T[-5][-2])      # orange
print(T[4][0][0])     # fraise
print(T[-2][-3][-2])  # fraise
```

Le tuple 2D
Un tuple à deux dimensions est une structure composée d'un tuple principal qui contient plusieurs sous-tuples. Chaque sous-tuple correspond à une « ligne », et chaque élément dans ces sous-tuples correspond à une « colonne ». Les sous-tuples peuvent avoir la même longueur (structure régulière) ou des longueurs différentes (structure irrégulière).
Syntaxe : une matrice de n lignes et de m colonnes
```syntaxe
Nom_tuple = ( ( val_00 , val_01 , … , val_0m ) ,
              ( val_10 , val_11 , … , val_1m ) ,
              ....
              ( val_n0 , val_n1 , … , val_nm ) )
```
Exemple :
```python
matrice = ((1, 2, 3),
           (4, 5, 6),
           (7, 8, 9))
```

Opérations sur les tuples 2D
```tableau
Type d'opération        Exemple                  Résultat        Remarque
Accès à élément         A[1][2]                  élément         Base essentielle
Accès ligne             A[0]                     tuple           Très utilisé
(+)                     A + B                    concaténation   pas une vraie addition
(*)                     A * 2                    répétition      pas mathématique
Appartenance (in)       (1,2) in A               True/False      vérifie une ligne
Appartenance élément    2 in A                   False           piège
Appartenance correcte   any(2 in l for l in A)   True/False      très utile
Comparaison (==)        A == B                   True/False      automatique
Différence (!=)         A != B                   True/False      utile
Comparaison < >         A < B                    True/False      rare
```
Les fonctions sur les tuples 2D
```tableau
Fonction      Exemple                     Utilisation
len()         len(A)                      nombre de lignes
len()         len(A[0])                   nombre de colonnes
sum()         sum(sum(l) for l in A)      somme totale
max()         max(max(l) for l in A)      valeur max
min()         min(min(l) for l in A)      valeur min
any()         any(2 in l for l in A)      appartenance
all()         all(len(l)==3 for l in A)   condition globale
sorted()      sorted(A)                   tri sans modifier
enumerate()   for i,l in enumerate(A)     index + valeur
zip()         zip(*A)                     colonnes (transposition)
```
Comme pour un tuple simple, les méthodes qui modifient (clear(), sort(), reverse()…) n'existent pas sur un tuple 2D ni sur ses sous-tuples.

Parcourir un tuple 2D
Pour parcourir les éléments d'un tuple à 2 dimensions, on distingue 2 niveaux : les lignes (qui sont les sous-tuples) et les éléments à l'intérieur de ces lignes.
```syntaxe
for ligne in Nom_tuple :                      # afficher les lignes
    print( ligne )

for i in range( len( Nom_tuple ) ) :          # afficher les lignes avec les indices
    print( Nom_tuple[ i ] )

for ligne in Nom_tuple :                      # afficher les éléments de chaque ligne
    for element in ligne :
        print( element , end=" " )
    print()

for i in range( len( Nom_tuple ) ) :          # avec des indices
    for j in range( len( Nom_tuple[0] ) ) :
        print( Nom_tuple[ i ][ j ] , end=" " )
    print()
```

Saisir un tuple 2D avec la boucle for
```code
matrice = ()   # tuple vide
for i in range(n):
    ligne = ()   # sous-tuple
    for j in range(m):
        valeur = int(input(f"Valeur [{i}][{j}] : "))
        ligne += (valeur,)
    matrice += (ligne,)
```"""),

        ("code", "Exercice : compter dans un tuple",
         "Le tuple notes contient plusieurs notes. Affichez combien de fois la note 15 apparaît.",
         "notes = (12, 15, 9, 15, 18, 15)\n# affichez le nombre de 15\n",
         "3"),
    ],
    "quiz": [
        ("Que se passe-t-il avec T = (1, 2, 3) puis T[0] = 9 ?", "Un tuple est immuable : l'affectation provoque une erreur.",
         [("Une erreur (TypeError)", True), ("T devient (9, 2, 3)", False), ("Rien ne change, sans erreur", False)]),
        ("Quelles méthodes possède un tuple ?", "Seulement index() et count().",
         [("index() et count()", True), ("append() et remove()", False), ("sort() et reverse()", False)]),
        ("Que renvoie sorted((3, 1, 2)) ?", "sorted renvoie toujours une liste.",
         [("[1, 2, 3]", True), ("(1, 2, 3)", False), ("une erreur", False)]),
        ("Que donne (1, 2) + (3, 4) ?", "+ crée un nouveau tuple en les assemblant.",
         [("(1, 2, 3, 4)", True), ("(4, 6)", False), ("une erreur", False)]),
        ("Comment ajouter un élément à un tuple pendant une saisie ?", "On crée un nouveau tuple avec +=.",
         [("Nom_tuple += (element,)", True), ("Nom_tuple.append(element)", False), ("Nom_tuple.add(element)", False)]),
    ],
})

# ---------------------------------------------------------------- ensembles (p. 485 à 545)
MODULES.append({
    "titre": "Les ensembles (set)",
    "lecons": [
        ("texte", "C'est quoi un ensemble ?", """Ensemble en Python
Un ensemble (set) en Python est une structure de données qui permet de regrouper plusieurs éléments uniques dans une seule variable. Les éléments sont placés entre accolades { } et séparés par des virgules « , ». Un ensemble ne conserve pas l'ordre des éléments et n'autorise pas les doublons : il n'est pas possible d'avoir des valeurs identiques dans un ensemble.

Il est possible d'ajouter ou de supprimer des éléments à tout moment. Les éléments peuvent être de différents types, mais ils doivent être immuables (nombre, chaîne de caractères, tuple, etc.). Chaque élément est accessible uniquement par parcours (boucle), car les ensembles ne possèdent pas d'indice comme les listes ou les tuples. Les opérations mathématiques telles que l'union, l'intersection, la différence et la différence symétrique peuvent être effectuées sur les ensembles.
```syntaxe
E = { ele1, … }
```"""),

        ("texte", "Création d'un ensemble", """Création d'un ensemble en Python

Méthode 1
Syntaxe :
```syntaxe
Nom_Ens = { val1 , val2 , val3 , … , val_n }
```
Ex :
```python
Ens_1 = {1, 2, 3}
Ens_2 = {"pomme", "banane", 1 + 3, 5.5, True}
Ens_3 = {1.786, 2.5, 3.14}
```

Méthode 2 : en utilisant la fonction set()
Syntaxe :
```syntaxe
Nom_Ens = set( ( val1 , val2 , val3 , … , val_n ) )
```
Ex :
```python
Ens_1 = set()   # set() pour un ensemble vide
Ens_2 = set((10, 2, 30, 17))
Ens_3 = set(("pomme", "banane", 1 + 3, 5.5, True))
Ens_4 = set(("pomme"))   # {'p', 'o', 'm', 'e'} : chaque caractère devient un élément
```

Méthode 3 : en utilisant la fonction set() et range() (série logique)
Syntaxe :
```syntaxe
Nom_Ens = set( range(start , end , step) )
```
Ex :
```python
E = set(range(5, 16))
print(E)   # {5, 6, 7, …, 15}
```"""),

        ("texte", "Accès et affichage d'un ensemble", """Affichage d'un ensemble : on a deux méthodes.

1- Affichage d'un ensemble : ici on affiche tous les éléments
Syntaxe 1 :
```syntaxe
print( Nom_Ens )
```

2- Méthode 2 : pour afficher les éléments des ensembles en Python, on utilise les boucles
Syntaxe :
```syntaxe
for element in Nom_Ens :
    print( element )
```
NB :
• On NE peut PAS utiliser d'index : E[0] → erreur !
• On parcourt avec une boucle for ou on teste l'appartenance.

À retenir :
• Tous les éléments sont uniques : s'il existe des éléments en double, ils seront ignorés.
• Un ensemble n'a pas de taille fixe ni d'indice.
• Les éléments peuvent être de types différents (int, float, str, booléen)."""),

        ("texte", "Méthodes et fonctions sur les ensembles", """Méthodes et fonctions sur les ensembles
```tableau
Création   Ajout      Suppression   Opération   Duplication
set()      add()      remove()      len()       copy()
           update()   discard()     sum()       frozenset()
                      pop()         max()
                                    min()
```

La fonction set()
La fonction set() en Python permet de créer un ensemble. Lorsqu'elle est appliquée sur une chaîne str, chaque caractère sera un élément du nouvel ensemble.
```syntaxe
Nom_Ens = set( ( ele1 , ele2 , ele3 , … ) )
```

La méthode add()
La méthode add() permet d'ajouter un élément.
```syntaxe
Nom_Ens.add( ele_a_ajouter )
```

La méthode update()
La méthode update() permet d'ajouter un ensemble à un autre ensemble.
```syntaxe
Nom_Ens1.update( Nom_Ens2 )
Nom_Ens1.update( Nom_tuple )            # ajouter un tuple
Nom_Ens1.update( Nom_liste )            # ajouter une liste
Nom_Ens1.update( { ele1 , ele2 , … } )  # ajouter un ensemble
```

La méthode remove()
La méthode remove() permet de supprimer un élément.
```syntaxe
Nom_Ens1.remove( élément )
```
NB : si l'élément n'existe pas, une erreur sera affichée.

La méthode discard()
La méthode discard() permet de supprimer un élément.
```syntaxe
Nom_Ens1.discard( élément )
```
NB : si l'élément n'existe pas, aucune erreur ne sera affichée.

La méthode pop()
La méthode pop() permet de supprimer un élément de façon aléatoire.
```syntaxe
Nom_Ens1.pop()
```
NB : l'élément est retourné si on l'affecte à une variable ou si on l'affiche :
```syntaxe
Var = Nom_Ens1.pop()
print( Nom_Ens1.pop() )
```

La fonction len()
La fonction len() permet de donner le nombre d'éléments.
```syntaxe
len( Nom_Ens1 )
```
```python
E = {10, 20, 30, 40, 50}
print(len(E))   # 5 comme résultat
```
La fonction sum()
La fonction sum() permet de faire la somme de tous les éléments.
```syntaxe
sum( Nom_Ens1 )
```
```python
E = {10, 20, 30, 40, 50}
print(sum(E))   # 150 comme résultat
```
La fonction max() et min()
La fonction max() permet de trouver la valeur maximale ; la fonction min() la valeur minimale.
```syntaxe
max( Nom_Ens1 )
min( Nom_Ens1 )
```
```python
E = {10, 20, 30, 40, 50}
print(max(E))   # 50 comme résultat
print(min(E))   # 10 comme résultat
```

La méthode copy()
La méthode copy() permet de copier un ensemble.
```syntaxe
Nom_var = Nom_Ens1.copy()
```

La fonction frozenset()
La fonction frozenset() permet de créer un ensemble non modifiable, c'est-à-dire que les méthodes d'ajout et de suppression ne sont pas applicables.
```syntaxe
Nom_var = frozenset( Nom_Ens1 )
```
Les autres syntaxes :
```syntaxe
Nom_Ens1 = frozenset( Nom_tuple )                # à partir d'un tuple
Nom_Ens1 = frozenset( Nom_liste )                # à partir d'une liste
Nom_Ens1 = frozenset( { ele1 , ele2 , … } )      # à partir d'un ensemble
Nom_Ens1 = frozenset( ( ele1 , ele2 , … ) )
Nom_Ens1 = frozenset( [ ele1 , ele2 , … ] )
```"""),

        ("texte", "Les opérations sur les ensembles", """Union · intersection · différence · différence symétrique · sous-ensemble · sur-ensemble · égalité · disjonction

Opération d'union (en math notée ∪)
L'union, notée | ou la méthode union(), permet de combiner deux ensembles E1 et E2.
```syntaxe
Nom_Ens = Nom_Ens1 | Nom_Ens2
Nom_Ens = Nom_Ens1.union( Nom_Ens2 )
```
NB : tous les éléments de E1 et de E2.
Les autres syntaxes :
```syntaxe
Nom_Ens1 |= Nom_Ens2
Nom_Ens1.update( Nom_Ens2 )
```

Opération d'intersection
L'intersection, notée & ou la méthode intersection(), permet de récupérer les éléments communs entre deux ensembles E1 et E2.
```syntaxe
Nom_Ens = Nom_Ens1 & Nom_Ens2
Nom_Ens = Nom_Ens1.intersection( Nom_Ens2 )
```
NB : tous les éléments de E1 qui sont aussi dans E2.
Les autres syntaxes :
```syntaxe
Nom_Ens1 &= Nom_Ens2
Nom_Ens1.intersection_update( Nom_Ens2 )
```

Opérateur de différence
La différence, notée - ou la méthode difference(), permet de récupérer les éléments non communs entre deux ensembles E1 et E2.
```syntaxe
Nom_Ens = Nom_Ens1 - Nom_Ens2
Nom_Ens = Nom_Ens1.difference( Nom_Ens2 )
```
NB : tous les éléments de E1 qui ne sont pas dans E2.
Les autres syntaxes :
```syntaxe
Nom_Ens1 -= Nom_Ens2
Nom_Ens1.difference_update( Nom_Ens2 )
```

Opérateur de différence symétrique (en math : delta)
La différence symétrique, notée ^ ou la méthode symmetric_difference(), permet de récupérer les éléments non communs entre deux ensembles E1 et E2.
```syntaxe
Nom_Ens = Nom_Ens1 ^ Nom_Ens2
Nom_Ens = Nom_Ens1.symmetric_difference( Nom_Ens2 )
```
NB : tous les éléments de E1 qui ne sont pas dans E2, et tous les éléments de E2 qui ne sont pas dans E1.
Les autres syntaxes :
```syntaxe
Nom_Ens1 ^= Nom_Ens2
Nom_Ens1.symmetric_difference_update( Nom_Ens2 )
```

Opérateur de sous-ensemble (en math : ⊆)
Le sous-ensemble, noté <= ou la méthode issubset(), permet de vérifier si un Ens1 est un sous-ensemble d'un Ens2 et renvoie True ou False.
```syntaxe
Nom_Ens1 <= Nom_Ens2
Nom_Ens1.issubset( Nom_Ens2 )
```
NB : <= et issubset renvoient True ou False. Il faut noter aussi qu'un sous-ensemble est un ensemble à l'intérieur d'un ensemble.

Opérateur de sous-ensemble propre
Le sous-ensemble propre est noté < : E1 est un sous-ensemble propre de E2 si et seulement si tous les éléments de E1 sont dans E2, mais au moins un élément de E2 n'est pas dans E1.
```syntaxe
Nom_Ens1 < Nom_Ens2
```

Opérateur de sur-ensemble (en math : ⊇)
Le sur-ensemble, noté >= ou la méthode issuperset(), permet de vérifier si un Ens1 est un sur-ensemble d'un Ens2 et renvoie True ou False.
```syntaxe
Nom_Ens1 >= Nom_Ens2
Nom_Ens1.issuperset( Nom_Ens2 )
```
NB : >= et issuperset renvoient True ou False. Il faut noter aussi qu'un sur-ensemble est un ensemble qui contient un ensemble.

Opérateur de sur-ensemble propre
Le sur-ensemble propre est noté > : E1 est un sur-ensemble propre de E2 si et seulement si tous les éléments de E2 sont dans E1, mais au moins un élément de E1 n'est pas dans E2.
```syntaxe
Nom_Ens1 > Nom_Ens2
```

Opérateur d'égalité et la méthode de disjonction isdisjoint
```syntaxe
Nom_Ens1 == Nom_Ens2
Nom_Ens1.isdisjoint( Nom_Ens2 )
```"""),

        ("texte", "Parcourir un ensemble", """Opérations d'appartenance in et not in
```syntaxe
élément in Nom_Ens
élément not in Nom_Ens
```
Parcourir avec la boucle for (impossible avec un indice)
```syntaxe
for élément in Nom_Ens :
    print( élément )
```
Ensembles imbriqués : impossible."""),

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

# ---------------------------------------------------------------- dictionnaires (p. 546 à 640)
MODULES.append({
    "titre": "Les dictionnaires",
    "lecons": [
        ("texte", "C'est quoi un dictionnaire ?", """Un dictionnaire est une collection ordonnée de paires clé-valeur, où l'ordre d'insertion des éléments est préservé. Un dictionnaire est une collection mutable d'éléments, où chaque élément est une paire clé-valeur. Les éléments sont placés entre accolades { } et séparés par des virgules ,
Sa taille n'est pas fixe : on peut ajouter ou supprimer des éléments à tout moment. Les éléments peuvent être de différents types.
Il est possible d'avoir des valeurs identiques dans un dictionnaire, mais il est impossible d'avoir des clés identiques.

Dictionnaire : dict
Un dictionnaire en Python est une structure de données qui permet de stocker des informations sous forme de paires clé : valeur. Les éléments sont placés entre accolades {} et chaque clé est associée à une valeur. Les paires sont séparées par des virgules. Un dictionnaire est modifiable, ce qui signifie qu'on peut ajouter, modifier ou supprimer des éléments à tout moment. Chaque clé doit être unique, mais plusieurs clés peuvent avoir la même valeur. Les dictionnaires sont très utiles pour organiser et retrouver rapidement des informations."""),

        ("texte", "Création d'un dictionnaire", """Création d'un dict en Python

Méthode 1
Syntaxe :
```syntaxe
Nom_dict = { cle1 : val1 , cle2 : val2 , cle3 : val3 , … , cle_n : val_n }
```
Ex :
```python
dict_1 = {}   # un dictionnaire vide
dict_2 = {"pomme": 150, "banane": 202, "pays": "Canada"}
```

Méthode 2 : en utilisant la fonction dict()
Syntaxe :
```syntaxe
Nom_dict = dict( { cle1 : val1 , cle2 : val2 , … , cle_n : val_n } )
Nom_dict = dict( cle1 = val1 , cle2 = val2 , … )
```
Les autres syntaxes de dict :
```syntaxe
Nom_dict = dict( [ (cle1 , val1) , (cle2 , val2) , … ] )
Nom_dict = dict( [ [cle1 , val1] , [cle2 , val2] , … ] )
Nom_dict = dict( ( (cle1 , val1) , (cle2 , val2) , … ) )
Nom_dict = dict( ( [cle1 , val1] , [cle2 , val2] , … ) )
```
NB : pourquoi ça marche ? Parce que dict() accepte n'importe quel itérable contenant des éléments de forme (clé, valeur).

Méthode 3 : en utilisant la fonction dict() et zip()
Syntaxe :
```syntaxe
Nom_dict = dict( zip( liste_cles , liste_val ) )
```
NB : liste_cles est une liste qui comporte toutes les clés du dict ; liste_val est une liste pour toutes les valeurs de notre dict.

Méthode 4 : en utilisant la fonction fromkeys()
Syntaxe :
```syntaxe
Nom_dict = dict.fromkeys( liste_cle , default_value )
```
NB : liste_cle est une liste qui comporte toutes les clés du dict ; default_value est une valeur par défaut donnée à toutes les clés."""),

        ("texte", "Accès et affichage d'un dictionnaire", """Accès : get(), items(), keys(), values()

Affichage d'un dict : ici on affiche tous les éléments
```syntaxe
print( Nom_dict )
```
Pour afficher un élément du dictionnaire
```syntaxe
print( Nom_dict[ cle_element ] )
```
Pour afficher un élément du dictionnaire avec la méthode get()
```syntaxe
Nom_dict.get( Nom_cle , default_value )
```
NB : Nom_cle est la clé de la valeur à récupérer ; default_value est un message affiché si la clé n'existe pas. Si vous ne donnez pas ce message, la valeur None sera retournée.

Pour accéder à toutes les clés du dict avec la méthode keys()
```syntaxe
Nom_dict.keys()
```
Pour accéder à toutes les valeurs du dict avec la méthode values()
```syntaxe
Nom_dict.values()
```
Pour accéder à toutes les paires clé-valeur du dict avec la méthode items()
```syntaxe
Nom_dict.items()
```
Pour modifier un élément du dictionnaire
```syntaxe
Nom_dict[ cle_element ] = valeur
```"""),

        ("texte", "Méthodes et fonctions sur les dictionnaires", """Méthodes et fonctions sur les dict en Python
```tableau
Création      Ajout          Suppression   Opérations        Duplication
dict()        update()       pop()         len()             copy()
dict + zip()  setdefault()   popitem()     sorted()
                             clear()       min(), max(), sum() : non utilisés
                             del           sort(), reverse() : impossibles
```

Création
```syntaxe
Nom_dict = { }                                                    # le dict vide
Nom_dict = dict( { cle1 : val1 , cle2 : val2 , … , cle_n : val_n } ) # la fonction dict
Nom_dict = dict( zip( liste_cles , liste_valeurs ) )              # la fonction dict + zip
```

La méthode update()
La méthode update() permet de modifier un dictionnaire en y ajoutant ou en remplaçant des paires clé-valeur. Elle fusionne un autre dictionnaire ou un ensemble de paires dans le dictionnaire d'origine. En résumé : update() ajoute les nouvelles clés et remplace les valeurs des clés déjà existantes.
```syntaxe
Nom_dict.update( { cle : valeur } )
Nom_dict1.update( Nom_dict2 )
Nom_dict.update( [ [cle1 , val1] , [cle2 , val2] , … ] )
```

La méthode setdefault() : méthode d'ajout et d'accès
Cette méthode permet de récupérer la valeur associée à une clé dans le dictionnaire ; si la clé n'existait pas, elle est ajoutée dans le dictionnaire avec une valeur par défaut spécifiée, puis cette valeur par défaut est renvoyée.
Syntaxe pour ajouter :
```syntaxe
Nom_dict.setdefault( cle , valeur_par_defaut )
```
NB : la paire (cle, valeur_par_defaut) sera ajoutée si elle n'existe pas dans le dictionnaire.
NB : si la valeur_par_defaut n'est pas précisée, la valeur None sera donnée : Nom_dict.setdefault( cle ) donne { … , cle : None }.
Syntaxe pour récupérer :
```syntaxe
Nom_dict.setdefault( cle , valeur_par_defaut )
```
Si une paire clé-valeur existe déjà dans le dictionnaire, la valeur par défaut donnée ne remplace pas l'ancienne valeur.
Ex :
```python
D = {'language': 'python'}
D.setdefault('language', 'java')
print(D)   # résultat : {'language': 'python'}
```

La méthode pop()
La méthode pop() permet de supprimer une clé et renvoie sa valeur. Si la clé n'existe pas, vous pouvez donner un message.
```syntaxe
Nom_dict.pop( Nom_cle , message_par_defaut )
```
NB : message_par_defaut est le message donné si la clé n'existe pas dans le dictionnaire.

La méthode popitem()
La méthode popitem() permet de supprimer la dernière paire clé-valeur du dictionnaire et retourne la paire (cle, valeur) sous forme de tuple.
```syntaxe
Nom_dict.popitem()
```

La méthode clear()
La méthode clear() permet de supprimer tous les éléments du dictionnaire.
```syntaxe
Nom_dict.clear()
```

L'instruction del
del : ce n'est pas une fonction ni une méthode. Il permet de supprimer une paire par sa clé.
```syntaxe
del Nom_dict[ Nom_cle ]
```

La fonction len()
Elle permet de compter le nombre d'éléments dans un dictionnaire.
```syntaxe
len( Nom_dict )
```
Ex :
```python
Nom_dict = dict({'cle1': 'val1', 'cle2': 'val2', 'cle3': 'val3'})
print(len(Nom_dict), end='')
```

La fonction sorted()
La fonction sorted() permet de trier les éléments d'un dict et retourne toujours une liste triée.
Syntaxe — une liste des clés triées (on donne directement le dict) :
```syntaxe
Liste_cle = sorted( Nom_dict , key = … , reverse = … )
```
Les paramètres key et reverse sont optionnels. Par défaut : key = None, reverse = False.
Les autres syntaxes :
```syntaxe
Liste = sorted( Nom_dict.values() , key = … , reverse = … )   # les valeurs triées
Liste = sorted( Nom_dict.items() , key = … , reverse = … )    # les paires triées
```

Le paramètre key
Le paramètre key permet de trier les éléments d'un dict selon un critère particulier, c'est-à-dire selon une règle de tri que tu choisis toi-même. C'est exactement son rôle : forcer la fonction sorted() à utiliser un critère spécifique, au lieu d'utiliser la valeur brute de chaque élément.
Ex : critères de tri des nombres avec key
""" + TRI_NOMBRES + """
Ex : critères de tri des chaînes (string) avec key
""" + TRI_TEXTES + """

""" + REVERSE + """

La méthode copy()
La méthode copy() permet de copier un dictionnaire.
```syntaxe
Nom_variable = Nom_dict.copy()
```"""),

        ("texte", "Parcourir un dictionnaire", """Parcourir un dictionnaire avec la boucle for
Syntaxe — pour les clés :
```syntaxe
for variable in Nom_dict :
```
Syntaxe — pour les valeurs :
```syntaxe
for variable in Nom_dict.values() :
```
Syntaxe — pour les clés et les valeurs :
```syntaxe
for cle , valeur in Nom_dict.items() :
```"""),

        ("texte", "Les dictionnaires imbriqués", """Un dictionnaire imbriqué est un dictionnaire à l'intérieur d'un dictionnaire.
Les éléments sont placés entre accolades { } et séparés par des virgules ,

Création d'un dict imbriqué en Python
Syntaxe :
```syntaxe
Nom_dict = {
    cle1 : val1 ,
    cle2 : { cle1 : val1 , cle2 : val2 , cle3 : val3 , … , cle_n : val_n } ,
    cle3 : { cle1 : val1 , cle2 : val2 , cle3 : val3 , … , cle_n : val_n } ,
    cle4 : val4 ,
    … ,
    cle_n : val_n }
```
Exercice : essayez de créer un dictionnaire imbriqué Python à partir de la visualisation du cours.
Correction :
```syntaxe
Nom_dict = {
    cle1 : "pomme" ,
    cle2 : { cle1 : "orange" , cle2 : 300 } ,
    cle3 : 5 ,
    cle4 : 2 ,
    cle5 : { cle1 : { cle1 : "orange" , cle2 : 200 } ,
             cle2 : 3.14 ,
             cle3 : False } ,
    cle6 : True }
```
Ex :
```python
etudiant = {
    "Alice": {
        "age": 22,
        "notes": [15, 18, 14],
        "filiere": "Informatique"
    },
    "Bob": {
        "age": 24,
        "notes": [12, 10, 16],
        "filiere": "Mathématiques"
    }
}
```

Accès et affichage d'un dict imbriqué
```syntaxe
print( Nom_dict_imbrique )                              # tout le dictionnaire
print( Nom_dict_2D[ Nom_cle ] )                         # une ligne d'un dict 2D
print( Nom_dict_2D.get( Nom_cle , default_message ) )   # message si la clé n'existe pas
```
Pour afficher un élément du sous-dictionnaire
```syntaxe
print( Nom_dict[ Nom_cle ][ Nom_cle_sous_dict ] )   # pour 2 dimensions
print( Nom_dict[ a ][ b ][ c ] )                    # pour 3 dimensions
print( Nom_dict[ a ][ b ][ c ][ d ] )               # pour 4 dimensions
```
Pour afficher un élément du sous-dictionnaire avec get() (on donne un dictionnaire vide {} comme valeur par défaut aux niveaux intermédiaires, pour pouvoir enchaîner les get) :
```syntaxe
print( Nom_dict_2D.get( Nom_cle , {} ).get( Nom_cle_sous_dict , default_m ) )        # 2 dimensions
print( Nom_dict_2D.get( a , {} ).get( b , {} ).get( c , default_m ) )                # 3 dimensions
print( Nom_dict_2D.get( a , {} ).get( b , {} ).get( c , {} ).get( d , default_m ) )  # 4 dimensions
```"""),

        ("texte", "Le dictionnaire 2D", """Un dictionnaire à deux dimensions est une structure composée d'un dictionnaire principal qui contient plusieurs sous-dictionnaires repérés par une clé.
Chaque sous-dictionnaire correspond à une « ligne ».
Les sous-dictionnaires peuvent avoir la même longueur (structure régulière) ou des longueurs différentes (structure irrégulière).

Création d'un dict 2D en Python
```python
boutique = {
    "P001": {
        "nom": "T-shirt",
        "prix": 5000,
        "stock": 20
    },
    "P002": {
        "nom": "Jean",
        "prix": 12000,
        "stock": 10
    },
    "P003": {
        "nom": "Basket",
        "prix": 25000,
        "stock": 5
    }
}
```

Méthodes et fonctions sur le dict 2D
```tableau
Accès     Ajout          Suppression   Opérations   Duplication
get()     update()       pop()         len()        copy()
items()   setdefault()   popitem()     sorted()
keys()                   clear()
values()                 del
```
Pour accéder à toutes les sous-clés du dict avec la méthode keys()
```syntaxe
Nom_dict[ Nom_cle ].keys()
```
Pour accéder à toutes les sous-valeurs du dict avec la méthode values()
```syntaxe
Nom_dict[ Nom_cle ].values()
```
Pour accéder à toutes les sous-paires clé-valeur du dict avec la méthode items()
```syntaxe
Nom_dict[ Nom_cle ].items()
```
Pour modifier un élément du dictionnaire
```syntaxe
Nom_dict[ cle_element ] = valeur
```

Ajout et suppression
```tableau
Opération                                Méthode / Instruction                       Exemple
Ajouter un élément                       Nom_dict[clé] = valeur                      Nom_dict["E003"] = {"nom": "Moussa", "age": 19}
Ajouter une information à un élément     Nom_dict[clé][sous_clé] = valeur            Nom_dict["E001"]["ville"] = "Laval"
Modifier une information                 Nom_dict[clé][sous_clé] = nouvelle_valeur   Nom_dict["E001"]["age"] = 21
Ajouter plusieurs informations           update()                                    Nom_dict["E001"].update({"tel": "123"})
Supprimer une information                del Nom_dict[clé][sous_clé]                 del Nom_dict["E001"]["ville"]
Supprimer un élément                     del Nom_dict[clé]                           del Nom_dict["E002"]
Supprimer et récupérer une information   pop()                                       age = Nom_dict["E001"].pop("age")
Supprimer et récupérer un élément        pop()                                       element = Nom_dict.pop("E001")
Supprimer le dernier élément ajouté      popitem()                                   Nom_dict.popitem()
Vider tout le dictionnaire               clear()                                     Nom_dict.clear()
```

Opérations : len() et sorted()
```tableau
Opération                              Syntaxe                      Exemple
Compter le nombre d'éléments           len(dict)                    len(Nom_dict)
Trier les clés par ordre croissant     sorted(dict)                 sorted(Nom_dict)
Trier les clés et les afficher         sorted(dict.keys())          sorted(Nom_dict.keys())
Trier les valeurs                      sorted(dict.values())        sorted(Nom_dict.values())
Trier les clés par ordre décroissant   sorted(dict, reverse=True)   sorted(Nom_dict, reverse=True)
Trier les couples (clé, valeur)        sorted(dict.items())         sorted(Nom_dict.items())
```"""),

        ("texte", "Parcourir et saisir un dictionnaire 2D", """Pour parcourir les éléments d'un dict à 2 dimensions, on distingue 2 niveaux : les lignes (qui sont les sous-dict) et les éléments à l'intérieur de ces lignes.

Parcourir un dict 2D avec la boucle for — afficher les lignes
```syntaxe
for cle , valeur in Nom_dict.items() :
    print( cle , ":" , valeur )
```
Afficher les éléments de chaque ligne avec la boucle for
```syntaxe
for cle , valeur in Nom_dict.items() :
    for sous_cle , sous_valeur in valeur.items() :
        print( sous_cle , sous_valeur )
    print()
```

Saisir un dict 2D
Pour saisir les éléments d'un dict 2D avec la boucle for :
```code
etudiants = {}
n = int(input("Nombre d'étudiants : "))
for i in range(n):
    code = input("Code de l'étudiant : ")
    nom = input("Nom : ")
    age = int(input("Âge : "))
    etudiants[code] = {
        "nom": nom,
        "age": age
    }
print(etudiants)
```"""),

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
    "devoir": ("Devoir : le suivi des commandes", """Exercice 1
Vous êtes chargé de suivre les commandes de produits passées par différents clients. Chaque client a commandé des produits avec des quantités spécifiques et des prix unitaires.
1. Créez un dictionnaire nommé commandes où chaque clé est le nom d'un client et chaque valeur est un sous-dictionnaire contenant les produits commandés et leurs détails (quantité et prix unitaire).
2. Affichez la commande d'un client spécifique.
3. Calculez le montant total pour chaque client.
4. Ajoutez une nouvelle commande pour un client existant."""),
})
