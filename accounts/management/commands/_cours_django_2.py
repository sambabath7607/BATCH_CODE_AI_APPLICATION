"""Formation Django, chapitres 7 à 12 : contenu repris de la présentation « django_mot_cles_et_queryset »
(diapositives 102 à 224). Les codes affichés en image dans la présentation (diapositives 113, 128 à 135 et 148)
sont recopiés en texte. Seules les erreurs techniques ont été corrigées."""
from accounts.management.commands._cours_django_1 import tableau

MODULES = [
    {
        "titre": "Django 7 · Les vues basées sur les classes (CBV)",
        "lecons": [
            ("texte", "Pourquoi des vues basées sur les classes ?", """Définition :
Une vue peut être une fonction (FBV, Function-Based View) ou une classe (CBV, Class-Based View). Django fournit des classes toutes prêtes pour les besoins courants : afficher une liste, un détail, créer, modifier, supprimer. On écrit beaucoup moins de code : seulement ce qui change d'une vue à l'autre.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.views.generic import ListView


class NomDeLaVue(ListView):          # ← hérite d'une vue toute prête
    model = NomDuModele              # ← on règle seulement des attributs
```
📄 Fichier : blogapp/urls.py
```code
path("adresse/", views.NomDeLaVue.as_view(), name="nom")   # ← .as_view() pour une classe
```
Exemple 1 : la même page, en fonction et en classe
📄 Fichier : blogapp/views.py
```code
def liste_articles(request):                                     # ← vue fonction
    articles = Article.objects.all()
    return render(request, "blogapp/article_list.html", {"article_list": articles})


class ArticleListView(ListView):                                 # ← vue classe : le même résultat
    model = Article
```
Exemple 2 : les vues génériques de Django
```tableau
Vue             Rôle                                   Module
View            la vue de base : on écrit get() et post()   django.views
TemplateView    afficher un template                   django.views.generic
ListView        afficher une liste d'objets            django.views.generic
DetailView      afficher un objet                      django.views.generic
CreateView      créer un objet avec un formulaire      django.views.generic
UpdateView      modifier un objet                      django.views.generic
DeleteView      supprimer un objet                     django.views.generic
FormView        traiter un forms.Form                  django.views.generic
```"""),
            ("texte", "La vue de base : View et as_view()", """Définition :
View est la classe de base de toutes les vues classes. On y écrit une méthode par type de requête : get() pour afficher, post() pour traiter un envoi. as_view() transforme la classe en vue utilisable dans urls.py.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.views import View


class NomDeLaVue(View):
    def get(self, request):
        ...
    def post(self, request):
        ...
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.http import HttpResponse
from django.views import View


class BonjourView(View):
    def get(self, request):
        return HttpResponse("Bonjour !")
```
📄 Fichier : blogapp/urls.py
```code
path("bonjour/", views.BonjourView.as_view(), name="bonjour")
```
Exemple 2 : avec un paramètre d'URL
📄 Fichier : blogapp/views.py
```code
class ArticleView(View):
    def get(self, request, pk):                 # ← le paramètre <int:pk> de l'URL
        article = get_object_or_404(Article, pk=pk)
        return render(request, "blogapp/detail.html", {"article": article})
```
Une requête dont la méthode n'est pas écrite (par exemple un POST sans méthode post()) reçoit une erreur 405."""),
            ("texte", "Afficher un template : TemplateView et get_context_data", """Définition :
TemplateView affiche un template, sans rien écrire d'autre. Pour envoyer des données au template, on réécrit la méthode get_context_data, qui renvoie le contexte.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.views.generic import TemplateView


class NomDeLaVue(TemplateView):
    template_name = "blogapp/page.html"

    def get_context_data(self, **kwargs):
        contexte = super().get_context_data(**kwargs)   # ← le contexte prévu par Django
        contexte["cle"] = "valeur"                      # ← ce que l'on ajoute
        return contexte
```
Exemple 1 : une page « À propos »
📄 Fichier : blogapp/views.py
```code
class AproposView(TemplateView):
    template_name = "blogapp/apropos.html"
```
📄 Fichier : blogapp/urls.py
```code
path("a-propos/", views.AproposView.as_view(), name="apropos")
```
Exemple 2 : une page d'accueil avec les derniers articles
📄 Fichier : blogapp/views.py
```code
class AccueilView(TemplateView):
    template_name = "blogapp/accueil.html"

    def get_context_data(self, **kwargs):
        contexte = super().get_context_data(**kwargs)
        contexte["derniers"] = Article.objects.order_by("-date_pub")[:3]
        return contexte
```"""),
            ("texte", "Afficher une liste : ListView", """Définition :
ListView affiche une liste d'objets d'un modèle. Elle lit tous les objets, et les envoie au template sous le nom object_list (ou nomdumodele_list).

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.views.generic import ListView


class NomListView(ListView):
    model = NomDuModele                             # ← le modèle à lister
    template_name = "blogapp/page.html"             # ← facultatif
    context_object_name = "nom_dans_le_template"    # ← facultatif (par défaut : object_list)
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
class ArticleListView(ListView):
    model = Article
    context_object_name = "articles"
```
📄 Fichier : blogapp/templates/blogapp/article_list.html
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
path("articles/", views.ArticleListView.as_view(), name="liste")
```"""),
            ("texte", "ListView : trier, paginer et filtrer", """Définition :
ListView accepte des réglages : ordering pour trier, paginate_by pour découper en pages, et la méthode get_queryset pour choisir les objets (par exemple seulement ceux de l'utilisateur connecté, ou ceux d'une recherche).

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
class NomListView(ListView):
    model = NomDuModele
    ordering = ["-date_pub"]
    paginate_by = 10

    def get_queryset(self):
        return NomDuModele.objects.filter(...)
```
```tableau
Besoin                                Réglage
afficher tous les objets              model = Article
trier                                 ordering = ["-date_pub"]
une condition fixe                    queryset = Article.objects.filter(est_pub=True)
selon l'utilisateur connecté          get_queryset() avec self.request.user
selon une recherche (?q=…)            get_queryset() avec self.request.GET.get("q")
```
Exemple 1 : les articles publiés, du plus récent au plus ancien, 5 par page
📄 Fichier : blogapp/views.py
```code
class ArticleListView(ListView):
    model = Article
    paginate_by = 5

    def get_queryset(self):
        return Article.objects.filter(est_pub=True).order_by("-date_pub")
```
Exemple 2 : une recherche
📄 Fichier : blogapp/views.py
```code
class RechercheView(ListView):
    template_name = "blogapp/recherche.html"

    def get_queryset(self):
        q = self.request.GET.get("q", "")
        return Article.objects.filter(titre__icontains=q)
```
Avec paginate_by, le template reçoit page_obj pour les liens « Précédent / Suivant » (voir le chapitre « Astuces et bonnes pratiques »)."""),
            ("texte", "Afficher un objet : DetailView", """Définition :
DetailView affiche un seul objet. Elle le trouve grâce au paramètre pk (ou slug) de l'URL, renvoie une page 404 s'il n'existe pas, et l'envoie au template sous le nom object (ou nomdumodele).

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.views.generic import DetailView


class NomDetailView(DetailView):
    model = NomDuModele
```
📄 Fichier : blogapp/urls.py
```code
path("adresse/<int:pk>/", views.NomDetailView.as_view(), name="detail")   # ← pk obligatoire
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
class ArticleDetailView(DetailView):
    model = Article
```
📄 Fichier : blogapp/templates/blogapp/article_detail.html
```html
{% extends "base.html" %}
{% block contenu %}
  <h1>{{ article.titre }}</h1>
  {{ article.contenu|linebreaks }}
{% endblock %}
```
Exemple 2 : avec un slug au lieu du numéro
📄 Fichier : blogapp/urls.py
```code
path("articles/<slug:slug>/", views.ArticleDetailView.as_view(), name="detail")
```
DetailView cherche alors le champ slug du modèle. Si le champ a un autre nom, on l'indique avec slug_field = "nom_du_champ"."""),
            ("texte", "Choisir l'objet : get_object et get_queryset", """Définition :
Par défaut, DetailView (comme UpdateView et DeleteView) cherche l'objet parmi tous les objets du modèle. get_queryset limite les objets autorisés ; get_object permet de choisir l'objet soi-même.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
def get_queryset(self):
    return Modele.objects.filter(...)     # ← les seuls objets que la vue peut afficher

def get_object(self):
    return ...                            # ← l'objet exact à afficher
```
Exemple 1 : seulement les articles publiés (les autres donnent une page 404)
📄 Fichier : blogapp/views.py
```code
class ArticleDetailView(DetailView):
    model = Article

    def get_queryset(self):
        return Article.objects.filter(est_pub=True)
```
Exemple 2 : la page « Mon profil », sans numéro dans l'adresse
📄 Fichier : blogapp/views.py
```code
class MonProfilView(LoginRequiredMixin, DetailView):
    template_name = "blogapp/profil.html"

    def get_object(self):
        return self.request.user.profil
```"""),
            ("texte", "Créer et modifier : CreateView et UpdateView (rappel)", """Définition :
CreateView affiche un formulaire vide et crée l'objet ; UpdateView affiche le formulaire rempli et modifie l'objet. Leur utilisation complète avec un ModelForm est expliquée au chapitre « Les formulaires basés sur les modèles ».

Syntaxe :
📄 Fichier : blogapp/views.py
```code
class NomCreateView(CreateView):
    model = NomDuModele
    fields = ["champ1", "champ2"]          # ← ou form_class = UnModelForm


class NomUpdateView(UpdateView):
    model = NomDuModele
    fields = ["champ1", "champ2"]
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.views.generic import CreateView, UpdateView


class ArticleCreateView(CreateView):
    model = Article
    fields = ["titre", "contenu"]


class ArticleUpdateView(UpdateView):
    model = Article
    fields = ["titre", "contenu"]
```
Exemple 2 : les URL
📄 Fichier : blogapp/urls.py
```code
path("articles/nouveau/", views.ArticleCreateView.as_view(), name="creer"),
path("articles/<int:pk>/modifier/", views.ArticleUpdateView.as_view(), name="modifier"),
```
Les deux utilisent le même template par défaut : article_form.html. Après l'enregistrement, elles redirigent vers get_absolute_url() de l'objet, ou vers success_url."""),
            ("texte", "Supprimer : DeleteView et la page de confirmation", """Définition :
DeleteView supprime un objet en deux temps : une requête GET affiche une page de confirmation, puis le formulaire POST de cette page supprime l'objet et redirige vers success_url.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.urls import reverse_lazy
from django.views.generic import DeleteView


class NomDeleteView(DeleteView):
    model = NomDuModele
    success_url = reverse_lazy("nom_de_l_url")      # ← obligatoire : l'objet n'existe plus après
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
class ArticleDeleteView(DeleteView):
    model = Article
    success_url = reverse_lazy("blogapp:liste")
```
📄 Fichier : blogapp/urls.py
```code
path("articles/<int:pk>/supprimer/", views.ArticleDeleteView.as_view(), name="supprimer")
```
Exemple 2 : la page de confirmation
📄 Fichier : blogapp/templates/blogapp/article_confirm_delete.html
```html
{% extends "base.html" %}
{% block contenu %}
  <h1>Supprimer « {{ object.titre }} » ?</h1>
  <form method="post">
    {% csrf_token %}
    <button type="submit">Oui, supprimer</button>
    <a href="{{ object.get_absolute_url }}">Annuler</a>
  </form>
{% endblock %}
```"""),
            ("texte", "La page après l'enregistrement : success_url et reverse_lazy", """Définition :
success_url est l'adresse où la vue redirige après un enregistrement ou une suppression réussis. Dans un attribut de classe, on utilise reverse_lazy, et non reverse : les URL ne sont pas encore chargées au moment où Python lit la classe.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.urls import reverse_lazy

success_url = reverse_lazy("blogapp:liste")       # ← dans un attribut de classe
```
Exemple 1 : vers la liste
📄 Fichier : blogapp/views.py
```code
class CategorieCreateView(CreateView):
    model = Categorie
    fields = ["nom"]
    success_url = reverse_lazy("blogapp:categories")
```
Exemple 2 : vers l'objet qui vient d'être enregistré (une méthode, donc reverse suffit)
📄 Fichier : blogapp/views.py
```code
from django.urls import reverse


class ArticleUpdateView(UpdateView):
    model = Article
    fields = ["titre", "contenu"]

    def get_success_url(self):
        return reverse("blogapp:detail", args=[self.object.pk])
```
Sans success_url, CreateView et UpdateView utilisent get_absolute_url() du modèle."""),
            ("texte", "Les noms de templates par défaut", """Définition :
Sans template_name, chaque vue générique cherche un template dont le nom est construit à partir du modèle : nom de l'application / nom du modèle en minuscules, puis un suffixe. Les objets arrivent aussi sous des noms par défaut.

Syntaxe :
```tableau
Vue           Template cherché                        Variable dans le template
ListView      blogapp/article_list.html               article_list (et object_list)
DetailView    blogapp/article_detail.html             article (et object)
CreateView    blogapp/article_form.html               form
UpdateView    blogapp/article_form.html               form et article
DeleteView    blogapp/article_confirm_delete.html     article (et object)
```
Exemple 1 : où ranger ces templates
```tableau
blogapp/
  templates/
    blogapp/
      article_list.html
      article_detail.html
      article_form.html
      article_confirm_delete.html
```
Exemple 2 : choisir d'autres noms
📄 Fichier : blogapp/views.py
```code
class ArticleListView(ListView):
    model = Article
    template_name = "blogapp/liste.html"        # ← un autre template
    context_object_name = "articles"            # ← un autre nom de variable
```"""),
            ("texte", "Exemple complet : le CRUD des articles", """Définition :
CRUD veut dire Create, Read, Update, Delete : créer, lire, modifier, supprimer. Voici les cinq pages d'un blog, avec les vues génériques, du modèle aux URL.

Syntaxe :
📄 Fichier : blogapp/models.py
```code
from django.db import models
from django.urls import reverse


class Article(models.Model):
    titre = models.CharField(max_length=200)
    contenu = models.TextField()
    date_pub = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_pub"]

    def __str__(self):
        return self.titre

    def get_absolute_url(self):
        return reverse("blogapp:detail", args=[self.pk])
```
Exemple 1 : les vues
📄 Fichier : blogapp/views.py
```code
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .models import Article


class ArticleListView(ListView):
    model = Article
    paginate_by = 10


class ArticleDetailView(DetailView):
    model = Article


class ArticleCreateView(CreateView):
    model = Article
    fields = ["titre", "contenu"]


class ArticleUpdateView(UpdateView):
    model = Article
    fields = ["titre", "contenu"]


class ArticleDeleteView(DeleteView):
    model = Article
    success_url = reverse_lazy("blogapp:liste")
```
Exemple 2 : les URL
📄 Fichier : blogapp/urls.py
```code
from django.urls import path

from . import views

app_name = "blogapp"

urlpatterns = [
    path("", views.ArticleListView.as_view(), name="liste"),
    path("articles/<int:pk>/", views.ArticleDetailView.as_view(), name="detail"),
    path("articles/nouveau/", views.ArticleCreateView.as_view(), name="creer"),
    path("articles/<int:pk>/modifier/", views.ArticleUpdateView.as_view(), name="modifier"),
    path("articles/<int:pk>/supprimer/", views.ArticleDeleteView.as_view(), name="supprimer"),
]
```
Il reste les quatre templates de la leçon précédente. Les protections (seul l'auteur peut modifier) sont vues dans le chapitre « Astuces et bonnes pratiques »."""),
            ("texte", "Les exercices sur les vues basées sur les classes", """Exo1
Réécris la page « À propos » avec TemplateView, et ajoute la date du jour au contexte avec get_context_data.

Exo2
Crée ArticleListView avec context_object_name = "articles", ordering et paginate_by = 5.

Exo3
Crée ArticleDetailView, d'abord avec <int:pk>, puis avec <slug:slug>.

Exo4
Limite ArticleDetailView aux articles publiés avec get_queryset.

Exo5
Crée ArticleCreateView, ArticleUpdateView et ArticleDeleteView, avec leurs URL et leurs templates par défaut.

Exo6
Dans ArticleUpdateView, redirige vers la page de l'article avec get_success_url."""),
        ],
    },
    {
        "titre": "Django 8 · L'ORM : relations et QuerySet",
        "lecons": [
            ("texte", "Qu'est-ce qu'un QuerySet ?", """Définition :
L'ORM (Object-Relational Mapping) est la partie de Django qui traduit le Python en SQL. Un QuerySet est une requête vers la base de données : Article.objects.all() ou Article.objects.filter(…). Il n'est exécuté qu'au moment où l'on en a besoin (dans une boucle, avec list(), len(), un affichage…), et on peut enchaîner les méthodes.

Syntaxe :
📄 Où : dans une vue (blogapp/views.py) ou dans le shell (python manage.py shell)
```syntaxe
Modele.objects.methode1(...).methode2(...)
```
Exemple 1 : enchaîner les méthodes
```code
articles = Article.objects.filter(est_pub=True).exclude(titre="").order_by("-date_pub")
```
Exemple 2 : voir le SQL écrit par Django
```code
print(Article.objects.filter(est_pub=True).query)
```
```tableau
SELECT … FROM "blogapp_article" WHERE "blogapp_article"."est_pub"
```"""),
            ("texte", "Filtrer : filter et exclude", """Définition :
filter garde les objets qui respectent toutes les conditions ; exclude retire ceux qui les respectent. Plusieurs conditions séparées par des virgules doivent être vraies en même temps (ET).

Syntaxe :
```syntaxe
Modele.objects.filter(champ=valeur, autre_champ=valeur)
Modele.objects.exclude(champ=valeur)
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
publies = Article.objects.filter(est_pub=True)
brouillons = Article.objects.exclude(est_pub=True)
```
Exemple 2 : deux conditions (ET)
```code
Article.objects.filter(est_pub=True, categorie__nom="Django")
```"""),
            ("texte", "Les recherches : __icontains, __gt, __in…", """Définition :
Après le nom d'un champ, deux tirets bas et un mot-clé (un « lookup ») précisent la comparaison : contient, plus grand que, dans une liste, commence par, année…

Syntaxe :
```syntaxe
Modele.objects.filter(champ__lookup=valeur)
```
```tableau
Lookup           Signification                   Exemple
exact            égal (par défaut)               titre__exact="Bonjour"
icontains        contient (sans tenir compte des majuscules)   titre__icontains="django"
startswith       commence par                    titre__startswith="Les"
gt, gte          plus grand, plus grand ou égal  nbre_vues__gt=100
lt, lte          plus petit, plus petit ou égal  nbre_vues__lte=10
in               dans une liste                  pk__in=[1, 2, 3]
isnull           est vide                        categorie__isnull=True
year, month      l'année, le mois d'une date     date_pub__year=2026
range            entre deux valeurs              nbre_vues__range=(10, 100)
```
Exemple 1 :
```code
Article.objects.filter(titre__icontains="django")
Article.objects.filter(nbre_vues__gte=100)
```
Exemple 2 :
```code
Article.objects.filter(date_pub__year=2026, date_pub__month=3)
Article.objects.filter(pk__in=[1, 4, 7])
```"""),
            ("texte", "Trier et choisir : order_by, first, last, [:n]", """Définition :
order_by trie les résultats (le signe moins pour l'ordre décroissant). first et last renvoient le premier ou le dernier objet (ou None). Les crochets [:n] limitent le nombre de résultats.

Syntaxe :
```syntaxe
Modele.objects.order_by("champ", "-autre_champ")
Modele.objects.first()
Modele.objects.order_by(...)[:n]
```
Exemple 1 :
```code
Article.objects.order_by("-date_pub")               # ← du plus récent au plus ancien
Article.objects.order_by("categorie", "titre")       # ← par catégorie, puis par titre
```
Exemple 2 : les trois articles les plus vus
```code
Article.objects.order_by("-nbre_vues")[:3]
Article.objects.order_by("date_pub").first()        # ← le plus ancien
```"""),
            ("texte", "Compter et vérifier : count et exists", """Définition :
count() renvoie le nombre d'objets ; exists() renvoie True s'il y en a au moins un. Les deux demandent à la base une seule petite requête, plus rapide que de charger tous les objets.

Syntaxe :
```syntaxe
Modele.objects.filter(...).count()
Modele.objects.filter(...).exists()
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
nombre = Article.objects.filter(est_pub=True).count()
```
Exemple 2 :
```code
if Article.objects.filter(slug="mon-article").exists():
    print("Ce slug est déjà pris.")
```"""),
            ("texte", "Lire seulement certaines colonnes : values et values_list", """Définition :
values renvoie des dictionnaires et values_list des tuples, avec seulement les colonnes demandées. C'est plus léger que des objets complets, par exemple pour un export ou une liste déroulante.

Syntaxe :
```syntaxe
Modele.objects.values("champ1", "champ2")
Modele.objects.values_list("champ", flat=True)
```
Exemple 1 :
```code
Article.objects.values("titre", "nbre_vues")
```
```tableau
[{'titre': 'Les vues', 'nbre_vues': 120}, {'titre': 'Les modèles', 'nbre_vues': 80}]
```
Exemple 2 : une simple liste de titres
```code
Article.objects.values_list("titre", flat=True)
```
```tableau
['Les vues', 'Les modèles']
```"""),
            ("texte", "Modifier ou supprimer plusieurs objets : update et delete", """Définition :
update et delete s'appliquent à tous les objets d'un QuerySet en une seule requête, sans les charger un par un.

Syntaxe :
```syntaxe
Modele.objects.filter(...).update(champ=valeur)
Modele.objects.filter(...).delete()
```
Exemple 1 : publier tous les brouillons d'une catégorie
```code
Article.objects.filter(est_pub=False, categorie__nom="Django").update(est_pub=True)
```
Exemple 2 : supprimer les commentaires vides
```code
Commentaire.objects.filter(texte="").delete()
```
Attention : update n'appelle pas la méthode save() du modèle, ni les signaux pre_save et post_save."""),
            ("texte", "Utiliser la valeur d'un champ : F()", """Définition :
F("champ") désigne la valeur d'un champ directement dans la base. On l'utilise pour comparer deux champs d'un même objet, ou pour modifier un champ à partir de sa propre valeur (compteur de vues, stock) sans risque de perdre une modification faite en même temps.

Syntaxe :
```syntaxe
from django.db.models import F

Modele.objects.filter(champ1__gt=F("champ2"))
Modele.objects.filter(...).update(champ=F("champ") + 1)
```
Exemple 1 : augmenter le compteur de vues
📄 Fichier : blogapp/views.py
```code
from django.db.models import F


def detail_article(request, pk):
    Article.objects.filter(pk=pk).update(nbre_vues=F("nbre_vues") + 1)
    article = get_object_or_404(Article, pk=pk)
    return render(request, "blogapp/detail.html", {"article": article})
```
Exemple 2 : comparer deux champs, et retirer du stock
```code
Produit.objects.filter(prix__gt=F("prix_promo"))
Stock.objects.filter(pk=3).update(quantite=F("quantite") - 5)
```"""),
            ("texte", "Combiner les conditions : Q() pour OU et NON", """Définition :
Dans filter, les conditions séparées par des virgules sont reliées par ET. Q() permet d'écrire OU (|), ET (&) et NON (~) entre des conditions.

Syntaxe :
```syntaxe
from django.db.models import Q

Modele.objects.filter(Q(condition1) | Q(condition2))     # OU
Modele.objects.filter(Q(condition1) & Q(condition2))     # ET
Modele.objects.filter(~Q(condition))                     # NON
```
Exemple 1 : une recherche dans le titre OU le contenu
📄 Fichier : blogapp/views.py
```code
from django.db.models import Q


def recherche(request):
    q = request.GET.get("q", "")
    articles = Article.objects.filter(Q(titre__icontains=q) | Q(contenu__icontains=q))
    return render(request, "blogapp/recherche.html", {"articles": articles, "q": q})
```
Exemple 2 : ET et NON
```code
Article.objects.filter(Q(est_pub=True) & Q(nbre_vues__gt=100))
Article.objects.filter(~Q(est_pub=True))           # ← les articles non publiés
```"""),
            ("texte", "Calculer : aggregate (Sum, Avg, Max, Min, Count)", """Définition :
aggregate calcule une seule valeur sur tous les objets du QuerySet : un total, une moyenne, un maximum. Il renvoie un dictionnaire. (annotate, vu au chapitre des relations, calcule une valeur pour chaque objet.)

Syntaxe :
```syntaxe
from django.db.models import Avg, Count, Max, Min, Sum

Modele.objects.aggregate(nom=Fonction("champ"))
```
Exemple 1 :
```code
from django.db.models import Avg, Max, Sum

Article.objects.aggregate(total=Sum("nbre_vues"), moyenne=Avg("nbre_vues"), record=Max("nbre_vues"))
```
```tableau
{'total': 650, 'moyenne': 162.5, 'record': 450}
```
Exemple 2 : dans une vue de statistiques
📄 Fichier : blogapp/views.py
```code
def statistiques(request):
    stats = Article.objects.filter(est_pub=True).aggregate(total=Count("id"), vues=Sum("nbre_vues"))
    return render(request, "blogapp/stats.html", {"stats": stats})
```
📄 Fichier : blogapp/templates/blogapp/stats.html
```html
<p>{{ stats.total }} articles, {{ stats.vues }} vues au total.</p>
```"""),
            ("texte", "Tableau récapitulatif : les méthodes du QuerySet", """Tableau des principales méthodes QuerySet en Django
""" + tableau(
                ("Méthode", "Description", "Exemple"),
                ("all()", "Retourne tous les objets du modèle", "Article.objects.all()"),
                ("filter()", "Filtre les résultats selon des conditions", "Article.objects.filter(est_pub=True)"),
                ("exclude()", "Opposé de filter, exclut des résultats", "Article.objects.exclude(auteur=None)"),
                ("get()", "Retourne un seul objet (erreur si 0 ou plusieurs)", "Article.objects.get(id=1)"),
                ("order_by()", "Trie les résultats", "Article.objects.order_by(\"-dat_pub\")"),
                ("first()", "Premier élément du QuerySet ou None", "Article.objects.first()"),
                ("last()", "Dernier élément", "Article.objects.last()"),
                ("count()", "Retourne le nombre d'objets", "Article.objects.count()"),
                ("exists()", "Vérifie si au moins 1 objet existe", "Article.objects.filter(est_pub=True).exists()"),
                ("values()", "Retourne des dictionnaires (colonnes seulement)", "Article.objects.values(\"titre\", \"auteur\")"),
                ("values_list()", "Retourne des tuples (plus léger que values)", "Article.objects.values_list(\"titre\", flat=True)"),
                ("create()", "Crée et sauvegarde un objet", "Article.objects.create(titre=\"Test\")"),
                ("update()", "Modifie plusieurs objets en une requête", "Article.objects.update(est_pub=True)"),
                ("delete()", "Supprime plusieurs objets", "Article.objects.filter(est_pub=False).delete()"),
                ("distinct()", "Évite les doublons", "Article.objects.distinct()"),
                ("reverse()", "Inverse l'ordre actuel", "Article.objects.order_by(\"id\").reverse()"),
                ("annotate()", "Ajoute des champs calculés", "Article.objects.annotate(...)"),
                ("aggregate()", "Calcule (sum, avg, max…)", "Article.objects.aggregate(Count(\"id\"))"),
            ) + """

Méthodes spécifiques au QuerySet (moins connues mais puissantes)
""" + tableau(
                ("Méthode", "Description", "Exemple"),
                ("earliest()", "Renvoie l'objet le plus ancien selon un champ", "Article.objects.earliest(\"dat_pub\")"),
                ("latest()", "Renvoie l'objet le plus récent", "Article.objects.latest(\"dat_pub\")"),
                ("bulk_create()", "Crée plusieurs objets d'un coup", "Article.objects.bulk_create([...])"),
                ("bulk_update()", "Met à jour plusieurs objets d'un coup", "Article.objects.bulk_update(objets, [\"champ\"])"),
                ("in_bulk()", "Récupère plusieurs objets par IDs", "Article.objects.in_bulk([1, 2, 3])"),
                ("none()", "Retourne un QuerySet vide", "Article.objects.none()"),
                ("union()", "Combine deux QuerySets", "qs1.union(qs2)"),
                ("intersection()", "Intersection de QuerySets", "qs1.intersection(qs2)"),
                ("difference()", "Différence entre QuerySets", "qs1.difference(qs2)"),
            )),
            ("texte", "Les signaux : réagir à un événement", """Définition :
Un signal exécute automatiquement une fonction quand un événement se produit : un objet est enregistré, supprimé, un utilisateur se connecte… L'émetteur (sender) déclenche l'événement ; le récepteur (receiver) est la fonction qui réagit.

Syntaxe :
📄 Fichier : blogapp/signals.py (à créer)
```code
from django.db.models.signals import post_save
from django.dispatch import receiver


@receiver(post_save, sender=NomDuModele)                     # ← quel signal, quel modèle
def nom_de_la_fonction(sender, instance, created, **kwargs):
    ...
```
• instance : l'objet concerné ; created : True si l'objet vient d'être créé (post_save) ; **kwargs : obligatoire.
```tableau
Signal                       Envoyé quand
pre_save / post_save         juste avant / juste après l'enregistrement d'un objet
pre_delete / post_delete     juste avant / juste après la suppression
m2m_changed                  une relation ManyToMany change
user_logged_in / out         un utilisateur se connecte / se déconnecte
user_login_failed            une connexion échoue
```
Exemple 1 : créer le profil de chaque nouvel utilisateur
📄 Fichier : blogapp/signals.py
```code
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Profil


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def creer_profil(sender, instance, created, **kwargs):
    if created:
        Profil.objects.create(utilisateur=instance)
```
Exemple 2 : réagir à la connexion
📄 Fichier : blogapp/signals.py
```code
from django.contrib.auth.signals import user_logged_in


@receiver(user_logged_in)
def apres_connexion(sender, request, user, **kwargs):
    print(f"{user.username} vient de se connecter")
```"""),
            ("texte", "Charger les signaux : la méthode ready() de apps.py", """Définition :
Le fichier signals.py n'est lu par Django que si on l'importe au démarrage de l'application. On le fait dans la méthode ready() de la configuration de l'application, dans apps.py.

Syntaxe :
📄 Fichier : blogapp/apps.py
```code
from django.apps import AppConfig


class BlogappConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "blogapp"

    def ready(self):
        from . import signals     # ← charge les récepteurs au démarrage
```
Exemple 1 : remplir le slug juste avant l'enregistrement (pre_save)
📄 Fichier : blogapp/signals.py
```code
from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.utils.text import slugify

from .models import Article


@receiver(pre_save, sender=Article)
def remplir_slug(sender, instance, **kwargs):
    if not instance.slug:
        instance.slug = slugify(instance.titre)
```
Exemple 2 : ce qu'il faut savoir
• update() et bulk_create() n'appellent pas save() : pre_save et post_save ne sont pas envoyés ;
• le récepteur s'exécute pendant la requête : gardez son code court ;
• si la logique ne concerne qu'un modèle, une méthode save() dans le modèle est souvent plus simple."""),
            ("texte", "Les exercices sur l'ORM", """Exo1
Dans le shell, affiche les articles publiés, puis ceux qui ne le sont pas, avec filter et exclude.

Exo2
Cherche les articles dont le titre contient « django », puis ceux de plus de 100 vues (__icontains, __gt).

Exo3
Affiche les trois articles les plus vus, et le nombre d'articles publiés (order_by, [:3], count).

Exo4
Augmente le compteur de vues d'un article avec F(), dans la vue detail_article.

Exo5
Écris une recherche qui cherche dans le titre OU le contenu, avec Q().

Exo6
Calcule le total et la moyenne des vues avec aggregate, puis crée un signal qui remplit le slug avant l'enregistrement."""),
        ],
    },
    {
        "titre": "Django 9 · Les bases de l'authentification et l'inscription (vues fonctions et vues classes)",
        "lecons": [
            ("texte", "Le système d'authentification de Django", """Définition :
L'authentification, c'est savoir qui est l'utilisateur : l'inscrire, le connecter, le déconnecter, protéger certaines pages. Django fournit tout cela dans l'application django.contrib.auth, déjà installée par startproject.

Syntaxe :
📄 Fichier : monsite/settings.py (déjà présent depuis startproject)
```code
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",              # ← l'authentification : utilisateurs, mots de passe, permissions
    "django.contrib.contenttypes",
    "django.contrib.sessions",          # ← les sessions : garder l'utilisateur connecté d'une page à l'autre
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "blogapp",
]

MIDDLEWARE = [
    # ...
    "django.contrib.sessions.middleware.SessionMiddleware",
    # ...
    "django.contrib.auth.middleware.AuthenticationMiddleware",   # ← remplit request.user
    # ...
]
```
Exemple 1 : la table des utilisateurs est créée par migrate
```bash
python manage.py migrate
```
```tableau
Applying auth.0001_initial... OK      ← crée la table auth_user dans la base de données
```
Exemple 2 : ce que l'on apprend dans cette partie, en trois niveaux
```tableau
Niveau                                  Ce que l'on écrit
1. vue fonction                         def inscription(request): … tout à la main
2. vue classe écrite soi-même           class InscriptionView(View): get() et post()
3. vue générique de Django              LoginView, LogoutView… : des vues classes déjà écrites
```
```tableau
Chapitre                                Actions
ce chapitre                             s'inscrire (4 façons), en vue fonction puis en vue classe
chapitre suivant                        se connecter, se déconnecter, protéger une page, changer le mot de passe,
                                        en vue fonction puis en vue classe
chapitre d'après                        les mêmes actions avec les vues génériques de Django
```"""),
            ("texte", "Le modèle User et la table auth_user", """Définition :
Django range chaque utilisateur dans la base de données, dans la table auth_user, grâce au modèle User. Le mot de passe n'est jamais enregistré en clair : Django enregistre seulement une empreinte chiffrée (un « hash »), impossible à relire.

Syntaxe :
📄 Où : le modèle est fourni par Django, on l'importe
```code
from django.contrib.auth.models import User              # ← le modèle des utilisateurs
from django.contrib.auth import get_user_model           # ← la façon recommandée de l'obtenir
User = get_user_model()
```
```tableau
Champ de User     Contient
username          le nom d'utilisateur (obligatoire, unique)
password          le mot de passe chiffré (jamais en clair)
email             l'adresse courriel
first_name        le prénom
last_name         le nom
is_active         le compte est-il actif ?
is_staff          peut-il entrer dans /admin/ ?
is_superuser      a-t-il tous les droits ?
date_joined       la date d'inscription
last_login        la date de dernière connexion
```
Exemple 1 : ce que contient la base de données
```tableau
auth_user
id   username   email               password
1    awa        awa@exemple.com     pbkdf2_sha256$870000$Xy3…$kLm9…   ← chiffré
```
Exemple 2 : lire les utilisateurs dans le shell
```code
from django.contrib.auth import get_user_model

User = get_user_model()
User.objects.count()
User.objects.get(username="awa").email
```"""),
            ("texte", "Créer un utilisateur en Python : create_user et set_password", """Définition :
Pour créer un utilisateur, on utilise toujours User.objects.create_user : il chiffre le mot de passe avant de l'enregistrer. On ne donne jamais le mot de passe directement au champ password. set_password change le mot de passe d'un utilisateur existant, et check_password le vérifie.

Syntaxe :
```syntaxe
User.objects.create_user(username="nom", email="email", password="mot_de_passe")
utilisateur.set_password("nouveau_mot_de_passe")
utilisateur.save()
utilisateur.check_password("mot_de_passe")      # True ou False
```
Exemple 1 : dans le shell
```code
from django.contrib.auth import get_user_model

User = get_user_model()
awa = User.objects.create_user(username="awa", email="awa@exemple.com", password="Dakar-2026!")
awa.check_password("Dakar-2026!")      # ← True
awa.check_password("mauvais")          # ← False
```
Exemple 2 : l'erreur à ne jamais faire
```code
User.objects.create(username="awa", password="Dakar-2026!")    # ← le mot de passe est enregistré EN CLAIR
```
Avec create, la connexion ne fonctionnera jamais, et le mot de passe est lisible par quiconque voit la base de données. Utilisez toujours create_user (ou set_password)."""),
            ("texte", "L'inscription : d'où viennent les informations ?", """Définition :
Pour inscrire un utilisateur, ses informations (nom, email, mot de passe) peuvent venir de quatre sources. Le parcours est toujours le même : afficher un formulaire, récupérer les informations dans la vue, les vérifier, puis les enregistrer dans la base de données (table auth_user).

Syntaxe :
```tableau
Étape            Ce qui se passe
1. le formulaire     l'utilisateur tape ses informations dans le navigateur
2. la récupération   la vue lit les informations envoyées
3. la vérification   nom déjà pris ? mots de passe identiques ? mot de passe solide ?
4. l'enregistrement  un nouvel utilisateur est créé dans la table auth_user
```
Exemple 1 : les quatre sources, une leçon pour chacune
```tableau
Source des informations         Récupération dans la vue    Vérification            Enregistrement
1. page HTML écrite à la main   request.POST.get(...)       écrite à la main        create_user(...)
2. notre fichier forms.py       form.cleaned_data[...]      clean() du formulaire   create_user(...)
3. UserCreationForm (Django)    form.cleaned_data           faite par Django        form.save()
4. ModelForm sur le modèle User form.cleaned_data           Django + la nôtre       set_password + save()
```
Exemple 2 : les fichiers concernés
```tableau
blogapp/templates/registration/inscription.html    le formulaire (étape 1)
blogapp/forms.py                                    les sources 2 et 4
blogapp/views.py                                    les étapes 2, 3 et 4
blogapp/urls.py                                     l'adresse /inscription/
```"""),
            ("texte", "Inscription avec une page HTML (1/4) : le formulaire HTML", """Définition :
📥 Les informations viennent de : la page HTML.
Dans cette première façon, le formulaire est écrit à la main, en HTML, dans un template. Chaque champ a un attribut name : c'est ce nom que la vue utilisera pour lire la valeur.

Syntaxe :
📄 Fichier : blogapp/templates/registration/inscription.html
```html
<form method="post">
  {% csrf_token %}
  <input type="text" name="username">          <!-- ← name : le nom lu par la vue -->
  <input type="password" name="password1">
  <input type="password" name="password2">
  <button type="submit">S'inscrire</button>
</form>
```
Exemple 1 : le formulaire complet
📄 Fichier : blogapp/templates/registration/inscription.html
```html
{% extends "base.html" %}
{% block contenu %}
  <h1>Créer un compte</h1>
  {% for erreur in erreurs %}<p class="erreur">{{ erreur }}</p>{% endfor %}
  <form method="post">
    {% csrf_token %}
    <label for="username">Nom d'utilisateur</label>
    <input type="text" id="username" name="username" value="{{ username|default:'' }}" required>

    <label for="email">Email</label>
    <input type="email" id="email" name="email" value="{{ email|default:'' }}">

    <label for="password1">Mot de passe</label>
    <input type="password" id="password1" name="password1" required>

    <label for="password2">Confirmez le mot de passe</label>
    <input type="password" id="password2" name="password2" required>

    <button type="submit">S'inscrire</button>
  </form>
{% endblock %}
```
Exemple 2 : l'URL
📄 Fichier : blogapp/urls.py
```code
path("inscription/", views.inscription, name="inscription")
```
On ne remet jamais le mot de passe dans value="…" : seuls le nom et l'email sont réaffichés en cas d'erreur."""),
            ("texte", "Inscription avec une page HTML (2/4) : récupérer les informations", """Définition :
📥 Les informations viennent de : la page HTML → lues dans la vue avec request.POST.
Quand l'utilisateur clique sur « S'inscrire », le navigateur envoie une requête POST. La vue lit chaque champ avec request.POST.get("name_du_champ").

Syntaxe :
📄 Fichier : blogapp/views.py
```code
def inscription(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()   # ← le champ name="username"
        password1 = request.POST.get("password1", "")
        ...
    return render(request, "registration/inscription.html")
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.shortcuts import render


def inscription(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip().lower()
        password1 = request.POST.get("password1", "")
        password2 = request.POST.get("password2", "")
        # étape suivante : vérifier ces informations
    return render(request, "registration/inscription.html")
```
Exemple 2 : ce que contient request.POST
```tableau
{'csrfmiddlewaretoken': '…', 'username': 'awa', 'email': 'awa@exemple.com',
 'password1': 'Dakar-2026!', 'password2': 'Dakar-2026!'}
```
strip() retire les espaces tapés par erreur autour du nom ; on ne l'applique pas au mot de passe."""),
            ("texte", "Inscription avec une page HTML (3/4) : vérifier les informations", """Définition :
Avant d'enregistrer, la vue vérifie tout elle-même : le nom n'est pas vide et pas déjà pris (une recherche dans la table auth_user), les deux mots de passe sont identiques, et le mot de passe est assez solide. validate_password applique les règles de solidité de Django (longueur, mot de passe trop courant, que des chiffres…).

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

User = get_user_model()
```
```syntaxe
erreurs = []
if User.objects.filter(username=username).exists():      # ← vérification dans la base de données
    erreurs.append("Ce nom d'utilisateur est déjà pris.")
try:
    validate_password(password1)                          # ← règles de solidité de Django
except ValidationError as e:
    erreurs.extend(e.messages)
```
Exemple 1 : toutes les vérifications
📄 Fichier : blogapp/views.py
```code
def verifier_inscription(username, password1, password2):
    erreurs = []
    if not username:
        erreurs.append("Le nom d'utilisateur est obligatoire.")
    elif User.objects.filter(username__iexact=username).exists():
        erreurs.append("Ce nom d'utilisateur est déjà pris.")
    if password1 != password2:
        erreurs.append("Les deux mots de passe ne correspondent pas.")
    try:
        validate_password(password1)
    except ValidationError as e:
        erreurs.extend(e.messages)
    return erreurs
```
Exemple 2 : les règles de solidité, réglées dans settings.py
📄 Fichier : monsite/settings.py (déjà présent depuis startproject)
```code
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},   # ← pas trop proche du nom
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},            # ← 8 caractères au moins
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},           # ← pas un mot de passe courant
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},          # ← pas seulement des chiffres
]
```"""),
            ("texte", "Inscription avec une page HTML (4/4) : enregistrer dans la base de données", """Définition :
📥 Les informations viennent de : la page HTML → enregistrées dans : la base de données (table auth_user).
Si tout est correct, la vue crée l'utilisateur avec create_user, qui chiffre le mot de passe, puis redirige vers la page de connexion. Sinon, elle réaffiche le formulaire avec les erreurs.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
User.objects.create_user(username=username, email=email, password=password1)
return redirect("login")
```
Exemple 1 : la vue complète
📄 Fichier : blogapp/views.py
```code
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.shortcuts import redirect, render

User = get_user_model()


def inscription(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip().lower()
        password1 = request.POST.get("password1", "")
        password2 = request.POST.get("password2", "")
        erreurs = verifier_inscription(username, password1, password2)
        if not erreurs:
            User.objects.create_user(username=username, email=email, password=password1)   # ← enregistrement
            messages.success(request, "Compte créé ! Vous pouvez vous connecter.")
            return redirect("login")
        return render(request, "registration/inscription.html",
                      {"erreurs": erreurs, "username": username, "email": email})
    return render(request, "registration/inscription.html")
```
Exemple 2 : vérifier l'enregistrement dans le shell
```code
User.objects.get(username="awa").password      # ← 'pbkdf2_sha256$…' : le mot de passe est bien chiffré
```
Cette façon montre tout ce qui se passe, mais demande beaucoup de code. Les façons suivantes font le même travail avec moins de lignes."""),
            ("texte", "Inscription avec une page HTML, en vue classe : View", """Définition :
📥 Les informations viennent de : la page HTML (request.POST) → enregistrées dans : la base de données.
La même inscription peut s'écrire avec une vue classe qui hérite de View. Le code est le même ; il est seulement rangé dans deux méthodes : get() affiche le formulaire, post() récupère, vérifie et enregistre. Le template ne change pas.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.views import View


class InscriptionView(View):
    def get(self, request):          # ← afficher le formulaire (requête GET)
        ...
    def post(self, request):         # ← récupérer, vérifier, enregistrer (requête POST)
        ...
```
📄 Fichier : blogapp/urls.py
```code
path("inscription/", views.InscriptionView.as_view(), name="inscription")
```
Exemple 1 : la vue complète
📄 Fichier : blogapp/views.py
```code
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.shortcuts import redirect, render
from django.views import View

User = get_user_model()


class InscriptionView(View):
    template_name = "registration/inscription.html"

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        username = request.POST.get("username", "").strip()                 # ← récupération
        email = request.POST.get("email", "").strip().lower()
        password1 = request.POST.get("password1", "")
        password2 = request.POST.get("password2", "")
        erreurs = verifier_inscription(username, password1, password2)     # ← vérification
        if erreurs:
            return render(request, self.template_name,
                          {"erreurs": erreurs, "username": username, "email": email})
        User.objects.create_user(username=username, email=email, password=password1)   # ← enregistrement
        messages.success(request, "Compte créé ! Vous pouvez vous connecter.")
        return redirect("login")
```
Exemple 2 : vue fonction et vue classe côte à côte
```tableau
Vue fonction                              Vue classe (View)
def inscription(request):                 class InscriptionView(View):
    if request.method == "POST":              def post(self, request):
        … traiter …                               … traiter …
    return render(… formulaire …)             def get(self, request):
                                                  return render(… formulaire …)
path(…, views.inscription)                path(…, views.InscriptionView.as_view())
```"""),
            ("texte", "Inscription avec forms.py (notre formulaire)", """Définition :
📥 Les informations viennent de : notre fichier forms.py → enregistrées dans : la base de données.
On écrit un formulaire forms.Form pour l'inscription. Le formulaire affiche les champs, vérifie les règles (avec clean_username et clean), et la vue n'a plus qu'à enregistrer avec create_user.

Syntaxe :
📄 Fichier : blogapp/forms.py
```syntaxe
class InscriptionForm(forms.Form):
    username = forms.CharField(...)
    password1 = forms.CharField(widget=forms.PasswordInput)
    def clean_username(self): ...      # ← nom déjà pris ?
    def clean(self): ...               # ← mots de passe identiques et solides ?
```
Exemple 1 : le formulaire
📄 Fichier : blogapp/forms.py
```code
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

User = get_user_model()


class InscriptionForm(forms.Form):
    username = forms.CharField(max_length=150, label="Nom d'utilisateur")
    email = forms.EmailField(required=False)
    password1 = forms.CharField(widget=forms.PasswordInput, label="Mot de passe")
    password2 = forms.CharField(widget=forms.PasswordInput, label="Confirmation")

    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username__iexact=username).exists():      # ← vérifié dans la base
            raise forms.ValidationError("Ce nom d'utilisateur est déjà pris.")
        return username

    def clean(self):
        donnees = super().clean()
        if donnees.get("password1") != donnees.get("password2"):
            self.add_error("password2", "Les deux mots de passe ne correspondent pas.")
        elif donnees.get("password1"):
            try:
                validate_password(donnees["password1"])
            except forms.ValidationError as e:
                self.add_error("password1", e)
        return donnees
```
Exemple 2 : la vue et le template
📄 Fichier : blogapp/views.py
```code
from .forms import InscriptionForm


def inscription(request):
    form = InscriptionForm(request.POST or None)
    if form.is_valid():
        User.objects.create_user(
            username=form.cleaned_data["username"],          # ← récupération dans cleaned_data
            email=form.cleaned_data["email"],
            password=form.cleaned_data["password1"],
        )
        return redirect("login")
    return render(request, "registration/inscription.html", {"form": form})
```
📄 Fichier : blogapp/templates/registration/inscription.html
```html
<form method="post">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit">S'inscrire</button>
</form>
```"""),
            ("texte", "Inscription avec forms.py, en vue classe", """Définition :
📥 Les informations viennent de : notre fichier forms.py → enregistrées dans : la base de données.
Avec une vue classe, le formulaire est créé vide dans get(), et rempli avec request.POST dans post(). Si le formulaire est valide, on enregistre avec create_user ; sinon, on le réaffiche avec ses erreurs.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
class InscriptionView(View):
    def get(self, request):
        form = InscriptionForm()                 # ← formulaire vide
    def post(self, request):
        form = InscriptionForm(request.POST)     # ← formulaire rempli
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.views import View

from .forms import InscriptionForm


class InscriptionView(View):
    template_name = "registration/inscription.html"

    def get(self, request):
        return render(request, self.template_name, {"form": InscriptionForm()})

    def post(self, request):
        form = InscriptionForm(request.POST)
        if form.is_valid():
            User.objects.create_user(
                username=form.cleaned_data["username"],
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password1"],
            )
            return redirect("login")
        return render(request, self.template_name, {"form": form})       # ← avec les erreurs
```
Exemple 2 : le template ne change pas
📄 Fichier : blogapp/templates/registration/inscription.html
```html
<form method="post">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit">S'inscrire</button>
</form>
```"""),
            ("texte", "UserCreationForm : le formulaire d'inscription de Django", """Définition :
📥 Les informations viennent de : UserCreationForm, un formulaire fourni par Django.
UserCreationForm est un ModelForm sur le modèle User, déjà écrit par Django. Il contient trois champs (username, password1, password2) et fait toutes les vérifications : nom déjà pris, mots de passe identiques, règles de solidité. Sa méthode save() crée l'utilisateur avec le mot de passe chiffré.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth.forms import UserCreationForm      # ← le formulaire fourni par Django
```
```tableau
Champ          Rôle                                   Vérifié par Django
username       le nom d'utilisateur                   obligatoire, unique, caractères autorisés
password1      le mot de passe                        AUTH_PASSWORD_VALIDATORS
password2      la confirmation                        identique à password1
```
```tableau
Méthode        Rôle
is_valid()     lance toutes les vérifications
save()         crée l'utilisateur dans auth_user (mot de passe chiffré) et le renvoie
```
Exemple 1 : l'essayer dans le shell
```code
from django.contrib.auth.forms import UserCreationForm

form = UserCreationForm({"username": "moussa", "password1": "Thies-2026!", "password2": "Thies-2026!"})
form.is_valid()          # ← True
utilisateur = form.save()  # ← l'utilisateur est créé dans la base de données
```
Exemple 2 : les erreurs qu'il trouve tout seul
```code
form = UserCreationForm({"username": "moussa", "password1": "123", "password2": "456"})
form.is_valid()          # ← False
form.errors
```
```tableau
username : Un utilisateur avec ce nom existe déjà.
password2 : Les deux mots de passe ne correspondent pas.
```"""),
            ("texte", "Inscription avec UserCreationForm dans une vue fonction", """Définition :
📥 Les informations viennent de : UserCreationForm → enregistrées dans : la base de données, par form.save().
Avec UserCreationForm, la vue d'inscription tient en quelques lignes : il n'y a plus de vérification ni de create_user à écrire.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
form = UserCreationForm(request.POST or None)
if form.is_valid():
    form.save()
```
Exemple 1 : la vue
📄 Fichier : blogapp/views.py
```code
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render


def inscription(request):
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        form.save()                                         # ← enregistrement dans auth_user
        messages.success(request, "Compte créé ! Vous pouvez vous connecter.")
        return redirect("login")
    return render(request, "registration/inscription.html", {"form": form})
```
Exemple 2 : le template
📄 Fichier : blogapp/templates/registration/inscription.html
```html
{% extends "base.html" %}
{% block contenu %}
  <h1>Créer un compte</h1>
  <form method="post">
    {% csrf_token %}
    {{ form.as_p }}                 <!-- ← username, password1, password2, avec leurs aides et erreurs -->
    <button type="submit">S'inscrire</button>
  </form>
{% endblock %}
```"""),
            ("texte", "Ajouter des champs à UserCreationForm : email, prénom, nom", """Définition :
UserCreationForm ne demande pas l'email. Pour ajouter des champs du modèle User, on crée notre propre formulaire qui hérite de UserCreationForm, et on complète la liste fields de sa classe Meta.

Syntaxe :
📄 Fichier : blogapp/forms.py
```code
from django.contrib.auth.forms import UserCreationForm


class InscriptionForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        fields = ("username", "email", "first_name")      # ← les champs du modèle User à demander
```
Exemple 1 : un email obligatoire
📄 Fichier : blogapp/forms.py
```code
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm


class InscriptionForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Adresse email")

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if get_user_model().objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Un compte existe déjà avec cet email.")
        return email
```
Exemple 2 : dans la vue, seul le nom du formulaire change
📄 Fichier : blogapp/views.py
```code
from .forms import InscriptionForm


def inscription(request):
    form = InscriptionForm(request.POST or None)
    if form.is_valid():
        form.save()                # ← enregistre aussi l'email dans auth_user
        return redirect("login")
    return render(request, "registration/inscription.html", {"form": form})
```"""),
            ("texte", "Inscription avec UserCreationForm, en vue classe", """Définition :
📥 Les informations viennent de : UserCreationForm → enregistrées dans : la base de données, par form.save().
Dans une vue classe, UserCreationForm s'utilise comme dans la vue fonction : get() l'affiche vide, post() le valide et appelle form.save().

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
class InscriptionView(View):
    def post(self, request):
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth.forms import UserCreationForm
from django.views import View


class InscriptionView(View):
    template_name = "registration/inscription.html"

    def get(self, request):
        return render(request, self.template_name, {"form": UserCreationForm()})

    def post(self, request):
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()                                    # ← enregistrement dans auth_user
            return redirect("login")
        return render(request, self.template_name, {"form": form})
```
Exemple 2 : avec notre formulaire qui demande l'email
📄 Fichier : blogapp/views.py
```code
from .forms import InscriptionForm          # ← hérite de UserCreationForm


class InscriptionView(View):
    template_name = "registration/inscription.html"
    form_class = InscriptionForm

    def get(self, request):
        return render(request, self.template_name, {"form": self.form_class()})

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")
        return render(request, self.template_name, {"form": form})
```"""),
            ("texte", "Inscription avec un ModelForm sur le modèle User", """Définition :
📥 Les informations viennent de : le modèle User, à travers un ModelForm que nous écrivons → enregistrées dans : la base de données.
Un ModelForm sur User reprend les champs du modèle (username, email, first_name…). Mais il ne sait pas gérer le mot de passe : on ajoute nous-mêmes les deux champs de mot de passe, et on appelle set_password avant de sauvegarder.

Syntaxe :
📄 Fichier : blogapp/forms.py
```syntaxe
class CompteForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["username", "email"]
```
📄 Fichier : blogapp/views.py
```syntaxe
utilisateur = form.save(commit=False)
utilisateur.set_password(form.cleaned_data["password1"])    # ← chiffrer le mot de passe
utilisateur.save()
```
Exemple 1 : le formulaire
📄 Fichier : blogapp/forms.py
```code
from django import forms
from django.contrib.auth import get_user_model


class CompteForm(forms.ModelForm):
    password1 = forms.CharField(widget=forms.PasswordInput, label="Mot de passe")
    password2 = forms.CharField(widget=forms.PasswordInput, label="Confirmation")

    class Meta:
        model = get_user_model()
        fields = ["username", "email", "first_name"]       # ← jamais "password" ni "is_superuser"

    def clean(self):
        donnees = super().clean()
        if donnees.get("password1") != donnees.get("password2"):
            self.add_error("password2", "Les deux mots de passe ne correspondent pas.")
        return donnees
```
Exemple 2 : la vue
📄 Fichier : blogapp/views.py
```code
from .forms import CompteForm


def inscription(request):
    form = CompteForm(request.POST or None)
    if form.is_valid():
        utilisateur = form.save(commit=False)
        utilisateur.set_password(form.cleaned_data["password1"])
        utilisateur.save()
        return redirect("login")
    return render(request, "registration/inscription.html", {"form": form})
```
C'est exactement ce que fait UserCreationForm : préférez-le, sauf si vous avez besoin d'un contrôle total."""),
            ("texte", "Inscription avec un ModelForm sur User, en vue classe", """Définition :
📥 Les informations viennent de : le modèle User, à travers notre ModelForm → enregistrées dans : la base de données.
La vue classe fait le même travail que la vue fonction : dans post(), save(commit=False), puis set_password, puis save().

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
def post(self, request):
    form = CompteForm(request.POST)
    if form.is_valid():
        utilisateur = form.save(commit=False)
        utilisateur.set_password(form.cleaned_data["password1"])
        utilisateur.save()
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.views import View

from .forms import CompteForm


class InscriptionView(View):
    template_name = "registration/inscription.html"

    def get(self, request):
        return render(request, self.template_name, {"form": CompteForm()})

    def post(self, request):
        form = CompteForm(request.POST)
        if form.is_valid():
            utilisateur = form.save(commit=False)
            utilisateur.set_password(form.cleaned_data["password1"])     # ← chiffrer le mot de passe
            utilisateur.save()
            return redirect("login")
        return render(request, self.template_name, {"form": form})
```
Exemple 2 : l'URL
📄 Fichier : blogapp/urls.py
```code
path("inscription/", views.InscriptionView.as_view(), name="inscription")
```"""),
            ("texte", "Connecter l'utilisateur juste après l'inscription", """Définition :
Après l'inscription, on peut connecter l'utilisateur tout de suite, au lieu de l'envoyer vers la page de connexion. La fonction login(request, utilisateur) ouvre sa session.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
from django.contrib.auth import login

utilisateur = form.save()
login(request, utilisateur)
```
Exemple 1 : avec UserCreationForm
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth import login


def inscription(request):
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        utilisateur = form.save()
        login(request, utilisateur)                       # ← l'utilisateur est connecté
        return redirect("blogapp:accueil")
    return render(request, "registration/inscription.html", {"form": form})
```
Exemple 2 : un utilisateur déjà connecté n'a rien à faire sur la page d'inscription
```code
def inscription(request):
    if request.user.is_authenticated:
        return redirect("blogapp:accueil")
    # … la suite de la vue …
```"""),
            ("texte", "Connecter après l'inscription, en vue classe", """Définition :
Dans une vue classe, on connecte l'utilisateur au même endroit : dans post(), juste après l'enregistrement, avec login(request, utilisateur). Pour refuser la page aux utilisateurs déjà connectés, on vérifie request.user.is_authenticated dans dispatch(), la méthode qui s'exécute avant get() et post().

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
def post(self, request):
    ...
    utilisateur = form.save()
    login(request, utilisateur)
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth import login


class InscriptionView(View):
    template_name = "registration/inscription.html"

    def get(self, request):
        return render(request, self.template_name, {"form": UserCreationForm()})

    def post(self, request):
        form = UserCreationForm(request.POST)
        if form.is_valid():
            utilisateur = form.save()
            login(request, utilisateur)                     # ← l'utilisateur est connecté
            return redirect("blogapp:accueil")
        return render(request, self.template_name, {"form": form})
```
Exemple 2 : un utilisateur déjà connecté est redirigé
📄 Fichier : blogapp/views.py
```code
class InscriptionView(View):
    def dispatch(self, request, *args, **kwargs):           # ← s'exécute avant get() et post()
        if request.user.is_authenticated:
            return redirect("blogapp:accueil")
        return super().dispatch(request, *args, **kwargs)
```"""),
            ("texte", "Aller plus loin : un modèle d'utilisateur personnalisé", """Définition :
Pour ajouter des champs aux utilisateurs (un téléphone, une photo, un rôle), il y a deux solutions : un modèle Profil relié par un OneToOneField (vu au chapitre des relations), ou un modèle d'utilisateur personnalisé, qui hérite de AbstractUser. Django conseille de créer ce modèle personnalisé dès le début d'un nouveau projet, avant la toute première migration.

Syntaxe :
📄 Fichier : comptes/models.py (une application dédiée aux comptes)
```code
from django.contrib.auth.models import AbstractUser


class Utilisateur(AbstractUser):
    telephone = models.CharField(max_length=20, blank=True)
```
📄 Fichier : monsite/settings.py
```code
AUTH_USER_MODEL = "comptes.Utilisateur"          # ← Django utilise ce modèle partout à la place de User
```
Exemple 1 : le formulaire d'inscription adapté
📄 Fichier : comptes/forms.py
```code
from django.contrib.auth.forms import UserCreationForm

from .models import Utilisateur


class InscriptionForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Utilisateur
        fields = ("username", "email", "telephone")
```
Exemple 2 : pourquoi get_user_model() et settings.AUTH_USER_MODEL
Dans tout le code, on écrit get_user_model() (dans le Python) et settings.AUTH_USER_MODEL (dans les ForeignKey) au lieu de User : le code fonctionne ainsi avec User comme avec un modèle personnalisé."""),
            ("texte", "Récapitulatif : les quatre façons de s'inscrire", """Définition :
Les quatre façons font le même travail (formulaire, récupération, vérification, enregistrement) : ce qui change, c'est qui écrit chaque étape, vous ou Django.

Syntaxe :
```tableau
Façon                       Formulaire          Récupération             Vérification           Enregistrement
1. page HTML                template à la main  request.POST.get         à la main (if)         create_user
2. forms.py (forms.Form)    notre classe        form.cleaned_data        clean_…() et clean()   create_user
3. UserCreationForm         fourni par Django   form.cleaned_data        faite par Django       form.save()
4. ModelForm sur User       notre classe        form.cleaned_data        Django + la nôtre      set_password + save()
```
Chaque façon s'écrit aussi bien en vue fonction (def inscription(request)) qu'en vue classe (class InscriptionView(View) avec get() et post()) : seule la place du code change.

Exemple 1 : laquelle choisir ?
• pour apprendre et comprendre : la page HTML (1) ;
• dans un vrai projet : UserCreationForm (3), éventuellement avec des champs ajoutés ; puis, au chapitre 11, CreateView.

Exemple 2 : les règles communes à toutes les façons
• toujours {% csrf_token %} dans le formulaire ;
• toujours create_user, set_password ou form.save() : jamais le mot de passe en clair ;
• ne jamais réafficher le mot de passe dans le formulaire en cas d'erreur ;
• rediriger après une inscription réussie."""),
            ("texte", "Les exercices sur les bases de l'authentification et l'inscription", """Exo1
Dans le shell, crée un utilisateur avec create_user, affiche son mot de passe enregistré, puis vérifie-le avec check_password.

Exo2
Écris la page d'inscription en HTML (username, email, password1, password2), la vue qui récupère les informations avec request.POST et les enregistre avec create_user.

Exo3
Ajoute les vérifications à la main : nom déjà pris, mots de passe identiques, validate_password.

Exo4
Réécris l'inscription avec ton propre InscriptionForm dans forms.py.

Exo5
Réécris-la avec UserCreationForm, puis ajoute un champ email obligatoire en héritant de UserCreationForm.

Exo6
Réécris en vue classe (class InscriptionView(View), avec get() et post()) les inscriptions des exercices 2, 4 et 5, puis connecte l'utilisateur juste après son inscription avec login()."""),
        ],
    },
    {
        "titre": "Django 10 · Connexion, déconnexion et mot de passe (vues fonctions et vues classes)",
        "lecons": [
            ("texte", "L'utilisateur connecté : request.user et is_authenticated", """Définition :
Dans chaque vue, request.user est l'utilisateur qui fait la requête. S'il est connecté, c'est un objet User (lu dans la base de données grâce à la session) ; sinon, c'est un utilisateur anonyme. is_authenticated vaut True seulement si l'utilisateur est connecté. Dans les templates, la même information s'appelle user.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
request.user                    # l'utilisateur (ou AnonymousUser)
request.user.is_authenticated   # True ou False
request.user.username
```
📄 Fichier : un template
```html
{% if user.is_authenticated %} … {% endif %}
```
Exemple 1 : dans une vue
📄 Fichier : blogapp/views.py
```code
def accueil(request):
    if request.user.is_authenticated:
        message = f"Bon retour, {request.user.username} !"
    else:
        message = "Bienvenue, visiteur."
    return render(request, "blogapp/accueil.html", {"message": message})
```
Exemple 2 : dans le menu du template de base
📄 Fichier : templates/base.html
```html
{% if user.is_authenticated %}
  <span>Bonjour {{ user.username }}</span>
{% else %}
  <a href="{% url 'login' %}">Connexion</a>
  <a href="{% url 'inscription' %}">Inscription</a>
{% endif %}
```"""),
            ("texte", "Connexion avec une page HTML (1/3) : le formulaire de connexion", """Définition :
📥 Les informations viennent de : la page HTML.
Le formulaire de connexion demande le nom d'utilisateur et le mot de passe. Il est écrit à la main dans un template, avec un attribut name sur chaque champ.

Syntaxe :
📄 Fichier : blogapp/templates/registration/connexion.html
```html
<form method="post">
  {% csrf_token %}
  <input type="text" name="username">
  <input type="password" name="password">
  <button type="submit">Se connecter</button>
</form>
```
Exemple 1 : le template complet
📄 Fichier : blogapp/templates/registration/connexion.html
```html
{% extends "base.html" %}
{% block contenu %}
  <h1>Connexion</h1>
  {% if erreur %}<p class="erreur">{{ erreur }}</p>{% endif %}
  <form method="post">
    {% csrf_token %}
    <label for="username">Nom d'utilisateur</label>
    <input type="text" id="username" name="username" value="{{ username|default:'' }}" required>
    <label for="password">Mot de passe</label>
    <input type="password" id="password" name="password" required>
    <button type="submit">Se connecter</button>
  </form>
  <a href="{% url 'inscription' %}">Pas encore de compte ? Inscrivez-vous</a>
{% endblock %}
```
Exemple 2 : l'URL
📄 Fichier : blogapp/urls.py
```code
path("connexion/", views.connexion, name="login")
```"""),
            ("texte", "Connexion avec une page HTML (2/3) : vérifier avec authenticate()", """Définition :
📥 Les informations viennent de : la page HTML (request.POST) → vérifiées dans : la base de données (table auth_user).
authenticate() cherche l'utilisateur dans la base et compare le mot de passe tapé avec l'empreinte chiffrée enregistrée. Il renvoie l'utilisateur si tout est correct, sinon None. Il ne connecte pas encore l'utilisateur.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth import authenticate

utilisateur = authenticate(request, username=username, password=password)   # ← User ou None
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
username = request.POST.get("username", "").strip()
password = request.POST.get("password", "")
utilisateur = authenticate(request, username=username, password=password)
if utilisateur is None:
    erreur = "Nom d'utilisateur ou mot de passe incorrect."
```
Exemple 2 : les cas où authenticate renvoie None
```tableau
Cas                                       Résultat
le nom n'existe pas dans auth_user        None
le mot de passe ne correspond pas         None
le compte est désactivé (is_active=False) None
tout est correct                          l'objet User
```
Pour la sécurité, le message d'erreur ne dit jamais lequel des deux (nom ou mot de passe) est faux."""),
            ("texte", "Connexion avec une page HTML (3/3) : ouvrir la session avec login()", """Définition :
login(request, utilisateur) connecte l'utilisateur : Django ouvre une session (un petit fichier côté serveur, relié au navigateur par un cookie). Dans toutes les pages suivantes, request.user sera cet utilisateur.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth import login

login(request, utilisateur)        # ← ouvre la session
```
Exemple 1 : la vue de connexion complète
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth import authenticate, login
from django.shortcuts import redirect, render


def connexion(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        utilisateur = authenticate(request, username=username, password=password)   # ← vérification
        if utilisateur is not None:
            login(request, utilisateur)                                             # ← connexion
            return redirect("blogapp:accueil")
        return render(request, "registration/connexion.html",
                      {"erreur": "Nom d'utilisateur ou mot de passe incorrect.", "username": username})
    return render(request, "registration/connexion.html")
```
Exemple 2 : ce qui est enregistré
```tableau
Table django_session      la session de l'utilisateur (son id, chiffré)
Table auth_user           last_login est mis à jour
Navigateur                un cookie sessionid
```"""),
            ("texte", "Connexion avec une page HTML, en vue classe : View", """Définition :
📥 Les informations viennent de : la page HTML (request.POST) → vérifiées dans : la base de données.
La même connexion s'écrit avec une vue classe : get() affiche le formulaire, post() récupère le nom et le mot de passe, appelle authenticate() puis login(). Le template ne change pas.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
class ConnexionView(View):
    def get(self, request):
        ...                    # ← afficher le formulaire
    def post(self, request):
        ...                    # ← authenticate() puis login()
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth import authenticate, login
from django.shortcuts import redirect, render
from django.views import View


class ConnexionView(View):
    template_name = "registration/connexion.html"

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        utilisateur = authenticate(request, username=username, password=password)   # ← vérification
        if utilisateur is not None:
            login(request, utilisateur)                                             # ← connexion
            return redirect("blogapp:accueil")
        return render(request, self.template_name,
                      {"erreur": "Nom d'utilisateur ou mot de passe incorrect.", "username": username})
```
Exemple 2 : l'URL
📄 Fichier : blogapp/urls.py
```code
path("connexion/", views.ConnexionView.as_view(), name="login")
```"""),
            ("texte", "AuthenticationForm : le formulaire de connexion de Django", """Définition :
📥 Les informations viennent de : AuthenticationForm, un formulaire fourni par Django → vérifiées dans : la base de données.
AuthenticationForm contient les champs username et password, et appelle authenticate() lui-même dans sa validation. Si les informations sont correctes, form.get_user() renvoie l'utilisateur ; on n'a plus qu'à appeler login(). Attention : il reçoit request en premier argument.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth.forms import AuthenticationForm

form = AuthenticationForm(request, data=request.POST or None)    # ← request d'abord, puis data=
```
```tableau
Élément           Rôle
username          le nom d'utilisateur
password          le mot de passe
is_valid()        appelle authenticate() et vérifie que le compte est actif
get_user()        l'utilisateur trouvé (après is_valid)
```
Exemple 1 : la vue
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm


def connexion(request):
    form = AuthenticationForm(request, data=request.POST or None)
    if form.is_valid():
        login(request, form.get_user())
        return redirect("blogapp:accueil")
    return render(request, "registration/connexion.html", {"form": form})
```
Exemple 2 : le template
📄 Fichier : blogapp/templates/registration/connexion.html
```html
<form method="post">
  {% csrf_token %}
  {{ form.non_field_errors }}        <!-- ← « Saisissez un nom d'utilisateur et un mot de passe valides… » -->
  {{ form.as_p }}
  <button type="submit">Se connecter</button>
</form>
```"""),
            ("texte", "Connexion avec AuthenticationForm, en vue classe", """Définition :
📥 Les informations viennent de : AuthenticationForm → vérifiées dans : la base de données.
Dans une vue classe, AuthenticationForm se crée dans get() (vide) et dans post() (rempli). Il reçoit toujours request en premier argument.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
form = AuthenticationForm(request)                       # ← dans get()
form = AuthenticationForm(request, data=request.POST)    # ← dans post()
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm
from django.views import View


class ConnexionView(View):
    template_name = "registration/connexion.html"

    def get(self, request):
        return render(request, self.template_name, {"form": AuthenticationForm(request)})

    def post(self, request):
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect("blogapp:accueil")
        return render(request, self.template_name, {"form": form})
```
Exemple 2 : le template ne change pas
📄 Fichier : blogapp/templates/registration/connexion.html
```html
<form method="post">
  {% csrf_token %}
  {{ form.non_field_errors }}
  {{ form.as_p }}
  <button type="submit">Se connecter</button>
</form>
```"""),
            ("texte", "Se déconnecter : logout()", """Définition :
logout(request) ferme la session : l'utilisateur redevient anonyme. Par sécurité, la déconnexion se fait avec un formulaire en POST (un lien GET pourrait être déclenché par un autre site).

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth import logout

logout(request)          # ← ferme la session
```
Exemple 1 : la vue
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth import logout
from django.views.decorators.http import require_POST


@require_POST                          # ← accepte seulement les requêtes POST
def deconnexion(request):
    logout(request)
    return redirect("blogapp:accueil")
```
📄 Fichier : blogapp/urls.py
```code
path("deconnexion/", views.deconnexion, name="logout")
```
Exemple 2 : le bouton dans le menu
📄 Fichier : templates/base.html
```html
{% if user.is_authenticated %}
  <form method="post" action="{% url 'logout' %}">
    {% csrf_token %}
    <button type="submit">Se déconnecter</button>
  </form>
{% endif %}
```"""),
            ("texte", "La déconnexion, en vue classe", """Définition :
Une vue classe de déconnexion n'a besoin que d'une méthode post() : la déconnexion se fait toujours avec un formulaire POST. Sans méthode get(), une requête GET reçoit automatiquement une erreur 405.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
class DeconnexionView(View):
    def post(self, request):         # ← seulement POST
        logout(request)
        return redirect("blogapp:accueil")
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.views import View


class DeconnexionView(View):
    def post(self, request):
        logout(request)
        return redirect("blogapp:accueil")
```
📄 Fichier : blogapp/urls.py
```code
path("deconnexion/", views.DeconnexionView.as_view(), name="logout")
```
Exemple 2 : le bouton du menu ne change pas
📄 Fichier : templates/base.html
```html
<form method="post" action="{% url 'logout' %}">
  {% csrf_token %}
  <button type="submit">Se déconnecter</button>
</form>
```"""),
            ("texte", "Protéger une page : @login_required et LOGIN_URL", """Définition :
Le décorateur @login_required, placé au-dessus d'une vue, la réserve aux utilisateurs connectés. Un visiteur non connecté est envoyé vers la page de connexion, dont l'adresse est réglée par LOGIN_URL.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth.decorators import login_required


@login_required
def ma_vue(request):
    ...
```
📄 Fichier : monsite/settings.py
```code
LOGIN_URL = "login"            # ← le nom (ou l'adresse) de la page de connexion
```
Exemple 1 : le tableau de bord, réservé aux membres
📄 Fichier : blogapp/views.py
```code
@login_required
def tableau_de_bord(request):
    articles = request.user.articles.all()
    return render(request, "blogapp/tableau_de_bord.html", {"articles": articles})
```
Exemple 2 : ce qui se passe pour un visiteur
```tableau
Le visiteur ouvre       /tableau-de-bord/
Django le redirige vers /connexion/?next=/tableau-de-bord/     ← next : la page demandée
```"""),
            ("texte", "Protéger une vue classe : LoginRequiredMixin", """Définition :
@login_required protège une vue fonction. Pour une vue classe, on utilise LoginRequiredMixin : on le met en premier dans la liste des classes héritées. Le résultat est le même : un visiteur non connecté est envoyé vers LOGIN_URL, avec ?next=.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth.mixins import LoginRequiredMixin


class NomDeLaVue(LoginRequiredMixin, View):      # ← LoginRequiredMixin toujours en premier
    ...
```
Exemple 1 : le tableau de bord, en vue fonction puis en vue classe
📄 Fichier : blogapp/views.py
```code
@login_required
def tableau_de_bord(request):
    return render(request, "blogapp/tableau_de_bord.html", {"articles": request.user.articles.all()})


class TableauDeBordView(LoginRequiredMixin, View):
    def get(self, request):
        return render(request, "blogapp/tableau_de_bord.html", {"articles": request.user.articles.all()})
```
Exemple 2 : avec une autre vue classe (ListView), seul l'auteur voit ses articles
📄 Fichier : blogapp/views.py
```code
class MesArticlesView(LoginRequiredMixin, ListView):
    template_name = "blogapp/mes_articles.html"

    def get_queryset(self):
        return self.request.user.articles.all()
```"""),
            ("texte", "Revenir à la page demandée : le paramètre next", """Définition :
Quand @login_required envoie un visiteur vers la connexion, il ajoute ?next=… à l'adresse : la page qu'il voulait voir. Après la connexion, la vue le renvoie vers cette page. On vérifie que l'adresse appartient bien au site avant de rediriger.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.utils.http import url_has_allowed_host_and_scheme

suivante = request.POST.get("next") or request.GET.get("next")
```
Exemple 1 : la vue de connexion avec next
📄 Fichier : blogapp/views.py
```code
def connexion(request):
    suivante = request.POST.get("next") or request.GET.get("next") or ""
    form = AuthenticationForm(request, data=request.POST or None)
    if form.is_valid():
        login(request, form.get_user())
        if url_has_allowed_host_and_scheme(suivante, allowed_hosts={request.get_host()}):   # ← pas d'autre site
            return redirect(suivante)
        return redirect("blogapp:accueil")
    return render(request, "registration/connexion.html", {"form": form, "next": suivante})
```
Exemple 2 : garder next dans le formulaire
📄 Fichier : blogapp/templates/registration/connexion.html
```html
<form method="post">
  {% csrf_token %}
  {{ form.as_p }}
  <input type="hidden" name="next" value="{{ next }}">       <!-- ← renvoyé avec le formulaire -->
  <button type="submit">Se connecter</button>
</form>
```"""),
            ("texte", "PasswordChangeForm : changer son mot de passe", """Définition :
📥 Les informations viennent de : PasswordChangeForm, un formulaire fourni par Django → enregistrées dans : la base de données.
PasswordChangeForm demande l'ancien mot de passe, puis deux fois le nouveau. Il vérifie l'ancien, les règles de solidité et la confirmation ; save() enregistre le nouveau mot de passe chiffré. Il reçoit l'utilisateur en premier argument.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth.forms import PasswordChangeForm

form = PasswordChangeForm(request.user, request.POST or None)    # ← l'utilisateur d'abord
```
```tableau
Champ            Rôle
old_password     l'ancien mot de passe (vérifié dans auth_user)
new_password1    le nouveau mot de passe (règles de solidité)
new_password2    la confirmation
```
Exemple 1 : la vue
📄 Fichier : blogapp/views.py
```code
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm


@login_required
def changer_mot_de_passe(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if form.is_valid():
        utilisateur = form.save()
        update_session_auth_hash(request, utilisateur)      # ← rester connecté (leçon suivante)
        messages.success(request, "Votre mot de passe a été changé.")
        return redirect("blogapp:accueil")
    return render(request, "registration/changer_mdp.html", {"form": form})
```
Exemple 2 : le template
📄 Fichier : blogapp/templates/registration/changer_mdp.html
```html
<h1>Changer mon mot de passe</h1>
<form method="post">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit">Enregistrer</button>
</form>
```"""),
            ("texte", "Rester connecté après le changement : update_session_auth_hash", """Définition :
Quand le mot de passe change, Django déconnecte par sécurité toutes les sessions ouvertes avec l'ancien mot de passe, y compris celle de l'utilisateur lui-même. update_session_auth_hash met à jour sa session : il reste connecté, et seules les autres sessions (un autre ordinateur, par exemple) sont fermées.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth import update_session_auth_hash

update_session_auth_hash(request, utilisateur)
```
Exemple 1 : à appeler juste après form.save()
📄 Fichier : blogapp/views.py
```code
utilisateur = form.save()
update_session_auth_hash(request, utilisateur)
```
Exemple 2 : sans cette ligne
```tableau
L'utilisateur change son mot de passe → il est renvoyé vers la page de connexion
```"""),
            ("texte", "Changer le mot de passe, en vue classe", """Définition :
📥 Les informations viennent de : PasswordChangeForm → enregistrées dans : la base de données.
La vue classe protégée par LoginRequiredMixin crée PasswordChangeForm avec request.user dans get() et post(), puis appelle update_session_auth_hash après l'enregistrement.

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
class ChangerMotDePasseView(LoginRequiredMixin, View):
    def post(self, request):
        form = PasswordChangeForm(request.user, request.POST)
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View


class ChangerMotDePasseView(LoginRequiredMixin, View):
    template_name = "registration/changer_mdp.html"

    def get(self, request):
        return render(request, self.template_name, {"form": PasswordChangeForm(request.user)})

    def post(self, request):
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            utilisateur = form.save()
            update_session_auth_hash(request, utilisateur)
            messages.success(request, "Votre mot de passe a été changé.")
            return redirect("blogapp:accueil")
        return render(request, self.template_name, {"form": form})
```
Exemple 2 : l'URL
📄 Fichier : blogapp/urls.py
```code
path("mot-de-passe/", views.ChangerMotDePasseView.as_view(), name="changer_mdp")
```
Dans le chapitre suivant, vous verrez que Django fournit déjà cette vue classe toute écrite : PasswordChangeView."""),
            ("texte", "Les exercices sur la connexion et la déconnexion", """Exo1
Affiche « Bonjour … » dans le menu si l'utilisateur est connecté, et les liens Connexion et Inscription sinon.

Exo2
Écris la page de connexion en HTML et la vue qui vérifie avec authenticate(), puis connecte avec login().

Exo3
Réécris la vue de connexion avec AuthenticationForm.

Exo4
Ajoute la déconnexion avec logout(), dans une vue en POST et un bouton dans le menu.

Exo5
Protège la vue tableau_de_bord avec @login_required, règle LOGIN_URL, et renvoie l'utilisateur vers la page demandée (next).

Exo6
Crée la page « Changer mon mot de passe » avec PasswordChangeForm et update_session_auth_hash, puis réécris en vue classe (View) la connexion, la déconnexion et le changement de mot de passe, en protégeant les vues avec LoginRequiredMixin."""),
        ],
    },
    {
        "titre": "Django 11 · L'authentification avec les vues génériques de Django",
        "lecons": [
            ("texte", "Django propose des vues toutes prêtes", """Définition :
Vous savez maintenant écrire l'authentification de deux façons : en vue fonction, et en vue classe (View, avec get() et post()). Django va plus loin : il fournit déjà ces vues classes, toutes écrites. Ce sont les vues génériques d'authentification : des classes qui héritent elles aussi de View, avec leur get() et leur post() déjà programmés. Elles utilisent en coulisse les mêmes outils (AuthenticationForm, authenticate, login, PasswordChangeForm…). Il ne reste qu'à écrire les templates.

Syntaxe :
📄 Où : les vues sont dans django.contrib.auth.views
```code
from django.contrib.auth import views as auth_views
```
Exemple 1 : la vue classe que vous avez écrite, et celle de Django
```tableau
Action                    Votre vue classe (chapitre précédent)    Vue générique de Django
connexion                 class ConnexionView(View)                LoginView
déconnexion               class DeconnexionView(View)              LogoutView
changer le mot de passe   class ChangerMotDePasseView(View)        PasswordChangeView
mot de passe oublié       (long à écrire soi-même)                 PasswordResetView et 3 autres
inscription               class InscriptionView(View)              pas de vue toute prête : CreateView
```
Exemple 2 : une connexion complète en une ligne d'URL
📄 Fichier : monsite/urls.py
```code
path("connexion/", auth_views.LoginView.as_view(), name="login")
```"""),
            ("texte", "Toutes les URL d'un coup : django.contrib.auth.urls", """Définition :
include("django.contrib.auth.urls") branche d'un coup toutes les vues génériques d'authentification, avec des adresses et des noms d'URL déjà choisis.

Syntaxe :
📄 Fichier : monsite/urls.py
```code
from django.urls import include, path

urlpatterns = [
    path("comptes/", include("django.contrib.auth.urls")),    # ← toutes les URL de l'authentification
]
```
Exemple 1 : les adresses obtenues
```tableau
Adresse                                 Nom de l'URL              Vue
comptes/login/                          login                     LoginView
comptes/logout/                         logout                    LogoutView
comptes/password_change/                password_change           PasswordChangeView
comptes/password_change/done/           password_change_done      PasswordChangeDoneView
comptes/password_reset/                 password_reset            PasswordResetView
comptes/password_reset/done/            password_reset_done       PasswordResetDoneView
comptes/reset/<uidb64>/<token>/         password_reset_confirm    PasswordResetConfirmView
comptes/reset/done/                     password_reset_complete   PasswordResetCompleteView
```
Exemple 2 : les liens dans le template de base
📄 Fichier : templates/base.html
```html
<a href="{% url 'login' %}">Connexion</a>
<a href="{% url 'password_change' %}">Changer mon mot de passe</a>
```
L'inscription n'en fait pas partie : on l'ajoute soi-même (voir plus loin)."""),
            ("texte", "Le dossier des templates : registration/", """Définition :
Les vues génériques cherchent leurs templates dans un dossier nommé registration/. Il suffit de créer ces fichiers dans le dossier templates/ du projet (déclaré dans DIRS).

Syntaxe :
```tableau
templates/
  registration/
    login.html                       ← LoginView
    password_change_form.html        ← PasswordChangeView
    password_change_done.html        ← PasswordChangeDoneView
    password_reset_form.html         ← PasswordResetView
    password_reset_done.html         ← PasswordResetDoneView
    password_reset_confirm.html      ← PasswordResetConfirmView
    password_reset_complete.html     ← PasswordResetCompleteView
    password_reset_email.html        ← le texte du courriel envoyé
```
Exemple 1 : chaque template reçoit le formulaire sous le nom form
📄 Fichier : templates/registration/login.html
```html
{% extends "base.html" %}
{% block contenu %}
  <form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Valider</button>
  </form>
{% endblock %}
```
Exemple 2 : sans ces templates
Sans registration/password_change_form.html, Django affiche les pages de son administration, qui ne ressemblent pas à votre site : créez toujours vos propres templates."""),
            ("texte", "LoginView : la connexion toute prête", """Définition :
📥 Les informations viennent de : la page login.html, construite par AuthenticationForm → vérifiées dans : la base de données.
LoginView affiche AuthenticationForm, appelle authenticate() et login(), puis redirige vers next ou vers LOGIN_REDIRECT_URL. On écrit seulement le template.

Syntaxe :
📄 Fichier : monsite/urls.py
```code
from django.contrib.auth import views as auth_views

path("connexion/", auth_views.LoginView.as_view(), name="login")
```
📄 Fichier : templates/registration/login.html (le template par défaut de LoginView)

Exemple 1 : le template de connexion
📄 Fichier : templates/registration/login.html
```html
{% extends "base.html" %}
{% block contenu %}
  <h1>Connexion</h1>
  <form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <input type="hidden" name="next" value="{{ next }}">    <!-- ← LoginView remplit next -->
    <button type="submit">Se connecter</button>
  </form>
  <a href="{% url 'password_reset' %}">Mot de passe oublié ?</a>
{% endblock %}
```
Exemple 2 : la page après la connexion
📄 Fichier : monsite/settings.py
```code
LOGIN_REDIRECT_URL = "blogapp:accueil"     # ← si l'adresse ne contient pas de next
```"""),
            ("texte", "Personnaliser LoginView", """Définition :
Les attributs de LoginView se changent directement dans as_view(…) ou dans une classe qui en hérite : un autre template, un autre formulaire, ne pas afficher la connexion à un utilisateur déjà connecté.

Syntaxe :
📄 Fichier : monsite/urls.py
```code
auth_views.LoginView.as_view(
    template_name="registration/connexion.html",     # ← un autre template
    redirect_authenticated_user=True,                # ← déjà connecté : redirigé tout de suite
)
```
Exemple 1 : dans urls.py
📄 Fichier : monsite/urls.py
```code
path("connexion/", auth_views.LoginView.as_view(template_name="registration/connexion.html",
                                                redirect_authenticated_user=True), name="login")
```
Exemple 2 : dans une classe, avec un formulaire personnalisé
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth import views as auth_views
from django.contrib.auth.forms import AuthenticationForm


class ConnexionForm(AuthenticationForm):
    error_messages = {**AuthenticationForm.error_messages,
                      "invalid_login": "Nom d'utilisateur ou mot de passe incorrect."}


class ConnexionView(auth_views.LoginView):
    template_name = "registration/connexion.html"
    authentication_form = ConnexionForm               # ← notre formulaire à la place d'AuthenticationForm
    redirect_authenticated_user = True
```"""),
            ("texte", "LogoutView : la déconnexion toute prête", """Définition :
LogoutView appelle logout() et redirige vers LOGOUT_REDIRECT_URL. Elle n'accepte que les requêtes POST : on la déclenche avec un petit formulaire, jamais avec un simple lien.

Syntaxe :
📄 Fichier : monsite/urls.py
```code
path("deconnexion/", auth_views.LogoutView.as_view(), name="logout")
```
📄 Fichier : monsite/settings.py
```code
LOGOUT_REDIRECT_URL = "blogapp:accueil"
```
Exemple 1 : le bouton dans le menu
📄 Fichier : templates/base.html
```html
<form method="post" action="{% url 'logout' %}">
  {% csrf_token %}
  <button type="submit">Se déconnecter</button>
</form>
```
Exemple 2 : l'erreur avec un lien
```html
<a href="{% url 'logout' %}">Se déconnecter</a>   <!-- ← requête GET : erreur 405 -->
```"""),
            ("texte", "Les redirections : LOGIN_REDIRECT_URL, LOGOUT_REDIRECT_URL et next", """Définition :
Trois réglages décident où va l'utilisateur. LOGIN_URL : la page de connexion (pour @login_required et LoginRequiredMixin). LOGIN_REDIRECT_URL : la page après la connexion, si next n'est pas donné. LOGOUT_REDIRECT_URL : la page après la déconnexion.

Syntaxe :
📄 Fichier : monsite/settings.py
```code
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "blogapp:accueil"
LOGOUT_REDIRECT_URL = "blogapp:accueil"
```
Exemple 1 : l'ordre de priorité après la connexion
```tableau
1. next dans l'adresse ou le formulaire     /connexion/?next=/panier/   → /panier/
2. next_page donné à la vue                 LoginView.as_view(next_page="…")
3. LOGIN_REDIRECT_URL dans settings.py      → l'accueil du blog
```
Exemple 2 : un lien de connexion qui revient à la page actuelle
📄 Fichier : templates/base.html
```html
<a href="{% url 'login' %}?next={{ request.path }}">Connexion</a>
```"""),
            ("texte", "PasswordChangeView : changer son mot de passe", """Définition :
📥 Les informations viennent de : PasswordChangeForm, affiché par PasswordChangeView → enregistrées dans : la base de données.
PasswordChangeView affiche PasswordChangeForm, enregistre le nouveau mot de passe, appelle update_session_auth_hash, puis redirige vers PasswordChangeDoneView. Elle est réservée aux utilisateurs connectés.

Syntaxe :
📄 Fichier : monsite/urls.py
```code
path("mot-de-passe/", auth_views.PasswordChangeView.as_view(), name="password_change"),
path("mot-de-passe/ok/", auth_views.PasswordChangeDoneView.as_view(), name="password_change_done"),
```
Exemple 1 : le formulaire
📄 Fichier : templates/registration/password_change_form.html
```html
{% extends "base.html" %}
{% block contenu %}
  <h1>Changer mon mot de passe</h1>
  <form method="post">
    {% csrf_token %}
    {{ form.as_p }}            <!-- ← old_password, new_password1, new_password2 -->
    <button type="submit">Enregistrer</button>
  </form>
{% endblock %}
```
Exemple 2 : la confirmation
📄 Fichier : templates/registration/password_change_done.html
```html
{% extends "base.html" %}
{% block contenu %}
  <p>Votre mot de passe a bien été changé.</p>
{% endblock %}
```"""),
            ("texte", "Le mot de passe oublié : les quatre étapes", """Définition :
La réinitialisation du mot de passe se fait en quatre pages, chacune avec sa vue générique. Django envoie un courriel contenant un lien à usage unique, valable un temps limité.

Syntaxe :
```tableau
Étape                                     Vue                          Template
1. l'utilisateur tape son email           PasswordResetView            password_reset_form.html
2. « Un courriel vous a été envoyé »      PasswordResetDoneView        password_reset_done.html
3. le lien du courriel : nouveau mot de passe   PasswordResetConfirmView   password_reset_confirm.html
4. « Votre mot de passe a été changé »    PasswordResetCompleteView    password_reset_complete.html
```
Exemple 1 : les URL (déjà fournies par django.contrib.auth.urls)
📄 Fichier : monsite/urls.py
```code
path("comptes/", include("django.contrib.auth.urls"))
```
Exemple 2 : les courriels pendant le développement
📄 Fichier : monsite/settings.py
```code
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"   # ← le courriel s'affiche dans le terminal
```
Copiez le lien affiché dans le terminal et ouvrez-le dans le navigateur. Le courriel n'est envoyé que si l'adresse correspond à un compte actif ; la page 2 s'affiche dans tous les cas, pour ne pas révéler quelles adresses sont inscrites."""),
            ("texte", "PasswordResetForm et SetPasswordForm", """Définition :
📥 Les informations viennent de : PasswordResetForm (étape 1) puis SetPasswordForm (étape 3), deux formulaires fournis par Django.
PasswordResetForm demande l'adresse email, cherche les comptes correspondants dans la base de données et envoie le courriel. SetPasswordForm demande deux fois le nouveau mot de passe (sans l'ancien) et l'enregistre chiffré.

Syntaxe :
📄 Où : utilisés automatiquement par les vues génériques
```code
from django.contrib.auth.forms import PasswordResetForm, SetPasswordForm
```
```tableau
Formulaire           Champs                          Rôle
PasswordResetForm    email                           trouve le compte et envoie le lien
SetPasswordForm      new_password1, new_password2    enregistre le nouveau mot de passe
```
Exemple 1 : le template de l'étape 1
📄 Fichier : templates/registration/password_reset_form.html
```html
{% extends "base.html" %}
{% block contenu %}
  <h1>Mot de passe oublié</h1>
  <form method="post">
    {% csrf_token %}
    {{ form.as_p }}                <!-- ← PasswordResetForm : le champ email -->
    <button type="submit">Recevoir le lien</button>
  </form>
{% endblock %}
```
Exemple 2 : le template de l'étape 3
📄 Fichier : templates/registration/password_reset_confirm.html
```html
{% extends "base.html" %}
{% block contenu %}
  {% if validlink %}
    <h1>Nouveau mot de passe</h1>
    <form method="post">
      {% csrf_token %}
      {{ form.as_p }}              <!-- ← SetPasswordForm -->
      <button type="submit">Enregistrer</button>
    </form>
  {% else %}
    <p>Ce lien n'est plus valable. Recommencez la demande.</p>
  {% endif %}
{% endblock %}
```"""),
            ("texte", "Le courriel de réinitialisation", """Définition :
Le texte du courriel envoyé à l'étape 1 est un template : registration/password_reset_email.html. Il reçoit protocol, domain, uid et token pour construire le lien personnel.

Syntaxe :
📄 Fichier : templates/registration/password_reset_email.html
```html
{{ protocol }}://{{ domain }}{% url 'password_reset_confirm' uidb64=uid token=token %}
```
Exemple 1 : le courriel complet
📄 Fichier : templates/registration/password_reset_email.html
```html
Bonjour {{ user.username }},

Vous avez demandé à changer votre mot de passe sur Mon blog.
Cliquez sur ce lien pour en choisir un nouveau :
{{ protocol }}://{{ domain }}{% url 'password_reset_confirm' uidb64=uid token=token %}

Si vous n'êtes pas à l'origine de cette demande, ignorez ce courriel.
```
Exemple 2 : les pages de fin
📄 Fichier : templates/registration/password_reset_done.html
```html
<p>Si un compte correspond à cette adresse, un courriel vient de vous être envoyé.</p>
```
📄 Fichier : templates/registration/password_reset_complete.html
```html
<p>Votre mot de passe a été changé. <a href="{% url 'login' %}">Se connecter</a></p>
```"""),
            ("texte", "L'inscription avec CreateView et UserCreationForm", """Définition :
📥 Les informations viennent de : UserCreationForm, affiché par CreateView → enregistrées dans : la base de données.
Django n'a pas de vue toute prête pour l'inscription. On utilise la vue générique CreateView avec form_class = UserCreationForm (ou notre formulaire qui en hérite) : elle affiche le formulaire, le valide, appelle form.save() et redirige.

Syntaxe :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy
from django.views.generic import CreateView


class InscriptionView(CreateView):
    form_class = UserCreationForm                          # ← le formulaire de Django
    template_name = "registration/inscription.html"
    success_url = reverse_lazy("login")                    # ← après l'inscription
```
Exemple 1 : l'URL
📄 Fichier : blogapp/urls.py
```code
path("inscription/", views.InscriptionView.as_view(), name="inscription")
```
Exemple 2 : avec notre formulaire qui demande l'email
📄 Fichier : blogapp/views.py
```code
from .forms import InscriptionForm


class InscriptionView(CreateView):
    form_class = InscriptionForm                           # ← hérite de UserCreationForm
    template_name = "registration/inscription.html"
    success_url = reverse_lazy("login")
```
Le template est le même que dans le chapitre de l'inscription : {{ form.as_p }} dans une balise <form>."""),
            ("texte", "Connecter après l'inscription dans form_valid", """Définition :
Pour connecter l'utilisateur dès son inscription avec CreateView, on réécrit form_valid : on laisse CreateView enregistrer l'utilisateur, puis on appelle login().

Syntaxe :
📄 Fichier : blogapp/views.py
```syntaxe
def form_valid(self, form):
    reponse = super().form_valid(form)     # ← enregistre l'utilisateur (self.object)
    login(self.request, self.object)
    return reponse
```
Exemple 1 :
📄 Fichier : blogapp/views.py
```code
from django.contrib.auth import login


class InscriptionView(CreateView):
    form_class = UserCreationForm
    template_name = "registration/inscription.html"
    success_url = reverse_lazy("blogapp:accueil")

    def form_valid(self, form):
        reponse = super().form_valid(form)
        login(self.request, self.object)
        return reponse
```
Exemple 2 : refuser la page aux utilisateurs déjà connectés
```code
class InscriptionView(CreateView):
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("blogapp:accueil")
        return super().dispatch(request, *args, **kwargs)
```"""),
            ("texte", "Récapitulatif : à la main ou avec les vues de Django", """Définition :
Les trois façons font exactement la même chose. En vue fonction, on voit chaque étape ; en vue classe écrite soi-même, le même code est rangé dans get() et post() ; avec les vues génériques, Django a déjà écrit ces classes. Dans un vrai projet, on utilise les vues génériques.

Syntaxe :
```tableau
Action               1. Vue fonction                    2. Vue classe écrite soi-même          3. Vue générique de Django
inscription          def inscription(request)           class InscriptionView(View)            CreateView + UserCreationForm
connexion            def connexion(request)             class ConnexionView(View)              LoginView
déconnexion          def deconnexion(request)           class DeconnexionView(View)            LogoutView
protéger une page    @login_required                    LoginRequiredMixin                     LoginRequiredMixin
changer le mot de passe   def changer_mot_de_passe(request)   class ChangerMotDePasseView(View)   PasswordChangeView
mot de passe oublié  —                                  —                                      PasswordResetView + 3 vues
```
Exemple 1 : tous les réglages de settings.py
📄 Fichier : monsite/settings.py
```code
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "blogapp:accueil"
LOGOUT_REDIRECT_URL = "blogapp:accueil"
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
```
Exemple 2 : toutes les URL
📄 Fichier : monsite/urls.py
```code
urlpatterns = [
    path("admin/", admin.site.urls),
    path("comptes/", include("django.contrib.auth.urls")),
    path("", include("blogapp.urls")),               # ← contient path("inscription/", …)
]
```"""),
            ("texte", "Les exercices sur les vues génériques d'authentification", """Exo1
Branche include("django.contrib.auth.urls") dans monsite/urls.py et crée templates/registration/login.html.

Exo2
Règle LOGIN_URL, LOGIN_REDIRECT_URL et LOGOUT_REDIRECT_URL, et ajoute le bouton de déconnexion (POST) dans le menu.

Exo3
Crée les templates du changement de mot de passe et teste-le.

Exo4
Crée les quatre templates du mot de passe oublié, règle EMAIL_BACKEND sur la console, et suis le lien affiché dans le terminal.

Exo5
Écris InscriptionView avec CreateView et UserCreationForm, et connecte l'utilisateur dans form_valid.

Exo6
Pour la connexion, compare les trois versions que tu as écrites : vue fonction, vue classe (View) et LoginView. Note ce que LoginView fait à ta place."""),
        ],
    },
    {
        "titre": "Django 12 · Récapitulatif de l'authentification et projet",
        "lecons": [
            ("texte", "Tableau récapitulatif : les outils de l'authentification", """Un tableau clair et complet qui regroupe les principaux « outils / formules / composants » de l'authentification Django, avec leur rôle exact, où ils s'utilisent, et dans quel cas.

🔐 TABLEAU COMPLET — Authentification Django

📦 1. Modèle & données utilisateur
""" + tableau(
                ("Élément", "Type", "Rôle", "Utilisé quand"),
                ("User", "Modèle", "Représente un utilisateur", "Toujours"),
                ("AbstractUser", "Modèle", "Personnaliser le user", "Projet avancé"),
                ("AbstractBaseUser", "Modèle", "User 100% custom", "Projet pro"),
                ("request.user", "Objet", "User connecté courant", "Dans les vues"),
                ("is_authenticated", "Bool", "Vérifie si connecté", "Templates / vues"),
            ) + """

🧾 2. Formulaires Django Auth
""" + tableau(
                ("Formulaire", "Hérite de", "Sert à quoi", "Utilisation"),
                ("UserCreationForm", "ModelForm", "Inscription utilisateur", "Register"),
                ("AuthenticationForm", "Form", "Connexion utilisateur", "Login"),
                ("PasswordChangeForm", "Form", "Changer mot de passe", "User connecté"),
                ("PasswordResetForm", "Form", "Demande reset password", "Email"),
                ("SetPasswordForm", "Form", "Nouveau mot de passe", "Après reset"),
            ) + """

⚙️ 3. Fonctions d'authentification (CORE)
""" + tableau(
                ("Fonction", "Rôle", "Où"),
                ("authenticate()", "Vérifie username/password", "Login"),
                ("login(request, user)", "Connecte l'utilisateur", "Après auth"),
                ("logout(request)", "Déconnecte", "Logout"),
                ("get_user_model()", "Récupère le modèle User", "Custom user"),
            ) + """

🧠 4. Permissions & sécurité
""" + tableau(
                ("Élément", "Type", "Sert à"),
                ("login_required", "Décorateur", "Protéger une vue"),
                ("LoginRequiredMixin", "Mixin", "Protéger CBV"),
                ("permission_required", "Décorateur", "Permission précise"),
                ("has_perm()", "Méthode", "Tester permission"),
                ("is_staff", "Bool", "Accès admin"),
                ("is_superuser", "Bool", "Tous les droits"),
            ) + """

🧩 5. Vues intégrées Django Auth (CBV prêtes)
""" + tableau(
                ("Vue", "Rôle", "URL par défaut"),
                ("LoginView", "Connexion", "/login/"),
                ("LogoutView", "Déconnexion", "/logout/"),
                ("PasswordChangeView", "Changer mdp", "/password_change/"),
                ("PasswordResetView", "Reset mdp", "/password_reset/"),
                ("PasswordResetConfirmView", "Confirmer reset", "token"),
                ("PasswordResetCompleteView", "Fin reset", "success"),
            ) + """

6. URLs standards Django Auth
""" + tableau(
                ("URL", "Action"),
                ("/login/", "Connexion"),
                ("/logout/", "Déconnexion"),
                ("/password_change/", "Changer mdp"),
                ("/password_reset/", "Reset mdp"),
            ) + """

🖼️ 7. Templates utilisés par Django Auth
""" + tableau(
                ("Template", "Rôle"),
                ("registration/login.html", "Page login"),
                ("registration/logged_out.html", "Après logout"),
                ("registration/password_change_form.html", "Change mdp"),
                ("registration/password_reset_form.html", "Reset"),
            ) + """

🧪 8. Vérifications utiles dans templates
""" + tableau(
                ("Expression", "Sert à"),
                ("{% if user.is_authenticated %}", "User connecté"),
                ("{% if user.is_staff %}", "Admin"),
                ("{{ user.username }}", "Nom user"),
                ("{% csrf_token %}", "Sécurité form"),
            ) + """

🔄 9. Workflow classique Auth Django
1️⃣ Inscription → UserCreationForm
2️⃣ Login → authenticate()
3️⃣ Connexion → login()
4️⃣ Accès protégé → login_required
5️⃣ Logout → logout()

🧠 Résumé ultra simple
Django Auth = modèles + forms + fonctions + vues + permissions
Tu peux tout faire :
• avec FBV
• avec CBV
UserCreationForm 👉 uniquement inscription
authenticate + login 👉 connexion
login_required 👉 protection"""),
            ("texte", "Projet : créer un blog", """Objectif de ce projet : créer un blog où :
1. Les utilisateurs peuvent s'inscrire et se connecter.
2. Les utilisateurs connectés peuvent créer des articles de blog.
3. Les utilisateurs connectés peuvent modifier et supprimer leurs propres articles.
4. Tout le monde (connecté ou non) peut lire les articles.
5. Seuls les utilisateurs connectés (autres que l'auteur de l'article) peuvent commenter les articles.
6. Chaque utilisateur aura une page de profil simple (nous verrons plus tard).

Nous allons commencer par la base : mettre en place le projet et gérer l'inscription et la connexion des utilisateurs. On va garder ça TRÈS simple pour bien comprendre."""),
            ("texte", "Les exercices de récapitulatif", """Exo1
Sans regarder le cours, cite les quatre façons d'inscrire un utilisateur, et d'où viennent les informations dans chacune.

Exo2
Explique la différence entre authenticate() et login().

Exo3
Pour chaque action (inscription, connexion, déconnexion, changement de mot de passe), donne la vue générique de Django et le nom de son template.

Exo4
Explique pourquoi la déconnexion se fait avec un formulaire POST, et écris le bouton de déconnexion du menu.

Exo5
Pour la page « Mon tableau de bord », écris la protection en vue fonction (@login_required) puis en vue classe (LoginRequiredMixin).

Exo6
Relis le cahier des charges du projet de blog et coche ce que ton blog sait déjà faire."""),
        ],
    },
]
