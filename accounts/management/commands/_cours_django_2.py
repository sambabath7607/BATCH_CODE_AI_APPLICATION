"""Formation Django, chapitres 7 à 12 : contenu repris de la présentation « django_mot_cles_et_queryset »
(diapositives 102 à 224). Les codes affichés en image dans la présentation (diapositives 113, 128 à 135 et 148)
sont recopiés en texte. Seules les erreurs techniques ont été corrigées."""
from accounts.management.commands._cours_django_1 import tableau

MODULES = [
    {
        "titre": "Django 7 · Les vues basées sur les classes (CBV)",
        "lecons": [
            ("texte", "La vue View", """Vues basées sur les classes en Django (CBV)

📘 Vue : View
• get(self, request) → Répond à une requête GET
• post(self, request) → Répond à une requête POST
• put(self, request) → Répond à une requête PUT
• delete(self, request) → Répond à une requête DELETE

```code
from django.views import View
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render

class MessageView(View):
    def get(self, request):
        # Affichage de la page (formulaire)
        return render(request, "message.html")

    def post(self, request):
        # Récupération des données envoyées par le formulaire
        message = request.POST.get("message")
        return HttpResponse(f"Message reçu (POST) : {message}")

    def put(self, request):
        # PUT n'utilise pas request.POST
        return HttpResponse("Requête PUT reçue")

    def delete(self, request):
        return HttpResponse("Requête DELETE reçue")
```

```html
<!DOCTYPE html>
<html>
    <head>
        <title>Message</title>
    </head>
    <body>
        <h1>Envoyer un message</h1>
        <form method="post">
            {% csrf_token %}
            <input type="text" name="message" placeholder="Votre message">
            <button type="submit">Envoyer</button>
        </form>
    </body>
</html>
```"""),
            ("texte", "La vue TemplateView", """📘 Vue : TemplateView
• template_name → Nom du fichier HTML à afficher
• Méthode get_context_data(self, **kwargs) → Injecte des variables dans le template

2️⃣ Exemple simple
views.py
```code
from django.views.generic import TemplateView

class AccueilView(TemplateView):
    template_name = "accueil.html"  # Le fichier HTML à afficher

    # Injection de variables dans le template
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titre'] = "Bienvenue sur mon site"
        context['message'] = "Ceci est un message depuis la vue"
        return context
```

Template HTML : accueil.html
```html
<!DOCTYPE html>
<html>
    <head>
        <title>{{ titre }}</title>
    </head>
    <body>
        <h1>{{ titre }}</h1>
        <p>{{ message }}</p>
    </body>
</html>
```"""),
            ("texte", "La vue ListView", """Explications sur les paramètres de ListView.

📘 Vue : ListView
• model → Modèle à afficher en liste
• queryset → Requête personnalisée
• context_object_name → Nom de la variable dans le template (par défaut : object_list)
• paginate_by → Nombre d'objets par page
• get_queryset(self) → Méthode pour personnaliser la requête

""" + tableau(
                ("Afficher tous les objets", "model = MonModel"),
                ("Filtrer selon une condition fixe", "queryset = MonModel.objects.filter(...)"),
                ("Filtrer selon l'utilisateur", "get_queryset() avec self.request.user"),
                ("Filtrer selon un paramètre GET", "get_queryset() avec self.request.GET.get()"),
            ) + """

Exemple complet avec ListView et queryset
Imaginons un modèle Produit lié à un modèle Commande :
```code
# models.py
from django.db import models

class Produit(models.Model):
    nom = models.CharField(max_length=100)
    prix = models.DecimalField(max_digits=8, decimal_places=2)
    stock = models.IntegerField()
    actif = models.BooleanField(default=True)

class Commande(models.Model):
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE, related_name="commandes")
    date = models.DateField()
    quantite = models.IntegerField()
```

Vue avec ListView
```code
# views.py
from django.views.generic import ListView
from django.db.models import Q, F, Count, Sum, Avg, Subquery, OuterRef
from .models import Produit, Commande

class ProduitListView(ListView):
    context_object_name = "produits"
    paginate_by = 10  # pagination

    def get_queryset(self):
        # 1. Filtrer : uniquement les produits actifs
        qs = Produit.objects.filter(actif=True)

        # 2. Trier : par prix décroissant
        qs = qs.order_by('-prix')

        # 3. Limiter : on prend seulement les 50 premiers
        qs = qs[:50]

        return qs
```
(La capture de la présentation s'arrête à l'étape « 4. Annoter : ajouter le nombre de commandes par produit ».)"""),
            ("texte", "La vue CreateView", """📘 Vue : CreateView
• model → Modèle à créer
• fields → Champs du modèle à afficher dans le formulaire
• form_class → Formulaire personnalisé
• success_url → URL de redirection après succès
• form_valid(self, form) → Logique si le formulaire est valide
• form_invalid(self, form) → Logique si le formulaire est invalide

2 options : avec un model et fields, ou avec un form_class dont le formulaire est basé sur un modèle.

Option 1
Ici on n'a besoin que de 2 choses : notre modèle et fields. On n'a pas besoin d'un formulaire qui vient du fichier forms.py.

📌 Modèle
```code
class Article(models.Model):
    titre = models.CharField(max_length=100)
    contenu = models.TextField()
```
📌 Vue
```code
class ClassCreateView(CreateView):
    model = Article
    fields = ['titre', 'contenu']
    template_name = "createview.html"
    success_url = "/"
```
📌 Template
```html
<form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Enregistrer</button>
</form>
```

Option 2
models.py
```code
class Articles(models.Model):
    nom = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField(blank=True)
```
forms.py
```code
class ContactMessageForm(forms.ModelForm):
    class Meta:
        model = Articles
        fields = ['nom', 'email', 'message']
        widgets = {
            'nom': forms.TextInput(),
            'email': forms.TextInput(attrs={"placeholder": "Votre email"}),
            'message': forms.Textarea(),
        }
```
views.py
```code
class ClassCreateView(CreateView):
    template_name = "createview.html"
    form_class = ContactMessageForm
    success_url = reverse_lazy("createview")
```"""),
            ("texte", "La vue DetailView", """📘 Vue : DetailView
• model → Modèle à afficher en détail
• pk_url_kwarg → Nom du paramètre URL pour la clé primaire (par défaut : pk)
• slug_field → Champ utilisé pour rechercher par slug
• slug_url_kwarg → Nom du paramètre URL pour le slug
• context_object_name → Nom de la variable dans le template (par défaut : object)
• get_object(self) → Méthode pour récupérer un objet personnalisé

Exemple
🟦 1. Vue DetailView (views.py)
```code
from django.views.generic import DetailView
from .models import Article

class ArticleDetailView(DetailView):
    model = Article
    template_name = "article_detail.html"
    context_object_name = "article"
```
• model = Article → Django sait quel modèle afficher
• template_name → ton fichier HTML
• context_object_name → le nom que tu utiliseras dans le template

2. URL DetailView (urls.py)
```code
path("detail/<int:pk>/", ArticleDetailView.as_view(), name="article_detail"),
```
👉 Le <int:pk> est obligatoire pour que Django sache quel article afficher.

🟧 3. Template DetailView (article_detail.html)
```html
<!DOCTYPE html>
<html>
    <head>
        <title>{{ article.titre }}</title>
    </head>
    <body>
        <h1>{{ article.titre }}</h1>
        <p>{{ article.contenu }}</p>
        <a href="{% url 'article_list' %}">Retour à la liste</a>
    </body>
</html>
```

4. Comment appeler la page détail depuis ta liste
Dans ton template liste il faut mettre :
```html
<a href="{% url 'article_detail' article.pk %}">Détail</a>
```
👉 Django génère automatiquement :
/detail/1/
/detail/2/
/detail/3/
selon l'article."""),
            ("texte", "Exemple complet : un CRUD minimal (modèle, formulaire, vues, URLs)", """Voici un exemple Django complet, propre, professionnel et prêt à copier-coller, basé exactement sur ce modèle :
```code
class Article(models.Model):
    titre = models.CharField(max_length=100)
    contenu = models.TextField()
```
Tu vas obtenir :
• un modèle
• un formulaire ModelForm
• une ListView
• une CreateView
• une DetailView
• les URLs
• les templates HTML
• un CRUD minimal et fonctionnel
C'est exactement ce qu'on utilise dans un vrai projet Django.

🟦 1. models.py
```code
from django.db import models

class Article(models.Model):
    titre = models.CharField(max_length=100)
    contenu = models.TextField()

    def __str__(self):
        return self.titre
```

🟩 2. forms.py (ModelForm)
```code
from django import forms
from .models import Article

class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ['titre', 'contenu']
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
            'contenu': forms.Textarea(attrs={'class': 'form-control'}),
        }
```

🟥 3. views.py
```code
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView
from .models import Article
from .forms import ArticleForm

class ArticleListView(ListView):
    model = Article
    template_name = "article_list.html"
    context_object_name = "articles"


class ArticleDetailView(DetailView):
    model = Article
    template_name = "article_detail.html"
    context_object_name = "article"


class ArticleCreateView(CreateView):
    model = Article
    form_class = ArticleForm
    template_name = "article_create.html"
    success_url = reverse_lazy("article_list")
```

🟪 4. urls.py
```code
from django.urls import path
from .views import ArticleListView, ArticleDetailView, ArticleCreateView

urlpatterns = [
    path("", ArticleListView.as_view(), name="article_list"),
    path("create/", ArticleCreateView.as_view(), name="article_create"),
    path("detail/<int:pk>/", ArticleDetailView.as_view(), name="article_detail"),
]
```"""),
            ("texte", "Exemple complet : les pages HTML", """Les pages HTML

📝 article_list.html
```html
<!DOCTYPE html>
<html>
<head>
    <title>Liste des articles</title>
</head>
<body>

<h1>Liste des articles</h1>

<a href="{% url 'article_create' %}">Créer un nouvel article</a>

<ul>
    {% for article in articles %}
        <li>
            <strong>{{ article.titre }}</strong>
            <br>
            <a href="{% url 'article_detail' article.pk %}">Voir le détail</a>
        </li>
    {% empty %}
        <li>Aucun article pour le moment.</li>
    {% endfor %}
</ul>

</body>
</html>
```

📝 article_create.html
```html
<!DOCTYPE html>
<html>
<head>
    <title>Créer un article</title>
</head>
<body>

<h1>Créer un article</h1>

<form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Enregistrer</button>
</form>

<a href="{% url 'article_list' %}">Retour à la liste</a>

</body>
</html>
```

📝 article_detail.html
```html
<!DOCTYPE html>
<html>
<head>
    <title>{{ article.titre }}</title>
</head>
<body>

<h1>{{ article.titre }}</h1>

<p>{{ article.contenu }}</p>

<a href="{% url 'article_list' %}">Retour à la liste</a>

</body>
</html>
```"""),
            ("texte", "Le slug et la méthode get_object avec DetailView", """Comment le slug fonctionne avec DetailView

🧭 Astuce PRO (automatique pour le futur)
Pour ne plus jamais gérer ça à la main, ajoute ceci dans ton modèle :
```code
from django.utils.text import slugify

class Articles(models.Model):
    titre = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.titre)
        super().save(*args, **kwargs)
```

La méthode get_object dans DetailView
""" + tableau(
                ("Usage", "Exemple"),
                ("Sécurité utilisateur", "user=self.request.user"),
                ("Filtrage par statut", "is_published=True"),
                ("Relations parent → enfant", "article=article"),
                ("Optimisation SQL", "select_related() / prefetch_related()"),
                ("Logique personnalisée", "slug, uuid, code, etc."),
                ("Permissions dynamiques", "PermissionDenied"),
                ("Modification à la volée", "compteur, flag, etc."),
                ("Logs / traçage", "print / logging"),
                ("Conditions complexes", "filtres multi-modèles"),
                ("Règles par rôle", "admin vs utilisateur"),
            ) + """

```code
def get_object(self, queryset=None):
    obj = super().get_object(queryset)
    if obj.auteur != self.request.user:
        raise Http404("Accès interdit")
    return obj
```
```code
def get_queryset(self):
    return Articles.objects.filter(auteur=self.request.user)
```"""),
            ("texte", "Les vues UpdateView, DeleteView et FormView", """📘 Vue : UpdateView
• template_name → La page html à afficher
• model → Modèle à modifier
• fields → Champs modifiables
• form_class → Formulaire personnalisé
• success_url → URL de redirection après mise à jour
• get_object(self) → Récupère l'objet à modifier

🧭 RÈGLE D'OR À RETENIR
🔑 UpdateView = redirection obligatoire → success_url OU get_absolute_url()

📘 Vue : DeleteView
• model → Modèle à supprimer
• template_name → le nom de la page html
• context_object_name
• success_url → URL de redirection après suppression
• get_object(self) → Récupère l'objet à supprimer

FORMVIEW : tous les paramètres et méthodes de FormView de Django
""" + tableau(
                ("Paramètre / Méthode", "Type", "Rôle"),
                ("template_name", "str", "Template HTML du formulaire"),
                ("form_class", "Form", "Classe du formulaire utilisée"),
                ("success_url", "str / reverse_lazy", "URL de redirection après succès"),
                ("initial", "dict", "Valeurs par défaut des champs"),
                ("prefix", "str", "Préfixe HTML des champs"),
                ("extra_context", "dict", "Contexte statique ajouté au template"),
                ("get_form()", "méthode", "Crée / personnalise l'instance du formulaire"),
                ("get_form_kwargs()", "méthode", "Arguments transmis au formulaire"),
                ("get_initial()", "méthode", "Initialisation dynamique des champs"),
                ("get_success_url()", "méthode", "Redirection dynamique après validation"),
                ("form_valid()", "méthode", "Logique exécutée si formulaire valide"),
                ("form_invalid()", "méthode", "Logique exécutée si formulaire invalide"),
                ("get_context_data()", "méthode", "Ajout de variables au contexte du template"),
                ("http_method_names", "list", "Méthodes HTTP autorisées"),
            )),
        ],
    },
    {
        "titre": "Django 8 · L'ORM : relations et QuerySet",
        "lecons": [
            ("texte", "Accès aux contenus : les relations", """ACCÈS AUX CONTENUS

⚡ Différences avec ForeignKey et OneToOne
""" + tableau(
                ("Relation", "Enfant → Parent", "Parent → Enfants"),
                ("One-to-Many", "livre.auteur", "auteur.livre_set.all()"),
                ("One-to-One", "profil.auteur", "auteur.profilauteur"),
                ("Many-to-Many", "livre.categories.all()", "categorie.livre_set.all()"),
            )),
            ("texte", "Les principales méthodes du QuerySet", """Tableau des principales méthodes QuerySet en Django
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
            ("texte", "Les fonctions F et Q", """Syntaxes générales de F et Q dans Django ORM :
• F("champ") → référence un champ directement dans la base (utile pour comparaisons et mises à jour).
• Q(...) → construit des conditions logiques complexes (OR, AND, NOT).

F() : comparer deux champs du modèle
Modèle :
```code
class Produit(models.Model):
    prix = models.FloatField()
    promo = models.FloatField()
```
Objet : (pas nécessaire)
Méthode F() :
```code
Produit.objects.filter(prix__gt=F('promo'))
```
Compare les champs prix et promo directement dans SQL.

F() : modifier plusieurs champs d'un coup
Modèle :
```code
class Stock(models.Model):
    nom = models.CharField(max_length=100)
    quantite = models.IntegerField()
```
Objet :
```code
p = Stock.objects.get(id=3)
```
Méthode F() :
```code
Stock.objects.filter(id=3).update(quantite=F('quantite') - 5)
```
Enlève 5 unités au stock directement dans SQL.

F() : manipuler un champ directement dans la base
Modèle :
```code
class Article(models.Model):
    titre = models.CharField(max_length=255)
    nbre_vues = models.IntegerField(default=0)
```
Objet :
```code
article = Article.objects.get(id=1)
```
Méthode F() :
```code
Article.objects.filter(id=1).update(nbre_vues=F('nbre_vues') + 1)
```
Augmente la valeur de nbre_vues dans la base SQL, sans charger l'objet dans Python.

Q() : faire un OR entre conditions
Modèle :
```code
class Article(models.Model):
    titre = models.CharField(max_length=255)
    contenu = models.TextField()
```
Objet : (pas nécessaire)
Méthode Q() :
```code
Article.objects.filter(Q(titre__icontains="django") | Q(contenu__icontains="django"))
```

Q() : faire un AND complexe
Modèle :
```code
class Article(models.Model):
    est_pub = models.BooleanField(default=False)
    nbre_vues = models.IntegerField(default=0)
```
Méthode Q() :
```code
Article.objects.filter(Q(est_pub=True) & Q(nbre_vues__gt=100))
```
Filtre : publié ET plus de 100 vues.

Q() : faire un NOT (exclusion)
Modèle :
```code
class Article(models.Model):
    est_pub = models.BooleanField(default=False)
```
Méthode Q() :
```code
Article.objects.filter(~Q(est_pub=True))
```
Renvoie tous les articles non publiés."""),
            ("texte", "Les signaux (signals)", """Les signaux en Django

Définition
Un signal permet d'exécuter automatiquement une fonction quand un événement se produit dans l'application : un objet est enregistré, un objet est supprimé, un utilisateur se connecte…
• L'émetteur (sender) est ce qui déclenche l'événement, par exemple un modèle.
• Le récepteur (receiver) est la fonction qui réagit à cet événement.

Les principaux signaux
""" + tableau(
                ("Signal", "Envoyé quand", "Module"),
                ("pre_save", "Juste avant l'enregistrement d'un objet (save())", "django.db.models.signals"),
                ("post_save", "Juste après l'enregistrement (created=True si c'est une création)", "django.db.models.signals"),
                ("pre_delete", "Juste avant la suppression d'un objet", "django.db.models.signals"),
                ("post_delete", "Juste après la suppression d'un objet", "django.db.models.signals"),
                ("m2m_changed", "Quand une relation ManyToMany change", "django.db.models.signals"),
                ("request_started / request_finished", "Au début / à la fin d'une requête HTTP", "django.core.signals"),
                ("user_logged_in / user_logged_out", "À la connexion / à la déconnexion", "django.contrib.auth.signals"),
                ("user_login_failed", "Quand une connexion échoue", "django.contrib.auth.signals"),
            ) + """

Syntaxe :
```syntaxe
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=MonModele)
def ma_fonction(sender, instance, created, **kwargs):
    ...
```
• sender → le modèle qui envoie le signal
• instance → l'objet qui vient d'être enregistré
• created → True si l'objet vient d'être créé (seulement pour post_save)
• **kwargs → obligatoire : Django peut envoyer d'autres arguments

Ex : créer automatiquement un profil pour chaque nouvel utilisateur
models.py
```code
from django.conf import settings
from django.db import models

class Profil(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
```
signals.py
```code
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Profil

@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def creer_profil(sender, instance, created, **kwargs):
    if created:
        Profil.objects.create(user=instance)
```
apps.py : les signaux doivent être chargés au démarrage de l'application
```code
from django.apps import AppConfig

class BlogappConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "blogapp"

    def ready(self):
        from . import signals  # charge les récepteurs
```

Ex : remplir le slug juste avant l'enregistrement (pre_save)
```code
from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.utils.text import slugify
from .models import Articles

@receiver(pre_save, sender=Articles)
def remplir_slug(sender, instance, **kwargs):
    if not instance.slug:
        instance.slug = slugify(instance.titre)
```

Ex : réagir à la connexion d'un utilisateur
```code
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

@receiver(user_logged_in)
def apres_connexion(sender, request, user, **kwargs):
    print(f"{user.username} vient de se connecter")
```

⚠️ À savoir
• QuerySet.update() et bulk_create() n'appellent pas save() : les signaux pre_save et post_save ne sont pas envoyés.
• Le récepteur s'exécute pendant la même requête : garde son code court et rapide.
• Si la logique ne concerne qu'un seul modèle, une méthode save() dans le modèle est souvent plus simple. Les signaux sont utiles pour relier des applications différentes (exemple : l'application des comptes et l'application des profils)."""),
        ],
    },
    {
        "titre": "Django 9 · L'authentification avec des vues fonctions",
        "lecons": [
            ("texte", "Les fichiers à importer et la connexion", """Créations manuelles des vues de connexion, déconnexion, changement de mot de passe et réinitialisation de mot de passe.

🔹 1. Méthode classique (Function-Based Views)
Avec des views classiques, tu contrôles les redirections avec redirect() ou HttpResponseRedirect.
Exemple des cas courants :

Les fichiers à importer
```code
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
```

🔐 1. login.html — Connexion : la view
```code
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate
from django.contrib.auth import login

def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("dashboard")  # redirection après connexion
    return render(request, "registration/login.html")
```

Notre page HTML de notre view de connexion
```html
{% extends "PageBase.html" %}
{% block contenu %}
<h1>La page de connexion</h1>
<form action="" method="post">
    {% csrf_token %}
    <label for="username">Your name :</label>
    <input type="text" id="username" name="username">
    <label for="password">Your password :</label>
    <input type="password" id="password" name="password">
    <button type="submit">envoyer</button>
</form>
{% endblock %}
```

Une page de connexion dont les champs dépendent du fichier forms.py :
```code
def Loginview(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                return redirect("success")
    else:
        form = LoginForm()
    return render(request, "registration/login.html", {"form": form})
```"""),
            ("texte", "La déconnexion et le changement de mot de passe", """🔓 2. logout.html — Déconnexion
```code
# Déconnexion
from django.contrib.auth import logout

def logout_view(request):
    logout(request)
    return redirect("login")  # redirection après déconnexion
```

🔑 3. password_change_form.html — Changer mot de passe
```code
# Changement de mot de passe
def password_change_view(request):
    if request.method == "POST":
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # garde la session active
            return redirect("password_change_done")  # redirection après succès
    else:
        form = PasswordChangeForm(request.user)
    return render(request, "registration/password_change_form.html", {"form": form})
```"""),
            ("texte", "La réinitialisation du mot de passe", """Pour faire la réinitialisation du mot de passe

Les fichiers à importer
```code
from django.contrib.auth.forms import PasswordResetForm, SetPasswordForm
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str
from django.core.mail import send_mail
```

```code
# Demande de réinitialisation (envoi d'email)
def password_reset_request_view(request):
    if request.method == "POST":
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            users = User.objects.filter(email=email)
            if users.exists():
                for user in users:
                    # Django gère normalement l'email via PasswordResetView,
                    # mais ici on montre une logique simplifiée
                    send_mail(
                        subject="Réinitialisation de mot de passe",
                        message="Cliquez sur le lien pour réinitialiser votre mot de passe.",
                        from_email="admin@monsite.com",
                        recipient_list=[user.email],
                    )
            return redirect("password_reset_done")
    else:
        form = PasswordResetForm()
    return render(request, "registration/password_reset_form.html", {"form": form})
```

```code
# Confirmation (nouveau mot de passe après lien reçu)
def password_reset_confirm_view(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user and default_token_generator.check_token(user, token):
        if request.method == "POST":
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                return redirect("password_reset_complete")
        else:
            form = SetPasswordForm(user)
        return render(request, "registration/password_reset_confirm.html", {"form": form})
    else:
        return redirect("password_reset_invalid")  # page optionnelle
```

```code
# Pages finales
def password_reset_done_view(request):
    return render(request, "registration/password_reset_done.html")

def password_reset_complete_view(request):
    return render(request, "registration/password_reset_complete.html")
```"""),
        ],
    },
    {
        "titre": "Django 10 · L'authentification avec les vues de Django",
        "lecons": [
            ("texte", "Les vues de connexion basées sur les classes", """🔹 2. Méthode avec Classes (Class-Based Views)
Django fournit des views génériques dans django.contrib.auth.views. Elles ont déjà des redirections par défaut, mais tu peux les personnaliser avec success_url ou next_page.

Les fichiers à importer
```code
from django.urls import reverse_lazy
from django.contrib.auth.views import (
    LoginView, LogoutView,
    PasswordChangeView, PasswordChangeDoneView,
    PasswordResetView, PasswordResetDoneView,
    PasswordResetConfirmView, PasswordResetCompleteView,
)
```

🔐 1. login.html — Connexion
```code
# Connexion
class CustomLoginView(LoginView):
    template_name = "registration/login.html"
    redirect_authenticated_user = True
    next_page = reverse_lazy("dashboard")  # redirection après connexion
```
Paramètres utilisés pour la redirection de LoginView (Django 5.2), dans cet ordre :
• next (dans l'URL) → priorité absolue.
• next_page (dans la vue) → si next n'existe pas.
• LOGIN_REDIRECT_URL (dans settings.py) → si ni next ni next_page ne sont définis.
LogoutView utilise aussi next_page (ou LOGOUT_REDIRECT_URL).

🔓 2. logout.html — Déconnexion
```code
# Déconnexion
class CustomLogoutView(LogoutView):
    next_page = reverse_lazy("login")  # redirection après déconnexion
```

🔑 3. password_change_form.html — Changer mot de passe
```code
class CustomPasswordChangeView(PasswordChangeView):
    template_name = "registration/password_change_form.html"
    success_url = reverse_lazy("password_change_done")  # redirection après succès

class CustomPasswordChangeDoneView(PasswordChangeDoneView):
    template_name = "registration/password_change_done.html"
```

```code
# Réinitialisation du mot de passe
class CustomPasswordResetView(PasswordResetView):
    template_name = "registration/password_reset_form.html"
    email_template_name = "registration/password_reset_email.html"
    success_url = reverse_lazy("password_reset_done")

class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = "registration/password_reset_done.html"

class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "registration/password_reset_confirm.html"
    success_url = reverse_lazy("password_reset_complete")

class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "registration/password_reset_complete.html"
```
👉 Ici, tu utilises success_url ou next_page pour définir la redirection."""),
            ("texte", "Les URL, vues et templates fournis par Django", """L'application d'authentification de Django : les vues créées automatiquement par Django.
""" + tableau(
                ("Nom de l'URL", "Chemin", "Description"),
                ("Connexion", "/login/", "Page de connexion de l'utilisateur"),
                ("Déconnexion", "/logout/", "Page de déconnexion de l'utilisateur"),
                ("Mot de passe modifié", "/password_change/", "Formulaire pour changer le mot de passe (utilisateur authentifié)"),
                ("Confirmation de changement de mot de passe", "/password_change/done/", "Message de confirmation après modification du mot de passe"),
                ("Réinitialisation du mot de passe", "/password_reset/", "Formulaire pour demander la réinitialisation du mot de passe"),
                ("Email de réinitialisation envoyé", "/password_reset/done/", "Message confirmant l'envoi de l'email de réinitialisation"),
                ("Confirmation de réinitialisation", "/reset/<uidb64>/<token>/", "Lien unique pour réinitialiser le mot de passe (avec identifiant et jeton)"),
                ("Réinitialisation terminée", "/reset/done/", "Message de confirmation après la réinitialisation du mot de passe"),
            ) + """

Les fichiers HTML doivent avoir exactement ces noms :
""" + tableau(
                ("Nom de l'URL", "Vue Django", "Template attendu"),
                ("Connexion", "LoginView", "registration/login.html"),
                ("Déconnexion", "LogoutView", "registration/logged_out.html"),
                ("Mot de passe modifié", "PasswordChangeView", "registration/password_change_form.html"),
                ("Confirmation de changement de mot de passe", "PasswordChangeDoneView", "registration/password_change_done.html"),
                ("Réinitialisation du mot de passe", "PasswordResetView", "registration/password_reset_form.html"),
                ("Email de réinitialisation envoyé", "PasswordResetDoneView", "registration/password_reset_done.html"),
                ("Confirmation de réinitialisation", "PasswordResetConfirmView", "registration/password_reset_confirm.html"),
                ("Réinitialisation du mot de passe est complète.", "PasswordResetCompleteView", "registration/password_reset_complete.html"),
            )),
            ("texte", "Les templates de l'authentification", """L'ensemble des templates des vues de connexion, déconnexion et changement de mot de passe.

🔐 1. login.html — Connexion
```html
<h2>Connexion</h2>

<form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Se connecter</button>
</form>

<p>
    <a href="{% url 'password_reset' %}">Mot de passe oublié ?</a>
</p>
```

🔓 2. logged_out.html — Déconnexion
```html
<h2>Vous êtes déconnecté</h2>

<p><a href="{% url 'login' %}">Se reconnecter</a></p>
```

🔑 3. password_change_form.html — Changer mot de passe
```html
<h2>Changer mon mot de passe</h2>

<form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Valider</button>
</form>
```

✔ 4. password_change_done.html — Mot de passe changé
```html
<h2>Mot de passe modifié avec succès</h2>

<p><a href="/">Retour à l'accueil</a></p>
```

5. password_reset_form.html — Demander une réinitialisation
```html
<h2>Réinitialiser mon mot de passe</h2>

<form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Envoyer le lien</button>
</form>
```

📧 6. password_reset_done.html — Email envoyé
```html
<h2>Email envoyé</h2>

<p>Vérifiez votre email pour continuer.</p>
```

7. password_reset_confirm.html — Nouveau mot de passe (sur lien envoyé)
```html
<h2>Créer un nouveau mot de passe</h2>

<form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Changer</button>
</form>
```

🎉 8. password_reset_complete.html — Réinitialisation réussie
```html
<h2>Mot de passe réinitialisé</h2>

<p>
    <a href="{% url 'login' %}">Se connecter</a>
</p>
```"""),
            ("texte", "Les redirections après connexion et déconnexion", """Explication détaillée et pratique, cas par cas, pour gérer les redirections après connexion, déconnexion, changement de mot de passe et réinitialisation (paramètre next, LOGIN_REDIRECT_URL, messages, etc.).

Login — rediriger après connexion
Exemple simple (utiliser la vue intégrée mais configurer settings.py) :
```code
LOGIN_REDIRECT_URL = '/'          # redirection par défaut après login
LOGIN_URL = '/accounts/login/'    # où envoyer les utilisateurs non authentifiés
```

Logout — rediriger après déconnexion
Exemple simple (utiliser la vue intégrée mais configurer settings.py) :
```code
LOGOUT_REDIRECT_URL = '/'         # redirection par défaut après LOGOUT
```"""),
        ],
    },
    {
        "titre": "Django 11 · L'inscription des utilisateurs",
        "lecons": [
            ("texte", "L'inscription avec une vue basée sur une fonction", """La page d'inscription des utilisateurs : la méthode basée sur une fonction.

✅ ÉTAPE 1 : Créer un formulaire d'inscription
La méthode la plus simple :
Créer un fichier forms.py dans ton application (blogapp par exemple) :
```code
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
```
Django va gérer automatiquement :
• validation des mots de passe
• confirmation
• erreurs
• création d'utilisateur

✅ ÉTAPE 2 : Créer la vue d'inscription
Dans views.py :
```code
from django.shortcuts import render, redirect
from .forms import RegisterForm

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')   # après inscription → login
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})
```

✅ ÉTAPE 3 : Créer l'URL de l'inscription
Dans blogapp/urls.py :
```code
from django.urls import path
from .views import register

urlpatterns = [
    path("register/", register, name="register"),
]
```

✅ ÉTAPE 4 : Créer le template HTML
Crée un fichier :
blogapp/templates/registration/register.html
Contenu :
```html
<h2>Créer un compte</h2>
<form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">S'inscrire</button>
</form>
<p>Déjà un compte ?
    <a href="{% url 'login' %}">Connexion</a>
</p>
```

🧪 ÉTAPE 5 : Ajouter le lien dans ton menu
Dans ton navbar :
```html
{% if not user.is_authenticated %}
    <li><a href="{% url 'register' %}">Inscription</a></li>
{% endif %}
```"""),
            ("texte", "L'inscription avec une vue basée sur une classe", """Le formulaire d'inscription basé sur une classe.

🚀 Voici une vue CBV pour l'inscription (signup)
views.py
```code
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.contrib.auth.forms import UserCreationForm

class SignupView(CreateView):
    form_class = UserCreationForm
    template_name = "registration/signup.html"
    success_url = reverse_lazy("login")
```

🛣️ urls.py (de ton app blogapp)
```code
from django.urls import path
from .views import SignupView

urlpatterns = [
    path("signup/", SignupView.as_view(), name="signup"),
]
```

🖥️ Template (registration/signup.html)
```html
<h2>Créer un compte</h2>

<form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">S'inscrire</button>
</form>
```

🧭 Navigation (dans ton menu)
```html
{% if user.is_authenticated %}
    <li>{{ user.username }}</li>
    <li>
        <form action="{% url 'logout' %}" method="post">
            {% csrf_token %}
            <button type="submit" class="link-style">Déconnecter</button>
        </form>
    </li>
{% else %}
    <li><a href="{% url 'login' %}">Connexion</a></li>
    <li><a href="{% url 'signup' %}">Inscription</a></li>
{% endif %}
```"""),
            ("texte", "UserCreationForm et AuthenticationForm", """UserCreationForm avec une vue basée sur une fonction
```code
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import render, redirect

def inscription(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'inscription.html', {'form': form})
```

AuthenticationForm
Exemple COMPLET — Connexion utilisateur (FBV)
```code
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login
from django.shortcuts import render, redirect

def connexion(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():                  # 🔐 validation
            user = form.get_user()           # ✅ utilisateur authentifié
            login(request, user)             # connexion
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})
```"""),
        ],
    },
    {
        "titre": "Django 12 · Récapitulatif de l'authentification et projet",
        "lecons": [
            ("texte", "Les outils de l'authentification Django", """Un tableau clair et complet qui regroupe les principaux « outils / formules / composants » de l'authentification Django, avec leur rôle exact, où ils s'utilisent, et dans quel cas.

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
            ("texte", "GitHub : publier son projet", """GIT-HUB
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin git@github.com:...
git push -u origin main
```"""),
            ("texte", "Créer une page d'inscription : les différentes méthodes", """Créer une page d'inscription avec Django

1. Les différentes manières de créer une page d'inscription en Django
Il existe 4 grandes familles de méthodes :

A. FBV (Function-Based Views)
• FBV + Formulaire HTML manuel
• FBV + Django Forms (forms.Form)
• FBV + Django ModelForm (forms.ModelForm)

B. CBV (Class-Based Views)
• CBV générique : FormView
• CBV générique : CreateView
• CBV personnalisée (classique)
• CBV basée sur les vues d'auth Django : UserCreationForm + CreateView"""),
            ("texte", "Projet : créer un blog", """Objectif de ce projet : créer un blog où :
1. Les utilisateurs peuvent s'inscrire et se connecter.
2. Les utilisateurs connectés peuvent créer des articles de blog.
3. Les utilisateurs connectés peuvent modifier et supprimer leurs propres articles.
4. Tout le monde (connecté ou non) peut lire les articles.
5. Seuls les utilisateurs connectés (autres que l'auteur de l'article) peuvent commenter les articles.
6. Chaque utilisateur aura une page de profil simple (nous verrons plus tard).

Nous allons commencer par la base : mettre en place le projet et gérer l'inscription et la connexion des utilisateurs. On va garder ça TRÈS simple pour bien comprendre."""),
        ],
    },
]
