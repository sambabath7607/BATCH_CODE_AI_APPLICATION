"""Formation Django, chapitres 3 à 5 : les URL et le langage des templates ; les modèles, les migrations et
l'administration ; les relations entre modèles.

Même plan que le cours de Python : une leçon par notion (Définition, Syntaxe, Exemple 1, Exemple 2), la ligne
« 📄 Fichier : » au-dessus de chaque code, puis « Les exercices sur … » et un exercice de code à la fin du chapitre.
Projet d'exemple : monsite (dossier de configuration) et l'application blogapp.
Le numéro « Django N · » est ajouté par seed_cours_django selon la place du chapitre dans la formation.
Blocs : ```code (Python non exécuté), ```syntaxe (modèle d'écriture, non exécuté), ```html (templates),
```bash (terminal), ```tableau (arborescences et tableaux)."""

CHAPITRES = [
    # ------------------------------------------------------------------ URL et langage des templates
    {
        "nom": "Les URL et le langage des templates",
        "lecons": [
            ("texte", "Les paramètres dans l'URL : <int:pk>", """Définition :
Une partie de l'adresse peut changer : /articles/1/, /articles/2/… On la capture avec un paramètre entre chevrons < >. Django le transmet à la vue comme argument.

Syntaxe :
📄 Fichier : blogapp/urls.py
```code
path("articles/<int:pk>/", views.detail_article, name="detail")   # ← <int:pk> capture un nombre
```
📄 Fichier : blogapp/views.py
```code
def detail_article(request, pk):                                   # ← pk reçoit le nombre de l'adresse
    return HttpResponse(f"Article numéro {pk}")
```
Exemple 1 :
```tableau
Adresse tapée          Appel de la vue
/articles/1/           detail_article(request, pk=1)
/articles/25/          detail_article(request, pk=25)
/articles/abc/         erreur 404 : abc n'est pas un nombre
```
Exemple 2 : deux paramètres
📄 Fichier : blogapp/urls.py
```code
path("archives/<int:annee>/<int:mois>/", views.archives, name="archives")
```
📄 Fichier : blogapp/views.py
```code
def archives(request, annee, mois):
    return HttpResponse(f"Articles de {mois}/{annee}")
```"""),
            ("texte", "Les convertisseurs d'URL : int, slug, str", """Définition :
Le mot avant les deux-points, dans <int:pk>, est le convertisseur : il dit quel genre de valeur l'adresse accepte.

Syntaxe :
```syntaxe
<convertisseur:nom_du_parametre>
```
```tableau
Convertisseur   Accepte                              Exemple d'adresse
int             un nombre entier                     /articles/7/
slug            lettres, chiffres, tirets, _         /articles/mon-premier-article/
str             tout texte sans /                    /auteurs/awa/
path            tout texte, / compris                /fichiers/cours/django/plan.pdf
```
Exemple 1 : une adresse lisible avec un slug
📄 Fichier : blogapp/urls.py
```code
path("articles/<slug:slug>/", views.detail_article, name="detail")
```
📄 Fichier : blogapp/views.py
```code
def detail_article(request, slug):
    return HttpResponse(f"Article : {slug}")
```
Exemple 2 : la page d'un auteur
📄 Fichier : blogapp/urls.py
```code
path("auteurs/<str:nom>/", views.auteur, name="auteur")
```"""),
            ("texte", "Le nom des URL : name et {% url %}", """Définition :
name donne un nom à une URL. Dans les templates, la balise {% url %} fabrique l'adresse à partir de ce nom. Si l'adresse change un jour dans urls.py, tous les liens suivent automatiquement.

Syntaxe :
📄 Fichier : blogapp/urls.py
```code
path("contact/", views.contact, name="contact")      # ← le nom de l'URL
```
📄 Fichier : un template
```html
<a href="{% url 'contact' %}">Contact</a>
<a href="{% url 'detail' article.pk %}">Lire</a>      <!-- ← avec un paramètre -->
```
Exemple 1 : un menu
📄 Fichier : blogapp/templates/blogapp/base.html
```html
<nav>
  <a href="{% url 'accueil' %}">Accueil</a>
  <a href="{% url 'contact' %}">Contact</a>
</nav>
```
Exemple 2 : à éviter, l'adresse écrite à la main
```html
<a href="/contact/">Contact</a>   <!-- ← si l'adresse change, ce lien casse -->
```"""),
            ("texte", "L'espace de noms : app_name", """Définition :
Deux applications peuvent avoir une URL du même nom (accueil, detail…). app_name donne un préfixe à toutes les URL d'une application : on écrit alors "blogapp:detail".

Syntaxe :
📄 Fichier : blogapp/urls.py
```code
app_name = "blogapp"                      # ← le préfixe de toutes les URL de l'application

urlpatterns = [
    path("", views.accueil, name="accueil"),
]
```
📄 Fichier : un template
```html
<a href="{% url 'blogapp:accueil' %}">Accueil du blog</a>
```
Exemple 1 : le fichier complet
📄 Fichier : blogapp/urls.py
```code
from django.urls import path

from . import views

app_name = "blogapp"

urlpatterns = [
    path("", views.accueil, name="accueil"),
    path("articles/<int:pk>/", views.detail_article, name="detail"),
    path("contact/", views.contact, name="contact"),
]
```
Exemple 2 : les liens dans le template
📄 Fichier : blogapp/templates/blogapp/accueil.html
```html
<a href="{% url 'blogapp:contact' %}">Contact</a>
<a href="{% url 'blogapp:detail' 3 %}">Le troisième article</a>
```"""),
            ("texte", "Rediriger dans une vue : redirect et reverse", """Définition :
redirect envoie le visiteur vers une autre page (par exemple après l'envoi d'un formulaire). reverse fabrique l'adresse à partir du nom de l'URL, comme {% url %} dans un template.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.shortcuts import redirect
from django.urls import reverse

redirect("blogapp:accueil")                       # ← redirige vers une URL nommée
reverse("blogapp:detail", args=[3])               # ← donne "/articles/3/"
```
Exemple 1 : rediriger vers l'accueil
📄 Fichier : blogapp/views.py
```code
from django.shortcuts import redirect


def ancienne_page(request):
    return redirect("blogapp:accueil")
```
Exemple 2 : rediriger vers un article précis
📄 Fichier : blogapp/views.py
```code
from django.shortcuts import redirect


def dernier_article(request):
    return redirect("blogapp:detail", pk=12)
```"""),
            ("texte", "Afficher une variable : {{ }} et le point", """Définition :
Dans un template, une variable du contexte s'affiche entre doubles accolades {{ }}. Le point permet d'aller plus loin : un attribut d'objet, une clé de dictionnaire, un élément de liste ou une méthode sans argument.

Syntaxe :
📄 Fichier : un template
```html
{{ variable }}
{{ objet.attribut }}
{{ dictionnaire.cle }}
{{ liste.0 }}
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
def profil(request):
    eleve = {"prenom": "Awa", "notes": [15, 17]}
    return render(request, "blogapp/profil.html", {"eleve": eleve})
```
📄 Fichier : blogapp/templates/blogapp/profil.html
```html
<h1>{{ eleve.prenom }}</h1>
<p>Première note : {{ eleve.notes.0 }}</p>
```
Exemple 2 : l'utilisateur connecté, toujours disponible dans les templates
```html
<p>Bonjour {{ user.username }} !</p>
```
Une variable qui n'existe pas n'affiche rien (pas d'erreur)."""),
            ("texte", "La condition {% if %}", """Définition :
La balise {% if %} affiche un morceau du template seulement si une condition est vraie. Elle se ferme toujours par {% endif %}.

Syntaxe :
📄 Fichier : un template
```html
{% if condition %}
  ...
{% elif autre_condition %}
  ...
{% else %}
  ...
{% endif %}
```
Les opérateurs : ==, !=, <, >, <=, >=, and, or, not, in.

Exemple 1 :
📄 Fichier : blogapp/templates/blogapp/base.html
```html
{% if user.is_authenticated %}
  <p>Bonjour {{ user.username }} !</p>
{% else %}
  <a href="{% url 'login' %}">Se connecter</a>
{% endif %}
```
Exemple 2 :
```html
{% if article.nbre_vues > 100 %}
  <span>Populaire</span>
{% endif %}
```"""),
            ("texte", "La boucle {% for %}", """Définition :
La balise {% for %} répète un morceau du template pour chaque élément d'une liste. {% empty %} s'affiche quand la liste est vide. La variable forloop donne le numéro du tour.

Syntaxe :
📄 Fichier : un template
```html
{% for element in liste %}
  {{ element }}
{% empty %}
  La liste est vide.
{% endfor %}
```
Exemple 1 :
📄 Fichier : blogapp/templates/blogapp/liste.html
```html
<ul>
  {% for article in articles %}
    <li>{{ forloop.counter }}. {{ article.titre }}</li>
  {% empty %}
    <li>Aucun article pour le moment.</li>
  {% endfor %}
</ul>
```
Exemple 2 : les variables de forloop
```tableau
Variable            Contient
forloop.counter     le numéro du tour (1, 2, 3…)
forloop.counter0    le numéro du tour en partant de 0
forloop.first       True au premier tour
forloop.last        True au dernier tour
```"""),
            ("texte", "Les filtres des templates", """Définition :
Un filtre transforme une variable au moment de l'afficher. Il s'écrit après une barre verticale |, avec parfois un argument après deux-points.

Syntaxe :
📄 Fichier : un template
```html
{{ variable|filtre }}
{{ variable|filtre:"argument" }}
```
```tableau
Filtre                         Résultat
{{ nom|upper }}                AWA
{{ texte|truncatewords:20 }}   les 20 premiers mots, puis …
{{ texte|linebreaks }}         les retours à la ligne deviennent des paragraphes
{{ date_pub|date:"d/m/Y" }}    14/03/2026
{{ date_pub|timesince }}       il y a 3 jours
{{ liste|length }}             le nombre d'éléments
{{ bio|default:"Aucune bio" }} un texte de remplacement si la valeur est vide
{{ prix|floatformat:2 }}       12.50
```
Exemple 1 :
📄 Fichier : blogapp/templates/blogapp/liste.html
```html
<h2>{{ article.titre|title }}</h2>
<p>Publié le {{ article.date_pub|date:"d/m/Y" }}</p>
<p>{{ article.contenu|truncatewords:30 }}</p>
```
Exemple 2 : enchaîner deux filtres
```html
{{ article.titre|lower|truncatechars:40 }}
```"""),
            ("texte", "Les commentaires dans un template", """Définition :
Un commentaire de template n'est jamais envoyé au navigateur : il sert de note pour le développeur.

Syntaxe :
📄 Fichier : un template
```html
{# commentaire sur une ligne #}
{% comment %}
  commentaire sur plusieurs lignes
{% endcomment %}
```
Exemple 1 :
```html
{# la liste des articles publiés #}
<ul>…</ul>
```
Exemple 2 : désactiver un morceau de template
```html
{% comment %}
<p>Ancienne bannière, gardée pour plus tard.</p>
{% endcomment %}
```
Un commentaire HTML <!-- … --> est, lui, visible dans le code source de la page."""),
            ("texte", "Créer le template de base", """Définition :
Toutes les pages d'un site partagent les mêmes parties : l'en-tête, le menu, le pied de page, les liens vers le CSS et le JavaScript. Plutôt que de les recopier dans chaque page, on les écrit une seule fois dans un template de base, appelé par convention base.html. Les autres pages en héritent.

Syntaxe :
📄 Où le créer : dans le dossier templates/ du projet (celui déclaré dans "DIRS" de settings.py)
```tableau
monsite/
  manage.py
  templates/
    base.html            ← le template de base, commun à tout le site
  blogapp/
    templates/
      blogapp/
        accueil.html     ← une page qui en hérite
```
📄 Fichier : monsite/settings.py (rappel du chapitre 2)
```syntaxe
"DIRS": [BASE_DIR / "templates"],
```
Exemple 1 : un template de base minimal
📄 Fichier : templates/base.html
```html
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Mon blog</title>
</head>
<body>
  <header>Mon blog</header>
  <main>
    <!-- ici viendra le contenu de chaque page -->
  </main>
  <footer>&copy; 2026 Mon blog</footer>
</body>
</html>
```
Exemple 2 : ce qu'il contient en général
```tableau
Partie du template de base     Rôle
<head>                         titre, CSS, JavaScript, favicon
<header> et <nav>              le logo et le menu
<main>                         la zone que chaque page remplit
<footer>                       le pied de page
```"""),
            ("texte", "Définir les emplacements : {% block %}", """Définition :
Un bloc est un emplacement nommé dans le template de base. Chaque page pourra le remplir avec son propre contenu. Ce qui est écrit entre {% block %} et {% endblock %} dans le template de base est le contenu par défaut, affiché si la page ne remplit pas le bloc.

Syntaxe :
📄 Fichier : templates/base.html
```html
{% block nom_du_bloc %}contenu par défaut{% endblock %}
```
• nom_du_bloc : un nom libre (titre, contenu, css, js…), unique dans le template ;
• on peut écrire {% endblock nom_du_bloc %} pour s'y retrouver dans un long template.

Exemple 1 : les quatre blocs les plus courants
📄 Fichier : templates/base.html
```html
{% load static %}
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>{% block titre %}Mon blog{% endblock %}</title>          <!-- ← titre de l'onglet -->
  <link rel="stylesheet" href="{% static 'css/style.css' %}">
  {% block css %}{% endblock %}                                     <!-- ← CSS propre à une page -->
</head>
<body>
  <main>
    {% block contenu %}{% endblock contenu %}                       <!-- ← le contenu de la page -->
  </main>
  {% block js %}{% endblock %}                                      <!-- ← JavaScript propre à une page -->
</body>
</html>
```
Exemple 2 : un bloc avec un contenu par défaut
```html
<footer>
  {% block pied %}&copy; 2026 Mon blog{% endblock %}
</footer>
```
Toutes les pages affichent « © 2026 Mon blog », sauf celles qui remplissent le bloc pied."""),
            ("texte", "Hériter du template de base : {% extends %}", """Définition :
{% extends %} indique qu'une page hérite d'un autre template. La page reprend alors tout le template de base, et ne réécrit que les blocs qu'elle veut remplir.

Syntaxe :
📄 Fichier : une page
```html
{% extends "base.html" %}                 <!-- ← toujours la toute première ligne -->

{% block nom_du_bloc %}
  contenu de la page
{% endblock %}
```
• le chemin "base.html" part du dossier templates/ ;
• tout ce qui est écrit en dehors d'un bloc est ignoré.

Exemple 1 : la page d'accueil
📄 Fichier : blogapp/templates/blogapp/accueil.html
```html
{% extends "base.html" %}

{% block titre %}Accueil · Mon blog{% endblock %}

{% block contenu %}
  <h1>Bienvenue !</h1>
  <p>Les derniers articles du blog.</p>
{% endblock %}
```
Exemple 2 : une page qui ajoute son propre CSS et son JavaScript
📄 Fichier : blogapp/templates/blogapp/contact.html
```html
{% extends "base.html" %}
{% load static %}

{% block css %}
  <link rel="stylesheet" href="{% static 'css/contact.css' %}">
{% endblock %}

{% block contenu %}
  <h1>Contact</h1>
{% endblock %}

{% block js %}
  <script src="{% static 'js/contact.js' %}" defer></script>
{% endblock %}
```
La vue ne change pas : render(request, "blogapp/accueil.html") suffit, Django assemble lui-même les deux templates."""),
            ("texte", "Garder le contenu du parent : {{ block.super }}", """Définition :
Quand une page remplit un bloc, elle remplace complètement son contenu par défaut. {{ block.super }} permet de garder ce contenu par défaut et d'y ajouter quelque chose.

Syntaxe :
📄 Fichier : une page
```html
{% block nom_du_bloc %}
  {{ block.super }}          <!-- ← le contenu du bloc dans le template parent -->
  ce que la page ajoute
{% endblock %}
```
Exemple 1 : compléter le titre de l'onglet
📄 Fichier : templates/base.html
```html
<title>{% block titre %}Mon blog{% endblock %}</title>
```
📄 Fichier : blogapp/templates/blogapp/contact.html
```html
{% extends "base.html" %}
{% block titre %}Contact · {{ block.super }}{% endblock %}
```
Résultat dans l'onglet :
```tableau
Contact · Mon blog
```
Exemple 2 : ajouter une ligne au pied de page
```html
{% block pied %}
  {{ block.super }}
  <p>Dernière mise à jour : mars 2026</p>
{% endblock %}
```"""),
            ("texte", "Plusieurs niveaux d'héritage", """Définition :
Un template peut hériter d'un template qui hérite lui-même de base.html. On crée ainsi un template intermédiaire pour une partie du site : par exemple toutes les pages du blog, avec une colonne de côté commune.

Syntaxe :
```tableau
templates/base.html                         ← le site entier
  └─ blogapp/templates/blogapp/blog_base.html   ← les pages du blog
       └─ blogapp/templates/blogapp/liste.html  ← une page du blog
```
Exemple 1 : le template intermédiaire du blog
📄 Fichier : blogapp/templates/blogapp/blog_base.html
```html
{% extends "base.html" %}

{% block contenu %}
  <div class="blog">
    <aside>
      <h3>Catégories</h3>
      {% block colonne %}{% endblock %}      <!-- ← un nouveau bloc, pour les pages du blog -->
    </aside>
    <section>
      {% block article %}{% endblock %}
    </section>
  </div>
{% endblock %}
```
Exemple 2 : une page du blog
📄 Fichier : blogapp/templates/blogapp/liste.html
```html
{% extends "blogapp/blog_base.html" %}

{% block article %}
  <h1>Tous les articles</h1>
{% endblock %}
```
La page liste.html reçoit le menu et le pied de page de base.html, et la colonne de blog_base.html."""),
            ("texte", "Le menu et le lien actif", """Définition :
Le menu se place dans le template de base, avec des liens {% url %}. Pour montrer au visiteur la page où il se trouve, on compare l'adresse actuelle (request.path) à celle du lien, et on ajoute une classe CSS au lien actif.

Syntaxe :
📄 Fichier : templates/base.html
```html
<a href="{% url 'nom_de_l_url' %}"
   {% if request.path == "/adresse/" %}class="actif"{% endif %}>Texte</a>
```
request est disponible dans les templates grâce au context processor django.template.context_processors.request, déjà présent dans TEMPLATES (settings.py).

Exemple 1 : le menu du blog
📄 Fichier : templates/base.html
```html
<nav>
  <a href="{% url 'blogapp:accueil' %}" {% if request.path == "/" %}class="actif"{% endif %}>Accueil</a>
  <a href="{% url 'blogapp:liste' %}" {% if request.path == "/articles/" %}class="actif"{% endif %}>Articles</a>
  <a href="{% url 'blogapp:contact' %}" {% if request.path == "/contact/" %}class="actif"{% endif %}>Contact</a>
</nav>
```
📄 Fichier : static/css/style.css
```css
nav a.actif {
  font-weight: bold;
  border-bottom: 2px solid #1e90ff;
}
```
Exemple 2 : le menu selon l'utilisateur connecté
📄 Fichier : templates/base.html
```html
<nav>
  <a href="{% url 'blogapp:accueil' %}">Accueil</a>
  {% if user.is_authenticated %}
    <span>Bonjour {{ user.username }}</span>
  {% else %}
    <a href="{% url 'login' %}">Connexion</a>
  {% endif %}
</nav>
```"""),
            ("texte", "Réutiliser un morceau : {% include %}", """Définition :
{% include %} insère un petit template dans un autre. On l'utilise pour un élément répété : une carte d'article, un formulaire, un message.

Syntaxe :
📄 Fichier : un template
```html
{% include "chemin/du/morceau.html" %}
{% include "chemin/du/morceau.html" with cle=valeur %}
```
Exemple 1 : une carte d'article
📄 Fichier : blogapp/templates/blogapp/_carte.html
```html
<article class="carte">
  <h2>{{ article.titre }}</h2>
  <p>{{ article.contenu|truncatewords:20 }}</p>
</article>
```
📄 Fichier : blogapp/templates/blogapp/liste.html
```html
{% for article in articles %}
  {% include "blogapp/_carte.html" %}
{% endfor %}
```
Exemple 2 : passer une valeur au morceau
```html
{% include "blogapp/_bouton.html" with texte="Lire la suite" %}
```
Par convention, le nom d'un morceau commence par un tiret bas : _carte.html."""),
            ("texte", "Les exercices sur les URL et les templates", """Exo1
Crée l'URL articles/<int:pk>/ et une vue detail_article qui affiche « Article numéro … ».

Exo2
Ajoute app_name = "blogapp" dans blogapp/urls.py, puis un menu avec {% url 'blogapp:accueil' %} et {% url 'blogapp:contact' %}.

Exo3
Dans une vue, envoie une liste de trois prénoms au template et affiche-la avec {% for %}, avec le numéro de chaque tour (forloop.counter).

Exo4
Affiche « Liste vide » avec {% empty %} quand la liste ne contient rien.

Exo5
Crée templates/base.html avec un {% block contenu %}, et fais-en hériter deux pages avec {% extends %}.

Exo6
Affiche une date au format jour/mois/année avec le filtre date, et un long texte coupé à 10 mots avec truncatewords."""),
        ],
        "exercices": [
            ("code", "Code : remplir un template",
             "Le moteur de templates remplace chaque {{ variable }} par sa valeur du contexte.\n"
             "Complétez afficher(gabarit, contexte) : pour chaque clé du dictionnaire, remplacez « {{ cle }} » "
             "(avec un espace de chaque côté du nom) par la valeur, convertie en texte.",
             "def afficher(gabarit, contexte):\n    page = gabarit\n    # pour chaque clé et valeur du contexte, remplacez \"{{ cle }}\" par la valeur\n"
             "    return page\n\n\n"
             "gabarit = \"<h1>{{ titre }}</h1><p>{{ nombre }} articles</p>\"\n"
             "print(afficher(gabarit, {\"titre\": \"Mon blog\", \"nombre\": 12}))\n",
             "<h1>Mon blog</h1><p>12 articles</p>"),
        ],
        "quiz": [
            ("Que fait <int:pk> dans path(\"articles/<int:pk>/\", …) ?",
             "<int:pk> capture un nombre dans l'adresse et le passe à la vue sous le nom pk.",
             [("Il capture un nombre de l'adresse et le passe à la vue", True), ("Il crée un article", False),
              ("Il affiche le numéro de la page", False)]),
            ("À quoi sert app_name = \"blogapp\" dans blogapp/urls.py ?",
             "app_name donne un préfixe aux noms des URL : on écrit alors {% url 'blogapp:accueil' %}.",
             [("À préfixer les noms des URL de l'application", True), ("À installer l'application", False),
              ("À choisir le dossier des templates", False)]),
            ("Quelle balise affiche un texte quand la liste d'une boucle est vide ?",
             "{% empty %} s'affiche à la place de la boucle quand la liste ne contient rien.",
             [("{% empty %}", True), ("{% else %}", False), ("{% none %}", False)]),
            ("Que doit contenir la première ligne d'un template qui hérite de base.html ?",
             "{% extends \"base.html\" %} doit être la toute première balise du template.",
             [("{% extends \"base.html\" %}", True), ("{% include \"base.html\" %}", False),
              ("{% block base %}", False)]),
        ],
    },
    # ------------------------------------------------------------------ modèles, migrations, administration
    {
        "nom": "Les modèles, les migrations et l'administration",
        "lecons": [
            ("texte", "Qu'est-ce qu'un modèle ?", """Définition :
Un modèle décrit une table de la base de données. C'est une classe Python qui hérite de models.Model, écrite dans le fichier models.py de l'application. Chaque attribut de la classe devient une colonne de la table ; chaque objet créé devient une ligne. Django écrit le SQL à votre place.

Syntaxe :
📄 Fichier : blogapp/models.py
```code
from django.db import models


class NomDuModele(models.Model):
    nom_du_champ = models.TypeDeChamp(options)
```
Exemple 1 : le modèle Article
📄 Fichier : blogapp/models.py
```code
from django.db import models


class Article(models.Model):
    titre = models.CharField(max_length=200)
    contenu = models.TextField()
    date_pub = models.DateTimeField(auto_now_add=True)
```
Exemple 2 : la table obtenue dans la base de données
```tableau
blogapp_article
id   titre              contenu            date_pub
1    Bonjour            Mon premier…       2026-03-14 10:00
2    Les vues Django    Une vue est…       2026-03-15 09:30
```
La colonne id (aussi appelée pk) est ajoutée automatiquement."""),
            ("texte", "Les champs d'un modèle", """Définition :
Le type de champ dit ce que contient la colonne : un texte court, un texte long, un nombre, une date…

Syntaxe :
📄 Fichier : blogapp/models.py
```syntaxe
nom_du_champ = models.TypeDeChamp(options)
```
```tableau
Champ             Contient                        Option importante
CharField         un texte court                  max_length (obligatoire)
TextField         un texte long
IntegerField      un nombre entier
DecimalField      un prix, une note               max_digits, decimal_places
BooleanField      vrai / faux                     default
DateField         une date
DateTimeField     une date et une heure           auto_now_add, auto_now
EmailField        une adresse courriel
SlugField         un slug pour les URL            unique=True
ImageField        une image                       upload_to
FileField         un fichier                      upload_to
```
Exemple 1 :
📄 Fichier : blogapp/models.py
```code
class Article(models.Model):
    titre = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    contenu = models.TextField()
    nbre_vues = models.IntegerField(default=0)
    est_pub = models.BooleanField(default=False)
    date_pub = models.DateTimeField(auto_now_add=True)    # ← remplie à la création
    date_modif = models.DateTimeField(auto_now=True)      # ← mise à jour à chaque enregistrement
```
Exemple 2 :
📄 Fichier : blogapp/models.py
```code
class Produit(models.Model):
    nom = models.CharField(max_length=100)
    prix = models.DecimalField(max_digits=8, decimal_places=2)
    en_stock = models.BooleanField(default=True)
```"""),
            ("texte", "Les options des champs : null, blank, default, unique", """Définition :
Les options règlent le comportement d'un champ : est-il obligatoire ? a-t-il une valeur par défaut ? peut-il y avoir des doublons ?

Syntaxe :
📄 Fichier : blogapp/models.py
```syntaxe
models.CharField(max_length=100, null=True, blank=True, default="", unique=True, verbose_name="Nom affiché")
```
```tableau
Option          Effet
null=True       la base de données accepte une valeur vide (NULL)
blank=True      le formulaire accepte un champ vide
default         la valeur donnée si on n'en fournit pas
unique=True     deux lignes ne peuvent pas avoir la même valeur
verbose_name    le nom affiché dans l'administration et les formulaires
help_text       une aide affichée sous le champ
```
Exemple 1 : un champ facultatif
📄 Fichier : blogapp/models.py
```code
class Profil(models.Model):
    bio = models.TextField(blank=True)                        # ← le formulaire accepte un champ vide
    site_web = models.URLField(blank=True)
    naissance = models.DateField(null=True, blank=True)        # ← une date vide : null=True en plus
```
Exemple 2 : une valeur par défaut et un champ unique
📄 Fichier : blogapp/models.py
```code
class Categorie(models.Model):
    nom = models.CharField(max_length=50, unique=True, verbose_name="Nom de la catégorie")
    active = models.BooleanField(default=True)
```
Pour un texte facultatif, on met seulement blank=True (Django enregistre un texte vide). Pour un nombre ou une date facultatifs, on met null=True et blank=True."""),
            ("texte", "La méthode __str__", """Définition :
__str__ donne le texte qui représente un objet : dans l'administration, dans le shell, et quand on affiche l'objet dans un template.

Syntaxe :
📄 Fichier : blogapp/models.py
```syntaxe
class NomDuModele(models.Model):
    def __str__(self):
        return texte
```
Exemple 1 :
📄 Fichier : blogapp/models.py
```code
class Article(models.Model):
    titre = models.CharField(max_length=200)

    def __str__(self):
        return self.titre
```
Sans __str__, l'administration affiche « Article object (1) » ; avec, elle affiche le titre.

Exemple 2 :
📄 Fichier : blogapp/models.py
```code
class Commentaire(models.Model):
    auteur = models.CharField(max_length=100)
    texte = models.TextField()

    def __str__(self):
        return f"{self.auteur} : {self.texte[:30]}"
```"""),
            ("texte", "La classe Meta : ordering et verbose_name", """Définition :
La classe Meta, écrite à l'intérieur du modèle, règle son comportement sans créer de colonne : l'ordre par défaut des résultats, le nom affiché, des contraintes.

Syntaxe :
📄 Fichier : blogapp/models.py
```syntaxe
class NomDuModele(models.Model):
    class Meta:
        ordering = ["champ"]
        verbose_name = "nom au singulier"
        verbose_name_plural = "nom au pluriel"
```
Exemple 1 : les articles du plus récent au plus ancien
📄 Fichier : blogapp/models.py
```code
class Article(models.Model):
    titre = models.CharField(max_length=200)
    date_pub = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_pub"]          # ← le signe moins : ordre décroissant
        verbose_name = "article"
        verbose_name_plural = "articles"
```
Exemple 2 : trier sur deux champs
```code
class Meta:
    ordering = ["categorie", "titre"]    # ← par catégorie, puis par titre
```"""),
            ("texte", "Les choix : choices et TextChoices", """Définition :
Pour un champ qui n'accepte que quelques valeurs (un statut, un niveau), on définit la liste des choix. Le formulaire affiche alors une liste déroulante.

Syntaxe :
📄 Fichier : blogapp/models.py
```syntaxe
class NomDuModele(models.Model):
    class NomDesChoix(models.TextChoices):
        VALEUR = "valeur_en_base", "Libellé affiché"

    champ = models.CharField(max_length=20, choices=NomDesChoix.choices, default=NomDesChoix.VALEUR)
```
Exemple 1 :
📄 Fichier : blogapp/models.py
```code
class Article(models.Model):
    class Statut(models.TextChoices):
        BROUILLON = "brouillon", "Brouillon"
        PUBLIE = "publie", "Publié"

    statut = models.CharField(max_length=10, choices=Statut.choices, default=Statut.BROUILLON)
```
Exemple 2 : afficher le libellé dans un template
📄 Fichier : blogapp/templates/blogapp/detail.html
```html
<p>Statut : {{ article.get_statut_display }}</p>   <!-- ← affiche « Publié » et non « publie » -->
```"""),
            ("texte", "L'adresse d'un objet : get_absolute_url", """Définition :
get_absolute_url est une méthode du modèle qui renvoie l'adresse de la page de l'objet. Les vues CreateView et UpdateView l'utilisent pour rediriger après l'enregistrement, et les templates pour faire des liens.

Syntaxe :
📄 Fichier : blogapp/models.py
```syntaxe
from django.urls import reverse

def get_absolute_url(self):
    return reverse("nom_de_l_url", args=[self.pk])
```
Exemple 1 :
📄 Fichier : blogapp/models.py
```code
from django.db import models
from django.urls import reverse


class Article(models.Model):
    titre = models.CharField(max_length=200)

    def get_absolute_url(self):
        return reverse("blogapp:detail", args=[self.pk])
```
Exemple 2 : le lien dans un template
📄 Fichier : blogapp/templates/blogapp/liste.html
```html
<a href="{{ article.get_absolute_url }}">{{ article.titre }}</a>
```"""),
            ("texte", "Créer les migrations : makemigrations", """Définition :
Une migration est un fichier qui décrit un changement de la base de données (créer une table, ajouter une colonne). makemigrations lit models.py et écrit ces fichiers dans le dossier migrations/ de l'application.

Syntaxe :
📄 Où : dans le terminal, dans le dossier qui contient manage.py
```bash
python manage.py makemigrations
python manage.py makemigrations blogapp     # seulement pour une application
```
Exemple 1 :
```bash
python manage.py makemigrations
```
Résultat :
```tableau
Migrations for 'blogapp':
  blogapp/migrations/0001_initial.py
    + Create model Article
```
Exemple 2 : après avoir ajouté un champ au modèle
```tableau
Migrations for 'blogapp':
  blogapp/migrations/0002_article_nbre_vues.py
    + Add field nbre_vues to article
```
Si un champ ajouté est obligatoire et que la table contient déjà des lignes, Django demande quelle valeur leur donner : le plus simple est de prévoir default=… ou null=True."""),
            ("texte", "Appliquer les migrations : migrate", """Définition :
migrate applique les migrations à la base de données : les tables sont réellement créées ou modifiées. À chaque modification d'un modèle, on lance makemigrations, puis migrate.

Syntaxe :
📄 Où : dans le terminal
```bash
python manage.py migrate
python manage.py showmigrations      # la liste des migrations, appliquées [X] ou non [ ]
```
Exemple 1 :
```bash
python manage.py migrate
```
Résultat :
```tableau
Applying blogapp.0001_initial... OK
```
Exemple 2 : le cycle complet après une modification
```bash
python manage.py makemigrations
python manage.py migrate
```
Les fichiers de migration font partie du code : ils vont sur GitHub avec le reste du projet."""),
            ("texte", "Créer un administrateur : createsuperuser", """Définition :
Django fournit une interface d'administration toute prête, à l'adresse /admin/. Pour s'y connecter, il faut un compte administrateur (superutilisateur), créé avec createsuperuser.

Syntaxe :
📄 Où : dans le terminal
```bash
python manage.py createsuperuser
```
Exemple 1 :
```bash
python manage.py createsuperuser
```
Django demande un nom d'utilisateur, une adresse courriel et un mot de passe (rien ne s'affiche pendant qu'on tape le mot de passe : c'est normal).

Exemple 2 : se connecter
Lancez le serveur (python manage.py runserver), puis ouvrez http://127.0.0.1:8000/admin/. La ligne path("admin/", admin.site.urls) de monsite/urls.py est déjà présente depuis startproject."""),
            ("texte", "Afficher un modèle dans l'administration : admin.register", """Définition :
Un modèle n'apparaît dans l'administration que si on l'enregistre dans le fichier admin.py de l'application.

Syntaxe :
📄 Fichier : blogapp/admin.py
```code
from django.contrib import admin

from .models import Article

admin.site.register(Article)
```
Exemple 1 : la forme la plus courte (ci-dessus)
On peut alors ajouter, modifier et supprimer des articles depuis /admin/.

Exemple 2 : avec le décorateur @admin.register
📄 Fichier : blogapp/admin.py
```code
from django.contrib import admin

from .models import Article


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    pass
```
Cette forme permet ensuite de personnaliser l'affichage (leçon suivante)."""),
            ("texte", "Personnaliser l'administration : list_display et compagnie", """Définition :
La classe ModelAdmin règle l'affichage d'un modèle dans l'administration : les colonnes, les filtres, la recherche.

Syntaxe :
📄 Fichier : blogapp/admin.py
```syntaxe
@admin.register(Modele)
class ModeleAdmin(admin.ModelAdmin):
    list_display = [...]
    list_filter = [...]
    search_fields = [...]
```
```tableau
Option               Effet
list_display         les colonnes de la liste
list_filter          les filtres sur le côté
search_fields        la barre de recherche
prepopulated_fields  remplit le slug pendant qu'on tape le titre
readonly_fields      champs affichés mais non modifiables
list_editable        champs modifiables directement dans la liste
```
Exemple 1 :
📄 Fichier : blogapp/admin.py
```code
@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ["titre", "statut", "date_pub"]
    list_filter = ["statut", "date_pub"]
    search_fields = ["titre", "contenu"]
```
Exemple 2 : le slug rempli automatiquement
```code
@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ["titre"]}
```"""),
            ("texte", "Le shell de Django : créer des objets", """Définition :
Le shell de Django est une console Python où le projet est déjà chargé : idéal pour essayer des requêtes. On y crée un objet avec save() ou avec objects.create().

Syntaxe :
📄 Où : dans le terminal
```bash
python manage.py shell
```
📄 Où : dans le shell
```syntaxe
objet = Modele(champ=valeur)
objet.save()
Modele.objects.create(champ=valeur)
```
Exemple 1 :
```code
from blogapp.models import Article

a = Article(titre="Bonjour", contenu="Mon premier article")
a.save()
```
Exemple 2 :
```code
Article.objects.create(titre="Deuxième", contenu="Encore un article")
```
Pour quitter le shell : exit()."""),
            ("texte", "Lire des objets : all, get, filter", """Définition :
objects est le gestionnaire du modèle : il permet de lire les objets de la base. all() renvoie tous les objets, get() un seul, filter() ceux qui respectent une condition.

Syntaxe :
```syntaxe
Modele.objects.all()
Modele.objects.get(champ=valeur)
Modele.objects.filter(champ=valeur)
```
Exemple 1 :
```code
Article.objects.all()
Article.objects.get(pk=1)
Article.objects.count()
```
Exemple 2 :
```code
Article.objects.filter(est_pub=True)
Article.objects.filter(titre__icontains="django")   # ← le titre contient « django »
```
get() provoque une erreur s'il ne trouve aucun objet, ou s'il en trouve plusieurs. Les autres méthodes (exclude, order_by…) sont détaillées dans le chapitre sur l'ORM."""),
            ("texte", "Modifier et supprimer des objets", """Définition :
Pour modifier un objet, on change ses attributs puis on appelle save(). Pour le supprimer, on appelle delete().

Syntaxe :
```syntaxe
objet.champ = nouvelle_valeur
objet.save()
objet.delete()
```
Exemple 1 : modifier
```code
a = Article.objects.get(pk=1)
a.titre = "Bonjour à tous"
a.save()
```
Exemple 2 : supprimer
```code
a = Article.objects.get(pk=1)
a.delete()
```"""),
            ("texte", "Afficher les objets dans une page", """Définition :
Pour afficher les objets de la base sur le site, la vue les lit avec objects, les envoie au template dans le contexte, et le template les parcourt avec {% for %}.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
objets = Modele.objects.all()
return render(request, "blogapp/page.html", {"objets": objets})
```
Exemple 1 : la liste des articles publiés
📄 Fichier : blogapp/views.py
```code
from django.shortcuts import render

from .models import Article


def liste_articles(request):
    articles = Article.objects.filter(est_pub=True)
    return render(request, "blogapp/liste.html", {"articles": articles})
```
📄 Fichier : blogapp/templates/blogapp/liste.html
```html
{% extends "base.html" %}
{% block contenu %}
  {% for article in articles %}
    <h2><a href="{{ article.get_absolute_url }}">{{ article.titre }}</a></h2>
  {% empty %}
    <p>Aucun article.</p>
  {% endfor %}
{% endblock %}
```
Exemple 2 : l'URL
📄 Fichier : blogapp/urls.py
```code
path("articles/", views.liste_articles, name="liste")
```"""),
            ("texte", "Afficher un objet : get_object_or_404", """Définition :
get_object_or_404 renvoie l'objet demandé, ou affiche une page « 404 — page introuvable » s'il n'existe pas (au lieu d'une erreur 500).

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
from django.shortcuts import get_object_or_404

objet = get_object_or_404(Modele, pk=pk)
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.shortcuts import get_object_or_404, render

from .models import Article


def detail_article(request, pk):
    article = get_object_or_404(Article, pk=pk, est_pub=True)
    return render(request, "blogapp/detail.html", {"article": article})
```
📄 Fichier : blogapp/templates/blogapp/detail.html
```html
{% extends "base.html" %}
{% block contenu %}
  <h1>{{ article.titre }}</h1>
  <p>{{ article.date_pub|date:"d/m/Y" }}</p>
  {{ article.contenu|linebreaks }}
  <a href="{% url 'blogapp:liste' %}">Retour aux articles</a>
{% endblock %}
```
Exemple 2 : avec un slug
📄 Fichier : blogapp/views.py
```code
def detail_article(request, slug):
    article = get_object_or_404(Article, slug=slug)
    return render(request, "blogapp/detail.html", {"article": article})
```"""),
            ("texte", "Les exercices sur les modèles", """Exo1
Crée le modèle Article (titre, contenu, est_pub, date_pub) avec une méthode __str__ et ordering = ["-date_pub"].

Exo2
Crée et applique les migrations, puis regarde le fichier créé dans blogapp/migrations/.

Exo3
Crée un superutilisateur, enregistre Article dans admin.py avec list_display et search_fields, puis ajoute trois articles depuis /admin/.

Exo4
Dans le shell, crée un article, modifie son titre, compte les articles, puis supprime-le.

Exo5
Écris la vue liste_articles et son template, qui affichent seulement les articles publiés.

Exo6
Écris la vue detail_article avec get_object_or_404, et vérifie qu'un numéro qui n'existe pas affiche une page 404."""),
        ],
        "exercices": [
            ("code", "Code : __str__ et l'ordre par défaut",
             "Sans base de données, imitez un modèle : complétez la méthode __str__ de la classe Article "
             "pour qu'elle renvoie le titre, puis triez la liste du plus récent au plus ancien "
             "(comme ordering = [\"-date_pub\"]).",
             "class Article:\n    def __init__(self, titre, date_pub):\n        self.titre = titre\n        self.date_pub = date_pub\n\n"
             "    def __str__(self):\n        # renvoyez le titre\n        return \"Article\"\n\n\n"
             "articles = [Article(\"Les vues\", \"2026-01-10\"), Article(\"Les modèles\", \"2026-03-02\"), "
             "Article(\"Les URL\", \"2026-02-15\")]\n"
             "# triez articles par date_pub, du plus récent au plus ancien\n\n"
             "for a in articles:\n    print(a)\n",
             "Les modèles\nLes URL\nLes vues"),
        ],
        "quiz": [
            ("De quelle classe hérite un modèle Django ?",
             "Un modèle est une classe qui hérite de models.Model.",
             [("models.Model", True), ("forms.Form", False), ("View", False)]),
            ("Quelle commande applique les migrations à la base de données ?",
             "makemigrations écrit les fichiers de migration ; migrate les applique à la base.",
             [("python manage.py migrate", True), ("python manage.py makemigrations", False),
              ("python manage.py runserver", False)]),
            ("Que fait ordering = [\"-date_pub\"] dans la classe Meta ?",
             "Le signe moins trie dans l'ordre décroissant : du plus récent au plus ancien.",
             [("Il trie du plus récent au plus ancien", True), ("Il supprime la date", False),
              ("Il trie du plus ancien au plus récent", False)]),
            ("Que se passe-t-il avec get_object_or_404(Article, pk=99) si l'article n'existe pas ?",
             "get_object_or_404 affiche une page 404 au lieu de provoquer une erreur 500.",
             [("Une page 404 s'affiche", True), ("Le site plante avec une erreur 500", False),
              ("Un article vide est créé", False)]),
        ],
    },
    # ------------------------------------------------------------------ relations
    {
        "nom": "Les relations entre modèles",
        "lecons": [
            ("texte", "ForeignKey : la relation un-à-plusieurs", """Définition :
Une ForeignKey (clé étrangère) relie un objet à un autre : un article a une catégorie, mais une catégorie a plusieurs articles. C'est la relation un-à-plusieurs, la plus courante. La ForeignKey se place dans le modèle du côté « plusieurs ».

Syntaxe :
📄 Fichier : blogapp/models.py
```syntaxe
champ = models.ForeignKey(AutreModele, on_delete=models.CASCADE)
```
Exemple 1 :
📄 Fichier : blogapp/models.py
```code
class Categorie(models.Model):
    nom = models.CharField(max_length=100)

    def __str__(self):
        return self.nom


class Article(models.Model):
    titre = models.CharField(max_length=200)
    categorie = models.ForeignKey(Categorie, on_delete=models.CASCADE)   # ← un article → une catégorie
```
Exemple 2 : la colonne créée dans la base
```tableau
blogapp_article
id   titre         categorie_id
1    Les vues      2            ← l'id de la catégorie
2    Les modèles   2
```"""),
            ("texte", "Que faire à la suppression : on_delete", """Définition :
on_delete, obligatoire sur une ForeignKey, dit ce qui arrive aux objets reliés quand on supprime l'objet principal (par exemple : que deviennent les articles si on supprime leur catégorie ?).

Syntaxe :
📄 Fichier : blogapp/models.py
```syntaxe
models.ForeignKey(Modele, on_delete=models.CHOIX)
```
```tableau
Valeur        Effet
CASCADE       les objets reliés sont supprimés aussi
PROTECT       la suppression est refusée tant qu'il reste des objets reliés
SET_NULL      le champ devient vide (il faut null=True)
SET_DEFAULT   le champ prend sa valeur par défaut (il faut default=…)
```
Exemple 1 : les commentaires disparaissent avec leur article
📄 Fichier : blogapp/models.py
```code
class Commentaire(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    texte = models.TextField()
```
Exemple 2 : un article garde sa place si sa catégorie est supprimée
📄 Fichier : blogapp/models.py
```code
class Article(models.Model):
    categorie = models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True, blank=True)
```"""),
            ("texte", "Relier à l'utilisateur : settings.AUTH_USER_MODEL", """Définition :
Pour relier un objet à un utilisateur (l'auteur d'un article), on ne cite pas directement la classe User : on utilise settings.AUTH_USER_MODEL. Le code continue ainsi de fonctionner si le projet change un jour de modèle d'utilisateur.

Syntaxe :
📄 Fichier : blogapp/models.py
```code
from django.conf import settings

auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
```
Exemple 1 :
📄 Fichier : blogapp/models.py
```code
from django.conf import settings
from django.db import models


class Article(models.Model):
    titre = models.CharField(max_length=200)
    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
```
Exemple 2 : l'utilisateur connecté devient l'auteur, dans une vue
📄 Fichier : blogapp/views.py
```code
Article.objects.create(titre="Bonjour", auteur=request.user)
```"""),
            ("texte", "Lire une relation et son sens inverse : related_name", """Définition :
De l'article vers l'auteur, on suit simplement l'attribut : article.auteur. Dans l'autre sens, Django crée un accès inverse, nommé nommodele_set ; related_name lui donne un nom plus clair.

Syntaxe :
📄 Fichier : blogapp/models.py
```code
auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="articles")
```
```syntaxe
article.auteur              # l'auteur de l'article
auteur.article_set.all()    # ses articles, sans related_name
auteur.articles.all()       # ses articles, avec related_name="articles"
```
Exemple 1 : dans une vue
📄 Fichier : blogapp/views.py
```code
def profil(request):
    articles = request.user.articles.all()
    return render(request, "blogapp/profil.html", {"articles": articles})
```
Exemple 2 : dans un template (sans parenthèses)
📄 Fichier : blogapp/templates/blogapp/profil.html
```html
<h2>Les articles de {{ auteur.username }}</h2>
<ul>
  {% for article in auteur.articles.all %}
    <li>{{ article.titre }}</li>
  {% endfor %}
</ul>
```"""),
            ("texte", "Filtrer à travers une relation : les doubles tirets bas", """Définition :
Dans filter(), deux tirets bas __ permettent de traverser une relation et de filtrer sur un champ du modèle relié.

Syntaxe :
```syntaxe
Modele.objects.filter(relation__champ=valeur)
```
Exemple 1 :
```code
Article.objects.filter(auteur__username="awa")
Article.objects.filter(categorie__nom="Django")
```
Exemple 2 : dans l'autre sens
```code
Categorie.objects.filter(article__titre__icontains="vue")   # ← les catégories qui ont un article sur les vues
```"""),
            ("texte", "ManyToManyField : la relation plusieurs-à-plusieurs", """Définition :
Un article peut avoir plusieurs étiquettes, et une étiquette peut être sur plusieurs articles : c'est la relation plusieurs-à-plusieurs. Django crée seul la table intermédiaire.

Syntaxe :
📄 Fichier : blogapp/models.py
```syntaxe
champ = models.ManyToManyField(AutreModele, blank=True, related_name="nom")
```
Exemple 1 :
📄 Fichier : blogapp/models.py
```code
class Etiquette(models.Model):
    nom = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.nom


class Article(models.Model):
    titre = models.CharField(max_length=200)
    etiquettes = models.ManyToManyField(Etiquette, blank=True, related_name="articles")
```
Exemple 2 : lire dans les deux sens
```code
article.etiquettes.all()
etiquette.articles.all()
Article.objects.filter(etiquettes__nom="django")
```"""),
            ("texte", "Ajouter et retirer des liens : add, remove, set, clear", """Définition :
Une relation plusieurs-à-plusieurs se modifie avec des méthodes, pas avec le signe = : add ajoute un lien, remove en retire un, set remplace tous les liens, clear les retire tous.

Syntaxe :
```syntaxe
objet.relation.add(a, b)
objet.relation.remove(a)
objet.relation.set([a, b])
objet.relation.clear()
```
Exemple 1 :
```code
django_tag = Etiquette.objects.create(nom="django")
debutant = Etiquette.objects.create(nom="débutant")
article.etiquettes.add(django_tag, debutant)
```
Exemple 2 :
```code
article.etiquettes.remove(debutant)
article.etiquettes.set([django_tag])
article.etiquettes.clear()
```"""),
            ("texte", "Une table intermédiaire avec des informations : through", """Définition :
Quand le lien lui-même porte une information (la date d'inscription d'un élève à un cours, sa note), on crée le modèle intermédiaire soi-même et on l'indique avec through.

Syntaxe :
📄 Fichier : blogapp/models.py
```syntaxe
champ = models.ManyToManyField(AutreModele, through="ModeleIntermediaire")
```
Exemple 1 :
📄 Fichier : blogapp/models.py
```code
class Inscription(models.Model):
    eleve = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    cours = models.ForeignKey("Cours", on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)       # ← l'information portée par le lien


class Cours(models.Model):
    titre = models.CharField(max_length=200)
    eleves = models.ManyToManyField(settings.AUTH_USER_MODEL, through="Inscription", related_name="cours_suivis")
```
Exemple 2 : créer un lien
```code
Inscription.objects.create(eleve=awa, cours=cours_django)
cours_django.eleves.all()
```"""),
            ("texte", "OneToOneField : la relation un-à-un", """Définition :
Un utilisateur a un seul profil, et un profil appartient à un seul utilisateur : c'est la relation un-à-un. On l'utilise surtout pour ajouter des informations à l'utilisateur de Django.

Syntaxe :
📄 Fichier : blogapp/models.py
```syntaxe
champ = models.OneToOneField(AutreModele, on_delete=models.CASCADE, related_name="nom")
```
Exemple 1 :
📄 Fichier : blogapp/models.py
```code
class Profil(models.Model):
    utilisateur = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profil")
    bio = models.TextField(blank=True)
    ville = models.CharField(max_length=100, blank=True)
```
Exemple 2 : l'accès dans les deux sens renvoie un seul objet (pas de .all())
```code
profil.utilisateur.username
request.user.profil.ville
```"""),
            ("texte", "Récapitulatif des trois relations", """Définition :
Django propose trois relations. On choisit selon la question : « combien d'objets de chaque côté ? »

Syntaxe :
```tableau
Relation             Champ             Exemple                         Accès inverse
un-à-plusieurs       ForeignKey        une catégorie, plusieurs articles   categorie.article_set.all()
plusieurs-à-plusieurs ManyToManyField  des articles, des étiquettes    etiquette.articles.all()
un-à-un              OneToOneField     un utilisateur, un profil       user.profil
```
Exemple 1 : un blog complet
📄 Fichier : blogapp/models.py
```code
class Article(models.Model):
    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="articles")
    categorie = models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True, blank=True)
    etiquettes = models.ManyToManyField(Etiquette, blank=True)
```
Exemple 2 : les commentaires d'un article
📄 Fichier : blogapp/models.py
```code
class Commentaire(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="commentaires")
    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    texte = models.TextField()
    date = models.DateTimeField(auto_now_add=True)
```"""),
            ("texte", "Moins de requêtes : select_related", """Définition :
Afficher l'auteur de 50 articles fait 1 requête pour la liste, puis 1 requête par article : 51 requêtes. select_related récupère les articles et leurs auteurs en une seule requête. Il s'utilise pour les ForeignKey et les OneToOneField.

Syntaxe :
```syntaxe
Modele.objects.select_related("relation1", "relation2")
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
def liste_articles(request):
    articles = Article.objects.select_related("auteur", "categorie")
    return render(request, "blogapp/liste.html", {"articles": articles})
```
Exemple 2 : le template n'a pas besoin de changer
```html
{% for article in articles %}
  {{ article.titre }} par {{ article.auteur.username }}
{% endfor %}
```"""),
            ("texte", "Moins de requêtes : prefetch_related", """Définition :
prefetch_related fait la même chose que select_related, mais pour les ManyToManyField et les accès inverses (auteur.articles) : une requête pour les objets, une seule autre pour tous leurs liens.

Syntaxe :
```syntaxe
Modele.objects.prefetch_related("relation")
```
Exemple 1 :
```code
articles = Article.objects.prefetch_related("etiquettes")
```
Exemple 2 : les deux ensemble
```code
articles = Article.objects.select_related("auteur").prefetch_related("etiquettes", "commentaires")
```"""),
            ("texte", "Compter les objets reliés : annotate et Count", """Définition :
annotate ajoute à chaque objet une valeur calculée par la base, par exemple le nombre de ses articles, sans faire une requête par objet.

Syntaxe :
```syntaxe
from django.db.models import Count

Modele.objects.annotate(nom=Count("relation"))
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.db.models import Count


def categories(request):
    categories = Categorie.objects.annotate(nb_articles=Count("article"))
    return render(request, "blogapp/categories.html", {"categories": categories})
```
📄 Fichier : blogapp/templates/blogapp/categories.html
```html
{% for categorie in categories %}
  <li>{{ categorie.nom }} ({{ categorie.nb_articles }})</li>
{% endfor %}
```
Exemple 2 : trier par nombre de commentaires
```code
Article.objects.annotate(nb=Count("commentaires")).order_by("-nb")
```"""),
            ("texte", "Les exercices sur les relations", """Exo1
Crée le modèle Categorie et relie Article à Categorie avec une ForeignKey (on_delete=models.SET_NULL).

Exo2
Ajoute un champ auteur à Article avec settings.AUTH_USER_MODEL et related_name="articles".

Exo3
Crée le modèle Commentaire relié à Article (related_name="commentaires"), puis affiche les commentaires sous chaque article.

Exo4
Ajoute des étiquettes à Article avec un ManyToManyField, puis, dans le shell, ajoute et retire des étiquettes avec add et remove.

Exo5
Crée un modèle Profil relié à l'utilisateur par un OneToOneField, avec une bio et une ville.

Exo6
Affiche la liste des catégories avec le nombre d'articles de chacune (annotate et Count), et utilise select_related dans la liste des articles."""),
        ],
        "exercices": [
            ("code", "Code : les articles d'un auteur",
             "Reproduisez auteur.articles.all() et l'annotation Count sans base de données.\n"
             "Complétez articles_de(auteur, articles), qui renvoie les titres des articles de cet auteur, "
             "et compter_par_auteur(articles), qui renvoie un dictionnaire {auteur: nombre d'articles}.",
             "articles = [\n    {\"titre\": \"Les vues\", \"auteur\": \"awa\"},\n    {\"titre\": \"Les modèles\", \"auteur\": \"moussa\"},\n"
             "    {\"titre\": \"Les URL\", \"auteur\": \"awa\"},\n]\n\n\n"
             "def articles_de(auteur, articles):\n    # les titres des articles dont l'auteur correspond\n    return []\n\n\n"
             "def compter_par_auteur(articles):\n    compte = {}\n    # ajoutez 1 au compteur de chaque auteur\n    return compte\n\n\n"
             "print(articles_de(\"awa\", articles))\nprint(compter_par_auteur(articles))\n",
             "['Les vues', 'Les URL']\n{'awa': 2, 'moussa': 1}"),
        ],
        "quiz": [
            ("Une catégorie a plusieurs articles. Quel champ place-t-on dans le modèle Article ?",
             "La relation un-à-plusieurs se fait avec une ForeignKey, du côté « plusieurs ».",
             [("Une ForeignKey vers la catégorie", True), ("Un ManyToManyField dans la catégorie", False),
              ("Un OneToOneField", False)]),
            ("Avec on_delete=models.CASCADE, que deviennent les articles si on supprime leur catégorie ?",
             "CASCADE supprime aussi les objets reliés.",
             [("Ils sont supprimés aussi", True), ("Ils restent sans catégorie", False), ("La suppression est refusée", False)]),
            ("Avec related_name=\"articles\", comment obtenir les articles d'un auteur ?",
             "related_name donne le nom de l'accès inverse : auteur.articles.all().",
             [("auteur.articles.all()", True), ("auteur.article_set.all()", False), ("Article.auteur.all()", False)]),
            ("Quelle méthode évite une requête par article pour lire son auteur (ForeignKey) ?",
             "select_related récupère les objets reliés par ForeignKey ou OneToOneField en une seule requête.",
             [("select_related(\"auteur\")", True), ("prefetch_related(\"auteur\")", False), ("annotate(\"auteur\")", False)]),
        ],
    },
]

SOLUTIONS = {
    "Code : remplir un template":
        "def afficher(gabarit, contexte):\n    page = gabarit\n    for cle, valeur in contexte.items():\n"
        "        page = page.replace(\"{{ \" + cle + \" }}\", str(valeur))\n    return page\n\n"
        "gabarit = \"<h1>{{ titre }}</h1><p>{{ nombre }} articles</p>\"\n"
        "print(afficher(gabarit, {\"titre\": \"Mon blog\", \"nombre\": 12}))\n",
    "Code : __str__ et l'ordre par défaut":
        "class Article:\n    def __init__(self, titre, date_pub):\n        self.titre = titre\n        self.date_pub = date_pub\n\n"
        "    def __str__(self):\n        return self.titre\n\n"
        "articles = [Article(\"Les vues\", \"2026-01-10\"), Article(\"Les modèles\", \"2026-03-02\"), "
        "Article(\"Les URL\", \"2026-02-15\")]\n"
        "articles.sort(key=lambda a: a.date_pub, reverse=True)\n\nfor a in articles:\n    print(a)\n",
    "Code : les articles d'un auteur":
        "articles = [\n    {\"titre\": \"Les vues\", \"auteur\": \"awa\"},\n    {\"titre\": \"Les modèles\", \"auteur\": \"moussa\"},\n"
        "    {\"titre\": \"Les URL\", \"auteur\": \"awa\"},\n]\n\n"
        "def articles_de(auteur, articles):\n    return [a[\"titre\"] for a in articles if a[\"auteur\"] == auteur]\n\n"
        "def compter_par_auteur(articles):\n    compte = {}\n    for a in articles:\n"
        "        compte[a[\"auteur\"]] = compte.get(a[\"auteur\"], 0) + 1\n    return compte\n\n"
        "print(articles_de(\"awa\", articles))\nprint(compter_par_auteur(articles))\n",
}
