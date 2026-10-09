"""Formation « La programmation orientée objet (POO) en Python » : un chapitre par pilier
(même format que _cours_python_suite).

Chaque notion suit « Définition », « Syntaxe », puis « Exemple : » et « Résultat : » (vérifiés par les tests).
Les leçons « Le constructeur __init__ et self » et « Appeler une méthode » reprennent les pages POO du PDF
(exemple Voiture, __new__ / __init__). Les autres suivent le programme annoncé dans le PDF
(classes, héritage, encapsulation…) et sont à relire par l'auteur du cours.
"""

MODULES = [{
    "titre": "Les 5 piliers · Pilier 1 : classes et objets",
    "lecons": [
        ("texte", "Les 5 piliers de la POO", """Définition
La programmation orientée objet (POO) regroupe dans un même « objet » des données (les attributs) et des actions (les méthodes). Elle repose sur 5 piliers, présentés un par un dans cette formation :
1. Les classes et les objets : la classe est un modèle, l'objet est un exemplaire construit à partir de ce modèle.
2. L'héritage : créer une nouvelle classe à partir d'une classe existante, pour réutiliser son code.
3. L'encapsulation : protéger les données d'un objet et contrôler la façon dont on les lit et les modifie.
4. Le polymorphisme : une même méthode qui se comporte différemment selon l'objet qui l'utilise.
5. L'abstraction : ne montrer que l'essentiel, et imposer un « contrat » que les classes filles doivent respecter.
On parle souvent des « 4 principes » de la POO (héritage, encapsulation, polymorphisme, abstraction) : les classes et les objets sont la base sur laquelle ils reposent.

Syntaxe :
```syntaxe
class NomDeLaClasse:
    def methode(self):
        instructions
objet = NomDeLaClasse()
objet.methode()
```

Ex :
```python
class Chien:
    def aboyer(self):
        return "Wouf"

rex = Chien()
print(rex.aboyer())
```
Résultat :
```tableau
Wouf
```"""),

        ("texte", "Pilier 1 : classes et objets", """Définition
• Une classe est un modèle, un plan de construction. Exemple : le plan d'une voiture.
• Un objet (ou instance) est un exemplaire construit à partir de ce plan. Exemple : votre Toyota, la Honda du voisin.
• Les attributs sont les données de l'objet ; les méthodes sont ses actions.
Chaque objet a ses propres valeurs : deux objets construits sur le même plan sont deux objets différents.

Syntaxe :
```syntaxe
class NomDeLaClasse:
    def __init__(self, parametre):
        self.attribut = parametre
    def methode(self):
        instructions
objet = NomDeLaClasse(valeur)
objet.attribut
objet.methode()
```

Ex :
```python
class Voiture:
    def __init__(self, marque, modele):
        self.marque = marque
        self.modele = modele

    def presenter(self):
        print(f"Je suis une {self.marque} {self.modele}")

v1 = Voiture("Toyota", "Corolla")
v2 = Voiture("Honda", "Civic")
print(v1.marque)
v2.presenter()
```
Résultat :
```tableau
Toyota
Je suis une Honda Civic
```"""),

        ("texte", "Le constructeur __init__ et self", """1. Le constructeur __init__
Définition
Quand on écrit v1 = Voiture("Toyota", "Corolla"), Python fait automatiquement deux choses en coulisses :
• il appelle __new__ pour créer l'objet vide en mémoire ;
• il appelle __init__ avec self = v1 et les autres arguments, pour initialiser ses attributs.
Syntaxe :
```syntaxe
objet = Classe(arg1, arg2)
# ce que Python fait réellement :
objet = Classe.__new__(Classe)
Classe.__init__(objet, arg1, arg2)
```
Ex :
```python
class Voiture:
    def __init__(self, marque, modele):
        self.marque = marque
        self.modele = modele

v1 = Voiture.__new__(Voiture)
Voiture.__init__(v1, "Toyota", "Corolla")
print(v1.marque, v1.modele)
```
Résultat :
```tableau
Toyota Corolla
```

2. self
Définition
self représente l'instance sur laquelle on travaille. Dans __init__, self.marque = marque veut dire : « l'attribut marque de CET objet reçoit la valeur marque ». self est toujours le premier paramètre des méthodes, mais on ne le donne jamais soi-même : Python le passe automatiquement.
Syntaxe :
```syntaxe
def methode(self, parametre):
    self.attribut = parametre
```
Ex :
```python
class Compteur:
    def __init__(self):
        self.valeur = 0

    def ajouter(self):
        self.valeur += 1

a = Compteur()
b = Compteur()
a.ajouter()
a.ajouter()
b.ajouter()
print(a.valeur, b.valeur)
```
Résultat :
```tableau
2 1
```"""),

        ("texte", "Appeler une méthode : par l'instance ou par la classe", """Définition
Une méthode normale, contrairement à __init__, n'est pas appelée automatiquement : il faut l'appeler soi-même. On peut l'appeler par l'instance (self est passé automatiquement) ou par la classe (on passe l'instance soi-même comme self). Dans les deux cas, self représente l'instance, et la méthode peut modifier ses attributs.
• Méthode spéciale __init__ : appelée automatiquement à la création, par Classe(arg1, arg2).
• Méthode normale : instance.methode(arg1, arg2) ou Classe.methode(instance, arg1, arg2).

Syntaxe :
```syntaxe
instance.methode(arg1, arg2)
Classe.methode(instance, arg1, arg2)
```

Ex :
```python
class Voiture:
    def initialiser(self, marque, modele):
        self.marque = marque
        self.modele = modele

v2 = Voiture()
v2.initialiser("Honda", "Civic")
print(v2.marque)
v3 = Voiture()
Voiture.initialiser(v3, "Toyota", "Yaris")
print(v3.marque)
```
Résultat :
```tableau
Honda
Toyota
```"""),

        ("texte", "Attributs d'instance et attributs de classe", """Définition
• Un attribut d'instance appartient à un seul objet. On le crée avec self dans les méthodes.
• Un attribut de classe est partagé par TOUS les objets de la classe. On le déclare directement dans la classe.

Syntaxe :
```syntaxe
class Classe:
    attribut_de_classe = valeur
    def __init__(self, valeur):
        self.attribut_d_instance = valeur
Classe.attribut_de_classe
```

Ex :
```python
class Voiture:
    roues = 4
    nombre = 0

    def __init__(self, marque):
        self.marque = marque
        Voiture.nombre += 1

v1 = Voiture("Toyota")
v2 = Voiture("Honda")
print(v1.roues, v2.roues)
print(v1.marque, v2.marque)
print(Voiture.nombre)
```
Résultat :
```tableau
4 4
Toyota Honda
2
```"""),

        ("code", "Exercice : la classe Rectangle",
         "Complétez la classe Rectangle : __init__ reçoit la longueur et la largeur, et la méthode aire() renvoie longueur × largeur.\nLe programme affiche ensuite l'aire d'un rectangle de 4 sur 5.",
         "class Rectangle:\n    def __init__(self, longueur, largeur):\n        # enregistrez la longueur et la largeur dans self\n        pass\n\n    def aire(self):\n        # renvoyez la longueur multipliée par la largeur\n        pass\n\n\nr = Rectangle(4, 5)\nprint(r.aire())\n",
         "20"),
    ],
    "quiz": [
        ("Quelle est la différence entre une classe et un objet ?", "La classe est le modèle ; l'objet est un exemplaire construit à partir de ce modèle.",
         [("La classe est le plan, l'objet est un exemplaire construit avec ce plan", True),
          ("C'est la même chose", False), ("L'objet est le plan, la classe est l'exemplaire", False)]),
        ("Quels sont les 4 principes de la POO, bâtis sur les classes et les objets ?", "Avec les classes et les objets, ils forment les 5 piliers.",
         [("Héritage, encapsulation, polymorphisme, abstraction", True), ("Variables, conditions, boucles, fonctions", False),
          ("Listes, tuples, ensembles, dictionnaires", False)]),
        ("Que se passe-t-il quand on écrit v1 = Voiture(\"Toyota\", \"Corolla\") ?", "Python appelle __new__ puis __init__ automatiquement.",
         [("Python appelle __new__ puis __init__ automatiquement", True), ("Python appelle seulement les méthodes normales", False),
          ("Rien : il faut appeler __init__ soi-même", False)]),
        ("Que représente self dans une méthode ?", "self est l'instance sur laquelle la méthode est appelée.",
         [("L'instance sur laquelle on travaille", True), ("La classe elle-même", False), ("Le premier argument donné par l'utilisateur", False)]),
        ("v2.initialiser(\"Honda\", \"Civic\") est équivalent à…", "Par la classe, on passe l'instance soi-même comme self.",
         [("Voiture.initialiser(v2, \"Honda\", \"Civic\")", True), ("Voiture.initialiser(\"Honda\", \"Civic\")", False),
          ("initialiser(Voiture, \"Honda\", \"Civic\")", False)]),
        ("roues = 4 est déclaré directement dans la classe Voiture. Que vaut v2.roues ?", "Un attribut de classe est partagé par toutes les instances.",
         [("4, comme pour toutes les voitures", True), ("Une erreur : v2 n'a pas d'attribut roues", False), ("0", False)]),
    ],
}, {
    "titre": "Pilier 2 : l'héritage",
    "lecons": [
        ("texte", "Pilier 2 : l'héritage", """Définition
L'héritage permet de créer une nouvelle classe (la classe fille) à partir d'une classe existante (la classe mère). La classe fille récupère automatiquement les attributs et les méthodes de la mère, et peut en ajouter ou en redéfinir. super() donne accès aux méthodes de la classe mère. Un objet de la classe fille est aussi un objet de la classe mère : isinstance le confirme.

Syntaxe :
```syntaxe
class ClasseFille(ClasseMere):
    def __init__(self, param_mere, param_fille):
        super().__init__(param_mere)
        self.attribut = param_fille
    def methode_redefinie(self):
        instructions
isinstance(objet, ClasseMere)
```

Ex :
```python
class Animal:
    def __init__(self, nom):
        self.nom = nom

    def parler(self):
        return "..."

class Chien(Animal):
    def parler(self):
        return "Wouf"

rex = Chien("Rex")
print(rex.nom)
print(rex.parler())
print(isinstance(rex, Animal))
```
Résultat :
```tableau
Rex
Wouf
True
```

Ex :
```python
class Animal:
    def __init__(self, nom):
        self.nom = nom

class Chat(Animal):
    def __init__(self, nom, couleur):
        super().__init__(nom)
        self.couleur = couleur

tom = Chat("Tom", "gris")
print(tom.nom, tom.couleur)
```
Résultat :
```tableau
Tom gris
```"""),

        ("code", "Exercice : l'héritage",
         "La classe Chien hérite d'Animal. Redéfinissez la méthode parler() dans Chien pour qu'elle renvoie « Wouf ».",
         "class Animal:\n    def parler(self):\n        return \"...\"\n\n\nclass Chien(Animal):\n    # redéfinissez parler() ici\n    pass\n\n\nprint(Chien().parler())\n",
         "Wouf"),
    ],
    "quiz": [
        ("Comment écrire que la classe Chien hérite de la classe Animal ?", "La classe mère se met entre parenthèses.",
         [("class Chien(Animal):", True), ("class Chien extends Animal:", False), ("class Animal(Chien):", False)]),
        ("Que récupère une classe fille ?", "Elle hérite des attributs et des méthodes de la classe mère.",
         [("Les attributs et les méthodes de la classe mère", True), ("Rien : il faut tout réécrire", False),
          ("Seulement les attributs privés", False)]),
        ("À quoi sert super().__init__(nom) dans une classe fille ?", "super() appelle la méthode de la classe mère.",
         [("À appeler le __init__ de la classe mère", True), ("À créer une nouvelle classe", False), ("À supprimer l'objet", False)]),
        ("Chien hérite d'Animal. Que vaut isinstance(Chien(\"Rex\"), Animal) ?", "Un Chien est aussi un Animal.",
         [("True", True), ("False", False), ("une erreur", False)]),
    ],
}, {
    "titre": "Pilier 3 : l'encapsulation",
    "lecons": [
        ("texte", "Pilier 3 : l'encapsulation", """Définition
L'encapsulation consiste à protéger les données d'un objet : on contrôle comment elles sont lues et modifiées, au lieu de laisser tout le monde les changer librement. Python utilise des conventions de nommage :
• nom : attribut public, utilisable partout ;
• _nom : attribut « protégé », une convention qui veut dire « usage interne, n'y touchez pas de l'extérieur » ;
• __nom : attribut « privé » : Python change son nom en coulisses, et on ne peut plus y accéder directement de l'extérieur (erreur AttributeError).
Avec @property, on peut lire une méthode comme un attribut, sans parenthèses.

Syntaxe :
```syntaxe
class Classe:
    def __init__(self, valeur):
        self.__prive = valeur
    def modifier(self, valeur):
        if condition:
            self.__prive = valeur
    @property
    def prive(self):
        return self.__prive
```

Ex :
```python
class Compte:
    def __init__(self, titulaire, solde):
        self.titulaire = titulaire
        self.__solde = solde

    def deposer(self, montant):
        if montant > 0:
            self.__solde += montant

    def solde(self):
        return self.__solde

c = Compte("Samba", 100)
c.deposer(50)
c.deposer(-20)
print(c.solde())
print(hasattr(c, "__solde"))
```
Résultat :
```tableau
150
False
```

Ex :
```python
class Compte:
    def __init__(self, solde):
        self.__solde = solde

    @property
    def solde(self):
        return self.__solde

c = Compte(80)
print(c.solde)
```
Résultat :
```tableau
80
```"""),

        ("code", "Exercice : un dépôt contrôlé",
         "Complétez la méthode deposer() : elle ajoute le montant au solde privé SEULEMENT s'il est positif.\nLe dépôt de -30 doit donc être refusé, et le programme doit afficher 150.",
         "class Compte:\n    def __init__(self, solde):\n        self.__solde = solde\n\n    def deposer(self, montant):\n        # ajoutez montant à self.__solde seulement s'il est positif\n        pass\n\n    def solde(self):\n        return self.__solde\n\n\nc = Compte(100)\nc.deposer(50)\nc.deposer(-30)\nprint(c.solde())\n",
         "150"),
    ],
    "quiz": [
        ("Que signifie un attribut nommé __solde (deux tirets bas) ?", "Les deux tirets bas rendent l'attribut privé.",
         [("Il est privé : on ne peut pas y accéder directement de l'extérieur", True), ("Il est public", False),
          ("Il est partagé par toutes les instances", False)]),
        ("Que signifie un attribut nommé _solde (un seul tiret bas) ?", "C'est une convention : usage interne, mais Python ne bloque rien.",
         [("Une convention : « usage interne, n'y touchez pas »", True), ("Il est totalement inaccessible", False),
          ("Il est supprimé à la fin de la méthode", False)]),
        ("Pourquoi passer par une méthode deposer() plutôt que modifier le solde directement ?", "La méthode peut contrôler la modification, par exemple refuser un montant négatif.",
         [("Pour contrôler la modification (par exemple refuser un montant négatif)", True), ("Pour que le code soit plus long", False),
          ("Parce que Python interdit toute modification", False)]),
        ("À quoi sert @property ?", "Il permet de lire une méthode comme un attribut, sans parenthèses.",
         [("À lire une méthode comme un attribut, sans parenthèses", True), ("À rendre une classe abstraite", False),
          ("À hériter d'une autre classe", False)]),
    ],
}, {
    "titre": "Pilier 4 : le polymorphisme",
    "lecons": [
        ("texte", "Pilier 4 : le polymorphisme", """Définition
Le polymorphisme (« plusieurs formes ») : une même méthode, appelée de la même façon, donne un résultat différent selon l'objet qui l'utilise. Le code qui appelle la méthode n'a pas besoin de savoir de quel objet il s'agit : on peut ajouter un nouveau type d'objet sans le modifier.
Le polymorphisme existe aussi dans Python lui-même : len() marche sur une chaîne, une liste ou un dictionnaire, et + additionne des nombres mais assemble des chaînes.

Syntaxe :
```syntaxe
class ClasseA:
    def methode(self):
        return comportement_A
class ClasseB:
    def methode(self):
        return comportement_B
for objet in [ClasseA(), ClasseB()]:
    objet.methode()
```

Ex :
```python
class Animal:
    def parler(self):
        return "..."

class Chien(Animal):
    def parler(self):
        return "Wouf"

class Chat(Animal):
    def parler(self):
        return "Miaou"

for animal in [Chien(), Chat(), Animal()]:
    print(animal.parler())
```
Résultat :
```tableau
Wouf
Miaou
...
```

Ex :
```python
print(len("abc"), len([1, 2]), len({"a": 1}))
print(2 + 3, "Py" + "thon")
```
Résultat :
```tableau
3 2 1
5 Python
```"""),

        ("code", "Exercice : chaque animal parle à sa façon",
         "Ajoutez la méthode parler() à la classe Chat pour qu'elle renvoie « Miaou ».\nLa boucle doit afficher Wouf puis Miaou, sans être modifiée.",
         "class Animal:\n    def parler(self):\n        return \"...\"\n\n\nclass Chien(Animal):\n    def parler(self):\n        return \"Wouf\"\n\n\nclass Chat(Animal):\n    # ajoutez la méthode parler() ici\n    pass\n\n\nfor animal in [Chien(), Chat()]:\n    print(animal.parler())\n",
         "Wouf\nMiaou"),
    ],
    "quiz": [
        ("Qu'est-ce que le polymorphisme ?", "La même méthode donne un résultat différent selon l'objet.",
         [("Une même méthode qui se comporte différemment selon l'objet", True), ("Une classe qui hérite de plusieurs classes", False),
          ("Un attribut privé", False)]),
        ("Chien et Chat redéfinissent parler(). Qu'affiche : for a in [Chat(), Chien()]: print(a.parler()) ?", "Chaque objet utilise sa propre méthode parler().",
         [("Miaou puis Wouf", True), ("... puis ...", False), ("Wouf puis Miaou", False)]),
        ("Pourquoi le polymorphisme est-il utile ?", "On peut ajouter de nouvelles classes sans changer le code qui les utilise.",
         [("On peut ajouter un nouveau type d'objet sans modifier la boucle qui les utilise", True),
          ("Il rend les attributs privés", False), ("Il empêche l'héritage", False)]),
        ("Lequel est un exemple de polymorphisme intégré à Python ?", "len fonctionne sur des chaînes, des listes, des dictionnaires…",
         [("len() qui marche sur une chaîne, une liste ou un dictionnaire", True), ("print() qui affiche du texte", False),
          ("La boucle while", False)]),
    ],
}, {
    "titre": "Pilier 5 : l'abstraction",
    "lecons": [
        ("texte", "Pilier 5 : l'abstraction", """Définition
L'abstraction consiste à ne garder que l'essentiel : on décrit CE QU'UN objet doit savoir faire, sans dire COMMENT. Une classe abstraite est un « contrat » : toute classe fille DOIT définir ses méthodes abstraites. On ne peut pas créer d'objet à partir d'une classe abstraite (Forme() provoque une erreur TypeError), ni à partir d'une classe fille qui n'a pas défini toutes les méthodes abstraites.

Syntaxe :
```syntaxe
from abc import ABC, abstractmethod
class ClasseAbstraite(ABC):
    @abstractmethod
    def methode(self):
        pass
class ClasseFille(ClasseAbstraite):
    def methode(self):
        return resultat
```

Ex :
```python
from abc import ABC, abstractmethod

class Forme(ABC):
    @abstractmethod
    def aire(self):
        pass

class Carre(Forme):
    def __init__(self, cote):
        self.cote = cote

    def aire(self):
        return self.cote ** 2

class Cercle(Forme):
    def __init__(self, rayon):
        self.rayon = rayon

    def aire(self):
        return 3.14 * self.rayon ** 2

for forme in [Carre(3), Cercle(1)]:
    print(forme.aire())
```
Résultat :
```tableau
9
3.14
```

Ex :
```python
from abc import ABC, abstractmethod

class Forme(ABC):
    @abstractmethod
    def aire(self):
        pass

try:
    Forme()
except TypeError:
    print("Impossible de créer une Forme abstraite")
```
Résultat :
```tableau
Impossible de créer une Forme abstraite
```"""),

        ("code", "Exercice : respecter le contrat",
         "La classe abstraite Forme impose une méthode aire(). Complétez la classe Carre pour qu'elle respecte ce contrat : aire() renvoie le côté au carré.\nLe programme affiche ensuite l'aire d'un carré de côté 3.",
         "from abc import ABC, abstractmethod\n\n\nclass Forme(ABC):\n    @abstractmethod\n    def aire(self):\n        pass\n\n\nclass Carre(Forme):\n    def __init__(self, cote):\n        self.cote = cote\n\n    def aire(self):\n        # renvoyez le côté au carré\n        pass\n\n\nprint(Carre(3).aire())\n",
         "9"),
    ],
    "quiz": [
        ("Quel module de Python sert à créer des classes abstraites ?", "Le module abc fournit ABC et abstractmethod.",
         [("abc (avec ABC et @abstractmethod)", True), ("math", False), ("random", False)]),
        ("Une classe fille de Forme oublie de définir aire(). Que se passe-t-il quand on crée un objet de cette classe ?", "Tant qu'une méthode abstraite n'est pas définie, la classe reste abstraite.",
         [("Une erreur TypeError : la classe est encore abstraite", True), ("L'objet est créé normalement", False),
          ("aire() renvoie 0", False)]),
        ("À quoi sert une classe abstraite ?", "Elle impose un contrat : les méthodes que toute classe fille doit définir.",
         [("À imposer un « contrat » : les méthodes que les classes filles doivent définir", True),
          ("À stocker des données privées", False), ("À rendre le code plus rapide", False)]),
        ("Que se passe-t-il si on fait Forme() alors que Forme est une classe abstraite ?", "On ne peut pas créer d'objet à partir d'une classe abstraite.",
         [("Une erreur TypeError", True), ("Un objet Forme vide est créé", False), ("Python crée un Carre", False)]),
    ],
    "devoir": ("Devoir : la classe CompteBancaire", """Créez une classe CompteBancaire qui applique l'encapsulation.

1. __init__ reçoit le titulaire et un solde de départ ; le solde est un attribut privé (__solde).
2. Une méthode deposer(montant) ajoute le montant, seulement s'il est positif.
3. Une méthode retirer(montant) retire le montant, seulement si le solde est suffisant ; sinon, elle affiche « Solde insuffisant ».
4. Une méthode afficher() affiche le titulaire et le solde.
5. Créez une classe CompteEpargne qui hérite de CompteBancaire et ajoute une méthode ajouter_interets(taux).

Testez vos classes avec deux comptes, et ajoutez un commentaire # pour expliquer chaque partie."""),
}]
