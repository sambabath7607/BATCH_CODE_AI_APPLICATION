"""Formation HTML et CSS pour débutants complets, chapitres 7 à 11 : le CSS.

Les exercices CSS reçoivent une page HTML (le contexte) que l'élève met en forme ; l'aperçu s'affiche en direct."""

PAGE_CARTE = """<h1>Awa Diop</h1>
<p class="metier">Développeuse web débutante</p>
<p>J'apprends le HTML et le CSS sur Batch Code IA.</p>
<p id="contact">Contact : awa@exemple.com</p>"""

PAGE_BOITES = """<div class="carte">
  <h2>HTML</h2>
  <p>Le contenu et la structure de la page.</p>
</div>
<div class="carte">
  <h2>CSS</h2>
  <p>L'apparence : couleurs, marges, mise en page.</p>
</div>"""

PAGE_MENU = """<nav class="menu">
  <a href="#">Accueil</a>
  <a href="#">Projets</a>
  <a href="#">Contact</a>
</nav>
<section class="cartes">
  <div class="carte">Projet 1</div>
  <div class="carte">Projet 2</div>
  <div class="carte">Projet 3</div>
</section>"""

PAGE_RESPONSIVE = """<header class="entete">
  <h1>Mon portfolio</h1>
</header>
<section class="cartes">
  <article class="carte">Projet 1</article>
  <article class="carte">Projet 2</article>
  <article class="carte">Projet 3</article>
</section>"""

MODULES = [
    {
        "titre": "CSS 1 · Premiers pas en CSS",
        "lecons": [
            ("texte", "Qu'est-ce que le CSS ?", """Définition
CSS signifie Cascading Style Sheets, « feuilles de style en cascade ». Le HTML dit ce qu'est le contenu ; le CSS dit à quoi il ressemble : couleurs, tailles, polices, espacements, disposition.

Un même HTML peut avoir des apparences complètement différentes selon le CSS qu'on lui applique.

Syntaxe
Une règle CSS se compose d'un sélecteur (ce qu'on vise) et de déclarations (ce qu'on change) entre accolades.
```css
selecteur {
  propriete: valeur;
}
```
• chaque déclaration : une propriété, deux-points, une valeur, et un point-virgule à la fin ;
• on peut écrire plusieurs déclarations dans la même règle.

Exemple
```css
h1 {
  color: blue;
  font-size: 40px;
}
```
Tous les titres <h1> de la page seront bleus et mesureront 40 pixels."""),
            ("texte", "Les trois façons d'ajouter du CSS", """1. Le fichier externe (la bonne pratique)
On écrit le CSS dans un fichier à part, par exemple style.css, et on le relie à la page dans le <head> :
```html
<head>
  <meta charset="utf-8">
  <title>Mon site</title>
  <link rel="stylesheet" href="style.css">
</head>
```
Avantage : un seul fichier de style pour toutes les pages du site. On change une couleur à un endroit, et tout le site change.

2. La balise style dans le head
```html
<head>
  <style>
    p { color: gray; }
  </style>
</head>
```
Pratique pour un essai rapide, mais le style ne sert qu'à cette page.

3. L'attribut style sur une balise
```html
<p style="color: red;">Attention !</p>
```
À éviter : le style est mélangé au contenu, et il faut le répéter partout.

Les commentaires en CSS
```css
/* Ceci est un commentaire CSS */
```"""),
            ("texte", "Les couleurs", """Définition
Deux propriétés de base :
• color : la couleur du texte ;
• background-color : la couleur du fond.

Les façons d'écrire une couleur
```tableau
Écriture        Exemple                 Remarque
nom             red, navy, tomato       environ 140 noms en anglais
hexadécimal     #1e90ff                 le plus utilisé (# + 6 chiffres/lettres)
rgb             rgb(30, 144, 255)       rouge, vert, bleu, de 0 à 255
rgba            rgba(0, 0, 0, 0.5)      la 4e valeur est l'opacité (0 à 1)
```

Exemples
```css
body {
  background-color: #f5f5f5;
  color: #222222;
}

h1 {
  color: tomato;
}

.alerte {
  background-color: rgba(255, 0, 0, 0.1);
  color: rgb(180, 0, 0);
}
```

Astuce : les éditeurs comme Visual Studio Code affichent un petit carré de la couleur, et des sites gratuits (« color picker ») donnent le code hexadécimal de n'importe quelle couleur."""),
            ("code", "Exercice : vos premières couleurs",
             "La page HTML à mettre en forme est affichée au-dessus de l'éditeur. Écrivez le CSS pour :\n"
             "• donner un fond gris clair à la page (body) ;\n"
             "• mettre le titre h1 dans la couleur de votre choix ;\n"
             "• mettre les paragraphes (p) en gris foncé.",
             "body {\n  /* fond gris clair */\n}\n\nh1 {\n  /* couleur du titre */\n}\n",
             "", "css", PAGE_CARTE),
        ],
    },
    {
        "titre": "CSS 2 · Les sélecteurs et le texte",
        "lecons": [
            ("texte", "Les sélecteurs de base", """Définition
Le sélecteur choisit les éléments HTML auxquels la règle s'applique.

Les trois principaux
```tableau
Sélecteur   Écriture    Vise
balise      p           tous les paragraphes
classe      .carte      tous les éléments avec class="carte"
id          #contact    l'unique élément avec id="contact"
```

Exemples
```html
<p>Un paragraphe.</p>
<p class="important">Un paragraphe important.</p>
<p id="pied">Le dernier paragraphe.</p>
```
```css
p { color: gray; }
.important { font-weight: bold; }
#pied { font-size: 12px; }
```

Plusieurs sélecteurs à la fois
On les sépare par une virgule :
```css
h1, h2, h3 {
  color: navy;
}
```

Le sélecteur descendant
Un espace veut dire « à l'intérieur de » :
```css
nav a {
  color: white;
}
```
Seuls les liens qui sont dans le <nav> deviennent blancs.

Le sélecteur universel
* vise tous les éléments de la page."""),
            ("texte", "La cascade, l'héritage et la priorité", """L'héritage
Certaines propriétés (couleur, police, taille du texte) se transmettent des parents aux enfants. Si on écrit :
```css
body {
  font-family: Arial, sans-serif;
  color: #333;
}
```
tout le texte de la page en hérite, sans le répéter partout.

La cascade
Quand deux règles visent le même élément, la règle écrite en dernier l'emporte :
```css
p { color: blue; }
p { color: green; }  /* les paragraphes seront verts */
```

La priorité (spécificité)
Plus un sélecteur est précis, plus il est prioritaire, quel que soit l'ordre :
```tableau
Priorité   Sélecteur
faible     balise (p)
moyenne    classe (.important)
forte      id (#pied)
```
```css
.important { color: red; }
p { color: blue; }
```
Un <p class="important"> sera rouge : la classe est plus précise que la balise.

Conseil : utilisez surtout les classes. Elles sont réutilisables et faciles à gérer."""),
            ("texte", "Mettre en forme le texte", """Les propriétés du texte
```tableau
Propriété         Rôle                    Exemples de valeurs
font-family       la police               Arial, "Times New Roman", sans-serif
font-size         la taille               16px, 1.5rem
font-weight       l'épaisseur             normal, bold, 700
font-style        l'italique              normal, italic
text-align        l'alignement            left, center, right, justify
text-decoration   souligné / barré        none, underline, line-through
text-transform    la casse                uppercase, lowercase, capitalize
line-height       l'interligne            1.5
letter-spacing    l'espace entre lettres  1px
```

Exemple
```css
body {
  font-family: "Segoe UI", Arial, sans-serif;
  line-height: 1.6;
}

h1 {
  text-align: center;
  text-transform: uppercase;
  letter-spacing: 2px;
}

a {
  text-decoration: none;
}
```

Les polices de secours
Dans font-family, on donne plusieurs polices : si la première n'existe pas sur l'ordinateur du visiteur, le navigateur prend la suivante. On termine par une famille générique : sans-serif (sans empattements), serif (avec empattements) ou monospace (chasse fixe).

Google Fonts
Le site gratuit fonts.google.com propose des centaines de polices : il donne une ligne <link> à coller dans le <head>, puis le nom à utiliser dans font-family."""),
            ("texte", "Les unités de mesure", """Définition
Les tailles en CSS s'écrivent avec une unité, collée au nombre (16px, sans espace).

Les plus utiles
```tableau
Unité   Signification                                Usage conseillé
px      pixel, taille fixe                           bordures, petits détails
%       pourcentage de l'élément parent              largeurs
rem     multiple de la taille de base (16px)         textes, marges
em      multiple de la taille du texte du parent     espacements liés au texte
vw      1 % de la largeur de l'écran                 grands titres
vh      1 % de la hauteur de l'écran                 sections plein écran
```

Exemples
```css
html { font-size: 16px; }   /* la taille de base */
p    { font-size: 1rem; }   /* 16px */
h1   { font-size: 2.5rem; } /* 40px */
.bandeau { height: 100vh; } /* toute la hauteur de l'écran */
img { width: 100%; }        /* toute la largeur du parent */
```

Pourquoi rem plutôt que px pour le texte ? Si le visiteur agrandit le texte dans les réglages de son navigateur, les tailles en rem suivent ; celles en px, non."""),
            ("texte", "Les pseudo-classes : hover et compagnie", """Définition
Une pseudo-classe vise un élément dans un état particulier. Elle s'écrit avec deux-points après le sélecteur.

Les plus courantes
```tableau
Pseudo-classe    L'élément…
:hover           est survolé par la souris
:focus           est sélectionné (champ où l'on écrit)
:visited         est un lien déjà visité
:first-child     est le premier enfant de son parent
:nth-child(2)    est le 2e enfant (odd = impairs, even = pairs)
```

Exemples
```css
a:hover {
  color: tomato;
  text-decoration: underline;
}

input:focus {
  border-color: royalblue;
}

/* une ligne sur deux en gris dans un tableau */
tr:nth-child(even) {
  background-color: #f0f0f0;
}
```

La transition
Pour un changement en douceur plutôt que brutal :
```css
a {
  color: navy;
  transition: color 0.3s;
}
a:hover {
  color: tomato;
}
```"""),
            ("code", "Exercice : sélecteurs et texte",
             "Mettez en forme la carte de visite :\n"
             "• toute la page en police sans-serif ;\n"
             "• le h1 centré et en majuscules ;\n"
             "• la classe .metier en italique et en gris ;\n"
             "• l'id #contact en gras.",
             "body {\n  font-family: Arial, sans-serif;\n}\n\nh1 {\n  /* centré, majuscules */\n}\n\n"
             "/* la classe metier */\n\n/* l'id contact */\n",
             "", "css", PAGE_CARTE),
        ],
    },
    {
        "titre": "CSS 3 · Le modèle de boîte",
        "lecons": [
            ("texte", "Chaque élément est une boîte", """Définition
Pour le navigateur, chaque élément HTML est une boîte rectangulaire. Cette boîte a quatre couches, de l'intérieur vers l'extérieur :
1. le contenu (content) : le texte ou l'image ;
2. la marge intérieure (padding) : l'espace entre le contenu et la bordure ;
3. la bordure (border) ;
4. la marge extérieure (margin) : l'espace entre la boîte et ses voisines.

```tableau
+------------------- margin -------------------+
|  +---------------- border ----------------+  |
|  |  +------------- padding ------------+  |  |
|  |  |            contenu               |  |  |
|  |  +----------------------------------+  |  |
|  +----------------------------------------+  |
+----------------------------------------------+
```

Exemple
```css
.carte {
  width: 300px;
  padding: 20px;
  border: 2px solid #333;
  margin: 10px;
}
```

Astuce : dans le navigateur, faites un clic droit sur un élément puis « Inspecter ». Les outils de développement dessinent le modèle de boîte de l'élément, avec ses marges et sa bordure."""),
            ("texte", "padding, margin et border", """padding et margin
On peut régler les quatre côtés séparément :
```css
.boite {
  padding-top: 10px;
  padding-right: 20px;
  padding-bottom: 10px;
  padding-left: 20px;
}
```
ou en raccourci, dans le sens des aiguilles d'une montre (haut, droite, bas, gauche) :
```tableau
Écriture                  Signification
padding: 10px;            10px sur les quatre côtés
padding: 10px 20px;       10px en haut et en bas, 20px à gauche et à droite
padding: 5px 10px 15px 20px;   haut, droite, bas, gauche
```
margin s'écrit exactement de la même façon.

Centrer une boîte
Avec une largeur et des marges automatiques à gauche et à droite :
```css
.conteneur {
  width: 800px;
  margin: 0 auto;
}
```

border
Une bordure a une épaisseur, un style et une couleur :
```css
.carte {
  border: 1px solid #ccc;
}
.alerte {
  border-left: 5px solid tomato;
}
```
Styles possibles : solid (trait plein), dashed (tirets), dotted (pointillés), double.

border-radius
Arrondit les coins :
```css
.carte { border-radius: 12px; }
.avatar { border-radius: 50%; }  /* une image carrée devient ronde */
```"""),
            ("texte", "width, height et box-sizing", """La largeur et la hauteur
```css
.boite {
  width: 300px;
  height: 150px;
}
.image {
  max-width: 100%;   /* jamais plus large que son parent */
}
```
max-width et min-width fixent une largeur maximale ou minimale, très utiles pour les écrans de toutes tailles.

Le piège du calcul
Par défaut, width ne compte que le contenu. Une boîte de width: 300px avec padding: 20px et une bordure de 2px mesure en réalité 300 + 40 + 4 = 344px.

La solution : box-sizing
```css
* {
  box-sizing: border-box;
}
```
Avec border-box, width inclut le padding et la bordure : une boîte de 300px mesure vraiment 300px. Presque tous les sites commencent leur CSS par cette règle."""),
            ("texte", "Les fonds et les ombres", """Les fonds
```css
.bandeau {
  background-color: #1e90ff;
  background-image: url("images/fond.jpg");
  background-size: cover;      /* l'image couvre toute la boîte */
  background-position: center;
}
```

Les dégradés
```css
.bandeau {
  background: linear-gradient(to right, #1e90ff, #8a2be2);
}
```

Les ombres
box-shadow ajoute une ombre à une boîte : décalage horizontal, décalage vertical, flou, couleur.
```css
.carte {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}
```
text-shadow fait la même chose pour le texte :
```css
h1 {
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
}
```

Une carte moderne réunit souvent tout cela : un fond blanc, du padding, des coins arrondis et une ombre légère."""),
            ("code", "Exercice : de belles cartes",
             "Transformez les deux .carte en vraies cartes :\n"
             "• fond blanc, padding de 20px, coins arrondis de 12px ;\n"
             "• une ombre légère (box-shadow) ;\n"
             "• une marge de 16px entre les cartes ;\n"
             "• pour body, un fond gris clair et box-sizing: border-box sur tous les éléments (*).",
             "* {\n  /* box-sizing */\n}\n\nbody {\n  background-color: #eeeeee;\n  font-family: Arial, sans-serif;\n}\n\n"
             ".carte {\n  /* fond, padding, coins arrondis, ombre, marge */\n}\n",
             "", "css", PAGE_BOITES),
        ],
    },
    {
        "titre": "CSS 4 · La mise en page avec Flexbox",
        "lecons": [
            ("texte", "block, inline et inline-block", """Définition
La propriété display décide comment une boîte se place par rapport aux autres.

```tableau
Valeur          Comportement                                       Balises par défaut
block           prend toute la largeur, passe à la ligne           div, p, h1, section, ul
inline          reste dans le texte, ignore width et height        a, span, strong, img
inline-block    reste en ligne, mais accepte width et height       (à choisir en CSS)
none            l'élément disparaît                                (à choisir en CSS)
```

Exemples
```css
/* des liens en forme de boutons, côte à côte */
nav a {
  display: inline-block;
  padding: 10px 16px;
  background-color: navy;
  color: white;
}

/* cacher un élément */
.cache {
  display: none;
}
```

Pour placer des boîtes côte à côte et les aligner facilement, il existe un outil bien plus puissant : Flexbox."""),
            ("texte", "Flexbox : le conteneur flexible", """Définition
Flexbox aligne des boîtes sur une ligne (ou une colonne) et répartit l'espace entre elles. On l'active sur le parent, qu'on appelle le conteneur ; ses enfants directs deviennent des éléments flexibles.

Syntaxe
```css
.conteneur {
  display: flex;
}
```
Les enfants se placent aussitôt côte à côte.

Les propriétés du conteneur
```tableau
Propriété         Rôle                             Valeurs courantes
flex-direction    le sens                          row (ligne), column (colonne)
justify-content   la répartition dans le sens      flex-start, center, space-between,
                  principal                        space-around, flex-end
align-items       l'alignement dans l'autre sens   stretch, center, flex-start, flex-end
gap               l'espace entre les éléments      16px
flex-wrap         passer à la ligne si besoin      nowrap, wrap
```

Exemple : un menu
```html
<nav class="menu">
  <a href="#">Accueil</a>
  <a href="#">Projets</a>
  <a href="#">Contact</a>
</nav>
```
```css
.menu {
  display: flex;
  justify-content: center;
  gap: 20px;
}
```"""),
            ("texte", "Aligner et répartir avec Flexbox", """justify-content dans les exemples
```css
.menu { display: flex; justify-content: space-between; }
```
Le premier élément part à gauche, le dernier à droite, les autres se répartissent entre eux. C'est l'idéal pour un en-tête avec le logo à gauche et le menu à droite :
```html
<header class="entete">
  <span class="logo">MonSite</span>
  <nav>...</nav>
</header>
```
```css
.entete {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
```

Centrer parfaitement
Centrer un élément au milieu d'une boîte, horizontalement et verticalement :
```css
.bandeau {
  height: 300px;
  display: flex;
  justify-content: center;
  align-items: center;
}
```

Les éléments qui grandissent
Sur un enfant, flex: 1 lui fait prendre une part de l'espace libre :
```css
.cartes { display: flex; gap: 16px; }
.carte  { flex: 1; }   /* trois cartes de même largeur */
```

Passer à la ligne
```css
.cartes {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
}
.carte {
  flex: 1 1 250px;  /* au moins 250px, sinon passage à la ligne */
}
```"""),
            ("texte", "Un mot sur CSS Grid", """Définition
Flexbox travaille sur une dimension (une ligne ou une colonne). CSS Grid travaille sur deux dimensions : des lignes et des colonnes en même temps, comme une grille.

Syntaxe
```css
.galerie {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 16px;
}
```
• fr signifie « fraction de l'espace libre » : trois colonnes de même largeur ;
• on peut aussi écrire repeat(3, 1fr).

Exemple : une galerie qui s'adapte toute seule
```css
.galerie {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}
```
Autant de colonnes de 200px minimum que la largeur le permet : 4 sur un grand écran, 1 sur un téléphone.

Quand utiliser quoi ?
• Flexbox : un menu, un en-tête, une rangée de boutons, centrer un élément ;
• Grid : une galerie, une grille de cartes, la mise en page générale."""),
            ("code", "Exercice : un menu et des cartes",
             "Avec Flexbox :\n"
             "• le .menu : les liens côte à côte, centrés, espacés de 20px, sur un fond foncé, en blanc et sans soulignement ;\n"
             "• les .cartes : côte à côte avec un espace de 16px, chaque .carte de même largeur (flex: 1), "
             "avec un fond, du padding et des coins arrondis.",
             ".menu {\n  display: flex;\n  /* centrer, espacer, fond foncé */\n}\n\n.menu a {\n  /* blanc, sans soulignement */\n}\n\n"
             ".cartes {\n  /* flex et gap */\n}\n\n.carte {\n  /* flex: 1, fond, padding, coins arrondis */\n}\n",
             "", "css", PAGE_MENU),
        ],
    },
    {
        "titre": "CSS 5 · Le responsive : s'adapter au téléphone",
        "lecons": [
            ("texte", "Qu'est-ce que le responsive design ?", """Définition
Un site responsive s'adapte à la taille de l'écran : ordinateur, tablette et téléphone. Aujourd'hui, une grande partie des visiteurs arrive depuis un téléphone : un site qui ne s'adapte pas est difficile à lire, et Google le classe moins bien.

La première étape : la balise viewport
Sans elle, le téléphone affiche la page comme sur un ordinateur, en tout petit. Elle se place dans le <head> :
```html
<meta name="viewport" content="width=device-width, initial-scale=1">
```

Les bons réflexes
• des largeurs en % ou max-width plutôt qu'en pixels fixes ;
• des images qui ne dépassent jamais :
```css
img {
  max-width: 100%;
  height: auto;
}
```
• des textes en rem ;
• Flexbox avec flex-wrap: wrap, ou Grid avec auto-fit, pour que les boîtes passent à la ligne d'elles-mêmes."""),
            ("texte", "Les media queries", """Définition
Une media query applique des règles CSS seulement quand une condition est vraie, le plus souvent une largeur d'écran.

Syntaxe
```css
@media (max-width: 600px) {
  /* ces règles ne s'appliquent que sur un écran de 600px de large ou moins */
}
```

Exemple : des cartes en colonne sur téléphone
```css
.cartes {
  display: flex;
  gap: 16px;
}

@media (max-width: 600px) {
  .cartes {
    flex-direction: column;
  }
  h1 {
    font-size: 1.6rem;
  }
}
```

Les largeurs courantes
```tableau
Écran        Largeur
téléphone    jusqu'à 600px
tablette     de 600px à 1024px
ordinateur   plus de 1024px
```

Mobile d'abord (mobile first)
Beaucoup de développeurs écrivent d'abord le CSS du téléphone, puis ajoutent les règles des grands écrans avec min-width :
```css
.cartes { display: flex; flex-direction: column; }

@media (min-width: 768px) {
  .cartes { flex-direction: row; }
}
```

Pour tester : dans le navigateur, ouvrez les outils de développement (touche F12), puis cliquez sur l'icône téléphone pour simuler différents écrans."""),
            ("texte", "Les variables CSS", """Définition
Une variable CSS (propriété personnalisée) garde une valeur qu'on réutilise partout. Son nom commence par deux tirets, et on la lit avec var().

Syntaxe
```css
:root {
  --couleur-principale: #1e90ff;
  --rayon: 12px;
}

.bouton {
  background-color: var(--couleur-principale);
  border-radius: var(--rayon);
}

a {
  color: var(--couleur-principale);
}
```
:root désigne la page entière : les variables y sont disponibles partout.

L'avantage
Pour changer la couleur principale de tout le site, on modifie une seule ligne.

Exemple : un mode sombre automatique
```css
:root {
  --fond: #ffffff;
  --texte: #222222;
}

@media (prefers-color-scheme: dark) {
  :root {
    --fond: #121212;
    --texte: #eeeeee;
  }
}

body {
  background-color: var(--fond);
  color: var(--texte);
}
```
Si le téléphone ou l'ordinateur du visiteur est en mode sombre, la page passe en sombre toute seule."""),
            ("texte", "Récapitulatif et bonnes pratiques", """Ce que vous savez faire
• écrire une page HTML complète et bien structurée ;
• organiser son contenu avec des titres, listes, liens, images, tableaux, formulaires et balises sémantiques ;
• la mettre en forme avec le CSS : couleurs, textes, boîtes, ombres ;
• disposer les éléments avec Flexbox et Grid ;
• l'adapter au téléphone avec les media queries.

Les bonnes pratiques à garder
• HTML pour le contenu, CSS pour l'apparence, dans un fichier style.css séparé ;
• des balises sémantiques plutôt que des <div> partout ;
• un texte alt sur chaque image et un <label> pour chaque champ ;
• des noms de classes clairs (.carte, .menu, .bouton-principal) ;
• un code indenté et commenté ;
• tester sur ordinateur et sur téléphone.

Mettre son site en ligne gratuitement
Des services comme GitHub Pages ou Netlify publient gratuitement un site HTML et CSS : on y dépose ses fichiers, et le site obtient une adresse publique.

Et ensuite ?
La suite logique est JavaScript, pour rendre les pages interactives, ou Python et Django, pour créer des sites avec une base de données. Ces formations vous attendent sur Batch Code IA."""),
            ("code", "Exercice : une page qui s'adapte",
             "Rendez cette page responsive :\n"
             "• définissez une variable --couleur dans :root et utilisez-la pour le fond de .entete ;\n"
             "• les .cartes côte à côte (Flexbox, gap de 16px) ;\n"
             "• avec une media query, sous 600px, les cartes passent en colonne.\n"
             "Pour voir l'effet, réduisez la largeur de la fenêtre de votre navigateur.",
             ":root {\n  --couleur: #1e90ff;\n}\n\n.entete {\n  /* fond avec var(--couleur), texte blanc, padding */\n}\n\n"
             ".cartes {\n  display: flex;\n  gap: 16px;\n}\n\n.carte {\n  flex: 1;\n  padding: 20px;\n  background-color: #f0f0f0;\n}\n\n"
             "/* la media query pour les écrans de moins de 600px */\n",
             "", "css", PAGE_RESPONSIVE),
        ],
    },
]
