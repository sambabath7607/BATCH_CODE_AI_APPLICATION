"""Formation Django, chapitres 1 à 6. Les chapitres 1 et 2 suivent le plan du cours de Python (Définition, Syntaxe,
Exemples, avec le fichier où écrire chaque code) ; les chapitres 3 à 6 reprennent la présentation « django_mot_cles_et_queryset »
(diapositives 2 à 101). Seules les erreurs techniques ont été corrigées (indentation, guillemets, balises perdues…).

Blocs : ```code (Python non exécuté), ```html (gabarits), ```bash (terminal), ```tableau (tableaux de la présentation)."""


def tableau(*lignes):
    """Bloc ```tableau aux colonnes alignées. Chaque ligne est un tuple de cellules."""
    largeurs = [max(len(ligne[i]) for ligne in lignes if i < len(ligne)) for i in range(max(map(len, lignes)))]
    texte = "\n".join("   ".join(c.ljust(largeurs[i]) for i, c in enumerate(ligne)).rstrip() for ligne in lignes)
    return f"```tableau\n{texte}\n```"


MODULES = [
    {
        "titre": "Django 1 · Mettre en place un projet Django",
        "lecons": [
            ("texte", "Présentation de la formation", """Définition :
Django est un framework web écrit en Python : un ensemble d'outils prêts à l'emploi pour créer des sites web complets (pages, formulaires, base de données, comptes utilisateurs, administration) sans tout réécrire soi-même.

Ce que vous allez construire
Pendant toute la formation, vous construisez pas à pas un vrai projet : un blog, avec des articles, des commentaires, des comptes utilisateurs, puis sa mise en ligne sur un serveur.

Le plan de chaque leçon
Chaque notion suit le même plan, comme dans le cours de Python :
• Définition : ce que c'est, et à quoi ça sert ;
• Syntaxe : comment l'écrire, et dans quel fichier ;
• Exemples : du code complet, à recopier et à essayer.

Au-dessus de chaque code, la ligne « 📄 Fichier : » indique toujours où l'écrire.

Prérequis
Les bases de Python : variables, conditions, boucles, fonctions, listes, dictionnaires et classes."""),
            ("texte", "Vérifier l'installation de Python", """Définition :
Django fonctionne avec Python. Avant tout, on vérifie que Python est installé et quelle est sa version.

Syntaxe :
📄 Où : dans le terminal (Windows : PowerShell ou l'invite de commandes ; Mac et Linux : Terminal)
```bash
python --version
```
Exemple 1 : sous Windows
```bash
python --version
```
Résultat attendu :
```tableau
Python 3.12.4
```
Exemple 2 : sous Mac ou Linux, la commande s'appelle souvent python3
```bash
python3 --version
```
Si la commande n'est pas reconnue, installez Python depuis python.org. Sous Windows, cochez la case « Add Python to PATH » pendant l'installation."""),
            ("texte", "Créer l'environnement virtuel (venv)", """Définition :
Un environnement virtuel est un dossier qui contient une copie de Python et les bibliothèques d'un seul projet. Chaque projet a ses propres versions de bibliothèques, sans conflit avec les autres projets de l'ordinateur.

Syntaxe :
📄 Où : dans le terminal, dans le dossier de votre projet
```bash
python -m venv nom_du_dossier
```
On appelle presque toujours ce dossier venv.

Exemple 1 : créer le dossier du projet, puis l'environnement virtuel
```bash
mkdir monsite
cd monsite
python -m venv venv
```
Exemple 2 : ce que l'on obtient
```tableau
monsite/
  venv/          ← l'environnement virtuel (ne pas modifier à la main)
```"""),
            ("texte", "Activer et désactiver l'environnement virtuel", """Définition :
Activer l'environnement virtuel indique au terminal d'utiliser le Python et les bibliothèques du projet. Il faut l'activer à chaque fois qu'on ouvre un nouveau terminal pour travailler sur le projet.

Syntaxe :
📄 Où : dans le terminal, dans le dossier monsite
```bash
venv\\Scripts\\activate          # Windows
source venv/bin/activate        # Mac et Linux
deactivate                      # pour le désactiver
```
Exemple 1 : sous Windows
```bash
venv\\Scripts\\activate
```
Exemple 2 : sous Mac ou Linux
```bash
source venv/bin/activate
```
Quand l'environnement est activé, son nom apparaît au début de la ligne du terminal :
```tableau
(venv) C:\\Users\\awa\\monsite>
```
Sous Windows, si PowerShell refuse d'exécuter le script, tapez une fois : Set-ExecutionPolicy -Scope CurrentUser RemoteSigned"""),
            ("texte", "Installer Django avec pip", """Définition :
pip est l'outil qui installe les bibliothèques Python. On l'utilise pour installer Django dans l'environnement virtuel activé.

Syntaxe :
📄 Où : dans le terminal, avec (venv) activé
```bash
pip install nom_de_la_bibliotheque
```
Exemple 1 : installer Django
```bash
pip install django
```
Exemple 2 : vérifier la version installée
```bash
python -m django --version
```
Résultat attendu (le numéro peut être différent) :
```tableau
5.2.7
```"""),
            ("texte", "Le fichier requirements.txt", """Définition :
requirements.txt est un fichier texte qui liste toutes les bibliothèques du projet, avec leur version. Il permet de réinstaller exactement les mêmes bibliothèques sur un autre ordinateur ou sur le serveur.

Syntaxe :
📄 Où : dans le terminal, dans le dossier monsite
```bash
pip freeze > requirements.txt          # créer ou mettre à jour la liste
pip install -r requirements.txt        # tout installer à partir de la liste
```
Exemple 1 : le contenu du fichier
📄 Fichier : monsite/requirements.txt
```tableau
asgiref==3.8.1
Django==5.2.7
sqlparse==0.5.1
```
Exemple 2 : sur un autre ordinateur
```bash
python -m venv venv
venv\\Scripts\\activate
pip install -r requirements.txt
```
Erreurs courantes
• « pip n'est pas reconnu » : l'environnement virtuel n'est pas activé ;
• « No module named django » : Django n'est pas installé dans l'environnement activé ;
• oublier de relancer pip freeze après avoir installé une nouvelle bibliothèque."""),
            ("texte", "Créer le projet : startproject", """Définition :
La commande startproject crée la structure de base d'un projet Django : le fichier manage.py et le dossier de configuration.

Syntaxe :
📄 Où : dans le terminal, dans le dossier monsite, avec (venv) activé
```bash
django-admin startproject nom_du_projet .
```
Le point à la fin crée le projet dans le dossier actuel, sans sous-dossier en trop.

Exemple 1 :
```bash
django-admin startproject monsite .
```
Exemple 2 : sans le point, on obtient un dossier de plus (monsite/monsite/monsite) : c'est une erreur fréquente
```bash
django-admin startproject monsite
```"""),
            ("texte", "La structure d'un projet Django", """Définition :
Un projet Django est composé du fichier manage.py et d'un dossier de configuration qui porte le nom du projet. Chaque fichier a un rôle précis.

Syntaxe :
📄 Où : la structure créée par startproject
```tableau
monsite/                 ← le dossier du projet
  manage.py              ← l'outil pour lancer les commandes du projet
  venv/                  ← l'environnement virtuel
  monsite/               ← le dossier de configuration
    __init__.py          ← indique que c'est un paquet Python (vide)
    settings.py          ← tous les réglages du projet
    urls.py              ← les adresses principales du site
    wsgi.py              ← le point d'entrée pour un serveur en production
    asgi.py              ← le point d'entrée pour un serveur asynchrone
```
Exemple 1 : les fichiers que l'on modifie le plus
• settings.py : les applications installées, les templates, la langue, la base de données ;
• urls.py : les adresses du site.

Exemple 2 : manage.py s'utilise toujours dans le terminal, depuis le dossier qui le contient
```bash
python manage.py runserver
python manage.py startapp blogapp
python manage.py migrate
```"""),
            ("texte", "Les exercices sur la mise en place du projet", """Exo1
Vérifie la version de Python installée sur ton ordinateur.

Exo2
Crée un dossier monsite, puis un environnement virtuel venv à l'intérieur, et active-le.

Exo3
Installe Django, puis affiche sa version avec python -m django --version.

Exo4
Crée le fichier requirements.txt avec pip freeze, puis ouvre-le pour voir son contenu.

Exo5
Crée le projet avec django-admin startproject monsite . (n'oublie pas le point) et dessine la structure des fichiers obtenus.

Exo6
Désactive l'environnement virtuel, ouvre un nouveau terminal, et réactive-le."""),
        ],
    },
    {
        "titre": "Django 2 · Serveur de développement, vues, templates et applications",
        "lecons": [
            ("texte", "Lancer le serveur de développement : runserver", """Définition :
Django contient un petit serveur web pour tester le site sur son ordinateur pendant le développement. On le lance avec la commande runserver.

Syntaxe :
📄 Où : dans le terminal, dans le dossier qui contient manage.py, avec (venv) activé
```bash
python manage.py runserver
python manage.py runserver 8080        # sur un autre port
```
Exemple 1 :
```bash
python manage.py runserver
```
Résultat :
```tableau
Starting development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK.
```
Ouvrez http://127.0.0.1:8000/ dans le navigateur : la page d'accueil de Django s'affiche.

Exemple 2 : arrêter le serveur
Dans le terminal, appuyez sur Ctrl + C.

Le serveur redémarre tout seul à chaque fichier Python enregistré. Il est fait pour développer seulement, jamais pour un site en ligne."""),
            ("texte", "Le fichier settings.py : les réglages de base", """Définition :
settings.py contient tous les réglages du projet. Au début, on règle surtout la langue, le fuseau horaire et le mode de développement.

Syntaxe :
📄 Fichier : monsite/settings.py
```code
DEBUG = True
LANGUAGE_CODE = "fr-fr"
TIME_ZONE = "Africa/Dakar"
```
Exemple 1 : mettre le site en français
📄 Fichier : monsite/settings.py
```code
LANGUAGE_CODE = "fr-fr"
TIME_ZONE = "Europe/Paris"
USE_I18N = True
USE_TZ = True
```
Les messages de Django (administration, erreurs de formulaire) s'affichent alors en français.

Exemple 2 : les réglages importants à connaître
```tableau
Réglage          Rôle
DEBUG            True pendant le développement (pages d'erreur détaillées), False en ligne
INSTALLED_APPS   la liste des applications du projet
TEMPLATES        où Django cherche les fichiers HTML
DATABASES        la base de données (SQLite par défaut)
STATIC_URL       l'adresse des fichiers CSS, JavaScript et images
```"""),
            ("texte", "Créer une application : startapp", """Définition :
Un projet Django est découpé en applications : chacune s'occupe d'une partie du site (le blog, les comptes, la boutique…). On crée une application avec startapp.

Syntaxe :
📄 Où : dans le terminal, dans le dossier qui contient manage.py
```bash
python manage.py startapp nom_de_l_application
```
Exemple 1 :
```bash
python manage.py startapp blogapp
```
Exemple 2 : les fichiers créés
```tableau
monsite/
  manage.py
  monsite/
  blogapp/               ← la nouvelle application
    __init__.py
    admin.py             ← l'administration des modèles
    apps.py              ← la configuration de l'application
    migrations/          ← les changements de la base de données
    models.py            ← les modèles (les tables)
    tests.py             ← les tests
    views.py             ← les vues
```
Il n'y a pas de fichier urls.py dans l'application : on le crée soi-même (voir la leçon sur les URL)."""),
            ("texte", "Déclarer l'application : INSTALLED_APPS", """Définition :
Django ne connaît une application que si elle est déclarée dans la liste INSTALLED_APPS de settings.py. Sans cela, ses modèles et ses templates sont ignorés.

Syntaxe :
📄 Fichier : monsite/settings.py
```code
INSTALLED_APPS = [
    # ... les applications de Django ...
    "nom_de_l_application",
]
```
Exemple 1 :
📄 Fichier : monsite/settings.py
```code
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "blogapp",
]
```
Exemple 2 : l'erreur si on oublie de déclarer l'application
```tableau
TemplateDoesNotExist at /
blogapp/accueil.html
```
Django ne trouve pas les templates de blogapp tant qu'elle n'est pas dans INSTALLED_APPS."""),
            ("texte", "Créer une première vue", """Définition :
Une vue est une fonction Python qui reçoit la requête du visiteur (request) et renvoie une réponse (la page). Les vues s'écrivent dans le fichier views.py de l'application.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.http import HttpResponse


def nom_de_la_vue(request):
    return HttpResponse("contenu de la page")
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.http import HttpResponse


def accueil(request):
    return HttpResponse("Bienvenue sur mon blog !")
```
Exemple 2 : deux vues dans le même fichier
📄 Fichier : blogapp/views.py
```code
from django.http import HttpResponse


def accueil(request):
    return HttpResponse("Bienvenue sur mon blog !")


def contact(request):
    return HttpResponse("Écrivez-nous à contact@monsite.com")
```
Une vue seule ne s'affiche pas encore : il faut la relier à une adresse (une URL), dans la leçon suivante."""),
            ("texte", "Relier une vue à une URL : path", """Définition :
Une URL relie une adresse du site (/contact/) à une vue. On écrit les URL de l'application dans un fichier urls.py, à créer soi-même dans le dossier de l'application, avec la fonction path.

Syntaxe :
📄 Fichier : blogapp/urls.py (à créer)
```code
from django.urls import path

from . import views

urlpatterns = [
    path("adresse/", views.nom_de_la_vue, name="nom_de_l_url"),
]
```
• "adresse/" : la fin de l'adresse dans le navigateur ("" pour la page d'accueil) ;
• views.nom_de_la_vue : la vue appelée, sans parenthèses ;
• name : le nom de l'URL, pour faire des liens plus tard.

Exemple 1 :
📄 Fichier : blogapp/urls.py
```code
from django.urls import path

from . import views

urlpatterns = [
    path("", views.accueil, name="accueil"),
    path("contact/", views.contact, name="contact"),
]
```
Exemple 2 : ce que l'on obtient
```tableau
Adresse dans le navigateur          Vue appelée
http://127.0.0.1:8000/              views.accueil
http://127.0.0.1:8000/contact/      views.contact
```
Ces URL ne fonctionnent qu'une fois branchées dans le urls.py du projet (leçon suivante)."""),
            ("texte", "Brancher les URL de l'application : include", """Définition :
Le fichier urls.py du projet est la porte d'entrée de toutes les adresses. On y branche les URL de chaque application avec la fonction include.

Syntaxe :
📄 Fichier : monsite/urls.py
```code
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("debut_de_l_adresse/", include("nom_de_l_application.urls")),
]
```
Exemple 1 : le blog sur la page d'accueil du site
📄 Fichier : monsite/urls.py
```code
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("blogapp.urls")),
]
```
Exemple 2 : le blog sous l'adresse /blog/
📄 Fichier : monsite/urls.py
```code
urlpatterns = [
    path("admin/", admin.site.urls),
    path("blog/", include("blogapp.urls")),
]
```
L'adresse de contact devient alors http://127.0.0.1:8000/blog/contact/ : le début (blog/) vient du projet, la fin (contact/) de l'application."""),
            ("texte", "Le chemin d'une adresse, de monsite/urls.py à la vue", """Définition :
Quand un visiteur tape une adresse, Django la lit toujours dans le même ordre : d'abord le fichier urls.py du dossier de configuration (indiqué par ROOT_URLCONF dans settings.py), puis, grâce à include, le fichier urls.py de l'application, jusqu'à trouver la vue à appeler.

Syntaxe :
📄 Fichier : monsite/settings.py (créé par startproject, à ne pas modifier)
```code
ROOT_URLCONF = "monsite.urls"          # ← le premier fichier d'URL que Django lit
```
📄 Fichier : monsite/urls.py (dossier de configuration)
```code
path("blog/", include("blogapp.urls"))     # ← « blog/ » est retiré, la suite est envoyée à blogapp/urls.py
```
📄 Fichier : blogapp/urls.py (application)
```code
path("contact/", views.contact, name="contact")    # ← « contact/ » trouve la vue
```
Exemple 1 : le visiteur tape http://127.0.0.1:8000/blog/contact/
```tableau
Étape   Où                        Ce que fait Django
1       monsite/settings.py       ROOT_URLCONF = "monsite.urls" : il ouvre monsite/urls.py
2       monsite/urls.py           « blog/ » correspond à path("blog/", include(...))
3       monsite/urls.py           il retire « blog/ » et envoie « contact/ » à blogapp/urls.py
4       blogapp/urls.py           « contact/ » correspond à path("contact/", views.contact)
5       blogapp/views.py          il appelle la vue contact(request), qui renvoie la page
```
Exemple 2 : les fichiers complets
📄 Fichier : monsite/urls.py
```code
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("blog/", include("blogapp.urls")),
]
```
📄 Fichier : blogapp/urls.py
```code
from django.urls import path

from . import views

urlpatterns = [
    path("", views.accueil, name="accueil"),        # ← /blog/
    path("contact/", views.contact, name="contact"),  # ← /blog/contact/
]
```
Django lit les lignes de urlpatterns de haut en bas et s'arrête à la première qui correspond."""),
            ("texte", "Plusieurs applications dans un même projet", """Définition :
Un projet contient souvent plusieurs applications (le blog, la boutique, les comptes). Chacune a son propre fichier urls.py, et on les branche toutes dans le urls.py du dossier de configuration, chacune avec son propre début d'adresse.

Syntaxe :
📄 Fichier : monsite/urls.py
```code
urlpatterns = [
    path("debut1/", include("application1.urls")),
    path("debut2/", include("application2.urls")),
]
```
Exemple 1 : trois applications
📄 Fichier : monsite/urls.py
```code
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("blogapp.urls")),          # ← le blog sur la page d'accueil
    path("boutique/", include("boutique.urls")),   # ← /boutique/…
    path("compte/", include("comptes.urls")),      # ← /compte/…
]
```
```tableau
Adresse tapée            Fichier lu ensuite      Vue appelée
/                        blogapp/urls.py         la vue d'accueil du blog
/boutique/panier/        boutique/urls.py        la vue du panier
/compte/profil/          comptes/urls.py         la vue du profil
```
Chaque application doit aussi être déclarée dans INSTALLED_APPS, et avoir son fichier urls.py.

Exemple 2 : l'erreur 404 quand on oublie l'include
Si boutique n'est pas branchée dans monsite/urls.py, l'adresse /boutique/panier/ affiche (avec DEBUG = True) :
```tableau
Page not found (404)
Using the URLconf defined in monsite.urls, Django tried these URL patterns, in this order:
    admin/
    compte/
The current path, boutique/panier/, didn't match any of these.
```
Lisez cette liste : elle montre toutes les adresses que Django connaît. Si le début (boutique/) n'y apparaît pas, l'include manque dans monsite/urls.py ; s'il y apparaît mais pas la fin, l'erreur est dans le urls.py de l'application."""),
            ("texte", "Le slash final : APPEND_SLASH", """Définition :
Par convention, les adresses Django se terminent par un slash (/contact/). Le réglage APPEND_SLASH, actif par défaut, redirige automatiquement /contact vers /contact/ au lieu d'afficher une erreur 404.

Syntaxe :
📄 Fichier : monsite/settings.py (facultatif : c'est déjà la valeur par défaut)
```code
APPEND_SLASH = True
```
Exemple 1 : avec path("contact/", ...)
```tableau
Adresse tapée        Résultat
/contact/            la page s'affiche
/contact             redirection automatique vers /contact/
```
Exemple 2 : une erreur fréquente dans urls.py
📄 Fichier : blogapp/urls.py
```code
urlpatterns = [
    path("contact", views.contact),     # à éviter : pas de slash final
    path("contact/", views.contact),    # correct
]
```"""),
            ("texte", "Dire à Django où sont les templates : TEMPLATES et DIRS", """Définition :
Un template est un fichier HTML que Django remplit avec des données. Pour trouver les templates, Django regarde le réglage TEMPLATES de settings.py :
• DIRS : la liste des dossiers de templates communs à tout le projet ;
• APP_DIRS : si True, Django cherche aussi dans le dossier templates/ de chaque application déclarée dans INSTALLED_APPS.

Syntaxe :
📄 Fichier : monsite/settings.py
```code
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]
```
BASE_DIR est le dossier du projet (celui qui contient manage.py) : il est déjà défini en haut de settings.py.

Exemple 1 : un dossier templates commun au projet (avec "DIRS": [BASE_DIR / "templates"])
```tableau
monsite/
  manage.py
  templates/             ← à créer, au même niveau que manage.py
    base.html
    accueil.html
```
Exemple 2 : les templates rangés dans l'application (avec "APP_DIRS": True)
```tableau
monsite/
  blogapp/
    templates/
      blogapp/           ← un sous-dossier au nom de l'application
        accueil.html
```
Le sous-dossier blogapp/ évite les confusions quand deux applications ont un template du même nom : on l'appelle alors "blogapp/accueil.html"."""),
            ("texte", "Afficher un template : render", """Définition :
La fonction render prend un template, le remplit avec des données, et renvoie la page HTML. Les données sont passées dans un dictionnaire appelé le contexte.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.shortcuts import render


def nom_de_la_vue(request):
    contexte = {"cle": "valeur"}
    return render(request, "chemin/du/template.html", contexte)
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.shortcuts import render


def accueil(request):
    return render(request, "blogapp/accueil.html")
```
📄 Fichier : blogapp/templates/blogapp/accueil.html
```html
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Mon blog</title>
</head>
<body>
  <h1>Bienvenue sur mon blog !</h1>
</body>
</html>
```
Exemple 2 : l'erreur TemplateDoesNotExist
Si Django affiche « TemplateDoesNotExist », vérifiez dans l'ordre :
• le chemin écrit dans render ("blogapp/accueil.html") ;
• le dossier du fichier (blogapp/templates/blogapp/) ;
• l'application dans INSTALLED_APPS, et "APP_DIRS": True dans TEMPLATES."""),
            ("texte", "Envoyer des données au template : le contexte", """Définition :
Le contexte est le dictionnaire passé à render. Chaque clé devient une variable que le template affiche entre doubles accolades {{ }}.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
contexte = {"nom_de_la_variable": valeur}
return render(request, "blogapp/page.html", contexte)
```
📄 Fichier : blogapp/templates/blogapp/page.html
```html
<p>{{ nom_de_la_variable }}</p>
```
Exemple 1 : un texte et un nombre
📄 Fichier : blogapp/views.py
```code
def accueil(request):
    contexte = {"titre": "Mon blog", "nombre_articles": 12}
    return render(request, "blogapp/accueil.html", contexte)
```
📄 Fichier : blogapp/templates/blogapp/accueil.html
```html
<h1>{{ titre }}</h1>
<p>Il y a {{ nombre_articles }} articles.</p>
```
Exemple 2 : une liste, parcourue avec {% for %}
📄 Fichier : blogapp/views.py
```code
def accueil(request):
    contexte = {"articles": ["Les vues", "Les URL", "Les templates"]}
    return render(request, "blogapp/accueil.html", contexte)
```
📄 Fichier : blogapp/templates/blogapp/accueil.html
```html
<ul>
  {% for article in articles %}
    <li>{{ article }}</li>
  {% endfor %}
</ul>
```
Django échappe automatiquement les variables : un texte qui contient du HTML s'affiche comme du texte, sans être exécuté."""),
            ("texte", "Configurer les fichiers statiques : STATIC_URL et STATICFILES_DIRS", """Définition :
Les fichiers statiques sont les fichiers qui ne changent pas : CSS, JavaScript, images du site (logo, icônes). Django les trouve grâce à deux réglages de settings.py :
• STATIC_URL : le début de l'adresse des fichiers statiques dans le navigateur ;
• STATICFILES_DIRS : la liste des dossiers où vous rangez vos fichiers statiques.

Syntaxe :
📄 Fichier : monsite/settings.py
```code
STATIC_URL = "static/"                       # ← les fichiers seront à l'adresse /static/…
STATICFILES_DIRS = [BASE_DIR / "static"]     # ← le dossier static/, au même niveau que manage.py
```
STATIC_URL existe déjà dans settings.py ; il faut ajouter STATICFILES_DIRS.

Exemple 1 : le dossier à créer
```tableau
monsite/
  manage.py
  static/                ← à créer, au même niveau que manage.py
    css/
      style.css
    js/
      script.js
    images/
      logo.png
```
Exemple 2 : les fichiers statiques propres à une application
Django cherche aussi dans le dossier static/ de chaque application déclarée dans INSTALLED_APPS (sans rien ajouter dans settings.py) :
```tableau
blogapp/
  static/
    blogapp/             ← un sous-dossier au nom de l'application
      css/blog.css
```
Ne confondez pas avec les images envoyées par les utilisateurs (photo de profil, image d'un article) : ce sont les fichiers media, vus dans le chapitre sur les fichiers."""),
            ("texte", "Les balises {% load static %} et {% static %}", """Définition :
Dans un template, on n'écrit jamais l'adresse d'un fichier statique à la main. On charge d'abord la bibliothèque de balises avec {% load static %}, puis {% static %} fabrique l'adresse complète du fichier.

Syntaxe :
📄 Fichier : un template
```html
{% load static %}                          <!-- ← une fois, en haut du template -->
{% static 'chemin/du/fichier' %}           <!-- ← le chemin à partir du dossier static/ -->
```
Exemple 1 :
```html
{% load static %}
{% static 'css/style.css' %}
```
Résultat dans la page envoyée au navigateur :
```tableau
/static/css/style.css
```
Exemple 2 : un fichier dans le dossier static d'une application
```html
{% static 'blogapp/css/blog.css' %}
```
{% load static %} doit être écrit dans chaque template qui utilise {% static %}, même s'il hérite de base.html."""),
            ("texte", "Insérer un fichier CSS", """Définition :
Un fichier CSS se relie au template avec la balise <link>, placée dans le <head>, et dont l'adresse est donnée par {% static %}.

Syntaxe :
📄 Fichier : un template (dans le <head>)
```html
{% load static %}
<link rel="stylesheet" href="{% static 'css/nom_du_fichier.css' %}">
```
Exemple 1 : le fichier CSS
📄 Fichier : static/css/style.css
```css
h1 {
  color: #1e90ff;
}
```
Exemple 2 : le relier au template de base, pour toutes les pages
📄 Fichier : templates/base.html
```html
{% load static %}
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>Mon blog</title>
  <link rel="stylesheet" href="{% static 'css/style.css' %}">
</head>
<body>
  {% block contenu %}{% endblock %}
</body>
</html>
```"""),
            ("texte", "Insérer du code CSS directement dans un template", """Définition :
Pour quelques règles propres à une seule page, on peut écrire le CSS directement dans le template, entre des balises <style>. Pour tout le site, préférez un fichier CSS.

Syntaxe :
📄 Fichier : un template
```html
<style>
  /* règles CSS */
</style>
```
Exemple 1 : dans le <head> d'une page
📄 Fichier : blogapp/templates/blogapp/accueil.html
```html
<head>
  <style>
    .bandeau { background-color: #f0f0f0; padding: 20px; }
  </style>
</head>
```
Exemple 2 : un bloc prévu pour le CSS d'une page, dans le template de base
📄 Fichier : templates/base.html
```html
<head>
  <link rel="stylesheet" href="{% static 'css/style.css' %}">
  {% block css %}{% endblock %}            <!-- ← chaque page peut y ajouter son CSS -->
</head>
```
📄 Fichier : blogapp/templates/blogapp/accueil.html
```html
{% extends "base.html" %}
{% block css %}
  <style>
    .bandeau { padding: 20px; }
  </style>
{% endblock %}
```"""),
            ("texte", "Insérer une image", """Définition :
Une image du site (logo, illustration) se range dans le dossier static/, et s'insère avec la balise <img> dont l'adresse est donnée par {% static %}. N'oubliez jamais l'attribut alt, qui décrit l'image.

Syntaxe :
📄 Fichier : un template
```html
{% load static %}
<img src="{% static 'images/nom_de_l_image.png' %}" alt="description de l'image">
```
Exemple 1 : le logo dans le menu
📄 Où ranger l'image : static/images/logo.png
📄 Fichier : templates/base.html
```html
{% load static %}
<nav>
  <a href="{% url 'blogapp:accueil' %}">
    <img src="{% static 'images/logo.png' %}" alt="Logo de mon blog" width="120">
  </a>
</nav>
```
Exemple 2 : une image de fond, depuis le fichier CSS
📄 Fichier : static/css/style.css
```css
.bandeau {
  background-image: url("../images/fond.jpg");   /* ← le chemin part du dossier css/ */
}
```
Dans un fichier CSS, {% static %} ne fonctionne pas : on écrit un chemin relatif au fichier CSS."""),
            ("texte", "Insérer un fichier JavaScript", """Définition :
Un fichier JavaScript se relie au template avec la balise <script src>, dont l'adresse est donnée par {% static %}. L'attribut defer attend que la page soit chargée avant d'exécuter le script.

Syntaxe :
📄 Fichier : un template (dans le <head>)
```html
{% load static %}
<script src="{% static 'js/nom_du_fichier.js' %}" defer></script>
```
Exemple 1 : le fichier JavaScript
📄 Fichier : static/js/script.js
```javascript
console.log("Le script de mon blog est chargé !");
```
Exemple 2 : le relier au template de base
📄 Fichier : templates/base.html
```html
{% load static %}
<head>
  <meta charset="utf-8">
  <link rel="stylesheet" href="{% static 'css/style.css' %}">
  <script src="{% static 'js/script.js' %}" defer></script>
</head>
```
Pour vérifier, ouvrez la page puis la console du navigateur (F12) : le message doit s'afficher."""),
            ("texte", "Insérer du code JavaScript directement dans un template", """Définition :
Pour un petit script propre à une page, on peut écrire le JavaScript directement dans le template, entre des balises <script>. Le code peut alors utiliser des valeurs envoyées par la vue.

Syntaxe :
📄 Fichier : un template
```html
<script>
  // code JavaScript
</script>
```
Exemple 1 : un script en bas de page
📄 Fichier : blogapp/templates/blogapp/accueil.html
```html
<button id="bouton">Cliquez-moi</button>
<script>
  document.querySelector("#bouton").addEventListener("click", () => {
    alert("Bonjour !");
  });
</script>
```
Exemple 2 : passer des données de la vue au JavaScript, en toute sécurité, avec le filtre json_script
📄 Fichier : blogapp/views.py
```code
def accueil(request):
    return render(request, "blogapp/accueil.html", {"notes": [12, 15, 18]})
```
📄 Fichier : blogapp/templates/blogapp/accueil.html
```html
{{ notes|json_script:"donnees-notes" }}
<script>
  const notes = JSON.parse(document.getElementById("donnees-notes").textContent);
  console.log(notes);
</script>
```
json_script protège contre l'injection de code : ne collez jamais une variable directement dans un script."""),
            ("texte", "Les erreurs courantes avec les fichiers statiques", """Définition :
Quand un CSS, une image ou un script ne s'affiche pas, la cause est presque toujours l'une de celles-ci.

Syntaxe :
```tableau
Symptôme                                  Cause et solution
TemplateSyntaxError : 'static' tag        {% load static %} oublié en haut du template
erreur 404 sur /static/…                  chemin mal écrit, ou STATICFILES_DIRS absent
le CSS modifié ne change rien             le navigateur garde l'ancienne version : Ctrl + F5
rien ne s'affiche avec DEBUG = False      runserver ne sert plus les statiques : voir la mise en ligne (collectstatic)
l'image de fond n'apparaît pas            chemin url(...) à écrire depuis le fichier CSS
```
Exemple 1 : vérifier qu'un fichier est trouvé
Ouvrez directement son adresse dans le navigateur : http://127.0.0.1:8000/static/css/style.css. Si le contenu du fichier s'affiche, il est bien trouvé.

Exemple 2 : demander à Django où il cherche
📄 Où : dans le terminal
```bash
python manage.py findstatic css/style.css
```
La commande affiche le chemin du fichier trouvé, ou « No matching file found »."""),
            ("texte", "Les exercices sur le serveur, les vues et les templates", """Exo1
Lance le serveur avec runserver, ouvre http://127.0.0.1:8000/, puis arrête-le avec Ctrl + C.

Exo2
Mets ton site en français dans settings.py (LANGUAGE_CODE) et choisis ton fuseau horaire (TIME_ZONE).

Exo3
Crée l'application blogapp et déclare-la dans INSTALLED_APPS.

Exo4
Écris une vue apropos qui renvoie « À propos de mon blog » avec HttpResponse, et relie-la à l'adresse /a-propos/ (blogapp/urls.py, puis include dans monsite/urls.py).

Exo5
Remplace HttpResponse par render : crée le template blogapp/templates/blogapp/apropos.html et envoie-lui ton prénom dans le contexte.

Exo6
Crée le dossier static/ avec css/style.css, images/logo.png et js/script.js, déclare STATICFILES_DIRS dans settings.py, puis insère le CSS, le logo et le script dans ton template avec {% load static %} et {% static %}."""),
        ],
    },
    {
        "titre": "Django 3 · Les formulaires HTML classiques (sans forms.py)",
        "lecons": [
            ("texte", "Le formulaire HTML et {% csrf_token %}", """Définition :
Le formulaire le plus simple est écrit directement en HTML dans le template, sans fichier forms.py. Django impose seulement une chose : la balise {% csrf_token %} dans chaque formulaire envoyé en POST. Elle protège contre les attaques CSRF (un autre site qui enverrait le formulaire à la place de l'utilisateur).

Syntaxe :
📄 Fichier : un template
```html
<form method="post">
  {% csrf_token %}                          <!-- ← obligatoire pour method="post" -->
  <input type="text" name="nom_du_champ">   <!-- ← name : le nom que la vue utilisera -->
  <button type="submit">Envoyer</button>
</form>
```
Exemple 1 : un formulaire de contact
📄 Fichier : blogapp/templates/blogapp/contact.html
```html
{% extends "base.html" %}
{% block contenu %}
  <h1>Contact</h1>
  <form method="post">
    {% csrf_token %}
    <label for="nom">Nom</label>
    <input type="text" id="nom" name="nom">

    <label for="email">Email</label>
    <input type="email" id="email" name="email">

    <label for="message">Message</label>
    <textarea id="message" name="message"></textarea>

    <button type="submit">Envoyer</button>
  </form>
{% endblock %}
```
Exemple 2 : l'erreur sans {% csrf_token %}
```tableau
Forbidden (403)
CSRF verification failed. Request aborted.
```
Sans action="…", le formulaire est envoyé à l'adresse de la page elle-même : c'est la même vue qui affiche et qui traite le formulaire."""),
            ("texte", "Recevoir les données : request.method et request.POST", """Définition :
Une même vue affiche le formulaire (requête GET, quand on ouvre la page) et le traite (requête POST, quand on clique sur « Envoyer »). request.method dit de quelle requête il s'agit ; request.POST.get("nom") donne la valeur du champ dont l'attribut name vaut "nom".

Syntaxe :
📄 Fichier : blogapp/views.py
```code
def nom_de_la_vue(request):
    if request.method == "POST":                       # ← le formulaire a été envoyé
        valeur = request.POST.get("nom_du_champ", "")  # ← "" si le champ est absent
        ...
    return render(request, "blogapp/page.html")         # ← sinon : afficher le formulaire
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.shortcuts import render


def contact(request):
    if request.method == "POST":
        nom = request.POST.get("nom", "").strip()
        email = request.POST.get("email", "").strip()
        message = request.POST.get("message", "").strip()
        return render(request, "blogapp/merci.html", {"nom": nom})
    return render(request, "blogapp/contact.html")
```
📄 Fichier : blogapp/urls.py
```code
path("contact/", views.contact, name="contact")
```
Exemple 2 : une recherche en GET (les données sont dans l'adresse : /recherche/?q=django)
📄 Fichier : blogapp/views.py
```code
def recherche(request):
    q = request.GET.get("q", "")
    articles = Article.objects.filter(titre__icontains=q) if q else []
    return render(request, "blogapp/recherche.html", {"q": q, "articles": articles})
```
📄 Fichier : blogapp/templates/blogapp/recherche.html
```html
<form method="get">                          <!-- ← pas de csrf_token pour GET -->
  <input type="search" name="q" value="{{ q }}">
  <button type="submit">Chercher</button>
</form>
```"""),
            ("texte", "Valider les données à la main", """Définition :
Sans forms.py, Django ne vérifie rien : c'est la vue qui contrôle chaque champ avec des conditions if, et range les erreurs dans un dictionnaire.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
erreurs = {}
if condition_fausse:
    erreurs["nom_du_champ"] = "Message d'erreur"
if erreurs:
    # réafficher le formulaire avec les erreurs
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
def contact(request):
    if request.method == "POST":
        nom = request.POST.get("nom", "").strip()
        email = request.POST.get("email", "").strip()
        message = request.POST.get("message", "").strip()
        erreurs = {}
        if not nom:
            erreurs["nom"] = "Le nom est obligatoire."
        if "@" not in email:
            erreurs["email"] = "Adresse email invalide."
        if len(message) < 10:
            erreurs["message"] = "Le message est trop court."
        if erreurs:
            valeurs = {"nom": nom, "email": email, "message": message}
            return render(request, "blogapp/contact.html", {"erreurs": erreurs, "valeurs": valeurs})
        return render(request, "blogapp/merci.html", {"nom": nom})
    return render(request, "blogapp/contact.html")
```
Exemple 2 : les limites de la validation à la main
• il faut tout écrire soi-même, pour chaque formulaire ;
• on oublie facilement une vérification ;
• pour les formulaires importants (inscription, paiement), préférez forms.Form ou ModelForm (chapitres suivants)."""),
            ("texte", "Réafficher les erreurs et les valeurs saisies", """Définition :
Quand le formulaire contient des erreurs, on le réaffiche avec un message sous chaque champ fautif, et avec les valeurs déjà tapées, pour que l'utilisateur n'ait pas à tout réécrire.

Syntaxe :
📄 Fichier : un template
```html
<input name="champ" value="{{ valeurs.champ|default:'' }}">   <!-- ← la valeur déjà tapée -->
{% if erreurs.champ %}<p class="erreur">{{ erreurs.champ }}</p>{% endif %}
```
Exemple 1 :
📄 Fichier : blogapp/templates/blogapp/contact.html
```html
<form method="post">
  {% csrf_token %}
  <label for="nom">Nom</label>
  <input type="text" id="nom" name="nom" value="{{ valeurs.nom|default:'' }}">
  {% if erreurs.nom %}<p class="erreur">{{ erreurs.nom }}</p>{% endif %}

  <label for="email">Email</label>
  <input type="email" id="email" name="email" value="{{ valeurs.email|default:'' }}">
  {% if erreurs.email %}<p class="erreur">{{ erreurs.email }}</p>{% endif %}

  <label for="message">Message</label>
  <textarea id="message" name="message">{{ valeurs.message|default:'' }}</textarea>
  {% if erreurs.message %}<p class="erreur">{{ erreurs.message }}</p>{% endif %}

  <button type="submit">Envoyer</button>
</form>
```
Exemple 2 : le style des erreurs
📄 Fichier : static/css/style.css
```css
.erreur {
  color: #c0392b;
  font-size: 0.9rem;
}
```"""),
            ("texte", "Enregistrer le message dans la base de données", """Définition :
Pour garder les messages reçus, on crée un modèle, puis la vue enregistre les données avec objects.create() une fois qu'elles sont valides.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
Modele.objects.create(champ1=valeur1, champ2=valeur2)
```
Exemple 1 : le modèle
📄 Fichier : blogapp/models.py
```code
class ContactMessage(models.Model):
    nom = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    date_envoi = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nom} ({self.email})"
```
Puis, dans le terminal : python manage.py makemigrations et python manage.py migrate.

Exemple 2 : l'enregistrement dans la vue (après la validation)
📄 Fichier : blogapp/views.py
```code
from .models import ContactMessage

ContactMessage.objects.create(nom=nom, email=email, message=message)
```
Enregistrez aussi ContactMessage dans blogapp/admin.py pour lire les messages dans /admin/."""),
            ("texte", "Envoyer un courriel : send_mail", """Définition :
send_mail envoie un courriel. Pendant le développement, on affiche les courriels dans le terminal au lieu de les envoyer vraiment, grâce au réglage EMAIL_BACKEND.

Syntaxe :
📄 Fichier : monsite/settings.py
```code
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"   # ← affiche les courriels dans le terminal
DEFAULT_FROM_EMAIL = "Mon blog <noreply@monsite.com>"
```
📄 Fichier : blogapp/views.py
```code
from django.core.mail import send_mail

send_mail(sujet, message, expediteur, [destinataire1, destinataire2])
```
Exemple 1 : prévenir l'administrateur d'un nouveau message
📄 Fichier : blogapp/views.py
```code
from django.conf import settings
from django.core.mail import send_mail

send_mail(
    subject=f"Nouveau message de {nom}",
    message=f"{message}\\n\\nRépondre à : {email}",
    from_email=settings.DEFAULT_FROM_EMAIL,
    recipient_list=["contact@monsite.com"],
)
```
Exemple 2 : l'expéditeur
N'utilisez pas l'adresse du visiteur comme from_email : les messageries rejetteraient le courriel. Mettez votre adresse dans from_email, et celle du visiteur dans le texte du message. L'envoi réel (SMTP) se règle au moment de la mise en ligne."""),
            ("texte", "Après l'envoi : redirect ou message de succès", """Définition :
Après un envoi réussi, on redirige vers une autre page avec redirect. Sans redirection, si l'utilisateur actualise la page, le navigateur renvoie le formulaire une deuxième fois.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
from django.shortcuts import redirect

return redirect("nom_de_l_url")
```
Exemple 1 : une page « Merci »
📄 Fichier : blogapp/views.py
```code
def contact(request):
    if request.method == "POST":
        # … récupérer, valider, enregistrer …
        return redirect("blogapp:merci")
    return render(request, "blogapp/contact.html")


def merci(request):
    return render(request, "blogapp/merci.html")
```
📄 Fichier : blogapp/urls.py
```code
path("contact/merci/", views.merci, name="merci")
```
Exemple 2 : un message de succès sur la même page
📄 Fichier : blogapp/views.py
```syntaxe
return render(request, "blogapp/contact.html", {"succes": True, "nom": nom})
```
📄 Fichier : blogapp/templates/blogapp/contact.html
```html
{% if succes %}
  <p class="succes">Merci {{ nom }}, votre message a été envoyé !</p>
{% endif %}
```"""),
            ("texte", "Un formulaire HTML dans une vue basée sur une classe : View", """Définition :
Une vue peut aussi être une classe qui hérite de View. Au lieu d'un if request.method, on écrit une méthode get() pour afficher le formulaire et une méthode post() pour le traiter.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.views import View


class NomDeLaVue(View):
    def get(self, request):
        ...                     # ← afficher le formulaire
    def post(self, request):
        ...                     # ← traiter request.POST
```
📄 Fichier : blogapp/urls.py
```code
path("adresse/", views.NomDeLaVue.as_view(), name="nom")   # ← une classe s'appelle avec .as_view()
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.shortcuts import redirect, render
from django.views import View


class ContactView(View):
    def get(self, request):
        return render(request, "blogapp/contact.html")

    def post(self, request):
        nom = request.POST.get("nom", "").strip()
        erreurs = {}
        if not nom:
            erreurs["nom"] = "Le nom est obligatoire."
        if erreurs:
            return render(request, "blogapp/contact.html", {"erreurs": erreurs})
        return redirect("blogapp:merci")
```
Exemple 2 : quelles vues acceptent un formulaire HTML écrit à la main ?
```tableau
Type de vue           Formulaire HTML classique   Pourquoi
vue fonction (FBV)    oui                         on écrit tout à la main
View, TemplateView    oui                         on écrit get() et post()
FormView              en partie                   prévue pour forms.py
CreateView            non                         a besoin d'un ModelForm ou de fields
UpdateView, DeleteView non                        fonctionnent avec un modèle
```"""),
            ("texte", "Les exercices sur les formulaires HTML", """Exo1
Crée la page contact.html avec un formulaire (nom, email, message), sans oublier {% csrf_token %}, et la vue contact qui l'affiche.

Exo2
Dans la vue, récupère les trois champs avec request.POST.get quand request.method vaut "POST".

Exo3
Ajoute la validation à la main : nom obligatoire, « @ » dans l'email, message d'au moins 10 caractères.

Exo4
Réaffiche les erreurs sous chaque champ, avec les valeurs déjà tapées.

Exo5
Crée le modèle ContactMessage, enregistre chaque message valide, et lis-les dans /admin/.

Exo6
Après l'envoi, redirige vers une page « Merci » avec redirect, puis réécris la vue sous forme de classe ContactView(View)."""),
        ],
    },
    {
        "titre": "Django 4 · Les formulaires avec forms.Form",
        "lecons": [
            ("texte", "Créer un formulaire dans forms.py", """Définition :
forms.Form est une classe de Django qui décrit un formulaire : ses champs, leurs règles et leurs messages d'erreur. Django s'occupe ensuite de l'affichage, de la validation et du nettoyage des données. Les formulaires s'écrivent dans un fichier forms.py, à créer dans l'application.

Syntaxe :
📄 Fichier : blogapp/forms.py (à créer)
```code
from django import forms


class NomDuFormulaire(forms.Form):
    nom_du_champ = forms.TypeDeChamp(options)
```
Exemple 1 : le formulaire de contact
📄 Fichier : blogapp/forms.py
```code
from django import forms


class ContactForm(forms.Form):
    nom = forms.CharField(max_length=50, label="Nom")
    email = forms.EmailField(label="Email")
    message = forms.CharField(widget=forms.Textarea, label="Message")
```
Exemple 2 : un formulaire d'inscription à un événement
📄 Fichier : blogapp/forms.py
```code
class InscriptionForm(forms.Form):
    prenom = forms.CharField(max_length=50)
    age = forms.IntegerField(min_value=12)
    accepte = forms.BooleanField(label="J'accepte le règlement")
```
Les champs de formulaire (forms.CharField…) ressemblent aux champs de modèle (models.CharField…), mais ils ne créent rien dans la base de données."""),
            ("texte", "Utiliser le formulaire dans une vue fonction", """Définition :
La vue crée le formulaire vide pour l'afficher (GET), ou rempli avec request.POST pour le traiter (POST). Elle l'envoie au template dans le contexte, sous le nom form.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
def nom_de_la_vue(request):
    if request.method == "POST":
        form = NomDuFormulaire(request.POST)      # ← formulaire rempli avec les données envoyées
        if form.is_valid():
            ...                                   # ← traiter les données
    else:
        form = NomDuFormulaire()                  # ← formulaire vide
    return render(request, "blogapp/page.html", {"form": form})
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.shortcuts import redirect, render

from .forms import ContactForm


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            return redirect("blogapp:merci")
    else:
        form = ContactForm()
    return render(request, "blogapp/contact.html", {"form": form})
```
Exemple 2 : une écriture plus courte, très utilisée
📄 Fichier : blogapp/views.py
```code
def contact(request):
    form = ContactForm(request.POST or None)      # ← vide en GET, rempli en POST
    if form.is_valid():
        return redirect("blogapp:merci")
    return render(request, "blogapp/contact.html", {"form": form})
```"""),
            ("texte", "Afficher le formulaire : {{ form.as_p }}", """Définition :
Dans le template, Django sait afficher tout le formulaire en une ligne : les étiquettes, les champs, les erreurs. On l'entoure soi-même de la balise <form>, de {% csrf_token %} et du bouton.

Syntaxe :
📄 Fichier : un template
```html
<form method="post">
  {% csrf_token %}
  {{ form.as_p }}                  <!-- ← chaque champ dans un paragraphe <p> -->
  <button type="submit">Envoyer</button>
</form>
```
```tableau
Écriture            Affichage
{{ form }}          les champs les uns sous les autres (dans des <div>)
{{ form.as_p }}     chaque champ dans un paragraphe <p>
{{ form.as_div }}   chaque champ dans un <div>
{{ form.as_ul }}    chaque champ dans un élément de liste <li>
```
Exemple 1 :
📄 Fichier : blogapp/templates/blogapp/contact.html
```html
{% extends "base.html" %}
{% block contenu %}
  <h1>Contact</h1>
  <form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Envoyer</button>
  </form>
{% endblock %}
```
Exemple 2 : le HTML produit par Django pour le champ nom
```html
<p>
  <label for="id_nom">Nom :</label>
  <input type="text" name="nom" maxlength="50" required id="id_nom">
</p>
```"""),
            ("texte", "Afficher les champs un par un", """Définition :
Pour placer chaque champ où l'on veut et l'habiller avec son propre HTML, on affiche les champs un par un : form.nom donne le champ, form.nom.label_tag son étiquette, form.nom.errors ses erreurs.

Syntaxe :
📄 Fichier : un template
```html
{{ form.nom_du_champ.label_tag }}
{{ form.nom_du_champ }}
{{ form.nom_du_champ.errors }}
{{ form.nom_du_champ.help_text }}
```
Exemple 1 :
📄 Fichier : blogapp/templates/blogapp/contact.html
```html
<form method="post">
  {% csrf_token %}
  <div class="champ">
    {{ form.nom.label_tag }}
    {{ form.nom }}
    {{ form.nom.errors }}
  </div>
  <div class="champ">
    {{ form.email.label_tag }}
    {{ form.email }}
    {{ form.email.errors }}
  </div>
  <button type="submit">Envoyer</button>
</form>
```
Exemple 2 : une boucle sur tous les champs
```html
{% for champ in form %}
  <div class="champ">
    {{ champ.label_tag }} {{ champ }}
    {% if champ.errors %}<p class="erreur">{{ champ.errors.0 }}</p>{% endif %}
  </div>
{% endfor %}
```"""),
            ("texte", "Valider et lire les données : is_valid() et cleaned_data", """Définition :
form.is_valid() vérifie tous les champs selon leurs règles (obligatoire, longueur, format d'email…). S'il renvoie True, les données vérifiées et converties (un nombre devient un int, une date un objet date) sont dans le dictionnaire form.cleaned_data.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
if form.is_valid():
    valeur = form.cleaned_data["nom_du_champ"]
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
def contact(request):
    form = ContactForm(request.POST or None)
    if form.is_valid():
        nom = form.cleaned_data["nom"]
        email = form.cleaned_data["email"]
        message = form.cleaned_data["message"]
        ContactMessage.objects.create(nom=nom, email=email, message=message)
        return redirect("blogapp:merci")
    return render(request, "blogapp/contact.html", {"form": form})
```
Exemple 2 : les données sont converties
📄 Fichier : blogapp/views.py
```code
form = InscriptionForm({"prenom": "Awa", "age": "25", "accepte": "on"})
if form.is_valid():
    print(form.cleaned_data["age"] + 1)     # ← 26 : "25" est devenu le nombre 25
```
On ne lit jamais request.POST directement quand on a un formulaire : on lit form.cleaned_data, qui ne contient que des données vérifiées."""),
            ("texte", "Afficher les erreurs du formulaire", """Définition :
Quand is_valid() renvoie False, Django range les erreurs dans le formulaire : form.errors pour toutes, form.nom.errors pour un champ, form.non_field_errors pour les erreurs qui concernent plusieurs champs. {{ form.as_p }} les affiche déjà ; on peut aussi les placer soi-même.

Syntaxe :
📄 Fichier : un template
```html
{{ form.non_field_errors }}
{{ form.nom_du_champ.errors }}
{% if form.errors %} … {% endif %}
```
Exemple 1 : un message général en haut du formulaire
📄 Fichier : blogapp/templates/blogapp/contact.html
```html
{% if form.errors %}
  <p class="erreur">Merci de corriger les erreurs ci-dessous.</p>
{% endif %}
{{ form.non_field_errors }}
```
Exemple 2 : changer le message d'erreur d'un champ
📄 Fichier : blogapp/forms.py
```code
class ContactForm(forms.Form):
    email = forms.EmailField(error_messages={
        "required": "Indiquez votre adresse email.",
        "invalid": "Cette adresse email n'est pas valide.",
    })
```"""),
            ("texte", "Valider un champ : la méthode clean_<champ>()", """Définition :
Pour une règle propre à un champ que Django ne connaît pas (interdire un mot, vérifier qu'un nom n'est pas déjà pris), on écrit dans le formulaire une méthode clean_ suivie du nom du champ. Elle renvoie la valeur (éventuellement modifiée), ou lance une erreur avec ValidationError.

Syntaxe :
📄 Fichier : blogapp/forms.py
```syntaxe
def clean_nom_du_champ(self):
    valeur = self.cleaned_data["nom_du_champ"]
    if valeur_incorrecte:
        raise forms.ValidationError("Message d'erreur")
    return valeur
```
Exemple 1 : refuser un message trop court
📄 Fichier : blogapp/forms.py
```code
class ContactForm(forms.Form):
    message = forms.CharField(widget=forms.Textarea)

    def clean_message(self):
        message = self.cleaned_data["message"]
        if len(message.split()) < 3:
            raise forms.ValidationError("Écrivez au moins trois mots.")
        return message
```
Exemple 2 : nettoyer une valeur
📄 Fichier : blogapp/forms.py
```code
def clean_email(self):
    return self.cleaned_data["email"].lower()     # ← l'email est toujours enregistré en minuscules
```"""),
            ("texte", "Valider plusieurs champs ensemble : la méthode clean()", """Définition :
Quand une règle concerne plusieurs champs (deux mots de passe identiques, une date de fin après la date de début), on écrit la méthode clean() du formulaire. Elle lit tous les champs, et ajoute une erreur avec add_error ou ValidationError.

Syntaxe :
📄 Fichier : blogapp/forms.py
```syntaxe
def clean(self):
    donnees = super().clean()
    if condition_fausse:
        self.add_error("nom_du_champ", "Message d'erreur")
    return donnees
```
Exemple 1 : deux mots de passe identiques
📄 Fichier : blogapp/forms.py
```code
class MotDePasseForm(forms.Form):
    mdp1 = forms.CharField(widget=forms.PasswordInput, label="Mot de passe")
    mdp2 = forms.CharField(widget=forms.PasswordInput, label="Confirmation")

    def clean(self):
        donnees = super().clean()
        if donnees.get("mdp1") != donnees.get("mdp2"):
            self.add_error("mdp2", "Les deux mots de passe ne correspondent pas.")
        return donnees
```
Exemple 2 : une erreur générale (affichée par form.non_field_errors)
```code
def clean(self):
    donnees = super().clean()
    if donnees.get("debut") and donnees.get("fin") and donnees["fin"] < donnees["debut"]:
        raise forms.ValidationError("La date de fin doit être après la date de début.")
    return donnees
```"""),
            ("texte", "Le formulaire dans une vue basée sur une classe : FormView", """Définition :
FormView est une vue toute prête pour un forms.Form : elle affiche le formulaire, le valide, réaffiche les erreurs, et appelle form_valid() quand tout est correct.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.urls import reverse_lazy
from django.views.generic.edit import FormView


class NomDeLaVue(FormView):
    template_name = "blogapp/page.html"       # ← le template qui affiche {{ form }}
    form_class = NomDuFormulaire              # ← le formulaire de forms.py
    success_url = reverse_lazy("nom_de_l_url")   # ← la page après un envoi réussi

    def form_valid(self, form):
        ...                                   # ← traiter form.cleaned_data
        return super().form_valid(form)
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.urls import reverse_lazy
from django.views.generic.edit import FormView

from .forms import ContactForm
from .models import ContactMessage


class ContactView(FormView):
    template_name = "blogapp/contact.html"
    form_class = ContactForm
    success_url = reverse_lazy("blogapp:merci")

    def form_valid(self, form):
        ContactMessage.objects.create(**form.cleaned_data)
        return super().form_valid(form)
```
Exemple 2 : l'URL
📄 Fichier : blogapp/urls.py
```code
path("contact/", views.ContactView.as_view(), name="contact")
```
Le template est le même que pour la vue fonction : {{ form.as_p }} dans une balise <form>. reverse_lazy (et non reverse) est obligatoire dans un attribut de classe."""),
            ("texte", "Les exercices sur forms.Form", """Exo1
Crée blogapp/forms.py avec ContactForm (nom, email, message en Textarea).

Exo2
Utilise ContactForm dans la vue contact, et affiche-le avec {{ form.as_p }}.

Exo3
Affiche ensuite les champs un par un, avec leur étiquette et leurs erreurs.

Exo4
Dans la vue, lis les données avec form.cleaned_data et enregistre-les dans ContactMessage.

Exo5
Ajoute clean_message() pour refuser un message de moins de trois mots, et clean_email() pour mettre l'email en minuscules.

Exo6
Réécris la vue avec FormView (template_name, form_class, success_url, form_valid)."""),
        ],
    },
    {
        "titre": "Django 5 · Les formulaires basés sur les modèles (ModelForm)",
        "lecons": [
            ("texte", "Qu'est-ce qu'un ModelForm ?", """Définition :
Un ModelForm est un formulaire construit automatiquement à partir d'un modèle : Django crée un champ de formulaire pour chaque champ du modèle, et la méthode save() enregistre directement l'objet dans la base. Plus besoin d'écrire les champs deux fois.

Syntaxe :
```tableau
models.py          le modèle (les colonnes de la table)
   ↓
forms.py           le ModelForm (construit à partir du modèle)
   ↓
views.py           la vue (fonction, CreateView ou UpdateView)
   ↓
template           {{ form.as_p }}
```
Exemple 1 : forms.Form contre ModelForm
```tableau
                  forms.Form                       ModelForm
Champs            écrits à la main                 pris dans le modèle
Enregistrement    à écrire (objects.create)        form.save()
Usage             contact, recherche               créer ou modifier un objet
```
Exemple 2 : les trois façons de l'utiliser (une leçon pour chacune)
• ModelForm + vue fonction ;
• ModelForm + CreateView / UpdateView (recommandé) ;
• CreateView avec model et fields, sans forms.py."""),
            ("texte", "Créer un ModelForm : Meta, model et fields", """Définition :
Un ModelForm hérite de forms.ModelForm. Dans sa classe Meta, model indique le modèle, et fields la liste des champs à montrer dans le formulaire.

Syntaxe :
📄 Fichier : blogapp/forms.py
```code
from django import forms

from .models import NomDuModele


class NomDuFormulaire(forms.ModelForm):
    class Meta:
        model = NomDuModele                # ← le modèle utilisé
        fields = ["champ1", "champ2"]      # ← les champs affichés, dans cet ordre
```
Exemple 1 :
📄 Fichier : blogapp/models.py
```code
class Article(models.Model):
    titre = models.CharField(max_length=200)
    contenu = models.TextField(blank=True)
    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date_pub = models.DateTimeField(auto_now_add=True)
```
📄 Fichier : blogapp/forms.py
```code
from django import forms

from .models import Article


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ["titre", "contenu"]      # ← l'auteur et la date ne sont pas demandés à l'utilisateur
```
Exemple 2 : exclude, labels et help_texts
📄 Fichier : blogapp/forms.py
```code
class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        exclude = ["auteur"]                          # ← tous les champs sauf auteur
        labels = {"titre": "Titre de l'article"}
        help_texts = {"contenu": "Le texte complet de l'article."}
```
N'utilisez jamais fields = "__all__" : un champ ajouté plus tard au modèle (par exemple est_admin) deviendrait modifiable par n'importe qui."""),
            ("texte", "Personnaliser les champs : widgets", """Définition :
Dans la classe Meta, widgets choisit comment chaque champ s'affiche en HTML, et attrs ajoute des attributs (classe CSS, texte indicatif, nombre de lignes).

Syntaxe :
📄 Fichier : blogapp/forms.py
```syntaxe
class Meta:
    widgets = {
        "champ": forms.TypeDeWidget(attrs={"attribut": "valeur"}),
    }
```
Exemple 1 :
📄 Fichier : blogapp/forms.py
```code
class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ["titre", "contenu"]
        widgets = {
            "titre": forms.TextInput(attrs={"class": "form-control", "placeholder": "Le titre"}),
            "contenu": forms.Textarea(attrs={"class": "form-control", "rows": 8}),
        }
```
Exemple 2 : une date avec le calendrier du navigateur
```code
widgets = {
    "date_evenement": forms.DateInput(attrs={"type": "date"}),
}
```
Les widgets et leurs attributs sont détaillés dans le chapitre suivant."""),
            ("texte", "Méthode 1 : ModelForm et vue fonction", """Définition :
Dans une vue fonction, un ModelForm s'utilise comme un forms.Form, avec une différence : form.save() crée l'objet dans la base. Avec commit=False, on récupère l'objet sans l'enregistrer, pour compléter un champ (l'auteur) avant le save().

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
form = NomDuFormulaire(request.POST or None)
if form.is_valid():
    objet = form.save(commit=False)     # ← l'objet, pas encore enregistré
    objet.champ = valeur
    objet.save()
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import ArticleForm


@login_required
def creer_article(request):
    form = ArticleForm(request.POST or None)
    if form.is_valid():
        article = form.save(commit=False)
        article.auteur = request.user        # ← l'utilisateur connecté devient l'auteur
        article.save()
        return redirect("blogapp:detail", pk=article.pk)
    return render(request, "blogapp/article_form.html", {"form": form})
```
Exemple 2 : le template
📄 Fichier : blogapp/templates/blogapp/article_form.html
```html
{% extends "base.html" %}
{% block contenu %}
  <h1>Nouvel article</h1>
  <form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Enregistrer</button>
  </form>
{% endblock %}
```"""),
            ("texte", "Modifier un objet : le paramètre instance", """Définition :
Pour modifier un objet existant, on donne l'objet au formulaire avec instance= : les champs s'affichent déjà remplis, et save() met à jour l'objet au lieu d'en créer un nouveau.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
objet = get_object_or_404(Modele, pk=pk)
form = NomDuFormulaire(request.POST or None, instance=objet)
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
@login_required
def modifier_article(request, pk):
    article = get_object_or_404(Article, pk=pk, auteur=request.user)   # ← seulement ses propres articles
    form = ArticleForm(request.POST or None, instance=article)
    if form.is_valid():
        form.save()
        return redirect("blogapp:detail", pk=article.pk)
    return render(request, "blogapp/article_form.html", {"form": form})
```
Exemple 2 : l'URL
📄 Fichier : blogapp/urls.py
```code
path("articles/<int:pk>/modifier/", views.modifier_article, name="modifier")
```
Le même template article_form.html sert à créer et à modifier."""),
            ("texte", "Méthode 2 : ModelForm et CreateView / UpdateView (recommandé)", """Définition :
CreateView et UpdateView sont des vues toutes prêtes pour créer et modifier un objet avec un ModelForm. Elles affichent, valident, enregistrent et redirigent toutes seules. C'est la méthode recommandée.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.views.generic import CreateView, UpdateView


class NomCreateView(CreateView):
    form_class = NomDuFormulaire                     # ← le ModelForm de forms.py
    template_name = "blogapp/article_form.html"
    success_url = reverse_lazy("nom_de_l_url")       # ← facultatif si le modèle a get_absolute_url
```
Exemple 1 : créer un article
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView

from .forms import ArticleForm


class ArticleCreateView(LoginRequiredMixin, CreateView):
    form_class = ArticleForm
    template_name = "blogapp/article_form.html"

    def form_valid(self, form):
        form.instance.auteur = self.request.user      # ← compléter l'objet avant l'enregistrement
        return super().form_valid(form)
```
Exemple 2 : modifier un article
📄 Fichier : blogapp/views.py
```code
from django.views.generic import UpdateView


class ArticleUpdateView(LoginRequiredMixin, UpdateView):
    form_class = ArticleForm
    template_name = "blogapp/article_form.html"

    def get_queryset(self):
        return Article.objects.filter(auteur=self.request.user)
```
📄 Fichier : blogapp/urls.py
```code
path("articles/nouveau/", views.ArticleCreateView.as_view(), name="creer"),
path("articles/<int:pk>/modifier/", views.ArticleUpdateView.as_view(), name="modifier"),
```"""),
            ("texte", "Méthode 3 : CreateView avec model et fields (sans forms.py)", """Définition :
Pour aller vite, CreateView et UpdateView peuvent construire le ModelForm elles-mêmes : on donne model et fields directement dans la vue, sans fichier forms.py. C'est rapide, mais on ne peut pas personnaliser les widgets ni ajouter de validation.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
class NomCreateView(CreateView):
    model = NomDuModele
    fields = ["champ1", "champ2"]
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
class CategorieCreateView(CreateView):
    model = Categorie
    fields = ["nom"]
    success_url = reverse_lazy("blogapp:categories")
```
Exemple 2 : le nom du template par défaut
Sans template_name, Django cherche nomdumodele_form.html dans le dossier de l'application :
```tableau
blogapp/templates/blogapp/categorie_form.html
```
```tableau
Méthode                         Avantage                      Limite
ModelForm + vue fonction        contrôle total                plus de code
ModelForm + CreateView          peu de code, personnalisable  à comprendre d'abord
CreateView + model et fields    le plus rapide                pas de widgets ni de validation
```"""),
            ("texte", "Les exercices sur les ModelForm", """Exo1
Crée ArticleForm dans blogapp/forms.py avec les champs titre et contenu.

Exo2
Ajoute des widgets : une classe CSS et un texte indicatif pour le titre, 8 lignes pour le contenu.

Exo3
Écris la vue fonction creer_article qui enregistre l'article avec l'utilisateur connecté comme auteur (commit=False).

Exo4
Écris modifier_article avec instance=, en n'autorisant que l'auteur de l'article.

Exo5
Réécris ces deux vues avec CreateView et UpdateView.

Exo6
Crée CategorieCreateView avec model et fields, sans forms.py, et son template categorie_form.html."""),
        ],
    },
    {
        "titre": "Django 6 · Champs, options, widgets et validateurs",
        "lecons": [
            ("texte", "Les champs de formulaire", """Définition :
Chaque champ d'un formulaire (forms.Form) est créé avec une classe de forms : elle décide quelles valeurs sont acceptées, comment elles sont converties, et quel élément HTML est affiché.

Syntaxe :
📄 Fichier : blogapp/forms.py
```syntaxe
nom_du_champ = forms.TypeDeChamp(options)
```
Exemple 1 : les champs les plus courants
📄 Fichier : blogapp/forms.py
```code
from django import forms


class ProfilForm(forms.Form):
    pseudo = forms.CharField(max_length=30)            # ← texte court
    email = forms.EmailField()                         # ← email vérifié
    age = forms.IntegerField()                         # ← nombre entier
    site = forms.URLField(required=False)              # ← adresse web
    naissance = forms.DateField()                      # ← date
    newsletter = forms.BooleanField(required=False)    # ← case à cocher
```
Exemple 2 : texte long et mot de passe (un CharField avec un autre widget)
📄 Fichier : blogapp/forms.py
```code
class InscriptionForm(forms.Form):
    bio = forms.CharField(widget=forms.Textarea)
    mot_de_passe = forms.CharField(widget=forms.PasswordInput)
```
Le tableau récapitulatif de tous les champs se trouve à la fin du chapitre."""),
            ("texte", "Les options d'un champ : required, label, initial, help_text", """Définition :
Les options règlent le comportement et l'affichage d'un champ : obligatoire ou non, texte de l'étiquette, valeur déjà remplie, aide sous le champ.

Syntaxe :
📄 Fichier : blogapp/forms.py
```syntaxe
forms.CharField(required=False, label="Texte", initial="valeur", help_text="Aide", max_length=50, min_length=2)
```
```tableau
Option          Effet
required        False : le champ peut rester vide (True par défaut)
label           le texte de l'étiquette affichée
initial         une valeur déjà remplie à l'affichage
help_text       un texte d'aide sous le champ
max_length      longueur maximale (CharField)
min_length      longueur minimale (CharField)
disabled        le champ est affiché mais non modifiable
```
Exemple 1 :
📄 Fichier : blogapp/forms.py
```code
class ContactForm(forms.Form):
    nom = forms.CharField(label="Nom complet", max_length=50)
    telephone = forms.CharField(required=False, help_text="Facultatif")
    ville = forms.CharField(initial="Dakar")
```
Exemple 2 : un mot de passe d'au moins 8 caractères
```code
mot_de_passe = forms.CharField(min_length=8, widget=forms.PasswordInput, label="Mot de passe")
```"""),
            ("texte", "Choisir l'affichage : le paramètre widget", """Définition :
Le widget est l'élément HTML affiché pour un champ. Chaque champ a un widget par défaut (CharField → <input type="text">), qu'on peut remplacer avec le paramètre widget.

Syntaxe :
📄 Fichier : blogapp/forms.py
```syntaxe
forms.TypeDeChamp(widget=forms.TypeDeWidget())
```
```tableau
Widget              Affiche
TextInput           <input type="text">
Textarea            <textarea> (texte long)
PasswordInput       <input type="password"> (caractères masqués)
EmailInput          <input type="email">
NumberInput         <input type="number">
DateInput           <input> pour une date
CheckboxInput       une case à cocher
Select              une liste déroulante
RadioSelect         des boutons radio
HiddenInput         un champ caché
```
Exemple 1 :
📄 Fichier : blogapp/forms.py
```code
class CommentaireForm(forms.Form):
    texte = forms.CharField(widget=forms.Textarea)
```
Exemple 2 : une date avec le calendrier du navigateur
```code
naissance = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
```"""),
            ("texte", "Ajouter des attributs HTML : attrs", """Définition :
attrs est un dictionnaire, donné au widget, qui ajoute des attributs HTML à l'élément affiché : une classe CSS, un texte indicatif (placeholder), le nombre de lignes d'un textarea…

Syntaxe :
📄 Fichier : blogapp/forms.py
```syntaxe
forms.TypeDeChamp(
    widget=forms.TypeDeWidget(attrs={"attribut_html": "valeur"})
)
```
Exemple 1 :
📄 Fichier : blogapp/forms.py
```code
nom = forms.CharField(
    max_length=50,
    widget=forms.TextInput(attrs={
        "class": "form-control",        # ← une classe CSS (Bootstrap par exemple)
        "placeholder": "Votre nom",     # ← le texte gris dans le champ vide
    }),
)
```
Exemple 2 : le HTML obtenu
```html
<input type="text" name="nom" maxlength="50" class="form-control" placeholder="Votre nom" required id="id_nom">
```
Le tableau de tous les attributs utilisables dans attrs se trouve à la fin du chapitre."""),
            ("texte", "Les champs à choix : ChoiceField, Select, RadioSelect", """Définition :
ChoiceField propose une liste de choix. choices est une liste de paires (valeur enregistrée, texte affiché). Par défaut, le choix s'affiche en liste déroulante (Select) ; RadioSelect affiche des boutons radio. MultipleChoiceField permet plusieurs choix.

Syntaxe :
📄 Fichier : blogapp/forms.py
```syntaxe
forms.ChoiceField(choices=[("valeur", "Texte affiché"), ...], widget=forms.Select)
```
Exemple 1 :
📄 Fichier : blogapp/forms.py
```code
NIVEAUX = [("debutant", "Débutant"), ("moyen", "Intermédiaire"), ("avance", "Avancé")]


class InscriptionForm(forms.Form):
    niveau = forms.ChoiceField(choices=NIVEAUX)                              # ← liste déroulante
    niveau_radio = forms.ChoiceField(choices=NIVEAUX, widget=forms.RadioSelect)   # ← boutons radio
```
Exemple 2 : plusieurs choix avec des cases à cocher
```code
LANGAGES = [("py", "Python"), ("js", "JavaScript"), ("html", "HTML")]

langages = forms.MultipleChoiceField(choices=LANGAGES, widget=forms.CheckboxSelectMultiple)
```
Dans form.cleaned_data, on obtient la valeur enregistrée ("debutant"), pas le texte affiché."""),
            ("texte", "Les champs numériques : min_value, max_value, decimal_places", """Définition :
IntegerField (entier), FloatField (décimal) et DecimalField (décimal précis, pour les prix) acceptent des limites. Django refuse automatiquement les valeurs en dehors.

Syntaxe :
📄 Fichier : blogapp/forms.py
```syntaxe
forms.IntegerField(min_value=0, max_value=100)
forms.DecimalField(max_digits=8, decimal_places=2)
```
• max_digits : le nombre total de chiffres ;
• decimal_places : le nombre de chiffres après la virgule.

Exemple 1 :
📄 Fichier : blogapp/forms.py
```code
class NoteForm(forms.Form):
    note = forms.IntegerField(min_value=0, max_value=20)
    coefficient = forms.FloatField(min_value=0.5)
```
Exemple 2 : un prix
📄 Fichier : blogapp/forms.py
```code
prix = forms.DecimalField(max_digits=8, decimal_places=2, min_value=0)   # ← jusqu'à 999999.99
```"""),
            ("texte", "Les validateurs : validators", """Définition :
Un validateur est une fonction qui vérifie une valeur et lance une erreur si elle ne convient pas. Django en fournit beaucoup (longueur, nombre minimal, expression régulière…) ; on les donne à un champ dans la liste validators. Ils fonctionnent dans les formulaires comme dans les modèles.

Syntaxe :
📄 Fichier : blogapp/forms.py (ou blogapp/models.py)
```syntaxe
from django.core.validators import NomDuValidateur

champ = forms.TypeDeChamp(validators=[NomDuValidateur(valeur)])
```
Exemple 1 : des validateurs de Django
📄 Fichier : blogapp/forms.py
```code
from django.core.validators import MinValueValidator, RegexValidator


class InscriptionForm(forms.Form):
    age = forms.IntegerField(validators=[MinValueValidator(18)])
    telephone = forms.CharField(validators=[
        RegexValidator(r"^[0-9 ]{9,15}$", "Entrez un numéro de téléphone valide."),
    ])
```
Exemple 2 : écrire son propre validateur
📄 Fichier : blogapp/validators.py (à créer)
```code
from django.core.exceptions import ValidationError


def pas_de_majuscules(valeur):
    if valeur != valeur.lower():
        raise ValidationError("Utilisez seulement des minuscules.")
```
📄 Fichier : blogapp/forms.py
```code
from .validators import pas_de_majuscules

pseudo = forms.CharField(validators=[pas_de_majuscules])
```"""),
            ("texte", "Tableau récapitulatif : les champs", """Les différents champs qu'on peut utiliser dans les formulaires classiques ou dans un modèle :
""" + tableau(
                ("Champ Django", "Description", "Exemple d'utilisation"),
                ("CharField", "Champ texte court, avec une longueur maximale.", "forms.CharField(max_length=100)"),
                ("EmailField", "Champ pour une adresse email, avec validation intégrée.", "forms.EmailField()"),
                ("IntegerField", "Champ pour un nombre entier.", "forms.IntegerField(min_value=0)"),
                ("FloatField", "Champ pour un nombre décimal.", "forms.FloatField()"),
                ("DecimalField", "Champ pour un nombre décimal avec précision (ex: prix).", "forms.DecimalField(max_digits=5, decimal_places=2)"),
                ("BooleanField", "Case à cocher (True/False).", "forms.BooleanField(required=False)"),
                ("DateField", "Champ pour une date.", "forms.DateField(widget=forms.SelectDateWidget())"),
                ("TimeField", "Champ pour une heure.", "forms.TimeField()"),
                ("DateTimeField", "Champ pour une date et une heure.", "forms.DateTimeField()"),
                ("ChoiceField", "Liste déroulante avec des choix prédéfinis.", "forms.ChoiceField(choices=[('M', 'Male'), ('F', 'Female')])"),
                ("MultipleChoiceField", "Liste de choix multiples (checkbox ou multi-select).", "forms.MultipleChoiceField(choices=[...])"),
                ("FileField", "Champ pour téléverser un fichier.", "forms.FileField()"),
                ("ImageField", "Champ pour téléverser une image.", "forms.ImageField()"),
                ("URLField", "Champ pour une URL valide.", "forms.URLField()"),
                ("SlugField", "Champ pour un slug (texte URL-friendly).", "forms.SlugField()"),
                ("PasswordInput", "Champ texte masqué pour les mots de passe.", "forms.CharField(widget=forms.PasswordInput())"),
                ("TextField", "Zone de texte longue (souvent via Textarea).", "forms.CharField(widget=forms.Textarea)"),
                ("HiddenInput", "Champ caché, utile pour transmettre des données invisibles.", "forms.CharField(widget=forms.HiddenInput())"),
            )),
            ("texte", "Tableau récapitulatif : les options d'un champ", """L'ensemble des différentes OPTIONS que le champ d'un formulaire peut prendre :
""" + tableau(
                ("Option", "Description"),
                ("label", "Texte affiché à côté du champ (ex: \"Nom d'utilisateur\")"),
                ("help_text", "Texte d'aide affiché sous le champ"),
                ("required", "Définit si le champ est obligatoire (True par défaut)"),
                ("initial", "Valeur initiale pré-remplie dans le champ"),
                ("widget", "Personnalise le type d'entrée HTML (ex: Textarea, PasswordInput, etc.)"),
                ("max_length", "Longueur maximale autorisée pour le champ (utile pour CharField)"),
                ("min_length", "Longueur minimale requise"),
                ("choices", "Liste d'options pour un champ de type ChoiceField"),
                ("validators", "Liste de fonctions pour valider le contenu du champ"),
                ("error_messages", "Personnalise les messages d'erreur pour ce champ"),
            ) + """

Exemple
```code
nom = forms.CharField(label="Nom complet")
email = forms.EmailField(help_text="Entrez votre email professionnel")
telephone = forms.CharField(required=False)
ville = forms.CharField(initial="Dakar")
message = forms.CharField(widget=forms.Textarea(attrs={'rows': 5}))
username = forms.CharField(max_length=30)
mot_de_passe = forms.CharField(min_length=8)
genre = forms.ChoiceField(choices=[('M', 'Homme'), ('F', 'Femme')])
age = forms.IntegerField(validators=[MinValueValidator(18)])
email = forms.EmailField(error_messages={'invalid': "Email non valide"})
```"""),
            ("texte", "Tableau récapitulatif : les widgets", """Comprendre l'ensemble des paramètres de widget.

1️⃣ Syntaxe générale d'un widget (Form Django)
```syntaxe
forms.Champ(
    options_du_champ,
    widget=forms.TypeDeWidget(
        attrs={
            "attribut_html": "valeur",
            ...
        }
    )
)
```

2️⃣ Exemple concret simple
```code
nom = forms.CharField(
    max_length=50,
    widget=forms.TextInput(attrs={
        "class": "form-control",
        "placeholder": "Votre nom"
    })
)
```

""" + tableau(
                ("🧩 Widget Django", "🎯 Utilisation typique", "💡 Exemple avec \"sac\""),
                ("TextInput", "Texte court (nom, titre, etc.)", "sac = forms.CharField(widget=forms.TextInput())"),
                ("Textarea", "Texte long (description, commentaire)", "description = forms.CharField(widget=forms.Textarea())"),
                ("Select", "Choix unique dans une liste", "sac = forms.ChoiceField(choices=SACS, widget=forms.Select())"),
                ("SelectMultiple", "Choix multiple dans une liste", "sacs = forms.MultipleChoiceField(choices=SACS, widget=forms.SelectMultiple())"),
                ("CheckboxInput", "Booléen (oui/non)", "est_sac_recyclable = forms.BooleanField(widget=forms.CheckboxInput())"),
                ("RadioSelect", "Choix unique avec boutons radio", "sac = forms.ChoiceField(choices=SACS, widget=forms.RadioSelect())"),
                ("FileInput", "Téléversement de fichier", "image_sac = forms.FileField(widget=forms.FileInput())"),
                ("SelectDateWidget()", "Sélection de date", "date_achat = forms.DateField(widget=forms.SelectDateWidget())"),
            ) + """

""" + tableau(
                ("Widget", "Sélection", "Affichage dans le formulaire", "Type de champ associé"),
                ("Select", "🔘 Une seule option", "Menu déroulant (<select>)", "ChoiceField ou CharField"),
                ("SelectMultiple", "✅ Plusieurs options", "Liste déroulante à sélection multiple", "MultipleChoiceField ou ManyToManyField"),
                ("RadioSelect", "🔘 Une seule option", "Boutons radio (<input type=\"radio\">)", "ChoiceField"),
                ("CheckboxSelectMultiple", "✅ Plusieurs options", "Cases à cocher (<input type=\"checkbox\">)", "MultipleChoiceField"),
            ) + """

""" + tableau(
                ("Champ Django", "Widget par défaut", "Exemple d'usage"),
                ("CharField", "TextInput", "Nom, pseudo"),
                ("EmailField", "EmailInput", "Adresse email"),
                ("IntegerField", "NumberInput", "Âge, quantité"),
                ("FloatField", "NumberInput", "Prix, score"),
                ("BooleanField", "CheckboxInput", "Accepter conditions"),
                ("DateField", "DateInput", "Date de naissance"),
                ("TimeField", "TimeInput", "Heure précise"),
                ("DateTimeField", "DateTimeInput", "Date et heure"),
                ("URLField", "URLInput", "Lien web"),
                ("PasswordInput", "PasswordInput", "Mot de passe"),
                ("FileField", "ClearableFileInput", "Upload fichier"),
                ("ImageField", "ClearableFileInput", "Upload image"),
                ("ChoiceField", "Select (ou RadioSelect au choix)", "Catégorie, options"),
                ("MultipleChoiceField", "SelectMultiple (ou CheckboxSelectMultiple au choix)", "Tags, intérêts"),
            )),
            ("texte", "Tableau récapitulatif : les attributs HTML dans attrs", """📊 L'ensemble des attributs utilisés dans attrs à l'intérieur d'un widget :
""" + tableau(
                ("Attribut", "Valeurs possibles", "Description", "Exemple dans attrs"),
                ("id", "Texte unique (ex. \"champ_nom\")", "Identifiant unique d'un élément", "{\"id\": \"champ_nom\"}"),
                ("class", "Liste de classes CSS", "Applique des styles CSS", "{\"class\": \"form-control btn\"}"),
                ("style", "Règles CSS en ligne", "Applique un style directement", "{\"style\": \"color:red; font-size:14px;\"}"),
                ("title", "Texte libre", "Info-bulle au survol", "{\"title\": \"Votre nom complet\"}"),
                ("lang", "Code langue (\"fr\", \"en\")", "Indique la langue du contenu", "{\"lang\": \"fr\"}"),
                ("hidden", "\"hidden\" ou absent", "Cache l'élément", "{\"hidden\": \"true\"}"),
                ("tabindex", "Nombre entier", "Ordre de navigation au clavier", "{\"tabindex\": \"1\"}"),
                ("placeholder", "Texte libre", "Texte indicatif dans un champ", "{\"placeholder\": \"Entrez votre email\"}"),
                ("value", "Texte ou nombre", "Valeur par défaut", "{\"value\": \"Samba\"}"),
                ("name", "Texte (ex. \"email\")", "Nom du champ (souvent géré par Django)", "{\"name\": \"email\"}"),
                ("required", "\"required\" ou absent", "Rend le champ obligatoire", "{\"required\": \"true\"}"),
                ("readonly", "\"readonly\" ou absent", "Lecture seule", "{\"readonly\": \"true\"}"),
                ("disabled", "\"disabled\" ou absent", "Désactive le champ", "{\"disabled\": \"true\"}"),
                ("maxlength", "Nombre entier", "Longueur max du texte", "{\"maxlength\": \"50\"}"),
                ("minlength", "Nombre entier", "Longueur min du texte", "{\"minlength\": \"5\"}"),
                ("autocomplete", "\"on\" ou \"off\"", "Active/désactive saisie auto", "{\"autocomplete\": \"off\"}"),
                ("pattern", "Regex (ex. [0-9]+)", "Validation côté client", "{\"pattern\": \"[0-9]+\"}"),
                ("checked", "\"checked\" ou absent", "Case cochée par défaut", "{\"checked\": \"true\"}"),
                ("src", "URL (ex. \"image.png\")", "Source d'une image/script", "{\"src\": \"/static/img/logo.png\"}"),
                ("alt", "Texte libre", "Texte alternatif pour image", "{\"alt\": \"Logo du site\"}"),
                ("href", "URL", "Destination d'un lien", "{\"href\": \"https://example.com\"}"),
                ("target", "_self, _blank, _parent, _top", "Où ouvrir le lien", "{\"target\": \"_blank\"}"),
                ("download", "Nom fichier ou vide", "Force téléchargement", "{\"download\": \"fichier.pdf\"}"),
                ("type", "\"text\", \"email\", \"submit\", etc.", "Type d'un champ ou bouton", "{\"type\": \"email\"}"),
                ("accept", "Extensions/MIME (\".jpg,.png\")", "Types de fichiers acceptés", "{\"accept\": \".jpg,.png\"}"),
                ("rows", "Nombre entier", "Hauteur d'un <textarea>", "{\"rows\": \"5\"}"),
                ("cols", "Nombre entier", "Largeur d'un <textarea>", "{\"cols\": \"40\"}"),
                ("onclick", "Code JS", "Action au clic", "{\"onclick\": \"alert('Envoyé!')\"}"),
            )),
            ("texte", "Tableau récapitulatif : les validateurs", """Comprendre tout sur le paramètre validators.
""" + tableau(
                ("🧩 Validateur Django", "🎯 Description"),
                ("MinLengthValidator", "Vérifie que la chaîne a une longueur minimale"),
                ("MaxLengthValidator", "Vérifie que la chaîne ne dépasse pas une longueur max"),
                ("MinValueValidator", "Vérifie qu'un nombre est supérieur ou égal à une valeur"),
                ("MaxValueValidator", "Vérifie qu'un nombre est inférieur ou égal à une valeur"),
                ("EmailValidator", "Vérifie que la valeur est un email valide"),
                ("URLValidator", "Vérifie que la valeur est une URL valide"),
                ("RegexValidator", "Vérifie que la valeur correspond à une expression régulière"),
                ("validate_slug", "Vérifie que la valeur est un slug (lettres, chiffres, tirets)"),
                ("validate_email", "Variante de EmailValidator"),
                ("validate_ipv4_address", "Vérifie une adresse IPv4"),
                ("validate_ipv6_address", "Vérifie une adresse IPv6"),
                ("validate_image_file_extension", "Vérifie l'extension d'un fichier image"),
            )),
            ("texte", "Tableau récapitulatif : IntegerField et FloatField", """Comprendre l'ensemble des paramètres utilisables à l'intérieur de l'IntegerField.

⚙️ Paramètres utiles dans forms.IntegerField
""" + tableau(
                ("Paramètre", "Description"),
                ("min_value", "Limite la valeur minimale acceptée"),
                ("max_value", "Limite la valeur maximale acceptée"),
                ("required", "Définit si le champ est obligatoire (True par défaut)"),
                ("initial", "Donne une valeur initiale au champ"),
                ("label", "Texte du libellé dans le formulaire"),
                ("help_text", "Texte d'aide affiché sous le champ"),
                ("error_messages", "Personnalisation des messages d'erreur"),
                ("widget", "Pour choisir ou personnaliser l'affichage (ex: input type=\"number\")"),
                ("localize", "Active la localisation (ex: séparateurs décimaux selon la langue)"),
                ("disabled", "Rend le champ non modifiable par l'utilisateur"),
                ("validators", "Permet d'ajouter des validateurs personnalisés"),
            ) + """

Comprendre l'ensemble des paramètres utilisables à l'intérieur de FloatField.

🌊 FloatField dans Django Forms — Les paramètres communs
""" + tableau(
                ("Paramètre", "Description / Identique à IntegerField"),
                ("min_value", "Valeur minimale acceptée ✅"),
                ("max_value", "Valeur maximale acceptée ✅"),
                ("required", "Rend le champ obligatoire ✅"),
                ("initial", "Valeur initiale affichée ✅"),
                ("label", "Libellé affiché dans le formulaire ✅"),
                ("help_text", "Texte d'aide sous le champ ✅"),
                ("error_messages", "Messages d'erreur personnalisés ✅"),
                ("widget", "Type d'élément HTML (ex: NumberInput) ✅"),
                ("localize", "Localisation des nombres (ex: 1,5 vs 1.5) ✅"),
                ("disabled", "Rend le champ non modifiable ✅"),
                ("validators", "Liste de validateurs personnalisés ✅"),
            )),
            ("texte", "Tableau récapitulatif : DecimalField, BooleanField et DateTimeField", """Comprendre l'ensemble des paramètres utilisables à l'intérieur de DecimalField.

🧪 Paramètres clés de DecimalField
""" + tableau(
                ("Paramètre", "Description", "Exemple"),
                ("max_digits", "Nombre total de chiffres (avant + après la virgule)", "6 → total de 6 chiffres"),
                ("decimal_places", "Nombre de chiffres après la virgule", "2 → deux décimales comme 12.34"),
                ("default", "Valeur par défaut", "default=0.00"),
                ("null", "Autorise la valeur NULL en base", "null=True"),
                ("blank", "Autorise champ vide dans les formulaires (important pour admin/forms)", "blank=True"),
                ("verbose_name", "Nom lisible dans l'admin ou formulaire", "verbose_name=\"Prix du produit\""),
                ("help_text", "Petit texte explicatif en admin/formulaire", "help_text=\"Prix en euros (€)\""),
                ("validators", "Liste de validateurs personnalisés", "[MinValueValidator(0)]"),
            ) + """

Comprendre l'ensemble des paramètres utilisables à l'intérieur de BooleanField.

🧩 Paramètres principaux de BooleanField
Voici les options les plus courantes que tu peux utiliser :
""" + tableau(
                ("Paramètre", "Type de valeur", "Rôle 💬"),
                ("default", "True ou False", "Définit la valeur par défaut du champ"),
                ("null", "True ou False", "Permet de stocker NULL dans la base (⚠️ à utiliser avec précaution)"),
                ("blank", "True ou False", "Permet de laisser le champ vide dans les formulaires"),
                ("verbose_name", "str", "Nom lisible du champ dans l'admin"),
                ("help_text", "str", "Texte d'aide affiché sous le champ"),
                ("choices", "tuple ou list", "Permet de définir des libellés personnalisés pour True et False"),
            ) + """

Comprendre l'ensemble des paramètres utilisables à l'intérieur de DateTimeField.
""" + tableau(
                ("Paramètre", "Type / Valeur possible", "Rôle 📌"),
                ("auto_now", "True / False", "Met à jour à chaque sauvegarde"),
                ("auto_now_add", "True / False", "Définit à la création"),
                ("default", "timezone.now ou autre", "Date+heure par défaut"),
                ("null / blank", "True / False", "Permet les valeurs vides"),
                ("help_text", "Texte", "Texte d'aide"),
                ("verbose_name", "Texte", "Nom lisible"),
                ("validators", "Liste", "Validation personnalisée"),
            )),
            ("texte", "Les exercices sur les champs, les widgets et les validateurs", """Exo1
Crée un formulaire ProfilForm avec un pseudo (30 caractères au plus), un email, un âge et une case « newsletter » facultative.

Exo2
Donne une étiquette (label), une valeur initiale et un texte d'aide à trois champs de ProfilForm.

Exo3
Affiche la bio dans un Textarea de 5 lignes, avec la classe CSS form-control et un placeholder (attrs).

Exo4
Ajoute un champ niveau avec ChoiceField (débutant, intermédiaire, avancé), affiché en boutons radio.

Exo5
Ajoute une note entre 0 et 20 (IntegerField) et un prix avec deux chiffres après la virgule (DecimalField).

Exo6
Écris un validateur pas_de_majuscules dans blogapp/validators.py et utilise-le sur le pseudo."""),
        ],
    },
]
