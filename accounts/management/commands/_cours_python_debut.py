"""Début du cours complet de Python (chapitres 1 et 2) : texte repris du PDF « cours_python_2026 », pages 4 à 65.

Le texte est celui du PDF ; seules les erreurs techniques et quelques fautes de frappe évidentes sont corrigées.
Les blocs ```python (exemples, exécutés par les tests), ```syntaxe (colorés, non exécutés) et ```tableau
sont affichés par le filtre lecon_html.
Une leçon est ("texte", titre, contenu) ou ("code", titre, consigne, code_de_depart, sortie_attendue).
"""

MODULES = []

# ---------------------------------------------------------------- 1. introduction (PDF p. 4 à 27)
MODULES.append({
    "titre": "Introduction à Python",
    "lecons": [
        ("texte", "Introduction à Python", """Définition :
Python est un langage de programmation interprété, polyvalent et orienté objet, reconnu pour sa syntaxe claire et intuitive qui favorise la lisibilité du code et permet aux développeurs de se concentrer sur la logique plutôt que sur la complexité de la syntaxe.

Caractéristiques principales

Langage interprété :
Pas de compilation préalable, le code peut être exécuté directement.

Multi-paradigme :
Supporte la programmation impérative, fonctionnelle, orientée objet et plus.

Typage dynamique :
Les variables n'ont pas besoin d'être déclarées avec un type précis.

Extensible et portable :
Fonctionne sur de nombreuses plateformes et peut s'intégrer à d'autres langages (comme C ou Java).

Grande communauté :
Immense écosystème avec des milliers de bibliothèques (NumPy, Pandas, TensorFlow, Flask, etc.)."""),

        ("texte", "Pourquoi apprendre Python", """1- Python est un langage interprété
Pour les autres langages de programmation comme C, C++, Rust, Go, Swift, Java, Kotlin, Fortran, Ada, il faut écrire les instructions, ensuite compiler et exécuter le code :
code → Compiler → Exécuter

Avec Python, pas besoin de compiler — écris, lance, et vois les résultats instantanément :
code → (pas de compilation) → Exécuter

2- La simplicité de la syntaxe
La syntaxe de Python est très simple et facile à comprendre.
Exemple : afficher le message « Hello World ».
```python
print("Hello World")
```

3- La polyvalence incroyable
Python est utilisé en : développement web, intelligence artificielle, analyse de données, automatisation, jeux vidéo, et même pour piloter des robots.
Une seule langue, une infinité d'usages !

Web
• Créer des sites web dynamiques – avec des frameworks comme Django ou Flask.
• Gérer les bases de données – connexion, lecture, écriture (ex : SQLite, PostgreSQL).
• Traiter les formulaires et les utilisateurs – inscription, connexion, gestion des sessions.
• Développer des APIs – pour que d'autres applications ou sites utilisent tes données.
• Automatiser certaines tâches côté serveur – envoi d'emails, traitement d'images.

IA
• Manipulation des données
• Apprentissage automatique (Machine Learning)
• Apprentissage profond (Deep Learning)
• Traitement du langage naturel (NLP)
• Vision par ordinateur (Computer Vision)
• Automatisation et prototypage rapide

Jeux
• Programmation des jeux
• Programmer la logique du jeu
• Intelligence artificielle
• Tester les idées rapidement

Les librairies utilisées dans chaque domaine
• Analyse de données et science des données
• Développement web (avec Django, Flask)
• Intelligence artificielle et apprentissage automatique
• Automatisation de tâches et scripting
• Développement de jeux ou d'applications GUI"""),

        ("texte", "Python dans le domaine scientifique", """4- Domaine scientifique : Python est utilisé en :

Dans le domaine du calcul mathématique
Calculer – Résoudre – Analyser – Représenter graphiquement.
1) Faire des calculs numériques
• Additions, multiplications • Puissances • Racines carrées • Logarithmes • Calculs avec de grands nombres
Avec par exemple : NumPy
2) Faire de l'algèbre
• Résolution d'équations • Systèmes d'équations • Calcul matriciel • Déterminants
Avec : SymPy
3) Statistiques et probabilités
• Moyenne • Variance • Écart-type • Régression
Avec : SciPy
4) Tracer des fonctions mathématiques
• Courbes • Fonctions trigonométriques • Graphiques
Avec : Matplotlib

Dans le domaine de la chimie
1) Analyser des données expérimentales
Exemple : résultats d'expériences, mesures de pH, concentrations, température, vitesse de réaction.
Avec des bibliothèques comme : NumPy, Pandas, Matplotlib
2) Faire des simulations chimiques
Python peut simuler : réactions chimiques, structures moléculaires, mouvements d'atomes.
Avec par exemple : RDKit, PySCF
3) Chimie computationnelle
Calculer : l'énergie d'une molécule, la stabilité d'un composé, les interactions entre molécules.

Dans l'astronomie
Astropy est utilisé dans le domaine de l'astronomie et de l'astrophysique.

Dans la biologie
Biopython est utilisé dans les domaines de : la biologie, la biochimie, la biologie moléculaire, la bioinformatique, la recherche médicale, la génétique.
Biopython permet par exemple de :
• Lire et analyser des séquences ADN
• Traduire une séquence ADN en protéine
• Comparer des séquences biologiques
• Manipuler des fichiers biologiques (FASTA, GenBank, etc.)

5- Multi-paradigme
Programme impérative · Programme fonctionnelle · Programme orienté objet"""),

        ("texte", "Le programme de la formation", """Dans le cadre de cette formation, nous suivrons un programme structuré et progressif. Nous débuterons par les bases essentielles de la programmation : les variables, les conditions, les boucles, les fonctions et les modules. Une fois ces fondations posées, nous aborderons la programmation orientée objet (POO), en découvrant les notions de classes, d'héritage et d'encapsulation.

Ensuite, nous explorerons le monde de la science des données, ainsi que le développement web. Enfin, nous terminerons par une immersion dans le domaine passionnant de l'intelligence artificielle.

Pour la première partie de cette formation, nous allons utiliser un programme progressif."""),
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

# ---------------------------------------------------------------- 2. données et variables (PDF p. 40 à 65)
MODULES.append({
    "titre": "Données et variables",
    "lecons": [
        ("texte", "Notion de données en Python", """1- Qu'est-ce qu'une donnée ?
Une donnée est une valeur brute que l'on manipule dans un programme informatique.
Elle peut être un nombre, une phrase (texte), un booléen (vrai ou faux), etc.
Ex :
```tableau
nbre    : 255
texte   : bonjour
booléen : (vrai ou faux)
```

2. Types de données de base en Python
```tableau
Type       Exemple               Description simple
int        5, -3, 42             Nombre entier
float      3.14, 0.0, -12.5      Nombre à virgule
str        "Bonjour", 'Python'   Chaîne de caractères (texte)
bool       True, False           Booléen (vrai ou faux)
NoneType   None                  Absence de valeur
```"""),

        ("texte", "Les variables : déclarer, affecter et utiliser", """Comment déclarer, affecter et utiliser une variable en Python ?

Syntaxe :
```syntaxe
Nom_Variable = valeur
```
Ex :
```python
age = 20
temperature = 36.5
prix = 1999.99
booleen = True
```
Que age, temperature, prix, booleen soient de type int, float, bool ou string (str), Python s'occupera de ça pour nous.

Affectation d'une variable
L'affectation d'une variable, c'est l'action de donner une valeur à une variable. En Python, on utilise l'opérateur égal « = » pour faire l'affectation.
Ex :
```python
nom = "python"
age = 20
Numero = 72_74_78_86
```
Le symbole « = » (attention, ce n'est pas une égalité mathématique).
En Python, « = » signifie « prend ce qui est à droite et place-le dans la variable à gauche ».

Les autres syntaxes de l'affectation

1- L'affectation multiple
Syntaxe :
```syntaxe
variable1, variable2, variable… = valeur1, valeur2, …
```
Ex :
```python
a, b, c = 10, 20, 30
```
Ici : a reçoit 10, b reçoit 20, c reçoit 30.

2- L'affectation en chaîne
Syntaxe :
```syntaxe
variable1 = variable2 = variable… = valeur
```
Ex :
```python
x = y = z = 100
```
Ici : x reçoit 100, y reçoit 100, z reçoit 100.

Déclaration
En Python, la syntaxe pour créer (ou déclarer) une variable est extrêmement simple : tu n'as pas besoin de spécifier le type int, float, bool, str, double comme dans certains autres langages. Tu nommes ta variable, tu mets un signe égal =, et tu lui affectes une valeur.

Utilisation des variables
C'est quand on utilise la variable pour faire quelque chose :
Ex :
```python
prix = 5000
quantite = 3
total = prix * quantite
print(total)
```"""),

        ("texte", "Les méthodes d'affectation", """La liste de toutes les méthodes d'affectation en Python.
```tableau
Opérateur  Exemple    Équivalent    Description
=          x = 5      affectation   Attribue une valeur à la variable
+=         x += 3     x = x + 3     Ajoute une valeur à la variable existante
-=         x -= 2     x = x - 2     Soustrait une valeur à la variable
*=         x *= 4     x = x * 4     Multiplie la variable par une valeur
/=         x /= 2     x = x / 2     Divise la variable par une valeur
//=        x //= 2    x = x // 2    Effectue une division entière puis affecte le résultat
%=         x %= 3     x = x % 3     Affecte le reste de la division (modulo)
**=        x **= 2    x = x ** 2    Élève la variable à la puissance indiquée
&=         x &= 3     x = x & 3     Effectue un ET binaire entre x et la valeur
|=         x |= 2     x = x | 2     Effectue un OU binaire entre x et la valeur
^=         x ^= 2     x = x ^ 2     Effectue un OU exclusif (XOR) binaire
<<=        x <<= 1    x = x << 1    Décale les bits de x vers la gauche
>>=        x >>= 1    x = x >> 1    Décale les bits de x vers la droite
```"""),

        ("texte", "Différence entre données et variables", """3- Différence entre donnée et variable en Python :

Une donnée est une valeur brute, comme "Bonjour" ou 42.
Ex :
```python
print("Bonjour")
print(42)
```

Une variable est un nom (comme message ou age) qu'on utilise pour stocker cette donnée en mémoire.
Ex :
```python
nombre = 42
```
nombre est la variable, 42 est la donnée.

En d'autres termes
Une donnée, c'est le contenu : comme un chiffre (25) ou un mot ("Python").
Une variable, c'est le contenant : une boîte étiquetée qui garde cette donnée."""),

        ("texte", "Les règles de nommage des variables", """Règles de nommage de base en Python
• Elle doit commencer par une lettre (a–z, A–Z) ou par un underscore _
• Elle peut ensuite contenir des lettres, des chiffres (0–9) et des underscores
• La casse est prise en compte : nom et Nom sont deux variables différentes
• Elle ne peut pas commencer par un chiffre
• Elle ne doit pas contenir d'espaces, de tirets (-) ni de caractères spéciaux comme @, !, etc.
• Elle ne doit pas porter le nom d'un mot réservé ou d'une fonction de Python : def, try, for, print, input…"""),

        ("texte", "Les commentaires en Python", """Comment faire les commentaires en Python

Pour faire les commentaires en Python, on a deux manières :
• pour une seule ligne, on utilise le # ;
• pour plusieurs lignes, on utilise 3 guillemets simples ou doubles.

Syntaxe :
```syntaxe
# votre commentaire
\"\"\" votre commentaire \"\"\"
''' votre commentaire '''
```"""),

        ("texte", "Les chaînes de caractères", """Les notions de base à connaître sur les chaînes de caractères.

Voici les 4 manières d'écrire une chaîne de caractères (string) en Python, syntaxe exacte :
```syntaxe
' votre Texte '
''' votre Texte '''
" votre chaine de caractère ou Texte "
\"\"\" votre chaine de caractère ou Texte \"\"\"
```
NB : le texte qui est à l'intérieur est considéré comme une chaîne de caractères, y compris les nombres.

Si le texte contient le même guillemet que celui qui l'entoure, la chaîne se termine trop tôt :
```syntaxe
' votre ' Texte '
" votre chaine de " caractère ou Texte "
```
On le précède alors d'une barre oblique inversée \\ :
```python
print(' votre \\' Texte ')
print(" votre chaine de \\" caractère ou Texte ")
```"""),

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
