"""Formation JavaScript pour débutants, chapitres 1 à 6 : les instructions de base du langage.

Même structure que le cours de Python (les bases) : une leçon par notion, avec Définition, Syntaxe, Exemple 1,
Exemple 2 ; puis, à la fin de chaque chapitre, « Les exercices sur … » (Exo1, Exo2…) et un exercice de code.
Blocs : ```javascript (code JavaScript coloré), ```html (page HTML), ```tableau (tableaux à chasse fixe).
Exercices de code : ("code", titre, consigne, code de départ, résultat attendu, "javascript"). Le site compare ce
qu'affiche console.log au résultat attendu ; un tableau ou un objet s'affiche en JSON, comme [12,15] ou {"nom":"Awa"}."""

MODULES = [
    # ------------------------------------------------------------------ 1. introduction
    {
        "titre": "JavaScript 1 · Introduction à JavaScript",
        "lecons": [
            ("texte", "Introduction à JavaScript", """Définition :
JavaScript est le langage de programmation des navigateurs web. Il rend les pages interactives : un menu qui s'ouvre, un formulaire vérifié avant l'envoi, un panier qui se met à jour, un compteur qui change quand on clique.

Les trois langages d'une page web
• HTML : le contenu (les titres, les textes, les boutons) ;
• CSS : l'apparence (les couleurs, la mise en page) ;
• JavaScript : le comportement (ce qui se passe quand on clique, qu'on tape, qu'on fait défiler).

Caractéristiques principales

Langage interprété :
Le navigateur lit et exécute le code directement, sans compilation préalable.

Typage dynamique :
On ne déclare pas le type d'une variable : JavaScript le déduit de la valeur.

Partout :
Dans tous les navigateurs, sur les serveurs (avec Node.js), dans les applications mobiles et de bureau.

Attention : JavaScript n'a rien à voir avec Java. Ce sont deux langages différents, malgré leur nom."""),
            ("texte", "Le programme de la formation", """Il est conseillé de connaître les bases du HTML et du CSS (la formation HTML et CSS du site), car JavaScript sert surtout à animer des pages web.

Nous suivrons un programme progressif :
1. les instructions de base : afficher, les variables, les types, les opérateurs, les conditions, les boucles, les fonctions, les tableaux et les objets ;
2. JavaScript dans la page : le DOM (modifier la page) et les événements (réagir aux clics et aux saisies) ;
3. JavaScript moderne : l'asynchrone, les API, le stockage dans le navigateur, les classes et les modules.

Chaque notion suit le même plan : définition, syntaxe, exemples. Chaque chapitre se termine par des exercices, un exercice de code corrigé automatiquement et un quiz. Des devoirs, corrigés par le professeur, vous font construire une vraie application : une liste de tâches (to-do list)."""),
            ("texte", "Où écrire du JavaScript", """Définition :
Le code JavaScript s'écrit dans un fichier .js relié à la page HTML, ou directement dans la page, entre deux balises <script>.

Syntaxe :
```html
<script src="script.js" defer></script>
```
Exemple 1 : un fichier séparé (la bonne pratique)
```html
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Ma page</title>
  <script src="script.js" defer></script>
</head>
<body>
  <h1>Bonjour</h1>
</body>
</html>
```
defer attend que toute la page soit chargée avant d'exécuter le script.

Exemple 2 : directement dans la page
```html
<script>
  console.log("Bonjour depuis la page !");
</script>
```

La console du navigateur
Appuyez sur F12 (ou clic droit, puis « Inspecter ») et ouvrez l'onglet « Console » : on peut y taper du JavaScript, et c'est là que s'affichent les messages et les erreurs.

Sur Batch Code IA, dans les exercices, vous écrivez votre code dans l'éditeur puis vous cliquez sur « Exécuter » : le résultat s'affiche juste en dessous."""),
            ("texte", "La fonction console.log", """Définition :
console.log permet d'afficher une information ou la valeur d'une expression dans la console.

Syntaxe :
```javascript
console.log(valeur1, valeur2, ..., valeurN);
```
Exemple 1 :
```javascript
console.log("Bonjour !");
console.log(42);
```
Résultat :
```tableau
Bonjour !
42
```
Exemple 2 :
```javascript
console.log("Le résultat est", 10 + 5);
```
Résultat :
```tableau
Le résultat est 15
```
Avec plusieurs valeurs séparées par des virgules, console.log les affiche sur la même ligne, séparées par un espace."""),
            ("texte", "Les commentaires et les instructions", """Définition :
Un commentaire est une note pour le développeur : il n'est pas exécuté. Une instruction est un ordre donné à l'ordinateur ; les instructions s'exécutent de haut en bas, une par une.

Syntaxe :
```javascript
// commentaire sur une ligne

/* commentaire
   sur plusieurs lignes */

instruction;
```
Exemple 1 :
```javascript
// afficher un message de bienvenue
console.log("Bienvenue");
```
Exemple 2 :
```javascript
/* ce programme affiche
   deux lignes */
console.log("Ligne 1");  // première ligne
console.log("Ligne 2");  // deuxième ligne
```

À retenir
• chaque instruction se termine par un point-virgule ; ;
• JavaScript distingue les majuscules et les minuscules : console.log fonctionne, Console.Log provoque une erreur."""),
            ("texte", "Les exercices sur l'introduction", """Exo1
Écris un programme en JavaScript qui affiche « Bonjour le monde ! ».

Exo2
Écris un programme qui affiche ton prénom sur une ligne, puis ta ville sur la ligne suivante.

Exo3
Écris un programme qui affiche le résultat de 125 + 375, avec le texte « La somme est » devant, en une seule instruction console.log.

Exo4
Ajoute un commentaire au-dessus de chaque instruction de l'exercice 3 pour expliquer ce qu'elle fait.

Exo5
Ouvre la console de ton navigateur (F12), tape console.log("Je code en JavaScript") et appuie sur Entrée."""),
            ("code", "Code : votre premier programme",
             "Complétez le programme pour qu'il affiche exactement ces trois lignes :\n"
             "Bonjour, JavaScript !\nJ'apprends à coder.\n2026\n"
             "La troisième ligne doit être le nombre 2026, calculé avec l'addition 2000 + 26.",
             """\
console.log("Bonjour, JavaScript !");
// affichez la deuxième ligne

// affichez le résultat de 2000 + 26
""",
             "Bonjour, JavaScript !\nJ'apprends à coder.\n2026", "javascript"),
        ],
    },
    # ------------------------------------------------------------------ 2. variables et types
    {
        "titre": "JavaScript 2 · Les variables et les types de données",
        "lecons": [
            ("texte", "Les variables : let", """Définition :
Une variable est une boîte qui porte un nom et contient une valeur. let déclare une variable dont la valeur peut changer.

Syntaxe :
```javascript
let nomDeLaVariable = valeur;
```
Exemple 1 :
```javascript
let age = 25;
console.log(age);   // 25
```
Exemple 2 :
```javascript
let score = 0;
score = 10;         // la valeur change
score = score + 5;
console.log(score); // 15
```"""),
            ("texte", "Les constantes : const", """Définition :
const déclare une constante : une fois sa valeur donnée, on ne peut plus la remplacer.

Syntaxe :
```javascript
const NOM_OU_nom = valeur;
```
Exemple 1 :
```javascript
const pays = "Sénégal";
console.log(pays);
```
Exemple 2 :
```javascript
const tva = 0.18;
// tva = 0.2;   // erreur : on ne peut pas réaffecter une constante
console.log(1000 * tva);  // 180
```

Quelle déclaration choisir ?
• const par défaut ;
• let seulement si la valeur doit changer (un compteur, un total) ;
• évitez var : c'est l'ancienne façon de déclarer, elle a des comportements surprenants."""),
            ("texte", "Les règles de nommage", """Définition :
Le nom d'une variable doit respecter des règles, et suivre des conventions pour rester lisible.

Syntaxe :
```javascript
let nomEnCamelCase = valeur;
```
Les règles
• lettres, chiffres, _ et $ ;
• ne commence pas par un chiffre ;
• pas d'espace ; pas de mot réservé (let, if, function…).

Exemple 1 : des noms corrects
```javascript
let prixTotal = 1500;
let nombreDEleves = 30;
const _secret = "abc";
```
Exemple 2 : des noms incorrects
```javascript
// let 2eme = 5;        commence par un chiffre
// let prix total = 5;  contient un espace
// let let = 5;         mot réservé
```
Convention : le camelCase (prixTotal, nombreDEleves) et des noms clairs (prixTotal plutôt que p)."""),
            ("texte", "Les types de données et typeof", """Définition :
Chaque valeur a un type. typeof donne le type d'une valeur.

Les types de base
```tableau
Type        Exemple                 Description
string      "Bonjour", 'Dakar'      du texte (une chaîne de caractères)
number      42, 3.14, -7            un nombre, entier ou décimal
boolean     true, false             vrai ou faux
undefined   undefined               une variable déclarée sans valeur
null        null                    « aucune valeur », mis volontairement
```
Syntaxe :
```javascript
typeof valeur
```
Exemple 1 :
```javascript
console.log(typeof "Awa");   // string
console.log(typeof 25);      // number
console.log(typeof true);    // boolean
```
Exemple 2 :
```javascript
let vide;
console.log(vide);           // undefined
console.log(typeof vide);    // undefined
```"""),
            ("texte", "Les chaînes de caractères et la concaténation", """Définition :
Une chaîne de caractères (string) est du texte, écrit entre guillemets doubles "…", simples '…' ou accents graves `…`. La concaténation colle plusieurs chaînes avec le signe +.

Syntaxe :
```javascript
const texte = "chaine1" + "chaine2";
```
Exemple 1 :
```javascript
const prenom = "Awa";
console.log("Bonjour " + prenom + " !");  // Bonjour Awa !
```
Exemple 2 :
```javascript
const ville = "Dakar";
const phrase = "J'habite à " + ville + ".";
console.log(phrase);
```
Pour une phrase qui contient une apostrophe, utilisez les guillemets doubles."""),
            ("texte", "Les gabarits (template literals)", """Définition :
Un gabarit est une chaîne écrite entre accents graves ` ` dans laquelle ${ } insère directement une valeur ou un calcul. C'est la façon moderne et la plus lisible de construire un texte.

Syntaxe :
```javascript
`texte ${expression} texte`
```
Exemple 1 :
```javascript
const prenom = "Awa";
const age = 25;
console.log(`Je m'appelle ${prenom} et j'ai ${age} ans.`);
```
Exemple 2 :
```javascript
const prix = 1500;
const quantite = 3;
console.log(`Total : ${prix * quantite} FCFA`);  // Total : 4500 FCFA
```"""),
            ("texte", "Les méthodes des chaînes", """Définition :
Les chaînes ont des propriétés et des méthodes prêtes à l'emploi pour les mesurer, les transformer et y chercher du texte.

Syntaxe :
```javascript
texte.length
texte.methode(arguments)
```
```tableau
Écriture                     Résultat pour texte = "JavaScript"
texte.length                 10 (le nombre de caractères)
texte.toUpperCase()          JAVASCRIPT
texte.toLowerCase()          javascript
texte.includes("Script")     true
texte.startsWith("Java")     true
texte.slice(0, 4)            Java
texte.replace("Java", "Type")   TypeScript
"  bonjour  ".trim()         bonjour
texte[0]                     J (le premier caractère : les positions commencent à 0)
```
Exemple 1 :
```javascript
const nom = "awa diop";
console.log(nom.toUpperCase());   // AWA DIOP
console.log(nom.length);          // 8
```
Exemple 2 :
```javascript
const email = "  awa@exemple.com ";
const propre = email.trim();
console.log(propre.includes("@"));  // true
```"""),
            ("texte", "Les nombres et l'objet Math", """Définition :
JavaScript n'a qu'un seul type pour tous les nombres, entiers ou décimaux : number. L'objet Math fournit les fonctions mathématiques.

Syntaxe :
```javascript
const nombre = 42;
Math.fonction(nombre);
```
Exemple 1 :
```javascript
const decimal = 3.14;               // le point, pas la virgule
console.log(0.1 + 0.2);             // 0.30000000000000004 (imprécision des décimaux)
console.log((0.1 + 0.2).toFixed(2)); // 0.30
```
Exemple 2 :
```javascript
console.log(Math.round(4.6));    // 5 (arrondi)
console.log(Math.floor(4.6));    // 4 (arrondi vers le bas)
console.log(Math.max(3, 9, 1));  // 9
console.log(Math.sqrt(16));      // 4 (racine carrée)
console.log(Math.random());      // un nombre au hasard entre 0 et 1
```"""),
            ("texte", "Les conversions de type", """Définition :
Convertir, c'est changer le type d'une valeur : un texte en nombre, ou un nombre en texte. C'est indispensable car tout ce que tape un utilisateur est du texte.

Syntaxe :
```javascript
Number(valeur)
parseInt(texte)
parseFloat(texte)
String(valeur)
```
Exemple 1 :
```javascript
const saisie = "25";
console.log(saisie + 5);          // 255 : le + colle les textes !
console.log(Number(saisie) + 5);  // 30
console.log(parseInt("42 ans"));  // 42
```
Exemple 2 :
```javascript
console.log(Number("bonjour"));   // NaN (Not a Number : conversion impossible)
const n = 25;
console.log(String(n) + " ans");  // 25 ans
```"""),
            ("texte", "Les exercices sur les variables et les types", """Exo1
Déclare une constante prenom et une variable age, puis affiche « Je m'appelle … et j'ai … ans. » avec un gabarit.

Exo2
Déclare une variable compteur à 0, ajoute-lui 5, puis 3, et affiche sa valeur finale.

Exo3
Affiche le type (typeof) de ces valeurs : "12", 12, false, et une variable déclarée sans valeur.

Exo4
Avec la chaîne "  Batch Code IA  " : enlève les espaces autour, mets-la en majuscules, puis affiche sa longueur.

Exo5
Les variables a = "10" et b = "5" sont des textes. Affiche a + b, puis la vraie somme 15 en les convertissant en nombres."""),
            ("code", "Code : se présenter avec un gabarit",
             "Avec les constantes prenom et age, et un gabarit (accents graves et ${ }), affichez exactement :\n"
             "Je m'appelle Awa et j'ai 25 ans.\nL'an prochain, j'aurai 26 ans.\n"
             "Le nombre 26 doit être calculé à partir de age.",
             """\
const prenom = "Awa";
const age = 25;

// remplacez ces deux lignes par des gabarits
console.log("Je m'appelle ...");
console.log("L'an prochain ...");
""",
             "Je m'appelle Awa et j'ai 25 ans.\nL'an prochain, j'aurai 26 ans.", "javascript"),
        ],
    },
    # ------------------------------------------------------------------ 3. opérateurs et conditions
    {
        "titre": "JavaScript 3 · Les opérateurs et les conditions",
        "lecons": [
            ("texte", "Les opérateurs arithmétiques", """Définition :
Les opérateurs arithmétiques font des calculs sur les nombres.

Syntaxe :
```javascript
valeur1 operateur valeur2
```
```tableau
Opérateur   Rôle                  Exemple     Résultat
+           addition              7 + 2       9
-           soustraction          7 - 2       5
*           multiplication        7 * 2       14
/           division              7 / 2       3.5
%           reste de la division  7 % 2       1
**          puissance             2 ** 3      8
```
Exemple 1 :
```javascript
const prix = 1500;
const quantite = 4;
console.log(prix * quantite);   // 6000
```
Exemple 2 :
```javascript
const n = 17;
console.log(n % 2);             // 1 : n est impair
console.log(n % 2 === 0);       // false
```"""),
            ("texte", "Les opérateurs d'affectation", """Définition :
Les opérateurs d'affectation modifient la valeur d'une variable à partir de sa valeur actuelle.

Syntaxe :
```javascript
variable += valeur;   // variable = variable + valeur
variable -= valeur;
variable *= valeur;
variable /= valeur;
variable++;           // ajoute 1
variable--;           // retire 1
```
Exemple 1 :
```javascript
let total = 10;
total += 5;    // 15
total *= 2;    // 30
console.log(total);
```
Exemple 2 :
```javascript
let vies = 3;
vies--;
console.log(`Il te reste ${vies} vies.`);  // 2
```"""),
            ("texte", "Les opérateurs de comparaison", """Définition :
Une comparaison compare deux valeurs et donne true (vrai) ou false (faux).

Syntaxe :
```javascript
valeur1 === valeur2
```
```tableau
Opérateur   Signification             Exemple       Résultat
===         strictement égal          5 === 5       true
!==         strictement différent     5 !== "5"     true
>           plus grand que            7 > 3         true
<           plus petit que            7 < 3         false
>=          plus grand ou égal        5 >= 5        true
<=          plus petit ou égal        4 <= 3        false
```
Exemple 1 :
```javascript
const age = 20;
console.log(age >= 18);   // true
```
Exemple 2 : === et non ==
```javascript
console.log(5 == "5");    // true  (le texte "5" est converti : piège !)
console.log(5 === "5");   // false (un nombre n'est pas un texte)
```
Règle simple : utilisez toujours === et !==."""),
            ("texte", "Les opérateurs logiques", """Définition :
Les opérateurs logiques combinent plusieurs conditions.
```tableau
Opérateur   Nom   Vrai quand…
&&          ET    les deux conditions sont vraies
||          OU    au moins une condition est vraie
!           NON   la condition est fausse
```
Syntaxe :
```javascript
condition1 && condition2
condition1 || condition2
!condition
```
Exemple 1 :
```javascript
const age = 20;
const aUnBillet = true;
console.log(age >= 18 && aUnBillet);  // true
console.log(!aUnBillet);              // false
```
Exemple 2 :
```javascript
const jour = "dimanche";
console.log(jour === "samedi" || jour === "dimanche");  // true : c'est le week-end
```

Les valeurs « fausses »
Dans une condition, comptent comme false : false, 0, "" (texte vide), null, undefined et NaN. Toutes les autres valeurs comptent comme true."""),
            ("texte", "Condition simple : if", """Définition :
Une condition simple vérifie une seule situation : le bloc s'exécute uniquement si la condition est vraie. Sinon, rien ne se passe et le programme continue.

Syntaxe :
```javascript
if (condition) {
  instructions;
}
```
Exemple 1 :
```javascript
const age = 18;
if (age >= 18) {
  console.log("Majeur");
}
```
Exemple 2 :
```javascript
const motDePasse = "abc";
if (motDePasse.length < 8) {
  console.log("Mot de passe trop court.");
}
```"""),
            ("texte", "Condition multiple : if else", """Définition :
if else vérifie une condition : si elle est vraie, on exécute le premier bloc ; sinon, le second.

Syntaxe :
```javascript
if (condition) {
  instructions;
} else {
  instructions;
}
```
Exemple 1 :
```javascript
const age = 16;
if (age >= 18) {
  console.log("Majeur");
} else {
  console.log("Mineur");
}
```
Exemple 2 :
```javascript
const temperature = 100;
if (temperature >= 100) {
  console.log("L'eau bout.");
} else {
  console.log("L'eau ne bout pas encore.");
}
```"""),
            ("texte", "Condition multiple : if else if … else", """Définition :
else if teste plusieurs cas les uns après les autres. Le programme vérifie chaque condition dans l'ordre ; dès qu'une est vraie, il exécute son bloc et ignore les suivantes.

Syntaxe :
```javascript
if (condition1) {
  instructions;
} else if (condition2) {
  instructions;
} else {
  instructions;
}
```
Exemple 1 :
```javascript
const temperature = 32;
if (temperature > 30) {
  console.log("Il fait très chaud.");
} else if (temperature > 20) {
  console.log("Il fait bon.");
} else {
  console.log("Il fait frais.");
}
```
Exemple 2 :
```javascript
const note = 13;
if (note >= 16) {
  console.log("Très bien");
} else if (note >= 14) {
  console.log("Bien");
} else if (note >= 12) {
  console.log("Assez bien");
} else {
  console.log("À améliorer");
}
```"""),
            ("texte", "Conditions imbriquées", """Définition :
Une condition imbriquée est une condition placée à l'intérieur d'une autre : la seconde n'est testée que si la première est vraie.

Syntaxe :
```javascript
if (condition1) {
  if (condition2) {
    instructions;
  }
}
```
Exemple 1 :
```javascript
const estConnecte = true;
const estAdmin = false;
if (estConnecte) {
  if (estAdmin) {
    console.log("Bienvenue dans l'administration.");
  } else {
    console.log("Bienvenue sur votre espace.");
  }
}
```
Exemple 2 :
```javascript
const a = 8;
const b = 3;
if (a > 0) {
  console.log("a est positif");
  if (a > b) {
    console.log("a est plus grand que b");
  }
}
```
Attention : trop d'imbrications rendent le code difficile à lire. On peut souvent les remplacer par && ."""),
            ("texte", "Condition ternaire", """Définition :
La condition ternaire choisit entre deux valeurs en une seule ligne, selon qu'une condition est vraie ou fausse.

Syntaxe :
```javascript
condition ? valeurSiVrai : valeurSiFaux
```
Exemple 1 :
```javascript
const age = 16;
const statut = age >= 18 ? "majeur" : "mineur";
console.log(statut);  // mineur
```
Exemple 2 :
```javascript
const n = 7;
console.log(n % 2 === 0 ? "pair" : "impair");  // impair
```"""),
            ("texte", "Condition switch", """Définition :
switch compare une valeur à plusieurs cas possibles. Il remplace une longue suite de else if qui testent la même variable.

Syntaxe :
```javascript
switch (valeur) {
  case cas1:
    instructions;
    break;
  case cas2:
    instructions;
    break;
  default:
    instructions;
}
```
break arrête le switch ; sans lui, l'exécution continue dans le cas suivant. default s'exécute si aucun cas ne correspond.

Exemple 1 :
```javascript
const jour = "samedi";
switch (jour) {
  case "samedi":
  case "dimanche":
    console.log("C'est le week-end !");
    break;
  default:
    console.log("C'est un jour de semaine.");
}
```
Exemple 2 :
```javascript
const choix = 2;
switch (choix) {
  case 1:
    console.log("Nouvelle partie");
    break;
  case 2:
    console.log("Charger une partie");
    break;
  default:
    console.log("Choix inconnu");
}
```"""),
            ("texte", "Les exercices sur les conditions", """Exo1
Écris un programme qui affiche « Positif » uniquement si la variable nombre est supérieure à 0.

Exo2
Écris un programme qui affiche « Majeur » si la variable age est supérieure ou égale à 18, « Mineur » sinon.

Exo3
Écris un programme qui affiche la mention d'une note sur 20 : « Très bien » (≥ 16), « Bien » (≥ 14), « Assez bien » (≥ 12), « Passable » (≥ 10), « Insuffisant » sinon.

Exo4
Avec deux nombres a et b : affiche « a est positif » si a > 0, puis, dans ce même bloc, « a est plus grand que b » si a > b.

Exo5
Avec la condition ternaire, range dans la variable parite « pair » ou « impair » selon le nombre n, puis affiche-la.

Exo6
Avec switch, affiche le nom du jour correspondant à un numéro de 1 à 7 (1 = lundi), et « Numéro invalide » sinon."""),
            ("code", "Code : la mention d'une note",
             "Complétez la fonction mention(note) avec if, else if et else. Elle renvoie :\n"
             "• « Très bien » à partir de 16 ;\n• « Bien » à partir de 14 ;\n• « Assez bien » à partir de 12 ;\n"
             "• « Passable » à partir de 10 ;\n• « Insuffisant » en dessous de 10.",
             """\
function mention(note) {
  // testez de la plus haute mention à la plus basse
  return "Insuffisant";
}

console.log(mention(17));
console.log(mention(12.5));
console.log(mention(8));
""",
             "Très bien\nAssez bien\nInsuffisant", "javascript"),
        ],
    },
    # ------------------------------------------------------------------ 4. boucles
    {
        "titre": "JavaScript 4 · Les boucles",
        "lecons": [
            ("texte", "Les structures répétitives", """Définition :
Une structure répétitive (une boucle) répète un bloc d'instructions plusieurs fois, sans réécrire le code.

JavaScript propose plusieurs boucles :
```tableau
Boucle        Quand l'utiliser
for           le nombre de répétitions est connu (de 1 à 10)
while         on répète tant qu'une condition est vraie
do…while      comme while, mais le bloc s'exécute au moins une fois
for…of        parcourir les éléments d'un tableau ou les lettres d'un texte
```
Exemple :
```javascript
// sans boucle
console.log("Bonjour");
console.log("Bonjour");
console.log("Bonjour");

// avec une boucle
for (let i = 1; i <= 3; i++) {
  console.log("Bonjour");
}
```"""),
            ("texte", "La boucle for", """Définition :
La boucle for est utilisée lorsque le nombre de répétitions est connu à l'avance.

Syntaxe :
```javascript
for (initialisation; condition; mise_a_jour) {
  instructions;
}
```
• initialisation : exécutée une fois, au départ (let i = 0) ;
• condition : testée avant chaque tour ; la boucle s'arrête quand elle devient fausse ;
• mise à jour : exécutée à la fin de chaque tour (i++).

Exemple 1 :
```javascript
for (let i = 1; i <= 5; i++) {
  console.log(`Tour numéro ${i}`);
}
```
Exemple 2 :
```javascript
let somme = 0;
for (let i = 1; i <= 10; i++) {
  somme += i;
}
console.log(somme);  // 55
```"""),
            ("texte", "La boucle for imbriquée", """Définition :
Une boucle for imbriquée est une boucle placée à l'intérieur d'une autre : pour chaque tour de la boucle extérieure, la boucle intérieure fait tous ses tours.

Syntaxe :
```javascript
for (let i = debut; i <= fin; i++) {
  for (let j = debut; j <= fin; j++) {
    instructions;
  }
}
```
Exemple 1 :
```javascript
for (let i = 1; i <= 2; i++) {
  for (let j = 1; j <= 3; j++) {
    console.log(`i = ${i}, j = ${j}`);
  }
}
```
Exemple 2 : les tables de 2 et de 3
```javascript
for (let table = 2; table <= 3; table++) {
  for (let n = 1; n <= 3; n++) {
    console.log(`${table} x ${n} = ${table * n}`);
  }
}
```"""),
            ("texte", "La boucle while", """Définition :
La boucle while est utilisée lorsque le nombre de répétitions n'est pas connu à l'avance : elle répète le bloc tant que la condition est vraie.

Syntaxe :
```javascript
while (condition) {
  instructions;
}
```
Exemple 1 :
```javascript
let compteur = 1;
while (compteur <= 3) {
  console.log(compteur);
  compteur++;
}
```
Exemple 2 :
```javascript
let argent = 1000;
let mois = 0;
while (argent < 2000) {
  argent *= 1.1;   // +10 % par mois
  mois++;
}
console.log(`Il faut ${mois} mois pour doubler la somme.`);
```
Attention à la boucle infinie : si la condition ne devient jamais fausse, la boucle ne s'arrête jamais et la page se fige."""),
            ("texte", "La boucle do…while", """Définition :
La boucle do…while exécute le bloc une première fois, puis le répète tant que la condition est vraie. Le bloc s'exécute donc au moins une fois.

Syntaxe :
```javascript
do {
  instructions;
} while (condition);
```
Exemple 1 :
```javascript
let n = 0;
do {
  console.log(n);
  n++;
} while (n < 3);
```
Exemple 2 :
```javascript
let n = 10;
do {
  console.log("Exécuté une fois, même si la condition est fausse.");
} while (n < 3);
```"""),
            ("texte", "La boucle for…of", """Définition :
La boucle for…of parcourt un à un les éléments d'un tableau, ou les caractères d'un texte.

Syntaxe :
```javascript
for (const element of collection) {
  instructions;
}
```
Exemple 1 :
```javascript
const fruits = ["mangue", "banane", "papaye"];
for (const fruit of fruits) {
  console.log(fruit);
}
```
Exemple 2 :
```javascript
for (const lettre of "Dakar") {
  console.log(lettre);
}
```"""),
            ("texte", "Les structures de contrôle : break et continue", """Définition :
break arrête complètement la boucle. continue arrête seulement le tour en cours et passe au tour suivant.

Syntaxe :
```javascript
for (...) {
  if (condition) {
    break;     // ou continue;
  }
}
```
Exemple 1 : break
```javascript
const nombres = [3, 8, 12, 5, 20];
for (const n of nombres) {
  if (n > 10) {
    console.log(`Premier nombre plus grand que 10 : ${n}`);
    break;
  }
}
```
Exemple 2 : continue
```javascript
for (let i = 1; i <= 6; i++) {
  if (i % 2 === 0) {
    continue;   // on saute les nombres pairs
  }
  console.log(i);  // 1, 3, 5
}
```"""),
            ("texte", "Les exercices sur les boucles", """Exo1
Avec une boucle for, affiche les nombres de 1 à 10.

Exo2
Avec une boucle for, affiche les nombres pairs de 0 à 20.

Exo3
Calcule et affiche la somme des nombres de 1 à 100.

Exo4
Avec deux boucles for imbriquées, affiche les tables de multiplication de 1 à 5 (de 1 x 1 à 5 x 10).

Exo5
Avec une boucle while, compte combien de fois on peut diviser 1000 par 2 avant d'obtenir un nombre inférieur à 1.

Exo6
Avec for…of et continue, affiche toutes les lettres du mot « JavaScript » sauf les « a »."""),
            ("code", "Code : table de multiplication et somme",
             "1. Avec une boucle for, affichez la table de 7, de 7 x 1 à 7 x 5, au format « 7 x 1 = 7 ».\n"
             "2. Avec une deuxième boucle, calculez la somme des nombres de 1 à 100, puis affichez « Somme : 5050 ».",
             """\
// 1. la table de 7, de 1 à 5
for (let i = 1; i <= 5; i++) {
  // affichez la ligne avec un gabarit
}

// 2. la somme de 1 à 100
let somme = 0;

console.log(`Somme : ${somme}`);
""",
             "7 x 1 = 7\n7 x 2 = 14\n7 x 3 = 21\n7 x 4 = 28\n7 x 5 = 35\nSomme : 5050", "javascript"),
        ],
    },
    # ------------------------------------------------------------------ 5. fonctions
    {
        "titre": "JavaScript 5 · Les fonctions",
        "lecons": [
            ("texte", "Qu'est-ce qu'une fonction ?", """Définition :
Une fonction est une boîte magique : on lui donne des valeurs (les paramètres), elle fait un travail, et elle peut rendre un résultat. On l'écrit une seule fois, et on l'utilise (on l'appelle) autant de fois qu'on veut, ce qui évite de répéter le même code.

Exemple :
```javascript
function direBonjour() {
  console.log("Bonjour !");
}

direBonjour();   // Bonjour !
direBonjour();   // Bonjour !
```
JavaScript fournit déjà beaucoup de fonctions (console.log, Math.round, parseInt) ; on apprend ici à créer les siennes."""),
            ("texte", "Définition et appel de la fonction", """Définition :
On définit une fonction avec le mot-clé function, son nom, ses paramètres entre parenthèses, et son code entre accolades. On l'appelle en écrivant son nom suivi des arguments entre parenthèses.

Syntaxe :
```javascript
function nomDeLaFonction(parametre1, parametre2) {
  instructions;
}

nomDeLaFonction(argument1, argument2);
```
Exemple 1 :
```javascript
function saluer(prenom) {
  console.log(`Bonjour ${prenom} !`);
}

saluer("Awa");      // Bonjour Awa !
saluer("Moussa");   // Bonjour Moussa !
```
Exemple 2 :
```javascript
function afficherSomme(a, b) {
  console.log(`${a} + ${b} = ${a + b}`);
}

afficherSomme(3, 4);   // 3 + 4 = 7
```
Le paramètre est le nom dans la définition (prenom) ; l'argument est la valeur donnée à l'appel ("Awa")."""),
            ("texte", "La valeur de retour : return", """Définition :
return renvoie un résultat à l'endroit où la fonction a été appelée, et arrête la fonction. Une fonction sans return renvoie undefined.

Syntaxe :
```javascript
function nomDeLaFonction(parametres) {
  return resultat;
}
```
Exemple 1 :
```javascript
function aire(longueur, largeur) {
  return longueur * largeur;
}

const resultat = aire(5, 3);
console.log(resultat);   // 15
```
Exemple 2 :
```javascript
function estMajeur(age) {
  return age >= 18;
}

if (estMajeur(20)) {
  console.log("Accès autorisé");
}
```"""),
            ("texte", "Les paramètres par défaut", """Définition :
Un paramètre par défaut prend une valeur prévue à l'avance quand l'argument n'est pas donné.

Syntaxe :
```javascript
function nomDeLaFonction(parametre = valeurParDefaut) {
  instructions;
}
```
Exemple 1 :
```javascript
function prixTTC(prixHT, taux = 0.18) {
  return prixHT * (1 + taux);
}

console.log(prixTTC(1000));       // 1180 (taux de 18 %)
console.log(prixTTC(1000, 0.2));  // 1200
```
Exemple 2 :
```javascript
function saluer(prenom = "visiteur") {
  console.log(`Bonjour ${prenom} !`);
}

saluer();        // Bonjour visiteur !
saluer("Fatou"); // Bonjour Fatou !
```"""),
            ("texte", "La portée des variables", """Définition :
La portée d'une variable est la partie du programme où elle existe. Une variable déclarée avec let ou const dans un bloc { } (une fonction, un if, une boucle) n'existe que dans ce bloc : c'est une variable locale. Une variable déclarée en dehors de tout bloc est globale.

Syntaxe :
```javascript
const globale = valeur;

function f() {
  const locale = valeur;
}
```
Exemple 1 :
```javascript
const pays = "Sénégal";        // globale : visible partout

function presenter() {
  const ville = "Thiès";       // locale : visible seulement dans la fonction
  console.log(`${ville}, ${pays}`);
}

presenter();
// console.log(ville);         // erreur : ville n'existe pas ici
```
Exemple 2 :
```javascript
if (true) {
  const message = "dans le bloc";
  console.log(message);
}
// console.log(message);       // erreur : message n'existe que dans le if
```
Bonne pratique : une fonction qui reçoit ses données en paramètres et renvoie un résultat est plus facile à comprendre que si elle utilise des variables globales."""),
            ("texte", "Les fonctions fléchées", """Définition :
Une fonction fléchée (arrow function) est une écriture plus courte d'une fonction, rangée dans une constante. Elle est très utilisée en JavaScript moderne.

Syntaxe :
```javascript
const nomDeLaFonction = (parametre1, parametre2) => {
  return resultat;
};

const raccourci = (parametre) => expression;
```
Avec une seule expression, on supprime les accolades et le return.

Exemple 1 :
```javascript
const carre = (n) => n * n;
console.log(carre(4));   // 16
```
Exemple 2 :
```javascript
const direBonjour = () => console.log("Bonjour !");
const additionner = (a, b) => {
  const somme = a + b;
  return somme;
};

direBonjour();
console.log(additionner(2, 3));  // 5
```"""),
            ("texte", "Les fonctions de rappel (callbacks)", """Définition :
En JavaScript, une fonction est une valeur : on peut la donner en argument à une autre fonction. Une fonction passée en argument s'appelle une fonction de rappel (callback).

Syntaxe :
```javascript
function principale(callback) {
  callback(valeur);
}

principale((valeur) => {
  instructions;
});
```
Exemple 1 :
```javascript
function repeter(fois, action) {
  for (let i = 1; i <= fois; i++) {
    action(i);
  }
}

repeter(3, (numero) => console.log(`Exécution ${numero}`));
```
Exemple 2 :
```javascript
function calculer(a, b, operation) {
  return operation(a, b);
}

console.log(calculer(6, 3, (x, y) => x + y));  // 9
console.log(calculer(6, 3, (x, y) => x * y));  // 18
```
Les callbacks sont partout : les méthodes des tableaux (map, filter), les événements (addEventListener) et les minuteries (setTimeout)."""),
            ("texte", "Les exercices sur les fonctions", """Exo1
Écris une fonction double(n) qui renvoie le double de n, et affiche double(21).

Exo2
Écris une fonction estPair(n) qui renvoie true si n est pair, false sinon.

Exo3
Écris une fonction maximum(a, b) qui renvoie le plus grand des deux nombres, sans utiliser Math.max.

Exo4
Écris une fonction saluer(prenom, langue = "fr") qui affiche « Bonjour prenom » en français, ou « Hello prenom » si langue vaut "en".

Exo5
Réécris les fonctions des exercices 1 et 2 sous forme de fonctions fléchées.

Exo6
Écris une fonction appliquer(nombres, action) qui appelle la fonction action sur chaque nombre du tableau nombres."""),
            ("code", "Code : trois fonctions fléchées",
             "Écrivez trois fonctions fléchées :\n"
             "• carre(n) renvoie n × n ;\n• estPair(n) renvoie true si n est pair (utilisez %) ;\n"
             "• prixTTC(prix, taux = 0.18) renvoie le prix toutes taxes comprises, arrondi avec Math.round.",
             """\
const carre = (n) => 0;
const estPair = (n) => false;
const prixTTC = (prix, taux = 0.18) => prix;

console.log(carre(5));
console.log(estPair(7));
console.log(estPair(10));
console.log(prixTTC(1000));
""",
             "25\nfalse\ntrue\n1180", "javascript"),
        ],
    },
    # ------------------------------------------------------------------ 6. tableaux
    {
        "titre": "JavaScript 6 · Les tableaux",
        "lecons": [
            ("texte", "Créer un tableau et accéder aux éléments", """Définition :
Un tableau (array) range plusieurs valeurs dans une seule variable, dans un ordre précis. Chaque valeur a une position, appelée indice, qui commence à 0.

Syntaxe :
```javascript
const nomDuTableau = [valeur1, valeur2, valeur3];
nomDuTableau[indice]
nomDuTableau.length
```
Exemple 1 :
```javascript
const fruits = ["mangue", "banane", "papaye"];
console.log(fruits[0]);        // mangue
console.log(fruits.length);    // 3
console.log(fruits[fruits.length - 1]);  // papaye (le dernier)
```
Exemple 2 :
```javascript
const notes = [12, 15, 9];
notes[2] = 11;                 // remplacer l'élément d'indice 2
console.log(notes);            // [12, 15, 11]
```"""),
            ("texte", "Ajouter et supprimer des éléments", """Définition :
Les méthodes push, pop, unshift et shift ajoutent ou retirent des éléments au début ou à la fin du tableau. splice retire ou insère à n'importe quelle position.

Syntaxe :
```javascript
tableau.push(valeur);      // ajoute à la fin
tableau.pop();             // retire le dernier
tableau.unshift(valeur);   // ajoute au début
tableau.shift();           // retire le premier
tableau.splice(indice, nombreASupprimer);
```
Exemple 1 :
```javascript
const fruits = ["mangue", "banane"];
fruits.push("orange");
fruits.unshift("citron");
console.log(fruits);   // ["citron", "mangue", "banane", "orange"]
```
Exemple 2 :
```javascript
const lettres = ["a", "b", "c", "d"];
lettres.pop();          // retire "d"
lettres.splice(1, 1);   // retire 1 élément à l'indice 1 ("b")
console.log(lettres);   // ["a", "c"]
```
Un tableau déclaré avec const peut être modifié : on change son contenu, on ne le remplace pas."""),
            ("texte", "Rechercher dans un tableau", """Définition :
includes vérifie si une valeur est présente ; indexOf donne sa position (-1 si elle est absente) ; slice extrait une partie ; join assemble les éléments en un texte.

Syntaxe :
```javascript
tableau.includes(valeur)
tableau.indexOf(valeur)
tableau.slice(debut, fin)
tableau.join(separateur)
```
Exemple 1 :
```javascript
const villes = ["Dakar", "Thiès", "Saint-Louis"];
console.log(villes.includes("Thiès"));  // true
console.log(villes.indexOf("Thiès"));   // 1
console.log(villes.indexOf("Paris"));   // -1
```
Exemple 2 :
```javascript
const lettres = ["a", "b", "c", "d"];
console.log(lettres.slice(1, 3));   // ["b", "c"] (de l'indice 1 à 3 non compris)
console.log(lettres.join(" - "));   // a - b - c - d
```"""),
            ("texte", "Parcourir un tableau : forEach", """Définition :
forEach appelle une fonction pour chaque élément du tableau. La fonction reçoit l'élément, et son indice.

Syntaxe :
```javascript
tableau.forEach((element, indice) => {
  instructions;
});
```
Exemple 1 :
```javascript
const eleves = ["Awa", "Moussa", "Fatou"];
eleves.forEach((eleve, indice) => {
  console.log(`${indice + 1}. ${eleve}`);
});
```
Résultat :
```tableau
1. Awa
2. Moussa
3. Fatou
```
Exemple 2 :
```javascript
const prix = [100, 250, 400];
let total = 0;
prix.forEach((p) => {
  total += p;
});
console.log(total);   // 750
```"""),
            ("texte", "Transformer un tableau : map", """Définition :
map crée un nouveau tableau en appliquant une fonction à chaque élément. Le tableau d'origine ne change pas.

Syntaxe :
```javascript
const nouveau = tableau.map((element) => transformation);
```
Exemple 1 :
```javascript
const prix = [1000, 2500, 400];
const doubles = prix.map((p) => p * 2);
console.log(doubles);   // [2000, 5000, 800]
```
Exemple 2 :
```javascript
const noms = ["awa", "moussa"];
console.log(noms.map((nom) => nom.toUpperCase()));   // ["AWA", "MOUSSA"]
```"""),
            ("texte", "Filtrer un tableau : filter et find", """Définition :
filter crée un nouveau tableau avec seulement les éléments pour lesquels la fonction renvoie true. find renvoie le premier élément qui convient (ou undefined).

Syntaxe :
```javascript
const garde = tableau.filter((element) => condition);
const premier = tableau.find((element) => condition);
```
Exemple 1 :
```javascript
const notes = [12, 8, 15, 6, 19];
const admis = notes.filter((note) => note >= 10);
console.log(admis);   // [12, 15, 19]
```
Exemple 2 :
```javascript
const notes = [12, 8, 15, 6, 19];
console.log(notes.find((note) => note < 10));   // 8
console.log(notes.some((note) => note === 20)); // false : au moins une vaut 20 ?
console.log(notes.every((note) => note >= 0));  // true : toutes sont positives ?
```"""),
            ("texte", "Réduire un tableau : reduce", """Définition :
reduce parcourt le tableau pour calculer une seule valeur : une somme, un maximum, un total. La fonction reçoit l'accumulateur (le résultat en cours) et l'élément courant ; le second argument de reduce est la valeur de départ.

Syntaxe :
```javascript
const resultat = tableau.reduce((accumulateur, element) => nouvelAccumulateur, valeurDeDepart);
```
Exemple 1 :
```javascript
const notes = [12, 8, 15, 6, 19];
const total = notes.reduce((somme, note) => somme + note, 0);
console.log(total);                  // 60
console.log(total / notes.length);   // 12 (la moyenne)
```
Exemple 2 : enchaîner filter et reduce
```javascript
const notes = [12, 8, 15, 6, 19];
const totalAdmis = notes
  .filter((n) => n >= 10)
  .reduce((somme, n) => somme + n, 0);
console.log(totalAdmis);   // 46
```"""),
            ("texte", "Trier un tableau : sort", """Définition :
sort trie le tableau et le modifie. Sans fonction de comparaison, il trie comme du texte ; pour des nombres, il faut toujours donner une fonction de comparaison.

Syntaxe :
```javascript
tableau.sort();                    // texte : ordre alphabétique
tableau.sort((a, b) => a - b);     // nombres : ordre croissant
tableau.sort((a, b) => b - a);     // nombres : ordre décroissant
```
Exemple 1 :
```javascript
const villes = ["Thiès", "Dakar", "Kaolack"];
villes.sort();
console.log(villes);   // ["Dakar", "Kaolack", "Thiès"]
```
Exemple 2 :
```javascript
const nombres = [10, 2, 33, 4];
nombres.sort();
console.log(nombres);   // [10, 2, 33, 4] : trié comme du texte, piège !
nombres.sort((a, b) => a - b);
console.log(nombres);   // [2, 4, 10, 33]
```"""),
            ("texte", "Les exercices sur les tableaux", """Exo1
Crée un tableau de cinq prénoms, puis affiche le premier, le dernier et le nombre d'éléments.

Exo2
Ajoute un prénom à la fin et un autre au début du tableau, puis retire le dernier. Affiche le tableau.

Exo3
Avec le tableau [4, 9, 16, 25], crée avec map le tableau des racines carrées (Math.sqrt).

Exo4
Avec le tableau [3, 12, 7, 20, 15], garde avec filter les nombres supérieurs à 10.

Exo5
Avec reduce, calcule le produit des nombres [1, 2, 3, 4, 5] (le résultat est 120).

Exo6
Trie le tableau [45, 3, 18, 100, 7] du plus grand au plus petit."""),
            ("code", "Code : statistiques des notes",
             "Avec le tableau notes :\n"
             "• calculez la moyenne avec reduce, et affichez-la ;\n"
             "• créez le tableau admis des notes supérieures ou égales à 10 avec filter, et affichez-le ;\n"
             "• affichez la meilleure note avec Math.max(...notes).",
             """\
const notes = [12, 8, 15, 19, 10];

const moyenne = 0;   // utilisez reduce, puis divisez par notes.length
const admis = [];    // utilisez filter

console.log(moyenne);
console.log(admis);
console.log(0);      // la meilleure note
""",
             "12.8\n[12,15,19,10]\n19", "javascript"),
        ],
    },
]
