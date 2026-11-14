"""Formation HTML et CSS pour débutants complets, chapitres 1 à 6 : le HTML.

Chaque notion suit le plan du site : définition, syntaxe, exemples.
Blocs : ```html (code HTML), ```css (feuille de style), ```tableau (tableaux à chasse fixe)."""

MODULES = [
    {
        "titre": "HTML 1 · Découvrir le web, le HTML et le CSS",
        "lecons": [
            ("texte", "Bienvenue dans la formation HTML et CSS", """Cette formation s'adresse aux débutants complets : aucune connaissance n'est nécessaire.

À la fin, vous saurez créer vos propres pages web, les mettre en forme, et les rendre lisibles aussi bien sur un ordinateur que sur un téléphone.

Le parcours :
• Partie 1 — le HTML : écrire le contenu d'une page (titres, textes, listes, liens, images, tableaux, formulaires) ;
• Partie 2 — le CSS : mettre en forme ce contenu (couleurs, polices, marges, mise en page, adaptation au téléphone).

Chaque chapitre contient des leçons, des exercices avec un aperçu en direct, et un quiz. Des devoirs, corrigés par le professeur, vous font construire pas à pas un vrai projet : votre propre page de présentation (portfolio).

Le seul outil nécessaire : votre navigateur. Les exercices se font directement sur le site."""),
            ("texte", "Comment fonctionne une page web ?", """Définition
Une page web est un fichier texte que votre navigateur (Chrome, Edge, Firefox, Safari…) lit et transforme en page visible.

Quand vous tapez une adresse, par exemple batchcodeia.com :
1. votre navigateur demande la page à un serveur (un ordinateur connecté à Internet) ;
2. le serveur lui renvoie des fichiers ;
3. le navigateur les lit et affiche le résultat à l'écran.

Les trois langages du navigateur
• HTML : le contenu et la structure (« ceci est un titre, ceci est un paragraphe, ceci est une image ») ;
• CSS : l'apparence (« ce titre est bleu, ce texte est centré ») ;
• JavaScript : le comportement (« quand on clique ici, il se passe ceci »).

Une image simple : le HTML est le squelette d'une maison, le CSS est la peinture et la décoration, JavaScript est l'électricité.

Dans cette formation, nous apprenons les deux premiers : HTML et CSS."""),
            ("texte", "Les balises HTML", """Définition
HTML signifie HyperText Markup Language, « langage de balisage hypertexte ». On écrit le contenu, et on l'entoure de balises qui disent au navigateur ce que c'est.

Syntaxe
Une balise s'écrit entre chevrons < et >. La plupart vont par paires : une balise ouvrante et une balise fermante (avec une barre oblique /).
```html
<balise>contenu</balise>
```
L'ensemble (balise ouvrante + contenu + balise fermante) s'appelle un élément.

Exemples
```html
<h1>Bienvenue sur mon site</h1>
<p>Ceci est un paragraphe.</p>
```
• <h1> veut dire « titre principal » ;
• <p> veut dire « paragraphe ».

Quelques balises sont orphelines : elles n'ont pas de contenu, donc pas de balise fermante.
```html
<br>
<img src="photo.jpg" alt="Ma photo">
```

Règle importante
Les balises s'emboîtent comme des boîtes : on ferme d'abord la dernière ouverte.
```html
<p>Un mot <strong>important</strong> dans la phrase.</p>
```"""),
            ("texte", "Les attributs", """Définition
Un attribut donne une information supplémentaire à une balise. Il se place dans la balise ouvrante.

Syntaxe
```html
<balise nom="valeur">contenu</balise>
```
• le nom de l'attribut, puis le signe = ;
• la valeur, entre guillemets.

Exemples
```html
<a href="https://batchcodeia.com">Visiter Batch Code IA</a>
<img src="chat.jpg" alt="Un chat qui dort">
<p lang="en">Hello world!</p>
```
• href indique l'adresse du lien ;
• src indique le fichier de l'image, et alt un texte qui la décrit ;
• lang indique la langue du texte.

Une balise peut avoir plusieurs attributs, séparés par un espace."""),
            ("texte", "Votre premier fichier HTML", """Définition
Une page HTML est un simple fichier texte dont le nom finit par .html, par exemple index.html. Le nom index.html est celui de la page d'accueil d'un site.

Les étapes sur votre ordinateur
1. Ouvrez un éditeur de texte. Visual Studio Code (gratuit) est le plus utilisé ; le Bloc-notes fonctionne aussi.
2. Écrivez votre code HTML.
3. Enregistrez le fichier sous le nom index.html.
4. Double-cliquez sur le fichier : il s'ouvre dans votre navigateur.
5. Après chaque modification, enregistrez puis actualisez la page (touche F5).

Exemple
```html
<h1>Bonjour !</h1>
<p>Ceci est ma toute première page web.</p>
```

Sur Batch Code IA
Pas besoin d'installer quoi que ce soit : dans les exercices, vous écrivez votre code à gauche et l'aperçu s'affiche juste en dessous."""),
            ("code", "Exercice : votre première page",
             "Écrivez un titre principal <h1> qui contient votre prénom, puis un paragraphe <p> qui dit d'où vous venez.\n"
             "L'aperçu se met à jour pendant que vous tapez. Quand la page vous plaît, marquez la leçon comme terminée.",
             "<h1>Votre prénom ici</h1>\n\n<!-- ajoutez un paragraphe <p> en dessous -->\n",
             "", "html"),
        ],
    },
    {
        "titre": "HTML 2 · La structure d'une page HTML",
        "lecons": [
            ("texte", "Le squelette d'une page HTML", """Définition
Toute page HTML complète suit la même structure de base, toujours dans le même ordre.

Syntaxe
```html
<!DOCTYPE html>
<html lang="fr">
  <head>
    <meta charset="utf-8">
    <title>Titre de l'onglet</title>
  </head>
  <body>
    <!-- le contenu visible de la page -->
  </body>
</html>
```

Ligne par ligne
• <!DOCTYPE html> : annonce au navigateur que c'est une page HTML moderne ;
• <html lang="fr"> : enveloppe toute la page, et dit qu'elle est en français ;
• <head> : la tête, les informations sur la page (invisibles dans la page elle-même) ;
• <body> : le corps, tout ce qui s'affiche à l'écran.

Retenez : <head> = informations sur la page ; <body> = ce que le visiteur voit."""),
            ("texte", "La balise head : charset, title et viewport", """Définition
La balise <head> contient les informations destinées au navigateur et aux moteurs de recherche.

Syntaxe et exemples
```html
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Samba · Développeur web</title>
  <meta name="description" content="Le portfolio de Samba, développeur web.">
</head>
```
• meta charset="utf-8" : le codage des caractères. Sans lui, les accents (é, à, ç) peuvent s'afficher en caractères bizarres ;
• meta name="viewport" : indispensable pour que la page s'affiche correctement sur un téléphone (nous y reviendrons dans le chapitre sur le responsive) ;
• title : le texte affiché dans l'onglet du navigateur et dans les résultats de Google ;
• meta name="description" : le petit résumé qui apparaît sous le titre dans Google."""),
            ("texte", "Les commentaires et l'indentation", """Les commentaires
Un commentaire est une note pour le développeur : le navigateur ne l'affiche pas.

Syntaxe
```html
<!-- Ceci est un commentaire -->
```

Exemple
```html
<!-- Menu principal -->
<p>Accueil</p>
<!-- <p>Cette ligne est désactivée</p> -->
```

L'indentation
Indenter, c'est décaler vers la droite les balises qui sont à l'intérieur d'une autre. Le navigateur n'en a pas besoin, mais votre code devient beaucoup plus lisible : on voit tout de suite quelle balise contient quelle autre.
```html
<body>
  <h1>Mon site</h1>
  <p>Bienvenue.</p>
</body>
```

Les espaces et retours à la ligne
Dans le texte, le navigateur remplace plusieurs espaces ou retours à la ligne par un seul espace. Pour aller à la ligne, il faut une balise (un nouveau paragraphe <p>, ou <br>)."""),
            ("code", "Exercice : une page complète",
             "Complétez ce squelette :\n"
             "• dans <title>, écrivez « Ma première page » ;\n"
             "• dans <body>, ajoutez un titre <h1> et deux paragraphes <p>.\n"
             "Ajoutez aussi un commentaire HTML au-dessus du titre.",
             "<!DOCTYPE html>\n<html lang=\"fr\">\n  <head>\n    <meta charset=\"utf-8\">\n    <title></title>\n  </head>\n"
             "  <body>\n\n  </body>\n</html>\n",
             "", "html"),
        ],
    },
    {
        "titre": "HTML 3 · Les textes et les listes",
        "lecons": [
            ("texte", "Les titres h1 à h6", """Définition
HTML propose six niveaux de titres, du plus important (<h1>) au moins important (<h6>).

Syntaxe
```html
<h1>Titre de niveau 1</h1>
<h2>Titre de niveau 2</h2>
<h3>Titre de niveau 3</h3>
```

Exemple : le plan d'un article
```html
<h1>Apprendre à cuisiner</h1>
<h2>Les entrées</h2>
<h3>La salade composée</h3>
<h2>Les desserts</h2>
```

Bonnes pratiques
• un seul <h1> par page : c'est le sujet de la page ;
• on ne saute pas de niveau (pas de <h4> directement après un <h2>) ;
• on choisit un titre pour son importance, pas pour sa taille : la taille se règle ensuite avec le CSS.

Les titres aident les moteurs de recherche et les personnes malvoyantes (dont le logiciel lit la page à voix haute) à comprendre le plan de la page."""),
            ("texte", "Paragraphes, retours à la ligne et mise en valeur", """Les paragraphes
```html
<p>Un premier paragraphe.</p>
<p>Un deuxième paragraphe.</p>
```
Le navigateur laisse un espace entre deux paragraphes.

Le retour à la ligne
<br> passe à la ligne sans créer un nouveau paragraphe (pratique pour une adresse ou un poème).
```html
<p>Batch Code IA<br>Dakar, Sénégal</p>
```

La mise en valeur
• <strong> : texte important (affiché en gras) ;
• <em> : texte accentué (affiché en italique) ;
• <mark> : texte surligné.
```html
<p>Ne partagez <strong>jamais</strong> votre mot de passe.</p>
<p>Ce cours est <em>vraiment</em> fait pour les débutants.</p>
<p>La réponse est <mark>HTML</mark>.</p>
```

La ligne de séparation
<hr> trace une ligne horizontale pour séparer deux parties.
```html
<p>Première partie.</p>
<hr>
<p>Deuxième partie.</p>
```"""),
            ("texte", "Les listes à puces et numérotées", """Définition
HTML propose deux sortes de listes :
• <ul> (unordered list) : une liste à puces, quand l'ordre n'a pas d'importance ;
• <ol> (ordered list) : une liste numérotée, quand l'ordre compte.
Chaque élément de la liste est dans une balise <li> (list item).

Syntaxe
```html
<ul>
  <li>premier élément</li>
  <li>deuxième élément</li>
</ul>
```

Exemples
```html
<h2>Mes langages</h2>
<ul>
  <li>HTML</li>
  <li>CSS</li>
  <li>Python</li>
</ul>

<h2>Préparer un thé</h2>
<ol>
  <li>Faire bouillir l'eau.</li>
  <li>Ajouter le thé.</li>
  <li>Laisser infuser trois minutes.</li>
</ol>
```

Une liste dans une liste
On peut placer une liste à l'intérieur d'un <li> :
```html
<ul>
  <li>Front-end
    <ul>
      <li>HTML</li>
      <li>CSS</li>
    </ul>
  </li>
  <li>Back-end</li>
</ul>
```"""),
            ("texte", "Les caractères spéciaux", """Définition
Certains caractères ont un sens particulier en HTML, surtout < et >, qui ouvrent et ferment les balises. Pour les afficher tels quels, on utilise des entités : un code qui commence par & et finit par ;.

Les plus utiles
```tableau
Caractère   Entité    Exemple d'usage
<           &lt;      afficher une balise dans un cours
>           &gt;
&           &amp;     « Questions & réponses »
espace      &nbsp;    espace qui ne coupe pas la ligne (10 h)
©           &copy;    © 2026 Batch Code IA
```

Exemple
```html
<p>La balise &lt;p&gt; crée un paragraphe.</p>
<p>&copy; 2026 Mon site</p>
```
Le navigateur affiche : La balise <p> crée un paragraphe.

Grâce à meta charset="utf-8", les accents (é, è, à, ç) s'écrivent directement, sans entité."""),
            ("code", "Exercice : une recette de cuisine",
             "Écrivez une petite recette :\n"
             "• un titre <h1> avec le nom du plat ;\n"
             "• un titre <h2> « Ingrédients » suivi d'une liste à puces <ul> ;\n"
             "• un titre <h2> « Préparation » suivi d'une liste numérotée <ol> ;\n"
             "• un paragraphe avec un mot important en <strong>.",
             "<h1>Le thiéboudienne</h1>\n\n<h2>Ingrédients</h2>\n<!-- liste à puces -->\n\n"
             "<h2>Préparation</h2>\n<!-- liste numérotée -->\n",
             "", "html"),
        ],
    },
    {
        "titre": "HTML 4 · Les liens et les images",
        "lecons": [
            ("texte", "Les liens", """Définition
Un lien permet d'aller vers une autre page en cliquant. C'est ce qui relie les pages du web entre elles (le « H » de HTML, hypertexte). On le crée avec la balise <a> (anchor, « ancre ») et son attribut href.

Syntaxe
```html
<a href="adresse">texte cliquable</a>
```

Exemples
```html
<!-- vers un autre site -->
<a href="https://www.wikipedia.org">Aller sur Wikipédia</a>

<!-- ouvrir dans un nouvel onglet -->
<a href="https://www.wikipedia.org" target="_blank">Wikipédia (nouvel onglet)</a>

<!-- écrire un courriel -->
<a href="mailto:contact@exemple.com">Écrivez-moi</a>

<!-- appeler (sur téléphone) -->
<a href="tel:+221770000000">Appelez-moi</a>
```

Bonne pratique
Le texte du lien doit dire où il mène : « Voir mes projets » plutôt que « Cliquez ici »."""),
            ("texte", "Chemins absolus et relatifs", """Définition
L'adresse d'un lien ou d'une image peut s'écrire de deux façons.

Le chemin absolu
L'adresse complète, avec https:// : on l'utilise pour aller sur un autre site.
```html
<a href="https://batchcodeia.com/cours/">Les cours</a>
```

Le chemin relatif
L'adresse à partir du fichier où l'on se trouve : on l'utilise pour les pages de son propre site.
Imaginons ce dossier :
```tableau
mon-site/
  index.html
  contact.html
  projets/
    projet1.html
  images/
    photo.jpg
```
Depuis index.html :
```html
<a href="contact.html">Contact</a>
<a href="projets/projet1.html">Mon premier projet</a>
<img src="images/photo.jpg" alt="Ma photo">
```
Depuis projets/projet1.html, on remonte d'un dossier avec ../ :
```html
<a href="../index.html">Retour à l'accueil</a>
```

Les ancres dans une même page
On peut aussi aller à un endroit précis de la page, grâce à l'attribut id :
```html
<a href="#contact">Aller au contact</a>
...
<h2 id="contact">Contact</h2>
```"""),
            ("texte", "Les images", """Définition
La balise <img> affiche une image. C'est une balise orpheline (sans balise fermante).

Syntaxe
```html
<img src="chemin-de-l-image" alt="description de l'image">
```
• src (source) : le fichier de l'image, en chemin relatif ou absolu ;
• alt (texte alternatif) : une description, obligatoire. Elle s'affiche si l'image ne charge pas, elle est lue aux personnes malvoyantes, et elle aide Google à comprendre l'image.

Exemples
```html
<img src="images/logo.png" alt="Logo de Batch Code IA">
<img src="photo.jpg" alt="Samba souriant devant son ordinateur" width="300">
```
L'attribut width fixe la largeur en pixels (la hauteur suit automatiquement). On préfère souvent régler la taille avec le CSS.

Les formats courants
```tableau
Format   Usage
.jpg     photos
.png     logos, images avec transparence
.svg     icônes et logos dessinés (nets à toutes les tailles)
.webp    format moderne, plus léger
```

Une image cliquable
On place l'image dans un lien :
```html
<a href="index.html"><img src="logo.png" alt="Retour à l'accueil"></a>
```"""),
            ("texte", "Les figures et la légende", """Définition
La balise <figure> regroupe une image (ou un schéma, un extrait de code) avec sa légende <figcaption>.

Syntaxe
```html
<figure>
  <img src="..." alt="...">
  <figcaption>La légende</figcaption>
</figure>
```

Exemple
```html
<figure>
  <img src="images/dakar.jpg" alt="Vue de Dakar au coucher du soleil">
  <figcaption>Dakar, vue depuis les Mamelles.</figcaption>
</figure>
```
La légende est visible par tout le monde ; le texte alt, lui, remplace l'image quand on ne peut pas la voir. Les deux sont complémentaires."""),
            ("code", "Exercice : liens et image",
             "Créez :\n"
             "• un lien vers https://www.wikipedia.org qui s'ouvre dans un nouvel onglet ;\n"
             "• un lien « Écrivez-moi » qui ouvre un courriel (mailto:) ;\n"
             "• une image avec un texte alt qui la décrit. Vous pouvez utiliser l'adresse "
             "https://picsum.photos/300/200 comme source.",
             "<h1>Mes liens</h1>\n\n<!-- lien vers Wikipédia, dans un nouvel onglet -->\n\n<!-- lien mailto -->\n\n<!-- image -->\n",
             "", "html"),
        ],
    },
    {
        "titre": "HTML 5 · Les tableaux et la structure sémantique",
        "lecons": [
            ("texte", "Les tableaux", """Définition
Un tableau présente des données en lignes et en colonnes (un emploi du temps, des notes, des prix).

Syntaxe
• <table> : le tableau ;
• <tr> (table row) : une ligne ;
• <th> (table header) : une cellule d'en-tête (en gras et centrée) ;
• <td> (table data) : une cellule normale.
```html
<table>
  <tr>
    <th>En-tête 1</th>
    <th>En-tête 2</th>
  </tr>
  <tr>
    <td>Donnée 1</td>
    <td>Donnée 2</td>
  </tr>
</table>
```

Exemple : un bulletin de notes
```html
<table>
  <caption>Mes notes du trimestre</caption>
  <thead>
    <tr><th>Matière</th><th>Note</th></tr>
  </thead>
  <tbody>
    <tr><td>HTML</td><td>18</td></tr>
    <tr><td>CSS</td><td>16</td></tr>
  </tbody>
</table>
```
• <caption> : le titre du tableau ;
• <thead> et <tbody> : séparent l'en-tête du corps du tableau.

Fusionner des cellules
colspan="2" étend une cellule sur deux colonnes, rowspan="2" sur deux lignes.
```html
<tr><td colspan="2">Total : 34</td></tr>
```

Important : les tableaux servent aux données, jamais à la mise en page du site (on utilise le CSS pour cela)."""),
            ("texte", "Les balises sémantiques", """Définition
Une balise sémantique a un nom qui dit à quoi sert son contenu. Elle aide les moteurs de recherche et les lecteurs d'écran à comprendre l'organisation de la page.

Les principales
```tableau
Balise      Rôle
<header>    l'en-tête (logo, titre du site)
<nav>       le menu de navigation
<main>      le contenu principal (un seul par page)
<section>   une partie du contenu, avec son titre
<article>   un contenu qui a un sens seul (un article de blog, une carte de projet)
<aside>     un contenu à côté (encadré, publicité)
<footer>    le pied de page (copyright, contacts)
```

Exemple : la structure d'une page
```html
<body>
  <header>
    <h1>Mon blog</h1>
    <nav>
      <a href="index.html">Accueil</a>
      <a href="contact.html">Contact</a>
    </nav>
  </header>
  <main>
    <article>
      <h2>Mon premier article</h2>
      <p>...</p>
    </article>
  </main>
  <footer>
    <p>&copy; 2026 Mon blog</p>
  </footer>
</body>
```"""),
            ("texte", "Les boîtes génériques div et span", """Définition
Quand aucune balise sémantique ne convient, on utilise deux boîtes « neutres », qui ne veulent rien dire en elles-mêmes. Elles servent surtout à appliquer du CSS.
• <div> : une boîte de type bloc (elle prend toute la largeur et passe à la ligne) ;
• <span> : une boîte en ligne (elle reste dans le texte).

Exemples
```html
<div>
  <h2>Carte de visite</h2>
  <p>Samba, développeur web</p>
</div>

<p>Prix : <span>5 000 FCFA</span></p>
```

Les attributs class et id
Pour viser un élément depuis le CSS, on lui donne :
• une class : un nom qu'on peut réutiliser sur plusieurs éléments ;
• un id : un nom unique dans la page.
```html
<div class="carte">...</div>
<div class="carte">...</div>
<section id="contact">...</section>
```

Règle : préférez toujours une balise sémantique quand elle existe ; utilisez <div> et <span> pour le reste."""),
            ("code", "Exercice : un emploi du temps",
             "Construisez un tableau avec une légende <caption> « Mon emploi du temps », "
             "une ligne d'en-tête (Jour, Matin, Après-midi) avec des <th>, et au moins trois jours avec des <td>.",
             "<table>\n  <caption></caption>\n  <tr>\n    <th>Jour</th>\n    <!-- les deux autres en-têtes -->\n  </tr>\n"
             "  <!-- une ligne <tr> par jour -->\n</table>\n",
             "", "html"),
            ("code", "Exercice : la structure d'une page",
             "Organisez cette page avec des balises sémantiques : un <header> avec le titre et un <nav>, "
             "un <main> avec une <section>, et un <footer>.",
             "<!-- entourez chaque partie avec la bonne balise sémantique -->\n<h1>Mon site</h1>\n"
             "<a href=\"#\">Accueil</a> <a href=\"#\">Contact</a>\n\n<h2>À propos</h2>\n<p>Je débute en HTML.</p>\n\n<p>&copy; 2026</p>\n",
             "", "html"),
        ],
    },
    {
        "titre": "HTML 6 · Les formulaires",
        "lecons": [
            ("texte", "La balise form", """Définition
Un formulaire permet au visiteur d'envoyer des informations : une inscription, un message de contact, une recherche.

Syntaxe
```html
<form action="adresse-de-traitement" method="post">
  <!-- les champs du formulaire -->
</form>
```
• action : la page qui reçoit les données (traitée par le serveur, par exemple avec Django) ;
• method : la façon d'envoyer. get met les données dans l'adresse (pour une recherche) ; post les envoie de façon discrète (pour un mot de passe ou un message).

En HTML seul, le formulaire s'affiche et se remplit ; c'est le serveur qui traite ensuite les données envoyées."""),
            ("texte", "Les champs input et leurs étiquettes", """Définition
La balise <input> crée un champ de saisie. Son attribut type choisit la sorte de champ. La balise <label> est l'étiquette qui dit quoi écrire.

Syntaxe
```html
<label for="identifiant">Texte de l'étiquette</label>
<input type="text" id="identifiant" name="nom_envoye">
```
• for du label = id du champ : cliquer sur l'étiquette place le curseur dans le champ ;
• name : le nom sous lequel la valeur est envoyée au serveur.

Les types les plus utiles
```tableau
type        Champ
text        texte court
email       adresse courriel (vérifiée par le navigateur)
password    mot de passe (caractères masqués)
number      nombre
date        date (avec un calendrier)
tel         numéro de téléphone
checkbox    case à cocher
radio       un choix parmi plusieurs
```

Exemple
```html
<label for="email">Votre courriel</label>
<input type="email" id="email" name="email" placeholder="vous@exemple.com" required>
```
• placeholder : un exemple affiché en gris dans le champ vide ;
• required : le champ est obligatoire, le navigateur refuse l'envoi s'il est vide."""),
            ("texte", "Zones de texte, listes déroulantes, cases et boutons", """La zone de texte
<textarea> permet d'écrire un texte long, sur plusieurs lignes.
```html
<label for="message">Votre message</label>
<textarea id="message" name="message" rows="5"></textarea>
```

La liste déroulante
```html
<label for="pays">Pays</label>
<select id="pays" name="pays">
  <option value="sn">Sénégal</option>
  <option value="ci">Côte d'Ivoire</option>
  <option value="fr">France</option>
</select>
```

Les boutons radio : un seul choix
Les boutons d'un même groupe ont le même name.
```html
<p>Votre niveau :</p>
<input type="radio" id="debutant" name="niveau" value="debutant">
<label for="debutant">Débutant</label>
<input type="radio" id="avance" name="niveau" value="avance">
<label for="avance">Avancé</label>
```

Les cases à cocher : plusieurs choix
```html
<input type="checkbox" id="news" name="newsletter">
<label for="news">Recevoir la lettre d'information</label>
```

Le bouton d'envoi
```html
<button type="submit">Envoyer</button>
```"""),
            ("texte", "Un formulaire de contact complet", """Exemple
Voici un formulaire de contact qui réunit tout ce chapitre :
```html
<form action="/contact/" method="post">
  <fieldset>
    <legend>Contactez-moi</legend>

    <p>
      <label for="nom">Nom</label>
      <input type="text" id="nom" name="nom" required>
    </p>
    <p>
      <label for="email">Courriel</label>
      <input type="email" id="email" name="email" required>
    </p>
    <p>
      <label for="sujet">Sujet</label>
      <select id="sujet" name="sujet">
        <option>Une question</option>
        <option>Une proposition de travail</option>
      </select>
    </p>
    <p>
      <label for="message">Message</label>
      <textarea id="message" name="message" rows="5" minlength="10"></textarea>
    </p>

    <button type="submit">Envoyer</button>
  </fieldset>
</form>
```
• <fieldset> regroupe des champs, et <legend> lui donne un titre ;
• minlength="10" : au moins 10 caractères.

Bonne pratique : chaque champ a son <label>. C'est plus clair pour tout le monde, et indispensable pour les personnes qui utilisent un lecteur d'écran."""),
            ("code", "Exercice : un formulaire d'inscription",
             "Créez un formulaire d'inscription avec :\n"
             "• un champ texte « Prénom » obligatoire ;\n"
             "• un champ courriel ;\n"
             "• un champ mot de passe ;\n"
             "• une liste déroulante de trois formations ;\n"
             "• un bouton « S'inscrire ».\n"
             "Chaque champ doit avoir son <label> relié par for et id.",
             "<form action=\"/inscription/\" method=\"post\">\n  <p>\n    <label for=\"prenom\">Prénom</label>\n"
             "    <input type=\"text\" id=\"prenom\" name=\"prenom\">\n  </p>\n\n  <!-- les autres champs -->\n\n</form>\n",
             "", "html"),
        ],
    },
]
