"""Formation Django : les chapitres de fin (astuces et bonnes pratiques ; les fichiers ; préparer le projet pour la
production ; mettre son projet sur GitHub ; mettre son site en ligne sur un serveur VPS ou sur Render).

Même plan que le cours de Python : une leçon par notion (Définition, Syntaxe, Exemple 1, Exemple 2), la ligne
« 📄 Fichier : » ou « 📄 Où : » au-dessus de chaque code et de chaque commande, puis « Les exercices sur … »,
un exercice de code, le quiz et, pour certains chapitres, un devoir.
Les exemples de mise en ligne utilisent des valeurs fictives : le projet monblog, l'utilisateur deploy, le domaine
monblog.com et l'adresse 203.0.113.10 (plage réservée aux exemples). Aucun secret réel n'y figure.
Blocs : ```code (Python non exécuté), ```syntaxe (modèle d'écriture), ```html (gabarits), ```css, ```bash (terminal),
```tableau (tableaux, fichiers de configuration)."""

PROJET = ("Projet fil rouge : le blog construit dans les devoirs précédents. Ce devoir ajoute une étape au même projet.\n\n")

CHAPITRES = [
    {
        "nom": "Astuces et bonnes pratiques",
        "lecons": [
            ("texte", "Les messages : messages.success, error…", """Définition :
Le système de messages affiche une information une seule fois, à la page suivante : « Article enregistré ! », « Vous êtes déconnecté. ». On ajoute un message dans la vue, juste avant une redirection.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.contrib import messages

messages.success(request, "Texte du message")      # ← aussi : info, warning, error
```
Exemple 1 : après une suppression, dans une vue fonction
📄 Fichier : blogapp/views.py
```code
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect


def supprimer_article(request, pk):
    article = get_object_or_404(Article, pk=pk, auteur=request.user)
    article.delete()
    messages.success(request, "L'article a été supprimé.")
    return redirect("blogapp:liste")
```
Exemple 2 : un message d'erreur
```code
messages.error(request, "Le fichier est trop lourd.")
```
```tableau
Fonction            Utilisation                   message.tags
messages.success    une action réussie            success
messages.info       une information               info
messages.warning    un avertissement              warning
messages.error      une erreur                    error
```"""),
            ("texte", "Les messages dans une vue classe : SuccessMessageMixin", """Définition :
Dans une vue classe qui enregistre un formulaire (CreateView, UpdateView, FormView), SuccessMessageMixin ajoute automatiquement un message de succès. On écrit seulement le texte dans success_message ; %(champ)s y insère une valeur du formulaire.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.contrib.messages.views import SuccessMessageMixin


class NomDeLaVue(SuccessMessageMixin, CreateView):
    success_message = "Texte avec %(nom_du_champ)s"
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
class ArticleCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Article
    fields = ["titre", "contenu"]
    success_message = "L'article « %(titre)s » a été publié."
```
Exemple 2 : dans une vue classe écrite soi-même (View)
📄 Fichier : blogapp/views.py
```code
class DeconnexionView(View):
    def post(self, request):
        logout(request)
        messages.info(request, "Vous êtes déconnecté.")
        return redirect("blogapp:accueil")
```"""),
            ("texte", "Afficher les messages dans le template de base", """Définition :
Les messages s'affichent une seule fois, dans le template de base dont héritent toutes les pages. message.tags donne le type du message, pratique pour choisir une couleur en CSS.

Syntaxe :
📄 Fichier : templates/base.html
```html
{% for message in messages %}
  <div class="message {{ message.tags }}">{{ message }}</div>
{% endfor %}
```
Exemple 1 : dans le template de base, au-dessus du contenu
📄 Fichier : templates/base.html
```html
<main>
  {% if messages %}
    <ul class="messages">
      {% for message in messages %}
        <li class="{{ message.tags }}">{{ message }}</li>
      {% endfor %}
    </ul>
  {% endif %}
  {% block contenu %}{% endblock %}
</main>
```
Exemple 2 : les couleurs
📄 Fichier : static/css/style.css
```css
.messages .success { background: #e6f7ec; color: #1e7b3c; }
.messages .error   { background: #fdecea; color: #b3261e; }
.messages .info    { background: #e8f1fd; color: #1a4f9c; }
```"""),
            ("texte", "La pagination dans une vue fonction : Paginator", """Définition :
Quand il y a beaucoup d'objets, on les affiche par pages. Paginator découpe une liste en pages ; get_page renvoie la page demandée dans l'adresse (?page=2), et gère les numéros invalides.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.core.paginator import Paginator

paginator = Paginator(liste, 10)                       # ← 10 objets par page
page_obj = paginator.get_page(request.GET.get("page"))  # ← la page demandée
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.core.paginator import Paginator


def liste_articles(request):
    articles = Article.objects.filter(est_pub=True)
    page_obj = Paginator(articles, 10).get_page(request.GET.get("page"))
    return render(request, "blogapp/liste.html", {"page_obj": page_obj})
```
Exemple 2 : ce que renvoie get_page
```tableau
Adresse                 Page renvoyée
/articles/              la page 1
/articles/?page=3       la page 3
/articles/?page=999     la dernière page
/articles/?page=abc     la page 1
```"""),
            ("texte", "La pagination dans une vue classe : paginate_by", """Définition :
Dans une ListView, il suffit d'un attribut : paginate_by. La vue envoie alors au template page_obj (la page) et is_paginated (True s'il y a plusieurs pages).

Syntaxe :
📄 Fichier : blogapp/views.py
```code
class NomListView(ListView):
    model = NomDuModele
    paginate_by = 10
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
class ArticleListView(ListView):
    model = Article
    paginate_by = 10
    context_object_name = "articles"
```
Exemple 2 : dans le template, articles ne contient que les objets de la page
```html
{% for article in articles %}
  <h2>{{ article.titre }}</h2>
{% endfor %}
{% if is_paginated %} … les liens de pagination … {% endif %}
```"""),
            ("texte", "Les liens « Précédent / Suivant » dans le template", """Définition :
L'objet page_obj sait s'il existe une page avant ou après, et leurs numéros. On s'en sert pour écrire les liens de pagination, valables pour la vue fonction comme pour la vue classe.

Syntaxe :
```tableau
page_obj.number                  le numéro de la page
page_obj.paginator.num_pages     le nombre total de pages
page_obj.has_previous            existe-t-il une page avant ?
page_obj.previous_page_number    le numéro de la page d'avant
page_obj.has_next                existe-t-il une page après ?
page_obj.next_page_number        le numéro de la page d'après
```
Exemple 1 :
📄 Fichier : blogapp/templates/blogapp/liste.html
```html
<nav class="pagination">
  {% if page_obj.has_previous %}
    <a href="?page={{ page_obj.previous_page_number }}">Précédent</a>
  {% endif %}
  <span>Page {{ page_obj.number }} sur {{ page_obj.paginator.num_pages }}</span>
  {% if page_obj.has_next %}
    <a href="?page={{ page_obj.next_page_number }}">Suivant</a>
  {% endif %}
</nav>
```
Exemple 2 : garder la recherche d'une page à l'autre
```html
<a href="?q={{ q|urlencode }}&page={{ page_obj.next_page_number }}">Suivant</a>
```"""),
            ("texte", "Seul l'auteur peut modifier : dans une vue fonction", """Définition :
Être connecté ne suffit pas : un utilisateur ne doit modifier ou supprimer que ses propres articles. Dans une vue fonction, on ajoute auteur=request.user à la recherche de l'objet : l'article d'un autre donne une page 404.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
article = get_object_or_404(Article, pk=pk, auteur=request.user)
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
@login_required
def modifier_article(request, pk):
    article = get_object_or_404(Article, pk=pk, auteur=request.user)    # ← seulement ses articles
    form = ArticleForm(request.POST or None, instance=article)
    if form.is_valid():
        form.save()
        return redirect(article)
    return render(request, "blogapp/article_form.html", {"form": form})
```
Exemple 2 : refuser avec une erreur 403 (accès refusé) au lieu d'une 404
```code
from django.core.exceptions import PermissionDenied

article = get_object_or_404(Article, pk=pk)
if article.auteur != request.user:
    raise PermissionDenied
```"""),
            ("texte", "Seul l'auteur peut modifier : dans une vue classe", """Définition :
Dans une vue classe, deux façons : get_queryset ne donne accès qu'aux articles de l'utilisateur (les autres : 404), ou UserPassesTestMixin vérifie une condition dans test_func (si elle est fausse : 403).

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth.mixins import UserPassesTestMixin


class NomDeLaVue(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    def test_func(self):
        return condition          # ← True : accès autorisé ; False : erreur 403
```
Exemple 1 : avec get_queryset
📄 Fichier : blogapp/views.py
```code
class ArticleUpdateView(LoginRequiredMixin, UpdateView):
    model = Article
    fields = ["titre", "contenu"]

    def get_queryset(self):
        return Article.objects.filter(auteur=self.request.user)
```
Exemple 2 : avec UserPassesTestMixin
📄 Fichier : blogapp/views.py
```code
class ArticleDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Article
    success_url = reverse_lazy("blogapp:liste")

    def test_func(self):
        return self.get_object().auteur == self.request.user
```"""),
            ("texte", "Cacher les boutons dans le template", """Définition :
Dans le template, on n'affiche les boutons « Modifier » et « Supprimer » qu'à l'auteur. C'est plus clair pour l'utilisateur, mais cela ne protège rien : quelqu'un peut taper l'adresse lui-même. La vérification se fait toujours dans la vue (leçons précédentes).

Syntaxe :
📄 Fichier : un template
```html
{% if article.auteur == user %}
  … boutons réservés à l'auteur …
{% endif %}
```
Exemple 1 :
📄 Fichier : blogapp/templates/blogapp/article_detail.html
```html
{% if article.auteur == user %}
  <a href="{% url 'blogapp:modifier' article.pk %}">Modifier</a>
  <a href="{% url 'blogapp:supprimer' article.pk %}">Supprimer</a>
{% endif %}
```
Exemple 2 : la règle d'or
```tableau
Où                Rôle
la vue            PROTÈGE : refuse l'accès (404 ou 403)
le template       CACHE : n'affiche pas le bouton
```"""),
            ("texte", "Les groupes et les permissions de Django", """Définition :
Django crée pour chaque modèle quatre permissions : ajouter, modifier, supprimer, voir (add_article, change_article…). On les donne à un utilisateur ou à un groupe (par exemple « Modérateurs ») dans l'administration. @permission_required (vue fonction) et PermissionRequiredMixin (vue classe) réservent une vue à ceux qui ont la permission.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth.decorators import permission_required
from django.contrib.auth.mixins import PermissionRequiredMixin

@permission_required("blogapp.delete_article")           # ← vue fonction
def ma_vue(request): ...


class MaVue(PermissionRequiredMixin, View):               # ← vue classe
    permission_required = "blogapp.delete_article"
```
Exemple 1 : les modérateurs peuvent supprimer n'importe quel commentaire
📄 Fichier : blogapp/views.py
```code
@permission_required("blogapp.delete_commentaire", raise_exception=True)
def supprimer_commentaire(request, pk):
    get_object_or_404(Commentaire, pk=pk).delete()
    return redirect("blogapp:liste")
```
Exemple 2 : vérifier une permission dans un template
📄 Fichier : un template
```html
{% if perms.blogapp.delete_commentaire %}
  <button>Supprimer ce commentaire</button>
{% endif %}
```
Pour créer le groupe : /admin/ → Groupes → Ajouter « Modérateurs », cochez « Can delete commentaire », puis ajoutez des utilisateurs au groupe."""),
            ("texte", "Les pages d'erreur personnalisées : 404, 500, 403", """Définition :
Quand DEBUG = False, Django affiche des pages d'erreur très simples. Il suffit de créer des templates 404.html, 500.html et 403.html dans le dossier templates/ du projet pour les remplacer par des pages aux couleurs du site.

Syntaxe :
📄 Où : le dossier templates/ du projet
```tableau
templates/
  404.html    page introuvable
  500.html    erreur du serveur
  403.html    accès refusé
```
Exemple 1 : la page 404
📄 Fichier : templates/404.html
```html
{% extends "base.html" %}
{% block contenu %}
  <h1>Page introuvable</h1>
  <p>La page que vous cherchez n'existe pas ou a été déplacée.</p>
  <a href="{% url 'blogapp:accueil' %}">Retour à l'accueil</a>
{% endblock %}
```
Exemple 2 : les tester sur son ordinateur
📄 Fichier : monsite/settings.py (temporairement)
```code
DEBUG = False
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]
```
La page 500 doit rester très simple (sans requête à la base de données) : elle s'affiche justement quand quelque chose a planté."""),
            ("texte", "Une donnée dans tous les templates : les context processors", """Définition :
Un context processor est une fonction qui ajoute des variables au contexte de tous les templates, sans les répéter dans chaque vue : le nom du site, les catégories du menu… On la déclare dans TEMPLATES, dans settings.py.

Syntaxe :
📄 Fichier : blogapp/context_processors.py (à créer)
```code
def nom_de_la_fonction(request):
    return {"nom_de_la_variable": valeur}
```
📄 Fichier : monsite/settings.py, dans TEMPLATES → OPTIONS → context_processors
```syntaxe
"blogapp.context_processors.nom_de_la_fonction",
```
Exemple 1 :
📄 Fichier : blogapp/context_processors.py
```code
from .models import Categorie


def menu(request):
    return {"categories_menu": Categorie.objects.all(), "nom_du_site": "Mon blog"}
```
Exemple 2 : la variable dans n'importe quel template
📄 Fichier : templates/base.html
```html
<title>{{ nom_du_site }}</title>
<nav>
  {% for categorie in categories_menu %}
    <a href="#">{{ categorie.nom }}</a>
  {% endfor %}
</nav>
```"""),
            ("texte", "Créer son propre filtre de template", """Définition :
On peut écrire ses propres filtres, comme |date ou |upper. Ils se rangent dans un dossier templatetags de l'application, et se chargent dans le template avec {% load %}.

Syntaxe :
📄 Où : la structure à créer
```tableau
blogapp/
  templatetags/
    __init__.py          ← fichier vide, obligatoire
    blog_extras.py       ← vos filtres
```
📄 Fichier : blogapp/templatetags/blog_extras.py
```code
from django import template

register = template.Library()


@register.filter
def nom_du_filtre(valeur):
    return resultat
```
Exemple 1 : le temps de lecture d'un article
📄 Fichier : blogapp/templatetags/blog_extras.py
```code
@register.filter
def temps_lecture(texte):
    minutes = max(1, len(texte.split()) // 200)
    return f"{minutes} min de lecture"
```
Exemple 2 : l'utiliser
📄 Fichier : blogapp/templates/blogapp/article_detail.html
```html
{% load blog_extras %}
<p>{{ article.contenu|temps_lecture }}</p>
```
Après avoir créé le dossier templatetags, redémarrez le serveur (runserver)."""),
            ("texte", "Les tests automatiques : TestCase et self.client", """Définition :
Un test est un petit programme qui vérifie que le site fonctionne. Django crée une base de données temporaire, lance chaque méthode qui commence par test_, puis la supprime : vos vraies données ne sont jamais touchées. self.client imite un navigateur.

Syntaxe :
📄 Fichier : blogapp/tests.py
```code
from django.test import TestCase


class NomDesTests(TestCase):
    def test_quelque_chose(self):
        reponse = self.client.get("/adresse/")
        self.assertEqual(reponse.status_code, 200)
```
📄 Où : dans le terminal
```bash
python manage.py test
python manage.py test blogapp        # seulement les tests de blogapp
```
Exemple 1 : la liste des articles s'affiche
📄 Fichier : blogapp/tests.py
```code
from django.test import TestCase
from django.urls import reverse

from .models import Article


class ArticleTests(TestCase):
    def test_la_liste_s_affiche(self):
        Article.objects.create(titre="Bonjour", contenu="Texte")
        reponse = self.client.get(reverse("blogapp:liste"))
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "Bonjour")
```
Exemple 2 : le résultat
```tableau
Ran 1 test in 0.05s
OK
```"""),
            ("texte", "Tester une page protégée et un formulaire", """Définition :
On teste aussi les règles importantes : un visiteur est redirigé vers la connexion, un autre utilisateur ne peut pas modifier l'article, un formulaire invalide affiche une erreur. self.client.login (ou force_login) connecte un utilisateur de test.

Syntaxe :
```tableau
Vérification          Contrôle
assertEqual           deux valeurs sont égales
assertContains        la page contient un texte
assertRedirects       la page redirige vers une adresse
assertTrue            une condition est vraie
```
Exemple 1 : la page est protégée
📄 Fichier : blogapp/tests.py
```code
def test_visiteur_redirige_vers_la_connexion(self):
    reponse = self.client.get(reverse("blogapp:creer"))
    self.assertRedirects(reponse, "/comptes/login/?next=/articles/nouveau/")
```
Exemple 2 : un autre utilisateur ne peut pas modifier
📄 Fichier : blogapp/tests.py
```code
def test_un_autre_utilisateur_ne_peut_pas_modifier(self):
    awa = User.objects.create_user("awa", password="mot-de-passe-test-123")
    article = Article.objects.create(titre="Bonjour", contenu="Texte", auteur=awa)
    moussa = User.objects.create_user("moussa", password="mot-de-passe-test-123")
    self.client.force_login(moussa)
    reponse = self.client.get(reverse("blogapp:modifier", args=[article.pk]))
    self.assertEqual(reponse.status_code, 404)
```"""),
            ("texte", "Les exercices sur les astuces et bonnes pratiques", """Exo1
Ajoute un message de succès après la création, la modification et la suppression d'un article, et affiche les messages dans base.html avec une couleur selon leur type.

Exo2
Pagine la liste des articles (5 par page), d'abord dans une vue fonction avec Paginator, puis dans une ListView avec paginate_by, avec les liens Précédent / Suivant.

Exo3
Empêche un utilisateur de modifier les articles des autres, en vue fonction puis en vue classe, et cache les boutons dans le template.

Exo4
Crée un groupe « Modérateurs » qui peut supprimer les commentaires, et protège la vue avec @permission_required.

Exo5
Crée templates/404.html et teste-le avec DEBUG = False.

Exo6
Écris un filtre temps_lecture et deux tests : la liste s'affiche, et un visiteur est redirigé vers la connexion."""),
        ],
        "exercices": [
            ("code", "Code : découper en pages",
             "Reproduisez le Paginator de Django. Complétez page(elements, numero, par_page) : elle renvoie "
             "les éléments de la page demandée (la page 1 contient les premiers), le numéro de la page "
             "et le nombre total de pages.",
             "def page(elements, numero, par_page):\n    nb_pages = 1  # calculez le nombre total de pages\n"
             "    contenu = []  # les éléments de la page demandée\n    return contenu, numero, nb_pages\n\n\n"
             "articles = [\"A1\", \"A2\", \"A3\", \"A4\", \"A5\", \"A6\", \"A7\"]\n"
             "print(page(articles, 1, 3))\nprint(page(articles, 3, 3))\n",
             "(['A1', 'A2', 'A3'], 1, 3)\n(['A7'], 3, 3)"),
        ],
        "quiz": [
            ("Où affiche-t-on les messages (messages.success…) pour qu'ils apparaissent sur toutes les pages ?",
             "On les affiche une seule fois dans le template de base, dont héritent toutes les pages.",
             [("Dans le template de base (base.html)", True), ("Dans chaque vue", False), ("Dans settings.py", False)]),
            ("Dans une ListView, quel attribut active la pagination ?",
             "paginate_by indique le nombre d'éléments par page.",
             [("paginate_by", True), ("per_page", False), ("Paginator = True", False)]),
            ("Où doit se faire la vérification « seul l'auteur peut modifier son article » ?",
             "La vérification se fait toujours dans la vue ; le template ne fait que cacher le bouton.",
             [("Dans la vue", True), ("Seulement dans le template", False), ("Dans le fichier CSS", False)]),
            ("Quelle commande lance les tests automatiques ?",
             "python manage.py test lance les tests dans une base de données temporaire.",
             [("python manage.py test", True), ("python manage.py check", False), ("python tests.py", False)]),
        ],
    },
    {
        "nom": "Les fichiers : images, vidéos, PDF, Word, Excel et PowerPoint",
        "lecons": [
            ("texte", "Fichiers statiques et fichiers media : la différence", """Définition :
Django distingue deux sortes de fichiers. Les fichiers statiques (CSS, JavaScript, logo) sont écrits par le développeur et rangés dans static/ (chapitre 2). Les fichiers media sont envoyés par les utilisateurs (photo de profil, image d'article, document) : ils sont rangés dans media/, et la base de données ne garde que leur chemin.

Syntaxe :
```tableau
                 Fichiers statiques              Fichiers media
Qui les crée     le développeur                  les utilisateurs du site
Exemples         style.css, logo.png, script.js  photo de profil, PDF envoyé
Dossier          static/                         media/
Réglages         STATIC_URL, STATICFILES_DIRS    MEDIA_URL, MEDIA_ROOT
Dans le template {% static 'css/style.css' %}    {{ objet.image.url }}
```
Exemple 1 : le logo du site est un fichier statique
```html
<img src="{% static 'images/logo.png' %}" alt="Logo">
```
Exemple 2 : la photo d'un utilisateur est un fichier media
```html
<img src="{{ profil.photo.url }}" alt="Photo de {{ profil.utilisateur.username }}">
```"""),
            ("texte", "Configurer MEDIA : MEDIA_URL, MEDIA_ROOT et urls.py", """Définition :
MEDIA_ROOT est le dossier où Django enregistre les fichiers envoyés ; MEDIA_URL le début de leur adresse. Pendant le développement, il faut aussi demander à Django de servir ces fichiers, dans le urls.py du projet.

Syntaxe :
📄 Fichier : monsite/settings.py
```code
MEDIA_URL = "media/"                  # ← les fichiers seront à l'adresse /media/…
MEDIA_ROOT = BASE_DIR / "media"       # ← le dossier media/, créé automatiquement au premier envoi
```
📄 Fichier : monsite/urls.py
```code
from django.conf import settings
from django.conf.urls.static import static

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)   # ← seulement avec DEBUG = True
```
Exemple 1 : le fichier monsite/urls.py complet
📄 Fichier : monsite/urls.py
```code
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("blogapp.urls")),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```
Exemple 2 : où arrivent les fichiers
```tableau
monsite/
  manage.py
  media/
    images/
      photo_awa.jpg      ← à l'adresse /media/images/photo_awa.jpg
```
En production, ce n'est plus Django mais Nginx qui sert le dossier media (chapitre de la mise en ligne)."""),
            ("texte", "FileField et ImageField dans un modèle", """Définition :
FileField enregistre un fichier, ImageField une image (il vérifie que c'est bien une image et demande la bibliothèque Pillow). upload_to donne le sous-dossier de MEDIA_ROOT ; %Y/%m/ range les fichiers par année et par mois.

Syntaxe :
📄 Fichier : blogapp/models.py
```code
fichier = models.FileField(upload_to="sous_dossier/")
image = models.ImageField(upload_to="sous_dossier/", blank=True)
```
📄 Où : dans le terminal (pour ImageField)
```bash
pip install Pillow
python manage.py makemigrations
python manage.py migrate
```
Exemple 1 : une image pour chaque article
📄 Fichier : blogapp/models.py
```code
class Article(models.Model):
    titre = models.CharField(max_length=200)
    image = models.ImageField(upload_to="articles/", blank=True)    # ← facultative
```
Exemple 2 : des documents rangés par mois
📄 Fichier : blogapp/models.py
```code
class Document(models.Model):
    titre = models.CharField(max_length=200)
    fichier = models.FileField(upload_to="documents/%Y/%m/")
    date_envoi = models.DateTimeField(auto_now_add=True)
```"""),
            ("texte", "Le formulaire d'envoi : enctype multipart/form-data", """Définition :
Pour qu'un formulaire envoie un fichier, la balise <form> doit avoir method="post" et enctype="multipart/form-data". Sans cet attribut, le fichier n'est jamais envoyé, sans aucun message d'erreur.

Syntaxe :
📄 Fichier : un template
```html
<form method="post" enctype="multipart/form-data">     <!-- ← obligatoire pour un fichier -->
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit">Envoyer</button>
</form>
```
Exemple 1 : le formulaire de l'article avec son image
📄 Fichier : blogapp/forms.py
```code
class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ["titre", "contenu", "image"]
```
Exemple 2 : un formulaire HTML écrit à la main
📄 Fichier : blogapp/templates/blogapp/document_form.html
```html
<form method="post" enctype="multipart/form-data">
  {% csrf_token %}
  <input type="text" name="titre">
  <input type="file" name="fichier" accept=".pdf">
  <button type="submit">Envoyer</button>
</form>
```"""),
            ("texte", "Recevoir le fichier dans une vue fonction : request.FILES", """Définition :
📥 Le fichier vient de : le formulaire → arrive dans : request.FILES (et non request.POST) → enregistré dans : le dossier media/, son chemin dans la base de données.
Dans une vue fonction, on donne request.FILES au formulaire, en plus de request.POST.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
form = MonFormulaire(request.POST or None, request.FILES or None)
```
Exemple 1 : avec un ModelForm
📄 Fichier : blogapp/views.py
```code
@login_required
def creer_article(request):
    form = ArticleForm(request.POST or None, request.FILES or None)     # ← sans request.FILES, pas d'image
    if form.is_valid():
        article = form.save(commit=False)
        article.auteur = request.user
        article.save()                                                  # ← l'image est enregistrée dans media/
        return redirect(article)
    return render(request, "blogapp/article_form.html", {"form": form})
```
Exemple 2 : avec un formulaire HTML écrit à la main
📄 Fichier : blogapp/views.py
```code
def envoyer_document(request):
    if request.method == "POST":
        fichier = request.FILES.get("fichier")                          # ← le name du <input type="file">
        if fichier:
            Document.objects.create(titre=request.POST.get("titre", ""), fichier=fichier)
            return redirect("blogapp:documents")
    return render(request, "blogapp/document_form.html")
```"""),
            ("texte", "Recevoir le fichier dans une vue classe : CreateView", """Définition :
CreateView et UpdateView donnent automatiquement request.FILES au formulaire : il n'y a rien à ajouter dans la vue. Seul le template doit avoir enctype="multipart/form-data".

Syntaxe :
📄 Fichier : blogapp/views.py
```code
class NomCreateView(CreateView):
    model = NomDuModele
    fields = ["titre", "fichier"]        # ← le champ FileField ou ImageField dans la liste
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
class ArticleCreateView(LoginRequiredMixin, CreateView):
    model = Article
    fields = ["titre", "contenu", "image"]

    def form_valid(self, form):
        form.instance.auteur = self.request.user
        return super().form_valid(form)
```
Exemple 2 : dans une vue classe écrite soi-même (View)
📄 Fichier : blogapp/views.py
```code
class DocumentView(View):
    def post(self, request):
        form = DocumentForm(request.POST, request.FILES)      # ← à donner soi-même
        if form.is_valid():
            form.save()
            return redirect("blogapp:documents")
        return render(request, "blogapp/document_form.html", {"form": form})
```"""),
            ("texte", "Afficher une image ou un lien vers un fichier", """Définition :
Un champ FileField ou ImageField donne l'adresse du fichier avec .url, son nom avec .name et sa taille avec .size. On vérifie qu'un fichier existe avant d'utiliser .url : un champ vide provoque une erreur.

Syntaxe :
📄 Fichier : un template
```html
{% if objet.image %}
  <img src="{{ objet.image.url }}" alt="…">
{% endif %}
```
Exemple 1 : l'image d'un article
📄 Fichier : blogapp/templates/blogapp/article_detail.html
```html
{% if article.image %}
  <img src="{{ article.image.url }}" alt="{{ article.titre }}" width="600">
{% endif %}
```
Exemple 2 : un lien de téléchargement
```html
<a href="{{ document.fichier.url }}" download>Télécharger {{ document.titre }}</a>
<span>({{ document.fichier.size|filesizeformat }})</span>      <!-- ← par exemple « 1,2 Mo » -->
```"""),
            ("texte", "Contrôler l'extension du fichier", """Définition :
Un fichier envoyé par un inconnu peut être de n'importe quel type. FileExtensionValidator n'accepte que les extensions autorisées ; l'attribut accept du champ filtre déjà la fenêtre de choix (mais le serveur doit toujours vérifier).

Syntaxe :
📄 Fichier : blogapp/models.py
```code
from django.core.validators import FileExtensionValidator

fichier = models.FileField(upload_to="documents/", validators=[FileExtensionValidator(["pdf", "docx"])])
```
Exemple 1 :
📄 Fichier : blogapp/models.py
```code
class Document(models.Model):
    fichier = models.FileField(
        upload_to="documents/",
        validators=[FileExtensionValidator(["pdf", "docx", "xlsx", "pptx"])],
    )
```
Exemple 2 : l'attribut accept dans le formulaire
📄 Fichier : blogapp/forms.py
```code
class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ["titre", "fichier"]
        widgets = {"fichier": forms.ClearableFileInput(attrs={"accept": ".pdf,.docx,.xlsx,.pptx"})}
```
N'exécutez jamais un fichier reçu, et ne faites jamais confiance à son nom ni à son extension seuls."""),
            ("texte", "Contrôler la taille du fichier", """Définition :
On limite la taille des fichiers avec un validateur écrit soi-même : fichier.size donne la taille en octets (1 Mo = 1024 × 1024 octets).

Syntaxe :
📄 Fichier : blogapp/validators.py (à créer)
```code
from django.core.exceptions import ValidationError


def taille_max_5_mo(fichier):
    if fichier.size > 5 * 1024 * 1024:
        raise ValidationError("Le fichier ne doit pas dépasser 5 Mo.")
```
Exemple 1 : l'utiliser dans le modèle
📄 Fichier : blogapp/models.py
```code
from .validators import taille_max_5_mo


class Document(models.Model):
    fichier = models.FileField(upload_to="documents/", validators=[taille_max_5_mo])
```
Exemple 2 : la limite du serveur web
En production, Nginx refuse aussi les envois trop gros (erreur 413) :
```tableau
client_max_body_size 10M;      ← dans la configuration Nginx (chapitre de la mise en ligne)
```"""),
            ("texte", "Supprimer le fichier avec l'objet", """Définition :
Supprimer un objet de la base de données ne supprime pas son fichier dans media/. Pour ne pas remplir le disque de fichiers orphelins, on supprime le fichier avec .delete() avant l'objet.

Syntaxe :
```syntaxe
objet.fichier.delete(save=False)     # supprime le fichier du disque
objet.delete()                       # supprime la ligne de la base de données
```
Exemple 1 : dans une vue de suppression
📄 Fichier : blogapp/views.py
```code
@login_required
def supprimer_document(request, pk):
    document = get_object_or_404(Document, pk=pk)
    if request.method == "POST":
        document.fichier.delete(save=False)
        document.delete()
        return redirect("blogapp:documents")
    return render(request, "blogapp/document_confirm_delete.html", {"document": document})
```
Exemple 2 : automatiquement, avec un signal
📄 Fichier : blogapp/signals.py
```code
from django.db.models.signals import post_delete
from django.dispatch import receiver


@receiver(post_delete, sender=Document)
def supprimer_le_fichier(sender, instance, **kwargs):
    instance.fichier.delete(save=False)
```"""),
            ("texte", "Une vidéo envoyée sur le site", """Définition :
Une vidéo s'enregistre comme un autre fichier (FileField), et s'affiche avec la balise HTML <video>. Le format MP4 est lu par tous les navigateurs. Attention : les vidéos sont lourdes et remplissent vite le disque du serveur.

Syntaxe :
📄 Fichier : un template
```html
<video controls width="100%" preload="metadata">
  <source src="{{ objet.video.url }}" type="video/mp4">
</video>
```
Exemple 1 : le modèle
📄 Fichier : blogapp/models.py
```code
class Lecon(models.Model):
    titre = models.CharField(max_length=200)
    video = models.FileField(upload_to="videos/", validators=[FileExtensionValidator(["mp4", "webm"])])
```
Exemple 2 : le template
📄 Fichier : blogapp/templates/blogapp/lecon.html
```html
<h1>{{ lecon.titre }}</h1>
<video controls width="100%" preload="metadata">        <!-- ← controls : lecture, pause, volume -->
  <source src="{{ lecon.video.url }}" type="video/mp4">
  Votre navigateur ne lit pas les vidéos.
</video>
```
preload="metadata" ne charge pas toute la vidéo avant le clic. Pour beaucoup de vidéos, on utilise un service spécialisé (YouTube, Vimeo, Mux…)."""),
            ("texte", "Une vidéo YouTube ou Vimeo", """Définition :
Plutôt que d'envoyer la vidéo sur son serveur, on peut la publier sur YouTube (ou Vimeo) et enregistrer seulement son identifiant. Le lecteur s'intègre avec une balise <iframe>. La vidéo ne pèse rien sur votre serveur.

Syntaxe :
📄 Fichier : un template
```html
<iframe src="https://www.youtube-nocookie.com/embed/{{ objet.youtube_id }}" allowfullscreen></iframe>
```
Exemple 1 : le modèle
📄 Fichier : blogapp/models.py
```code
class Lecon(models.Model):
    titre = models.CharField(max_length=200)
    youtube_id = models.CharField(max_length=20, blank=True)    # ← la partie après v= dans l'adresse
```
```tableau
Adresse YouTube : https://www.youtube.com/watch?v=dQw4w9WgXcQ
Identifiant     : dQw4w9WgXcQ
```
Exemple 2 : le template
📄 Fichier : blogapp/templates/blogapp/lecon.html
```html
{% if lecon.youtube_id %}
  <iframe width="560" height="315"
          src="https://www.youtube-nocookie.com/embed/{{ lecon.youtube_id }}"
          title="{{ lecon.titre }}" allowfullscreen></iframe>
{% endif %}
```"""),
            ("texte", "Afficher un PDF dans la page et le télécharger", """Définition :
Le navigateur sait afficher un PDF : on l'intègre dans la page avec une balise <iframe>. L'attribut download d'un lien propose d'enregistrer le fichier au lieu de l'ouvrir.

Syntaxe :
📄 Fichier : un template
```html
<iframe src="{{ objet.fichier.url }}" width="100%" height="600"></iframe>
<a href="{{ objet.fichier.url }}" download>Télécharger</a>
```
Exemple 1 :
📄 Fichier : blogapp/templates/blogapp/document.html
```html
<h1>{{ document.titre }}</h1>
<iframe src="{{ document.fichier.url }}" width="100%" height="600" title="{{ document.titre }}"></iframe>
<p><a href="{{ document.fichier.url }}" download>Télécharger le PDF</a></p>
```
Exemple 2 : un PDF du site (fichier statique)
```html
{% load static %}
<a href="{% static 'pdf/programme.pdf' %}" download>Télécharger le programme</a>
```"""),
            ("texte", "Envoyer un fichier depuis une vue : FileResponse", """Définition :
FileResponse envoie un fichier au navigateur depuis une vue. as_attachment=True propose de l'enregistrer, et filename choisit le nom proposé. C'est indispensable pour vérifier des droits avant de donner un fichier.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.http import FileResponse

reponse = FileResponse(fichier.open("rb"), as_attachment=True, filename="nom.pdf")
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.http import FileResponse


def telecharger(request, pk):
    document = get_object_or_404(Document, pk=pk)
    return FileResponse(document.fichier.open("rb"), as_attachment=True, filename=f"{document.titre}.pdf")
```
Exemple 2 : l'URL
📄 Fichier : blogapp/urls.py
```code
path("documents/<int:pk>/telecharger/", views.telecharger, name="telecharger")
```"""),
            ("texte", "Créer un PDF avec reportlab", """Définition :
La bibliothèque reportlab dessine un PDF ligne par ligne : une attestation, une facture. io.BytesIO crée le fichier en mémoire, sans l'écrire sur le disque, puis FileResponse l'envoie.

Syntaxe :
📄 Où : dans le terminal
```bash
pip install reportlab
```
📄 Fichier : blogapp/views.py
```syntaxe
pdf = canvas.Canvas(tampon, pagesize=A4)
pdf.drawString(x, y, "texte")
pdf.save()
```
Exemple 1 : une attestation
📄 Fichier : blogapp/views.py
```code
import io

from django.http import FileResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


@login_required
def attestation(request):
    tampon = io.BytesIO()
    pdf = canvas.Canvas(tampon, pagesize=A4)
    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(100, 750, "Attestation de réussite")
    pdf.setFont("Helvetica", 12)
    pdf.drawString(100, 710, f"Décernée à {request.user.get_full_name() or request.user.username}")
    pdf.showPage()
    pdf.save()
    tampon.seek(0)
    return FileResponse(tampon, as_attachment=True, filename="attestation.pdf")
```
Exemple 2 : les coordonnées
Sur une page A4, x va de 0 (gauche) à 595 et y de 0 (bas) à 842 : drawString(100, 750, …) écrit en haut de la page."""),
            ("texte", "Lire un fichier Excel envoyé (openpyxl)", """Définition :
openpyxl lit et écrit les fichiers Excel (.xlsx). Pour importer une liste (par exemple des élèves), on ouvre le fichier envoyé avec load_workbook, puis on parcourt les lignes.

Syntaxe :
📄 Où : dans le terminal
```bash
pip install openpyxl
```
📄 Fichier : blogapp/views.py
```syntaxe
classeur = load_workbook(request.FILES["fichier"], read_only=True)
for ligne in classeur.active.iter_rows(min_row=2, values_only=True):
    ...
```
Exemple 1 : importer une liste d'élèves
📄 Fichier : blogapp/views.py
```code
from openpyxl import load_workbook


def importer_eleves(request):
    if request.method == "POST" and request.FILES.get("fichier"):
        classeur = load_workbook(request.FILES["fichier"], read_only=True)
        for nom, email in classeur.active.iter_rows(min_row=2, max_col=2, values_only=True):   # ← saute la ligne de titres
            if nom and email:
                Eleve.objects.get_or_create(email=email, defaults={"nom": nom})
        messages.success(request, "Import terminé.")
    return render(request, "blogapp/importer.html")
```
Exemple 2 : le fichier Excel attendu
```tableau
     A          B
1    Nom        Email
2    Awa Diop   awa@exemple.com
3    Moussa Ba  moussa@exemple.com
```"""),
            ("texte", "Créer un fichier Excel (exporter des résultats)", """Définition :
Pour exporter des données, on crée un classeur avec Workbook, on ajoute des lignes avec append, puis on l'enregistre directement dans la réponse HTTP, avec l'en-tête Content-Disposition qui donne le nom du fichier.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
classeur = Workbook()
classeur.active.append(["colonne 1", "colonne 2"])
reponse = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
reponse["Content-Disposition"] = 'attachment; filename="nom.xlsx"'
classeur.save(reponse)
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.http import HttpResponse
from openpyxl import Workbook


def exporter_articles(request):
    classeur = Workbook()
    feuille = classeur.active
    feuille.title = "Articles"
    feuille.append(["Titre", "Auteur", "Vues"])
    for article in Article.objects.select_related("auteur"):
        feuille.append([article.titre, article.auteur.username, article.nbre_vues])
    reponse = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    reponse["Content-Disposition"] = 'attachment; filename="articles.xlsx"'
    classeur.save(reponse)
    return reponse
```
Exemple 2 : le lien
📄 Fichier : un template
```html
<a href="{% url 'blogapp:exporter' %}">Télécharger en Excel</a>
```"""),
            ("texte", "Exporter en CSV", """Définition :
Le CSV est le format de tableau le plus simple : du texte, une ligne par enregistrement, des valeurs séparées par des virgules. Le module csv de Python suffit, et Excel l'ouvre aussi.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
reponse = HttpResponse(content_type="text/csv")
ecrivain = csv.writer(reponse)
ecrivain.writerow(["colonne 1", "colonne 2"])
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
import csv

from django.http import HttpResponse


def exporter_csv(request):
    reponse = HttpResponse(content_type="text/csv; charset=utf-8")
    reponse["Content-Disposition"] = 'attachment; filename="articles.csv"'
    ecrivain = csv.writer(reponse)
    ecrivain.writerow(["Titre", "Auteur"])
    for article in Article.objects.select_related("auteur"):
        ecrivain.writerow([article.titre, article.auteur.username])
    return reponse
```
Exemple 2 : le fichier obtenu
```tableau
Titre,Auteur
Les vues,awa
Les modèles,moussa
```"""),
            ("texte", "Créer un document Word (python-docx)", """Définition :
python-docx crée des documents Word (.docx) : titres, paragraphes, tableaux. On enregistre le document directement dans la réponse HTTP.

Syntaxe :
📄 Où : dans le terminal
```bash
pip install python-docx
```
📄 Fichier : blogapp/views.py
```syntaxe
doc = Document()
doc.add_heading("Titre", level=1)
doc.add_paragraph("Texte")
doc.save(reponse)
```
Exemple 1 : une lettre de bienvenue
📄 Fichier : blogapp/views.py
```code
from django.http import HttpResponse
from docx import Document as DocumentWord


@login_required
def lettre_bienvenue(request):
    doc = DocumentWord()
    doc.add_heading("Lettre de bienvenue", level=1)
    doc.add_paragraph(f"Bonjour {request.user.username}, bienvenue sur notre blog !")
    reponse = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    reponse["Content-Disposition"] = 'attachment; filename="bienvenue.docx"'
    doc.save(reponse)
    return reponse
```
Exemple 2 : un tableau dans le document
```code
tableau = doc.add_table(rows=1, cols=2)
tableau.rows[0].cells[0].text = "Article"
tableau.rows[0].cells[1].text = "Vues"
for article in Article.objects.all():
    cellules = tableau.add_row().cells
    cellules[0].text = article.titre
    cellules[1].text = str(article.nbre_vues)
```"""),
            ("texte", "Créer une présentation PowerPoint (python-pptx)", """Définition :
python-pptx crée des présentations PowerPoint (.pptx) : des diapositives avec un titre et du texte.

Syntaxe :
📄 Où : dans le terminal
```bash
pip install python-pptx
```
📄 Fichier : blogapp/views.py
```syntaxe
pres = Presentation()
diapo = pres.slides.add_slide(pres.slide_layouts[0])
diapo.shapes.title.text = "Titre"
pres.save(reponse)
```
Exemple 1 : un bilan
📄 Fichier : blogapp/views.py
```code
from django.http import HttpResponse
from pptx import Presentation


def bilan(request):
    pres = Presentation()
    diapo = pres.slides.add_slide(pres.slide_layouts[0])         # ← la mise en page « titre »
    diapo.shapes.title.text = "Bilan du blog"
    diapo.placeholders[1].text = f"{Article.objects.count()} articles publiés"
    reponse = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.presentationml.presentation")
    reponse["Content-Disposition"] = 'attachment; filename="bilan.pptx"'
    pres.save(reponse)
    return reponse
```
Exemple 2 : les bibliothèques des fichiers Office
```tableau
Fichier      Bibliothèque    Installation
Excel        openpyxl        pip install openpyxl
Word         python-docx     pip install python-docx
PowerPoint   python-pptx     pip install python-pptx
PDF          reportlab       pip install reportlab
```"""),
            ("texte", "Protéger un fichier : passer par une vue", """Définition :
Tout fichier du dossier media a une adresse publique : quiconque connaît le lien peut l'ouvrir. Pour un fichier privé (un support de cours payant, un document personnel), on ne donne jamais le lien direct : on donne le lien d'une vue qui vérifie les droits, puis envoie le fichier avec FileResponse.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
@login_required
def telecharger(request, pk):
    if pas_le_droit:
        raise Http404
    return FileResponse(...)
```
Exemple 1 : réservé aux élèves inscrits
📄 Fichier : blogapp/views.py
```code
from django.http import FileResponse, Http404


@login_required
def telecharger_support(request, pk):
    support = get_object_or_404(Support, pk=pk)
    if not support.cours.eleves.filter(pk=request.user.pk).exists():
        raise Http404
    return FileResponse(support.fichier.open("rb"), as_attachment=True,
                        filename=support.fichier.name.split("/")[-1])
```
Exemple 2 : le lien dans le template
```html
<a href="{% url 'blogapp:support' support.pk %}">Télécharger le support</a>   <!-- ← pas {{ support.fichier.url }} -->
```
```tableau
Fichier                         Où le ranger              Comment le donner
photo d'article, logo           MEDIA_ROOT (public)       {{ objet.image.url }}
support de cours, bulletin      dossier privé             une vue qui vérifie les droits
fichier créé à la demande       en mémoire (io.BytesIO)   FileResponse / HttpResponse
```"""),
            ("texte", "Les exercices sur les fichiers", """Exo1
Configure MEDIA_URL et MEDIA_ROOT, ajoute static(...) dans monsite/urls.py, et un champ image (ImageField) à Article.

Exo2
Permets d'envoyer l'image de l'article, d'abord dans une vue fonction (request.FILES), puis dans CreateView, sans oublier enctype dans le template.

Exo3
Crée un modèle Document qui n'accepte que pdf, docx et xlsx, de 5 Mo au plus, et supprime le fichier avec l'objet.

Exo4
Affiche une vidéo YouTube dans une page à partir de son identifiant.

Exo5
Crée une vue qui exporte les articles en Excel, puis en CSV.

Exo6
Crée une vue qui génère une attestation PDF pour l'utilisateur connecté, et protège un fichier en le faisant passer par une vue."""),
        ],
        "exercices": [
            ("code", "Code : vérifier un fichier envoyé",
             "Comme FileExtensionValidator et un validateur de taille, complétez verifier(nom, taille_octets). "
             "Elle renvoie :\n"
             "• « Extension non autorisée. » si l'extension (après le dernier point, en minuscules) n'est pas dans AUTORISEES ;\n"
             "• sinon « Fichier trop lourd. » si la taille dépasse 5 Mo (5 × 1024 × 1024 octets) ;\n"
             "• sinon « Fichier accepté. »",
             "AUTORISEES = [\"pdf\", \"docx\", \"xlsx\", \"pptx\", \"mp4\"]\nMAX = 5 * 1024 * 1024\n\n\n"
             "def verifier(nom, taille_octets):\n    extension = nom.rsplit(\".\", 1)[-1]\n"
             "    # vérifiez l'extension (en minuscules), puis la taille\n    return \"Fichier accepté.\"\n\n\n"
             "print(verifier(\"cours.PDF\", 200000))\nprint(verifier(\"virus.exe\", 1000))\nprint(verifier(\"film.mp4\", 90000000))\n",
             "Fichier accepté.\nExtension non autorisée.\nFichier trop lourd."),
        ],
        "quiz": [
            ("Quel attribut faut-il ajouter à la balise <form> pour envoyer un fichier ?",
             "Sans enctype=\"multipart/form-data\", le fichier n'est jamais envoyé.",
             [("enctype=\"multipart/form-data\"", True), ("method=\"file\"", False), ("accept=\"all\"", False)]),
            ("Dans une vue fonction, où se trouvent les fichiers envoyés ?",
             "Les fichiers sont dans request.FILES, les autres champs dans request.POST.",
             [("Dans request.FILES", True), ("Dans request.POST", False), ("Dans request.GET", False)]),
            ("Quelle bibliothèque permet de lire et créer des fichiers Excel (.xlsx) ?",
             "openpyxl lit et écrit les fichiers Excel ; python-docx s'occupe de Word et python-pptx de PowerPoint.",
             [("openpyxl", True), ("python-docx", False), ("reportlab", False)]),
            ("Comment réserver un fichier aux élèves inscrits ?",
             "On donne le lien d'une vue qui vérifie les droits avant d'envoyer le fichier, jamais le lien direct.",
             [("Passer par une vue qui vérifie les droits, puis envoie le fichier", True),
              ("Donner le lien {{ fichier.url }} seulement aux élèves", False), ("Renommer le fichier", False)]),
        ],
        "devoir": ("Devoir : des images et des fichiers dans le blog", PROJET +
                   "1. Ajoutez au modèle Article un champ image (ImageField, facultatif) et affichez-la sur la liste et "
                   "le détail. N'oubliez pas MEDIA_URL, MEDIA_ROOT, enctype et Pillow.\n"
                   "2. Ajoutez un champ piece_jointe (FileField, facultatif) qui n'accepte que pdf, docx et xlsx, "
                   "de 5 Mo au plus.\n"
                   "3. Créez une vue qui exporte la liste des articles (titre, auteur, date) en fichier Excel ou CSV.\n"
                   "4. Bonus : une vue qui crée un PDF avec le titre et le contenu d'un article.\n\n"
                   "À rendre : le code de models.py, des vues ajoutées, et les lignes ajoutées dans settings.py et urls.py."),
    },
    {
        "nom": "Préparer le projet pour la production",
        "lecons": [
            ("texte", "Développement et production : la différence", """Définition :
Le développement, c'est votre ordinateur : vous seul voyez le site, avec runserver et DEBUG = True. La production, c'est le site en ligne, ouvert à tous : il doit être sûr et rapide. Avant de mettre en ligne, on change plusieurs réglages : c'est l'objet de ce chapitre.

Syntaxe :
```tableau
                     Développement               Production
Où                   votre ordinateur            un serveur sur Internet (VPS, Render…)
Lancement            python manage.py runserver  gunicorn
DEBUG                True                        False
SECRET_KEY           peut être simple            longue, secrète, jamais sur GitHub
ALLOWED_HOSTS        vide                        le nom de domaine (monblog.com)
Fichiers statiques   servis par runserver        rassemblés par collectstatic
Base de données      SQLite                      SQLite ou PostgreSQL
```
Exemple 1 : pourquoi pas runserver en ligne ?
La documentation de Django le dit clairement : runserver est fait pour développer. Il n'est ni assez sûr ni assez performant pour de vrais visiteurs.

Exemple 2 : le chemin vers la mise en ligne
```tableau
1. préparer le projet (ce chapitre)
2. le mettre sur GitHub (chapitre suivant)
3. le mettre en ligne depuis GitHub, sur un serveur (VPS) ou sur Render (dernier chapitre)
```"""),
            ("texte", "Les secrets dans un fichier .env : python-dotenv", """Définition :
La SECRET_KEY, les mots de passe et les clés d'API ne doivent jamais être écrits dans settings.py, car ce fichier part sur GitHub. On les range dans un fichier .env, propre à chaque ordinateur, que python-dotenv lit au démarrage.

Syntaxe :
📄 Où : dans le terminal de votre ordinateur, avec (venv) activé
```bash
pip install python-dotenv
```
📄 Fichier : .env (au même niveau que manage.py, à créer)
```bash
DJANGO_SECRET_KEY=une-longue-cle-secrete
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
```
Exemple 1 : lire le .env dans settings.py
📄 Fichier : monsite/settings.py
```code
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")                              # ← lit le fichier .env

SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
DEBUG = os.environ.get("DJANGO_DEBUG", "False") == "True"
ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",")
```
Exemple 2 : un fichier d'exemple, lui, peut aller sur GitHub
📄 Fichier : .env.example
```bash
DJANGO_SECRET_KEY=a-remplacer
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=monblog.com
```"""),
            ("texte", "La SECRET_KEY : la garder secrète, en générer une nouvelle", """Définition :
La SECRET_KEY sert à Django pour signer les sessions, les liens de réinitialisation de mot de passe, les jetons CSRF. Quiconque la connaît peut se faire passer pour un utilisateur. Chaque serveur doit avoir sa propre clé, longue et aléatoire, rangée dans son fichier .env.

Syntaxe :
📄 Où : dans le terminal
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```
Exemple 1 : le résultat (à copier dans le .env du serveur)
```tableau
k8#v2!q9z…   ← 50 caractères aléatoires, différents à chaque fois
```
Exemple 2 : si la clé a été publiée par erreur (sur GitHub)
Générez-en une nouvelle, mettez-la dans le .env, et redémarrez le site : les utilisateurs devront simplement se reconnecter."""),
            ("texte", "DEBUG = False et ALLOWED_HOSTS", """Définition :
Avec DEBUG = True, une erreur affiche une page détaillée avec votre code et vos réglages : précieux pour développer, dangereux en ligne. En production, DEBUG vaut toujours False. ALLOWED_HOSTS est alors obligatoire : la liste des noms de domaine que Django accepte de servir.

Syntaxe :
📄 Fichier : .env (du serveur)
```bash
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=monblog.com,www.monblog.com
```
Exemple 1 : ce que lit settings.py
```tableau
DEBUG = False
ALLOWED_HOSTS = ["monblog.com", "www.monblog.com"]
```
Exemple 2 : l'erreur si ALLOWED_HOSTS est vide ou incomplet
```tableau
Bad Request (400)
```
Si le site affiche « Bad Request (400) » après la mise en ligne, vérifiez d'abord ALLOWED_HOSTS."""),
            ("texte", "Rassembler les fichiers statiques : STATIC_ROOT et collectstatic", """Définition :
En production, Django ne sert plus le CSS, le JavaScript et les images du site. La commande collectstatic copie tous les fichiers statiques (ceux de static/, de chaque application et de l'administration) dans un seul dossier, STATIC_ROOT, que le serveur web (Nginx, ou WhiteNoise sur Render) servira.

Syntaxe :
📄 Fichier : monsite/settings.py
```code
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"     # ← le dossier rempli par collectstatic
```
📄 Où : dans le terminal (du serveur)
```bash
python manage.py collectstatic --noinput
```
Exemple 1 : le résultat
```tableau
128 static files copied to '/home/deploy/monblog/staticfiles'.
```
Exemple 2 : ne pas confondre
```tableau
STATICFILES_DIRS   les dossiers où VOUS rangez vos fichiers (static/)
STATIC_ROOT        le dossier où collectstatic les RASSEMBLE (staticfiles/), jamais modifié à la main
```"""),
            ("texte", "La liste des bibliothèques : requirements.txt", """Définition :
Le serveur doit installer exactement les mêmes bibliothèques que votre ordinateur. pip freeze écrit leur liste, avec leurs versions, dans requirements.txt. Pour la production, ajoutez gunicorn (le serveur Python de production).

Syntaxe :
📄 Où : dans le terminal de votre ordinateur, avec (venv) activé
```bash
pip install gunicorn
pip freeze > requirements.txt
```
Exemple 1 : le fichier
📄 Fichier : requirements.txt
```tableau
asgiref==3.8.1
Django==5.2.7
gunicorn==23.0.0
python-dotenv==1.0.1
sqlparse==0.5.1
```
Exemple 2 : sur le serveur
📄 Où : dans le terminal du serveur
```bash
pip install -r requirements.txt
```
Relancez pip freeze > requirements.txt après chaque nouvelle bibliothèque installée."""),
            ("texte", "La vérification de Django : check --deploy", """Définition :
La commande check --deploy liste les réglages à corriger avant la mise en ligne : DEBUG, SECRET_KEY trop courte, HTTPS, cookies sécurisés…

Syntaxe :
📄 Où : dans le terminal
```bash
python manage.py check --deploy
```
Exemple 1 : un résultat typique
```tableau
?: (security.W004) You have not set a value for the SECURE_HSTS_SECONDS setting.
?: (security.W008) Your SECURE_SSL_REDIRECT setting is not set to True.
?: (security.W018) You should not have DEBUG set to True in deployment.
```
Exemple 2 : les réglages HTTPS conseillés (une fois le site en HTTPS)
📄 Fichier : monsite/settings.py
```code
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    CSRF_TRUSTED_ORIGINS = ["https://monblog.com"]
```"""),
            ("texte", "Les exercices sur la préparation à la production", """Exo1
Installe python-dotenv, crée un fichier .env, et fais lire SECRET_KEY, DEBUG et ALLOWED_HOSTS depuis ce fichier.

Exo2
Génère une nouvelle SECRET_KEY avec get_random_secret_key et mets-la dans le .env.

Exo3
Passe DEBUG à False et vérifie que le site affiche « Bad Request (400) » tant que ALLOWED_HOSTS est vide, puis corrige.

Exo4
Ajoute STATIC_ROOT et lance collectstatic : regarde le dossier staticfiles/ créé.

Exo5
Installe gunicorn et mets à jour requirements.txt avec pip freeze.

Exo6
Lance python manage.py check --deploy et note les avertissements."""),
        ],
        "exercices": [
            ("code", "Code : prêt pour la production ?",
             "Comme python manage.py check --deploy, complétez verifier(reglages), qui renvoie la liste des problèmes, dans cet ordre :\n"
             "• « DEBUG doit valoir False. » si DEBUG est True ;\n"
             "• « ALLOWED_HOSTS est vide. » si la liste est vide ;\n"
             "• « SECRET_KEY trop courte. » si elle fait moins de 50 caractères.",
             "def verifier(reglages):\n    problemes = []\n    # ajoutez les trois vérifications, dans l'ordre\n    return problemes\n\n\n"
             "dev = {\"DEBUG\": True, \"ALLOWED_HOSTS\": [], \"SECRET_KEY\": \"django-insecure-123\"}\n"
             "prod = {\"DEBUG\": False, \"ALLOWED_HOSTS\": [\"monblog.com\"], \"SECRET_KEY\": \"x\" * 60}\n"
             "print(verifier(dev))\nprint(verifier(prod))\n",
             "['DEBUG doit valoir False.', 'ALLOWED_HOSTS est vide.', 'SECRET_KEY trop courte.']\n[]"),
        ],
        "quiz": [
            ("Pourquoi ne pas utiliser python manage.py runserver pour un site en ligne ?",
             "runserver est fait pour le développement : il n'est ni assez sûr ni assez performant pour la production.",
             [("Il est fait pour le développement, pas pour de vrais visiteurs", True),
              ("Il ne fonctionne pas sous Linux", False), ("Il ne lit pas les templates", False)]),
            ("Que doit valoir DEBUG sur le site en ligne ?",
             "DEBUG = True afficherait le code et les réglages du site à chaque erreur.",
             [("False", True), ("True", False), ("Peu importe", False)]),
            ("Où range-t-on la SECRET_KEY ?",
             "Dans le fichier .env, propre à chaque ordinateur, qui ne va jamais sur GitHub.",
             [("Dans le fichier .env", True), ("Dans settings.py", False), ("Dans requirements.txt", False)]),
            ("Que fait python manage.py collectstatic ?",
             "Il copie tous les fichiers statiques dans STATIC_ROOT, pour que le serveur web les serve.",
             [("Il rassemble les fichiers statiques dans STATIC_ROOT", True), ("Il supprime les fichiers CSS", False),
              ("Il crée la base de données", False)]),
        ],
    },
    {
        "nom": "Mettre son projet sur GitHub",
        "lecons": [
            ("texte", "Git et GitHub : la différence", """Définition :
Git est un logiciel installé sur votre ordinateur : il garde l'historique de toutes les versions de votre code (chaque enregistrement s'appelle un commit). GitHub est un site web qui garde une copie de votre projet en ligne : pour le sauvegarder, le partager, et le récupérer sur un serveur.

Syntaxe :
```tableau
Git         sur votre ordinateur    l'historique des versions (git add, git commit)
GitHub      sur Internet            la copie en ligne (git push pour envoyer, git clone / git pull pour récupérer)
```
Exemple 1 : le trajet du code
```tableau
votre ordinateur  --git push-->  GitHub  --git clone / git pull-->  le serveur (ou Render)
```
Exemple 2 : ce que l'on apprend dans ce chapitre
```tableau
1. installer Git et le configurer
2. choisir ce qui ne part pas (.gitignore)
3. créer le dépôt, enregistrer, envoyer sur GitHub
4. travailler au quotidien, et récupérer le projet ailleurs
```"""),
            ("texte", "Installer Git et se présenter : git config", """Définition :
Git s'installe une fois sur l'ordinateur. Ensuite, on lui donne son nom et son adresse : ils apparaissent dans chaque commit.

Syntaxe :
📄 Où : dans le terminal de votre ordinateur
```bash
git --version
git config --global user.name "Votre Nom"
git config --global user.email "vous@exemple.com"
```
Exemple 1 : vérifier l'installation
```bash
git --version
```
```tableau
git version 2.47.0
```
Si la commande n'est pas reconnue, installez Git depuis git-scm.com (sous Windows, gardez les options proposées), puis ouvrez un nouveau terminal.

Exemple 2 : vérifier la configuration
```bash
git config --global --list
```"""),
            ("texte", "Ce qui ne doit jamais partir : le fichier .gitignore", """Définition :
.gitignore est un fichier texte qui liste les fichiers et dossiers que Git doit ignorer. Les secrets (.env), l'environnement virtuel, la base de données et les fichiers envoyés par les utilisateurs ne vont jamais sur GitHub.

Syntaxe :
📄 Fichier : .gitignore (au même niveau que manage.py, à créer AVANT le premier commit)
```bash
.env
venv/
__pycache__/
*.pyc
db.sqlite3
media/
staticfiles/
```
Exemple 1 : pourquoi chaque ligne
```tableau
.env           les secrets (SECRET_KEY, mots de passe)
venv/          l'environnement virtuel : on le recrée avec requirements.txt
__pycache__/   des fichiers créés automatiquement par Python
db.sqlite3     la base de données et les comptes des utilisateurs
media/         les fichiers envoyés par les utilisateurs
staticfiles/   recréé par collectstatic
```
Exemple 2 : vérifier ce qui sera envoyé
📄 Où : dans le terminal
```bash
git status
```
Si .env ou db.sqlite3 apparaissent dans la liste, ils ne sont pas ignorés : corrigez le .gitignore avant de continuer."""),
            ("texte", "Créer le dépôt local : git init", """Définition :
git init transforme le dossier du projet en dépôt Git : Git commence à suivre ses fichiers. On le fait une seule fois, dans le dossier qui contient manage.py.

Syntaxe :
📄 Où : dans le terminal, dans le dossier du projet
```bash
git init
git branch -M main          # ← la branche principale s'appelle main
```
Exemple 1 :
```bash
cd monsite
git init
git branch -M main
```
```tableau
Initialized empty Git repository in C:/Users/awa/monsite/.git/
```
Exemple 2 : le dossier caché .git
Git crée un dossier caché .git, qui contient tout l'historique. Ne le modifiez jamais à la main."""),
            ("texte", "Enregistrer une version : git add et git commit", """Définition :
git add choisit les fichiers à enregistrer ; git commit enregistre une version, avec un message qui décrit les changements.

Syntaxe :
📄 Où : dans le terminal, dans le dossier du projet
```bash
git add .                                  # ← tous les fichiers modifiés (sauf ceux du .gitignore)
git commit -m "Message qui décrit les changements"
```
Exemple 1 : le premier commit
```bash
git add .
git commit -m "Premier commit : le projet de blog"
```
Exemple 2 : voir l'historique
```bash
git log --oneline
```
```tableau
a3f9c21 Ajout de la page contact
7b2e104 Premier commit : le projet de blog
```"""),
            ("texte", "Créer le dépôt sur GitHub", """Définition :
Sur le site github.com, on crée un dépôt vide qui recevra le projet. Un dépôt privé n'est visible que par vous (et les personnes invitées) ; un dépôt public par tout le monde.

Syntaxe :
📄 Où : sur le site github.com
```tableau
1. Créez un compte sur github.com (gratuit), et connectez-vous
2. En haut à droite : « + » → « New repository »
3. Repository name : monblog
4. Choisissez Private (conseillé pour un projet personnel) ou Public
5. Ne cochez PAS « Add a README » (votre projet a déjà ses fichiers)
6. Cliquez sur « Create repository »
```
Exemple 1 : l'adresse du dépôt, affichée par GitHub
```tableau
https://github.com/votre-compte/monblog.git     (adresse HTTPS)
git@github.com:votre-compte/monblog.git         (adresse SSH)
```
Exemple 2 : public ou privé ?
```tableau
Public    tout le monde voit le code : pratique pour un portfolio, mais jamais de secrets
Privé     vous seul : pour un vrai site, c'est le choix conseillé
```"""),
            ("texte", "Relier et envoyer : git remote et git push", """Définition :
git remote add origin relie votre dépôt local au dépôt GitHub (origin est le nom donné à GitHub). git push envoie vos commits sur GitHub.

Syntaxe :
📄 Où : dans le terminal, dans le dossier du projet
```bash
git remote add origin https://github.com/votre-compte/monblog.git     # ← une seule fois
git push -u origin main                                                # ← la première fois
git push                                                               # ← les fois suivantes
```
Exemple 1 : le premier envoi complet
```bash
git remote add origin https://github.com/votre-compte/monblog.git
git push -u origin main
```
Actualisez la page du dépôt sur github.com : vos fichiers apparaissent (sans .env ni db.sqlite3).

Exemple 2 : vérifier la liaison
```bash
git remote -v
```
```tableau
origin  https://github.com/votre-compte/monblog.git (fetch)
origin  https://github.com/votre-compte/monblog.git (push)
```"""),
            ("texte", "Se connecter à GitHub depuis le terminal : jeton ou clé SSH", """Définition :
GitHub n'accepte plus le mot de passe du compte dans le terminal. Deux solutions : un jeton d'accès (avec l'adresse HTTPS), ou une clé SSH (avec l'adresse SSH), plus pratique une fois installée.

Syntaxe :
📄 Où : dans le terminal de votre ordinateur
```bash
ssh-keygen -t ed25519 -C "vous@exemple.com"       # ← créer une clé SSH (appuyez sur Entrée aux questions)
cat ~/.ssh/id_ed25519.pub                          # ← afficher la clé publique, à copier dans GitHub
ssh -T git@github.com                              # ← tester la connexion
```
Exemple 1 : avec une clé SSH
```tableau
1. ssh-keygen -t ed25519 -C "vous@exemple.com"
2. copiez le contenu de id_ed25519.pub (la clé PUBLIQUE, jamais l'autre fichier)
3. sur github.com : Settings → SSH and GPG keys → New SSH key → collez → Add
4. ssh -T git@github.com  → « Hi votre-compte! You've successfully authenticated »
5. utilisez l'adresse SSH du dépôt : git@github.com:votre-compte/monblog.git
```
Exemple 2 : avec un jeton d'accès (HTTPS)
Sur github.com : Settings → Developer settings → Personal access tokens → Generate new token. Au premier git push, collez ce jeton quand le terminal demande le mot de passe. Ne le partagez jamais."""),
            ("texte", "Le travail de tous les jours : status, add, commit, push", """Définition :
Une fois le dépôt créé, le cycle de travail est toujours le même : modifier le code, vérifier, enregistrer, envoyer.

Syntaxe :
📄 Où : dans le terminal, dans le dossier du projet
```bash
git status                              # 1. qu'est-ce qui a changé ?
git add .                               # 2. choisir les changements
git commit -m "Ajout de la pagination"  # 3. enregistrer une version
git push                                # 4. envoyer sur GitHub
```
Exemple 1 : voir le détail d'un changement avant de l'enregistrer
```bash
git diff
```
Exemple 2 : de bons messages de commit
```tableau
À éviter         « modif », « test », « ça marche »
Conseillé        « Ajout de la page contact », « Correction du lien de connexion »
```"""),
            ("texte", "Récupérer le projet ailleurs : git clone et git pull", """Définition :
git clone télécharge un dépôt GitHub pour la première fois (sur un autre ordinateur ou sur le serveur). git pull récupère ensuite les nouveaux commits.

Syntaxe :
📄 Où : dans le terminal de l'autre ordinateur (ou du serveur)
```bash
git clone https://github.com/votre-compte/monblog.git     # ← la première fois
cd monblog
git pull                                                  # ← les fois suivantes
```
Exemple 1 : réinstaller le projet après un clone
```bash
git clone https://github.com/votre-compte/monblog.git
cd monblog
python -m venv venv
venv\\Scripts\\activate
pip install -r requirements.txt
```
Puis créez un nouveau fichier .env (il n'est pas sur GitHub) et lancez python manage.py migrate.

Exemple 2 : récupérer les derniers changements
```bash
git pull
```
```tableau
Updating 7b2e104..a3f9c21
Fast-forward
 blogapp/views.py | 12 ++++++++++--
```"""),
            ("texte", "Les erreurs fréquentes avec Git et GitHub", """Définition :
Quelques erreurs reviennent souvent. Voici comment les reconnaître et les corriger.

Syntaxe :
```tableau
Message ou problème                         Cause et solution
« rejected … fetch first »                  GitHub a des commits que vous n'avez pas : git pull, puis git push
« Permission denied (publickey) »           la clé SSH n'est pas ajoutée sur GitHub
« Authentication failed »                   utilisez un jeton d'accès, pas le mot de passe du compte
« CONFLICT (content) » après git pull       le même endroit a été modifié deux fois : voir l'exemple 2
.env envoyé par erreur sur GitHub           voir l'exemple 1
```
Exemple 1 : .env a été envoyé sur GitHub
📄 Où : dans le terminal
```bash
git rm --cached .env
git commit -m "Retrait du fichier .env"
git push
```
Ajoutez .env au .gitignore, et changez tout de suite tous les secrets qu'il contenait (nouvelle SECRET_KEY, nouveaux mots de passe) : ils restent visibles dans l'historique.

Exemple 2 : un conflit
Git marque l'endroit dans le fichier ; gardez la bonne version, supprimez les marques <<<<<<<, ======= et >>>>>>>, puis :
```bash
git add .
git commit -m "Résolution du conflit"
git push
```"""),
            ("texte", "Les exercices sur Git et GitHub", """Exo1
Installe Git, puis configure ton nom et ton adresse avec git config.

Exo2
Crée le fichier .gitignore du projet, puis vérifie avec git status que .env et db.sqlite3 n'apparaissent pas.

Exo3
Lance git init, puis fais ton premier commit.

Exo4
Crée un dépôt privé sur GitHub, relie-le avec git remote add origin, et envoie le projet avec git push.

Exo5
Crée une clé SSH, ajoute-la sur GitHub, et teste-la avec ssh -T git@github.com.

Exo6
Modifie un template, puis fais le cycle complet : git status, git add, git commit, git push. Clone ensuite le dépôt dans un autre dossier avec git clone."""),
        ],
        "exercices": [
            ("code", "Code : que va ignorer Git ?",
             "Reproduisez le fichier .gitignore. Complétez ignore(chemin) : elle renvoie True si le chemin commence par "
             "un des dossiers de DOSSIERS, ou s'il est égal à un des fichiers de FICHIERS.",
             "DOSSIERS = [\"venv/\", \"media/\", \"__pycache__/\"]\nFICHIERS = [\".env\", \"db.sqlite3\"]\n\n\n"
             "def ignore(chemin):\n    # vérifiez les dossiers (startswith) puis les fichiers (==)\n    return False\n\n\n"
             "for chemin in [\".env\", \"manage.py\", \"venv/Lib/site.py\", \"db.sqlite3\", \"blogapp/views.py\"]:\n"
             "    print(chemin, ignore(chemin))\n",
             ".env True\nmanage.py False\nvenv/Lib/site.py True\ndb.sqlite3 True\nblogapp/views.py False"),
        ],
        "quiz": [
            ("Quelle est la différence entre Git et GitHub ?",
             "Git garde l'historique sur votre ordinateur ; GitHub garde une copie du projet en ligne.",
             [("Git est sur l'ordinateur, GitHub est un site qui garde une copie en ligne", True),
              ("C'est la même chose", False), ("GitHub remplace Django", False)]),
            ("Quel fichier ne doit jamais aller sur GitHub ?",
             "Le fichier .env contient les secrets ; il est listé dans .gitignore.",
             [(".env", True), ("requirements.txt", False), ("manage.py", False)]),
            ("Quelle commande envoie les commits sur GitHub ?",
             "git push envoie les commits locaux vers GitHub.",
             [("git push", True), ("git commit", False), ("git clone", False)]),
            ("Quelle commande télécharge un dépôt GitHub pour la première fois ?",
             "git clone télécharge le dépôt ; git pull récupère ensuite les nouveaux commits.",
             [("git clone", True), ("git pull", False), ("git init", False)]),
        ],
    },
    {
        "nom": "Mettre son site en ligne : sur un serveur (VPS) ou sur Render",
        "lecons": [
            ("texte", "Choisir : un serveur VPS ou Render", """Définition :
Il y a deux grandes façons de mettre un site Django en ligne à partir de GitHub. Avec un VPS, vous louez un ordinateur sous Linux et vous installez tout vous-même. Avec Render (une plateforme), vous reliez votre dépôt GitHub et Render construit et lance le site pour vous.

Syntaxe :
```tableau
                         Serveur VPS (DigitalOcean, OVHcloud…)   Render
Prix                     quelques euros par mois                 offre gratuite (limitée), puis payant
Difficulté               plus élevée : tout à installer          plus simple : quelques réglages
Récupération du code     git clone / git pull sur le serveur     automatique à chaque git push
Lancement                gunicorn + systemd + Nginx              commande de démarrage (gunicorn)
Fichiers statiques       Nginx                                   WhiteNoise
Base de données          SQLite ou PostgreSQL, à installer       PostgreSQL proposé par Render
HTTPS                    Certbot, à installer                    automatique
```
Exemple 1 : quand choisir Render ?
Pour un premier site, un portfolio, une démonstration : en quelques minutes, le site est en ligne en HTTPS.

Exemple 2 : quand choisir un VPS ?
Pour un vrai site avec des fichiers envoyés par les utilisateurs, et un contrôle total : c'est aussi ce que l'on apprend le plus en le faisant.

La partie B de ce chapitre détaille le VPS, la partie C détaille Render."""),
            ("texte", "VPS (1) : louer un serveur et régler le nom de domaine", """Définition :
Un VPS (serveur privé virtuel) est un ordinateur loué chez un hébergeur, allumé en permanence et relié à Internet. On choisit en général le système Linux Ubuntu. Le nom de domaine (monblog.com), acheté chez un registraire, pointe vers l'adresse IP du serveur grâce à des enregistrements DNS de type A.

Syntaxe :
📄 Où : dans les réglages DNS de votre nom de domaine (chez le registraire)
```tableau
Type   Nom    Valeur
A      @      203.0.113.10     ← l'adresse IP du serveur (monblog.com)
A      www    203.0.113.10     ← www.monblog.com
```
Exemple 1 : ce qu'on obtient en créant le serveur
```tableau
Système          Ubuntu 24.04
Adresse IP       203.0.113.10
Accès            root, avec un mot de passe ou une clé SSH
```
Exemple 2 : vérifier le DNS
📄 Où : dans le terminal de votre ordinateur
```bash
nslookup monblog.com
```
Le changement de DNS peut prendre de quelques minutes à quelques heures."""),
            ("texte", "VPS (2) : se connecter avec SSH et les premières précautions", """Définition :
SSH ouvre, depuis votre ordinateur, un terminal sécurisé sur le serveur. Toutes les commandes tapées ensuite s'exécutent sur le serveur. On commence par mettre le système à jour, créer un utilisateur qui n'est pas l'administrateur (root), et activer le pare-feu.

Syntaxe :
📄 Où : dans le terminal de votre ordinateur
```bash
ssh root@203.0.113.10
```
📄 Où : dans le terminal du serveur (après la connexion)
```bash
apt update && apt upgrade -y          # mettre le système à jour
adduser deploy                        # créer l'utilisateur deploy
usermod -aG sudo deploy               # lui donner le droit d'utiliser sudo
ufw allow OpenSSH                     # le pare-feu laisse passer SSH
ufw allow "Nginx Full"                # … et le web (après l'installation de Nginx)
ufw enable                            # activer le pare-feu
```
Exemple 1 : se reconnecter avec l'utilisateur deploy
📄 Où : dans le terminal de votre ordinateur
```bash
ssh deploy@203.0.113.10
```
Exemple 2 : reconnaître où l'on tape
```tableau
C:\\Users\\awa>                             ← votre ordinateur (Windows)
deploy@monserveur:~$                       ← le serveur
(venv) deploy@monserveur:~/monblog$        ← le serveur, dans le projet, venv activé
```
Ne confondez jamais les deux : les commandes du serveur ne marchent pas dans le terminal de votre ordinateur."""),
            ("texte", "VPS (3) : donner au serveur l'accès à GitHub (clé SSH)", """Définition :
Pour un dépôt privé, le serveur doit prouver à GitHub qu'il a le droit de lire le projet. On crée une clé SSH sur le serveur, puis on l'ajoute dans GitHub comme « Deploy key » : elle donne accès à ce seul dépôt, en lecture.

Syntaxe :
📄 Où : dans le terminal du serveur
```bash
ssh-keygen -t ed25519 -C "serveur-monblog"     # Entrée à chaque question
cat ~/.ssh/id_ed25519.pub                       # afficher la clé publique, à copier
ssh -T git@github.com                           # tester
```
Exemple 1 : ajouter la clé dans GitHub
📄 Où : sur github.com, dans votre dépôt
```tableau
Settings → Deploy keys → Add deploy key
Title : serveur-monblog
Key   : collez le contenu de id_ed25519.pub
Laissez « Allow write access » décoché (le serveur lit seulement)
→ Add key
```
Exemple 2 : le test réussi
```tableau
Hi votre-compte/monblog! You've successfully authenticated, but GitHub does not provide shell access.
```
Pour un dépôt public, cette étape n'est pas nécessaire."""),
            ("texte", "VPS (4) : récupérer le projet depuis GitHub : git clone", """Définition :
Sur le serveur, git clone télécharge le projet depuis GitHub, avec l'adresse SSH du dépôt. On le fait une seule fois ; les mises à jour se feront ensuite avec git pull.

Syntaxe :
📄 Où : dans le terminal du serveur
```bash
sudo apt install -y git
cd /home/deploy
git clone git@github.com:votre-compte/monblog.git
cd monblog
```
Exemple 1 : vérifier le contenu
📄 Où : dans le terminal du serveur
```bash
ls
```
```tableau
blogapp  manage.py  monsite  requirements.txt  static  templates
```
Exemple 2 : ce qui manque (et c'est normal)
Le fichier .env, le dossier venv/ et la base de données ne sont pas sur GitHub : on les crée sur le serveur à l'étape suivante."""),
            ("texte", "VPS (5) : installer le projet sur le serveur", """Définition :
Après le clone, on installe Python et les bibliothèques, on crée le fichier .env du serveur, puis on prépare la base de données et les fichiers statiques. Tapez les commandes une par une, et lisez la réponse de chacune.

Syntaxe :
📄 Où : dans le terminal du serveur, dans /home/deploy/monblog
```bash
sudo apt install -y python3-venv python3-pip nginx
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
nano .env
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```
Exemple 1 : le fichier .env du serveur (écrit avec nano : Ctrl+O pour enregistrer, Ctrl+X pour quitter)
📄 Fichier : /home/deploy/monblog/.env
```bash
DJANGO_SECRET_KEY=une-nouvelle-cle-generee-pour-ce-serveur
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=monblog.com,www.monblog.com
```
Exemple 2 : un premier essai
📄 Où : dans le terminal du serveur
```bash
gunicorn --bind 0.0.0.0:8000 monsite.wsgi
```
Si la page s'ouvre à l'adresse http://203.0.113.10:8000 (sans style : c'est normal à ce stade), le projet fonctionne. Arrêtez avec Ctrl+C."""),
            ("texte", "VPS (6) : gunicorn, le serveur Python de production", """Définition :
gunicorn fait tourner Django en production, à la place de runserver. Il lance plusieurs « workers » (processus) pour répondre à plusieurs visiteurs en même temps. Il écoute sur 127.0.0.1 : seul Nginx, sur le même serveur, lui parle.

Syntaxe :
📄 Où : dans le terminal du serveur
```bash
gunicorn --workers 3 --bind 127.0.0.1:8000 monsite.wsgi
```
• monsite.wsgi : le fichier wsgi.py du dossier de configuration (monsite/wsgi.py) ;
• --workers 3 : trois processus.

Exemple 1 : la règle du nombre de workers
```tableau
workers = 2 × nombre de processeurs + 1      (1 processeur → 3 workers)
```
Exemple 2 : pourquoi pas directement ?
Lancé à la main, gunicorn s'arrête quand on ferme le terminal. C'est le rôle de systemd (leçon suivante) de le faire tourner en permanence."""),
            ("texte", "VPS (7) : le service systemd", """Définition :
systemd est le gestionnaire de services de Linux. On lui décrit gunicorn dans un fichier de service : il le démarre avec le serveur, et le relance s'il s'arrête.

Syntaxe :
📄 Où : dans le terminal du serveur
```bash
sudo nano /etc/systemd/system/monblog.service
```
📄 Fichier : /etc/systemd/system/monblog.service
```tableau
[Unit]
Description=gunicorn pour monblog
After=network.target

[Service]
User=deploy
Group=www-data
WorkingDirectory=/home/deploy/monblog
ExecStart=/home/deploy/monblog/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:8000 monsite.wsgi
Restart=always

[Install]
WantedBy=multi-user.target
```
Exemple 1 : démarrer le service
📄 Où : dans le terminal du serveur
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now monblog
sudo systemctl status monblog
```
status doit afficher « active (running) ».

Exemple 2 : les commandes utiles
```bash
sudo systemctl restart monblog       # relancer (après une mise à jour)
sudo systemctl stop monblog          # arrêter
sudo journalctl -u monblog -n 50     # les 50 dernières lignes du journal (erreurs)
```"""),
            ("texte", "VPS (8) : Nginx, la porte d'entrée", """Définition :
Nginx reçoit tous les visiteurs. Il sert lui-même les fichiers statiques et media, et transmet le reste à gunicorn.

Syntaxe :
📄 Où : dans le terminal du serveur
```bash
sudo nano /etc/nginx/sites-available/monblog
```
📄 Fichier : /etc/nginx/sites-available/monblog
```tableau
server {
    listen 80;
    server_name monblog.com www.monblog.com;
    client_max_body_size 10M;

    location /static/ {
        alias /home/deploy/monblog/staticfiles/;
    }

    location /media/ {
        alias /home/deploy/monblog/media/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```
Exemple 1 : activer le site
📄 Où : dans le terminal du serveur
```bash
sudo ln -s /etc/nginx/sites-available/monblog /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```
nginx -t vérifie la configuration : il doit répondre « syntax is ok ».

Exemple 2 : le trajet d'une visite
```tableau
Visiteur → Nginx (port 80/443) → /static/ et /media/ : servis directement
                               → le reste : gunicorn (127.0.0.1:8000) → Django
```"""),
            ("texte", "VPS (9) : le HTTPS avec Certbot", """Définition :
Certbot obtient gratuitement un certificat Let's Encrypt et configure Nginx tout seul : le site s'ouvre en https://, avec le cadenas. Le certificat se renouvelle automatiquement.

Syntaxe :
📄 Où : dans le terminal du serveur
```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d monblog.com -d www.monblog.com
```
Exemple 1 : vérifier le renouvellement automatique
```bash
sudo certbot renew --dry-run
```
Exemple 2 : les réglages HTTPS de Django
📄 Fichier : monsite/settings.py
```code
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
CSRF_TRUSTED_ORIGINS = ["https://monblog.com", "https://www.monblog.com"]
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
```
Envoyez ces modifications sur GitHub, puis mettez le serveur à jour (leçon suivante)."""),
            ("texte", "VPS (10) : mettre le site à jour depuis GitHub", """Définition :
Pour chaque modification : on la teste sur son ordinateur, on l'envoie sur GitHub, puis on la récupère sur le serveur avec git pull, et on relance le site.

Syntaxe :
📄 Où : 1. dans le terminal de votre ordinateur
```bash
git add .
git commit -m "Ajout de la page contact"
git push
```
📄 Où : 2. dans le terminal du serveur
```bash
cd /home/deploy/monblog
source venv/bin/activate
git pull
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart monblog
```
Exemple 1 : quelles commandes, quand ?
```tableau
Commande                       Nécessaire si…
git pull                       toujours
pip install -r requirements    une nouvelle bibliothèque a été ajoutée
migrate                        un modèle a changé (nouvelle migration)
collectstatic                  un fichier CSS, JS ou une image a changé
systemctl restart monblog      toujours (sinon l'ancien code tourne encore)
```
Exemple 2 : vérifier que le serveur a bien la dernière version
```bash
git log --oneline -1
```
Tapez les commandes une par une, et lisez la réponse de chacune avant de passer à la suivante."""),
            ("texte", "VPS (11) : les sauvegardes", """Définition :
La base de données et le dossier media contiennent les comptes et le travail des utilisateurs : ils ne sont pas sur GitHub. Il faut les sauvegarder régulièrement, et garder une copie hors du serveur.

Syntaxe :
📄 Où : dans le terminal du serveur
```bash
mkdir -p ~/sauvegardes
cp db.sqlite3 ~/sauvegardes/db-$(date +%F).sqlite3
tar czf ~/sauvegardes/media-$(date +%F).tar.gz media
```
Exemple 1 : toujours avant une mise à jour
```bash
cp db.sqlite3 ~/sauvegardes/db-avant-maj-$(date +%F).sqlite3
```
Exemple 2 : récupérer une sauvegarde sur votre ordinateur
📄 Où : dans le terminal de votre ordinateur
```bash
scp deploy@203.0.113.10:~/sauvegardes/db-2026-03-14.sqlite3 .
```"""),
            ("texte", "VPS (12) : quand ça ne marche pas", """Définition :
Chaque erreur a sa cause habituelle. Le journal de gunicorn (journalctl) et celui de Nginx donnent le détail.

Syntaxe :
📄 Où : dans le terminal du serveur
```bash
sudo journalctl -u monblog -n 50          # les erreurs de Django / gunicorn
sudo tail -n 50 /var/log/nginx/error.log  # les erreurs de Nginx
sudo systemctl status monblog             # gunicorn tourne-t-il ?
```
```tableau
Symptôme                    Cause habituelle
Erreur 502 Bad Gateway      gunicorn est arrêté : systemctl status monblog
Erreur 500                  une erreur dans le code : journalctl -u monblog -n 50
Erreur 400 Bad Request      ALLOWED_HOSTS dans le .env
Page sans style (sans CSS)  collectstatic oublié, ou chemin /static/ dans Nginx
Erreur 413                  fichier trop gros : client_max_body_size dans Nginx
« python: command not found »   venv non activé : source venv/bin/activate
```
Exemple 1 : après une erreur 500, lire la dernière erreur
```bash
sudo journalctl -u monblog -n 50 --no-pager
```
Exemple 2 : relancer proprement
```bash
sudo systemctl restart monblog
sudo systemctl reload nginx
```"""),
            ("texte", "Render (1) : qu'est-ce que Render ?", """Définition :
Render est une plateforme qui héberge des sites web. On relie son compte GitHub, on choisit le dépôt, et Render construit le site (installation des bibliothèques, collectstatic, migrate) puis le lance avec gunicorn. À chaque git push, Render recommence tout seul : c'est le déploiement automatique.

Syntaxe :
```tableau
votre ordinateur --git push--> GitHub --automatique--> Render : construction (build.sh) → démarrage (gunicorn)
```
Exemple 1 : ce que Render fait pour vous
• le serveur et sa mise à jour ;
• le HTTPS, avec une adresse comme https://monblog.onrender.com ;
• une base de données PostgreSQL (en option) ;
• le redéploiement à chaque git push.

Exemple 2 : ce qu'il faut préparer dans le projet
```tableau
gunicorn            le serveur de production
WhiteNoise          pour servir les fichiers statiques (Render n'a pas de Nginx)
dj-database-url     pour lire la base de données PostgreSQL de Render
build.sh            les commandes de construction
```"""),
            ("texte", "Render (2) : préparer le projet (gunicorn, WhiteNoise, base de données)", """Définition :
WhiteNoise permet à Django de servir lui-même les fichiers statiques en production. dj-database-url lit l'adresse de la base de données dans la variable DATABASE_URL, fournie par Render ; sans elle, le projet garde SQLite (sur votre ordinateur).

Syntaxe :
📄 Où : dans le terminal de votre ordinateur, avec (venv) activé
```bash
pip install gunicorn whitenoise dj-database-url "psycopg[binary]"
pip freeze > requirements.txt
```
Exemple 1 : WhiteNoise
📄 Fichier : monsite/settings.py
```code
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",        # ← juste après SecurityMiddleware
    # … les autres middlewares …
]

STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}
```
Exemple 2 : la base de données
📄 Fichier : monsite/settings.py
```code
import dj_database_url

DATABASES = {
    "default": dj_database_url.config(default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}", conn_max_age=600),
}
```"""),
            ("texte", "Render (3) : le fichier build.sh", """Définition :
build.sh contient les commandes que Render exécute à chaque déploiement, avant de lancer le site : installer les bibliothèques, rassembler les fichiers statiques, appliquer les migrations.

Syntaxe :
📄 Fichier : build.sh (au même niveau que manage.py, à créer)
```bash
#!/usr/bin/env bash
set -o errexit                               # arrêter au premier échec

pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate
```
Exemple 1 : le rendre exécutable, puis l'envoyer sur GitHub
📄 Où : dans le terminal de votre ordinateur
```bash
git add build.sh
git update-index --chmod=+x build.sh
git commit -m "Ajout du script de construction pour Render"
git push
```
Exemple 2 : ALLOWED_HOSTS pour Render
📄 Fichier : monsite/settings.py
```code
RENDER_HOST = os.environ.get("RENDER_EXTERNAL_HOSTNAME")     # ← fourni par Render
if RENDER_HOST:
    ALLOWED_HOSTS.append(RENDER_HOST)
```"""),
            ("texte", "Render (4) : créer la base de données PostgreSQL", """Définition :
Sur Render, le disque du serveur est effacé à chaque déploiement : une base SQLite y serait perdue. On crée donc une base PostgreSQL chez Render, qui reste, et on relie le site à cette base avec sa « Internal Database URL ».

Syntaxe :
📄 Où : sur le site dashboard.render.com
```tableau
1. New + → PostgreSQL
2. Name : monblog-db
3. Choisissez la même région que le futur site
4. Create Database
5. Copiez la « Internal Database URL » (elle commence par postgresql://)
```
Exemple 1 : l'adresse obtenue (exemple fictif)
```tableau
postgresql://monblog:motdepasse@dpg-abc123/monblog_db
```
Exemple 2 : à ne pas faire
Ne collez jamais cette adresse dans settings.py ni sur GitHub : elle contient le mot de passe de la base. Elle va dans les variables d'environnement de Render (leçon Render 6)."""),
            ("texte", "Render (5) : créer le Web Service relié à GitHub", """Définition :
Le Web Service est le site lui-même. On le relie au dépôt GitHub, et on donne deux commandes : la commande de construction (build.sh) et la commande de démarrage (gunicorn).

Syntaxe :
📄 Où : sur le site dashboard.render.com
```tableau
1. New + → Web Service
2. Connectez votre compte GitHub, puis choisissez le dépôt monblog
3. Name : monblog            Branch : main          Runtime : Python 3
4. Build Command : ./build.sh
5. Start Command : gunicorn monsite.wsgi
6. Instance Type : Free (ou payant)
7. Create Web Service
```
Exemple 1 : les deux commandes
```bash
./build.sh                       # construction : installer, collectstatic, migrate
gunicorn monsite.wsgi            # démarrage : monsite = le dossier qui contient wsgi.py
```
Exemple 2 : l'adresse du site
Render donne une adresse en HTTPS, par exemple https://monblog.onrender.com. Un nom de domaine personnel peut être ajouté dans Settings → Custom Domains."""),
            ("texte", "Render (6) : les variables d'environnement", """Définition :
Sur Render, il n'y a pas de fichier .env : les secrets se règlent dans l'onglet Environment du Web Service. Django les lit avec os.environ, exactement comme ceux du .env.

Syntaxe :
📄 Où : sur dashboard.render.com → votre Web Service → Environment → Add Environment Variable
```tableau
Clé                       Valeur
DJANGO_SECRET_KEY         une clé générée avec get_random_secret_key
DJANGO_DEBUG              False
DJANGO_ALLOWED_HOSTS      monblog.onrender.com
DATABASE_URL              la Internal Database URL de la base PostgreSQL
PYTHON_VERSION            3.12.4
```
Exemple 1 : générer la SECRET_KEY sur votre ordinateur
📄 Où : dans le terminal de votre ordinateur
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```
Exemple 2 : après chaque changement de variable
Render redéploie le site automatiquement. Les variables ne sont jamais visibles sur GitHub."""),
            ("texte", "Render (7) : le déploiement automatique et les journaux", """Définition :
À chaque git push sur la branche main, Render reconstruit et relance le site tout seul. L'onglet Logs affiche ce qui se passe : la construction (build.sh), puis les erreurs éventuelles du site.

Syntaxe :
📄 Où : dans le terminal de votre ordinateur
```bash
git add .
git commit -m "Nouvelle fonctionnalité"
git push                      # ← Render redéploie automatiquement
```
Exemple 1 : un déploiement réussi, dans l'onglet Logs
```tableau
==> Running build command './build.sh'...
128 static files copied to '/opt/render/project/src/staticfiles'.
Applying blogapp.0002_article_image... OK
==> Build successful 🎉
==> Starting service with 'gunicorn monsite.wsgi'
==> Your service is live 🎉
```
Exemple 2 : un déploiement échoué
Lisez la dernière ligne rouge des Logs : souvent une bibliothèque oubliée dans requirements.txt, ou une variable d'environnement manquante. Corrigez sur votre ordinateur, puis git push : Render réessaie."""),
            ("texte", "Render (8) : créer le superutilisateur avec le Shell", """Définition :
Le site en ligne a sa propre base de données, vide : il faut y créer le compte administrateur. L'onglet Shell de Render ouvre un terminal directement dans le site.

Syntaxe :
📄 Où : sur dashboard.render.com → votre Web Service → Shell
```bash
python manage.py createsuperuser
```
Exemple 1 :
```bash
python manage.py createsuperuser
```
Répondez aux questions (nom, email, mot de passe), puis ouvrez https://monblog.onrender.com/admin/.

Exemple 2 : d'autres commandes utiles dans le Shell
```bash
python manage.py showmigrations
python manage.py shell
```
Le Shell n'est disponible qu'avec une offre payante ; avec l'offre gratuite, on peut ajouter une commande de création du superutilisateur dans build.sh, avec des variables d'environnement."""),
            ("texte", "Render (9) : les limites à connaître", """Définition :
Render simplifie beaucoup la mise en ligne, mais l'offre gratuite a des limites, et le disque du serveur n'est pas permanent.

Syntaxe :
```tableau
Limite                                   Conséquence et solution
mise en veille (offre gratuite)          le site s'endort sans visite ; la première visite prend ~1 minute
disque effacé à chaque déploiement       les fichiers media (photos envoyées) disparaissent
base PostgreSQL gratuite                 limitée dans le temps : pensez aux sauvegardes
```
Exemple 1 : garder les fichiers media
• un disque permanent Render (« Persistent Disk », offre payante), monté sur le dossier media ;
• ou un stockage externe (Cloudinary, Amazon S3…) avec la bibliothèque django-storages.

Exemple 2 : sauvegarder la base PostgreSQL
📄 Où : dans le terminal de votre ordinateur (avec PostgreSQL installé)
```bash
pg_dump "postgresql://…external-database-url…" > sauvegarde.sql
```
L'« External Database URL » se trouve dans la page de la base, sur Render."""),
            ("texte", "Les exercices sur la mise en ligne", """Exo1
Compare le VPS et Render pour ton projet, et choisis l'une des deux solutions en expliquant pourquoi.

Exo2
Sur un VPS : connecte-toi avec SSH, crée l'utilisateur deploy, ajoute une Deploy key sur GitHub, et clone ton dépôt.

Exo3
Sur le VPS : installe le projet, crée le .env, lance gunicorn avec systemd, configure Nginx, puis le HTTPS avec Certbot.

Exo4
Fais une modification sur ton ordinateur, envoie-la avec git push, puis mets le serveur à jour (git pull, migrate, collectstatic, restart).

Exo5
Sur Render : ajoute WhiteNoise, dj-database-url et build.sh, crée la base PostgreSQL et le Web Service relié à GitHub, et règle les variables d'environnement.

Exo6
Sur Render : crée le superutilisateur, puis fais un git push et suis le redéploiement dans l'onglet Logs."""),
        ],
        "exercices": [
            ("code", "Code : lire un fichier .env",
             "Reproduisez python-dotenv. Complétez lire_env(texte) : pour chaque ligne qui n'est ni vide ni un commentaire (#), "
             "coupez au premier « = » et rangez la clé et la valeur dans un dictionnaire. Le programme en tire ensuite DEBUG "
             "(un booléen) et ALLOWED_HOSTS (une liste).",
             "def lire_env(texte):\n    variables = {}\n    for ligne in texte.splitlines():\n"
             "        # ignorez les lignes vides et les commentaires, puis coupez au premier \"=\"\n        pass\n"
             "    return variables\n\n\n"
             "texte = \"# réglages du serveur\\nDJANGO_DEBUG=False\\n\\nDJANGO_ALLOWED_HOSTS=monblog.com,www.monblog.com\\n\"\n"
             "env = lire_env(texte)\n"
             "print(env.get(\"DJANGO_DEBUG\", \"True\") == \"True\")\n"
             "print(env.get(\"DJANGO_ALLOWED_HOSTS\", \"\").split(\",\"))\n",
             "False\n['monblog.com', 'www.monblog.com']"),
        ],
        "quiz": [
            ("Sur un VPS, quelle commande récupère les derniers changements envoyés sur GitHub ?",
             "git pull récupère les nouveaux commits ; git clone ne sert que la première fois.",
             [("git pull", True), ("git push", False), ("git init", False)]),
            ("Quel est le rôle de Nginx devant gunicorn ?",
             "Nginx reçoit les visiteurs, sert les fichiers statiques et media, et transmet le reste à gunicorn.",
             [("Recevoir les visiteurs et servir les fichiers statiques", True),
              ("Exécuter le code Python", False), ("Remplacer la base de données", False)]),
            ("Sur Render, où règle-t-on SECRET_KEY et DATABASE_URL ?",
             "Dans les variables d'environnement du Web Service (onglet Environment), jamais sur GitHub.",
             [("Dans l'onglet Environment du Web Service", True), ("Dans settings.py", False),
              ("Dans le README", False)]),
            ("Pourquoi utiliser WhiteNoise sur Render ?",
             "Render n'a pas de Nginx : WhiteNoise permet à Django de servir lui-même les fichiers statiques.",
             [("Pour servir les fichiers statiques sans Nginx", True), ("Pour envoyer des courriels", False),
              ("Pour créer la base de données", False)]),
        ],
        "devoir": ("Dernier devoir : mettre le blog en ligne", PROJET +
                   "1. Préparez le projet : fichier .env (et .env dans .gitignore), DEBUG lu depuis le .env, ALLOWED_HOSTS, "
                   "STATIC_ROOT, requirements.txt avec gunicorn. Lancez python manage.py check --deploy.\n"
                   "2. Publiez le projet sur GitHub (dépôt privé), sans .env ni base de données.\n"
                   "3. Mettez le blog en ligne depuis GitHub, au choix : sur un VPS (gunicorn, systemd, Nginx, HTTPS) ou sur "
                   "Render (WhiteNoise, build.sh, PostgreSQL, variables d'environnement).\n"
                   "4. Faites une modification sur votre ordinateur, envoyez-la avec git push, puis mettez le site à jour.\n\n"
                   "À rendre : l'adresse du site en ligne, le lien du dépôt GitHub, la liste des commandes utilisées, et "
                   "(pour un VPS) le contenu de vos fichiers de service et de configuration Nginx, sans aucun secret. "
                   "Ne rendez jamais le contenu de votre fichier .env."),
    },
]

SOLUTIONS = {
    "Code : découper en pages":
        "def page(elements, numero, par_page):\n    nb_pages = (len(elements) + par_page - 1) // par_page\n"
        "    debut = (numero - 1) * par_page\n    contenu = elements[debut:debut + par_page]\n    return contenu, numero, nb_pages\n\n"
        "articles = [\"A1\", \"A2\", \"A3\", \"A4\", \"A5\", \"A6\", \"A7\"]\n"
        "print(page(articles, 1, 3))\nprint(page(articles, 3, 3))\n",
    "Code : vérifier un fichier envoyé":
        "AUTORISEES = [\"pdf\", \"docx\", \"xlsx\", \"pptx\", \"mp4\"]\nMAX = 5 * 1024 * 1024\n\n"
        "def verifier(nom, taille_octets):\n    extension = nom.rsplit(\".\", 1)[-1].lower()\n"
        "    if extension not in AUTORISEES:\n        return \"Extension non autorisée.\"\n"
        "    if taille_octets > MAX:\n        return \"Fichier trop lourd.\"\n    return \"Fichier accepté.\"\n\n"
        "print(verifier(\"cours.PDF\", 200000))\nprint(verifier(\"virus.exe\", 1000))\nprint(verifier(\"film.mp4\", 90000000))\n",
    "Code : prêt pour la production ?":
        "def verifier(reglages):\n    problemes = []\n    if reglages[\"DEBUG\"]:\n        problemes.append(\"DEBUG doit valoir False.\")\n"
        "    if not reglages[\"ALLOWED_HOSTS\"]:\n        problemes.append(\"ALLOWED_HOSTS est vide.\")\n"
        "    if len(reglages[\"SECRET_KEY\"]) < 50:\n        problemes.append(\"SECRET_KEY trop courte.\")\n    return problemes\n\n"
        "dev = {\"DEBUG\": True, \"ALLOWED_HOSTS\": [], \"SECRET_KEY\": \"django-insecure-123\"}\n"
        "prod = {\"DEBUG\": False, \"ALLOWED_HOSTS\": [\"monblog.com\"], \"SECRET_KEY\": \"x\" * 60}\n"
        "print(verifier(dev))\nprint(verifier(prod))\n",
    "Code : que va ignorer Git ?":
        "DOSSIERS = [\"venv/\", \"media/\", \"__pycache__/\"]\nFICHIERS = [\".env\", \"db.sqlite3\"]\n\n"
        "def ignore(chemin):\n    return any(chemin.startswith(d) for d in DOSSIERS) or chemin in FICHIERS\n\n"
        "for chemin in [\".env\", \"manage.py\", \"venv/Lib/site.py\", \"db.sqlite3\", \"blogapp/views.py\"]:\n"
        "    print(chemin, ignore(chemin))\n",
    "Code : lire un fichier .env":
        "def lire_env(texte):\n    variables = {}\n    for ligne in texte.splitlines():\n        ligne = ligne.strip()\n"
        "        if not ligne or ligne.startswith(\"#\"):\n            continue\n        cle, _, valeur = ligne.partition(\"=\")\n"
        "        variables[cle] = valeur\n    return variables\n\n"
        "texte = \"# réglages du serveur\\nDJANGO_DEBUG=False\\n\\nDJANGO_ALLOWED_HOSTS=monblog.com,www.monblog.com\\n\"\n"
        "env = lire_env(texte)\n"
        "print(env.get(\"DJANGO_DEBUG\", \"True\") == \"True\")\n"
        "print(env.get(\"DJANGO_ALLOWED_HOSTS\", \"\").split(\",\"))\n",
}
