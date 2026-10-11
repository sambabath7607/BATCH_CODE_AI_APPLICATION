"""Formation Django, chapitres 1 à 6 : contenu repris de la présentation « django_mot_cles_et_queryset »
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
            ("texte", "Présentation de la formation et objectifs pédagogiques", """Développer un projet Django : de l'environnement virtuel à la mise en forme du site
Guide complet pour créer et styliser une application web efficacement.

Plan de la présentation :
• Mise en place de l'environnement de travail
• Premiers pas avec Django
• Configuration et lancement du serveur de développement
• Développement des vues, templates et applications
• Structuration et mise en forme du site Django

Maîtrise du framework Django
La formation accompagne les débutants dans l'apprentissage complet du framework Django, de la configuration à la mise en forme finale du site.

Gestion d'environnement virtuel
Les apprenants découvrent comment gérer un environnement virtuel pour isoler les dépendances et faciliter le développement web.

Déploiement de projet fonctionnel
La formation permet d'acquérir les compétences nécessaires pour déployer un projet Django fonctionnel prêt à être utilisé."""),
            ("texte", "Création de l'environnement virtuel pour Python", """Isolation des dépendances
Les environnements virtuels isolent les dépendances, évitant ainsi les conflits entre différentes versions de bibliothèques dans les projets Python.

Commande venv standard
La commande venv est le standard actuel, offrant une méthode simple et efficace pour créer des environnements virtuels en Python.

Adoption professionnelle
En 2023, plus de 90% des développeurs Python professionnels utilisent des environnements virtuels pour garantir portabilité et stabilité des applications."""),
            ("texte", "Installation de Django avec pip et gestion des dépendances", """Installation via pip
Django s'installe facilement grâce au gestionnaire de paquets pip, simplifiant l'ajout des bibliothèques Python nécessaires.

Gestion des dépendances
Fixer les versions dans requirements.txt garantit compatibilité et stabilité du projet Django.

Déploiement et réplication
Le fichier requirements.txt facilite le déploiement et la réplication d'environnements de développement."""),
            ("texte", "Création du fichier requirements.txt et résolution des erreurs courantes", """Importance du fichier requirements.txt
Le fichier requirements.txt assure la portabilité en listant toutes les librairies nécessaires au projet.

Erreurs courantes rencontrées
Les incompatibilités de versions et les oublis de dépendances sont des erreurs fréquentes lors de la création du fichier.

Gestion et validation rigoureuses
Une gestion rigoureuse et une validation régulière réduisent les problèmes et améliorent la collaboration entre développeurs."""),
            ("texte", "Création d'un projet Django depuis la ligne de commande", """Commande startproject
La commande "django-admin startproject" crée rapidement la structure de base d'un projet Django conforme aux bonnes pratiques.

Structure projet initiale
La structure générée sert de fondation standardisée pour le développement des applications Django.

Simplicité et intégration CI/CD
Cette méthode est appréciée pour sa simplicité et sa compatibilité avec les processus d'intégration continue et déploiement continu."""),
            ("texte", "Comprendre la structure d'un projet Django", """Composants clés du projet
Le projet Django inclut un répertoire principal, des fichiers de configuration importants et des applications modulaires.

Modularité et maintenabilité
La séparation claire des composants améliore la modularité et facilite la maintenance du code sur le long terme.

Architecture pour 2024
Cette architecture reste une référence pour un développement web pythonique flexible et intégrable avec d'autres services."""),
        ],
    },
    {
        "titre": "Django 2 · Serveur de développement, vues, templates et applications",
        "lecons": [
            ("texte", "Lancer le serveur de développement Django", """Serveur intégré Django
Django offre un serveur de développement intégré pour tester rapidement les applications localement.

Commande Runserver
La commande 'python manage.py runserver' lance facilement le serveur de développement Django.
```bash
python manage.py runserver
```

Détection d'erreurs locale
Le serveur local permet aux développeurs de détecter et corriger rapidement les erreurs avant déploiement."""),
            ("texte", "Configurer le projet dans l'IDE PyCharm", """Intégration avec Django
PyCharm intègre la gestion automatique des environnements virtuels et facilite l'exécution des serveurs Django.

Débogage simplifié
Le débogueur intégré de PyCharm permet d'identifier rapidement les erreurs lors du développement.

Productivité accrue
La configuration dans PyCharm réduit les erreurs et accélère le développement en équipe."""),
            ("texte", "Gestion des chemins d'URL et présentation du paramètre APPEND_SLASH", """Fonction du paramètre APPEND_SLASH
APPEND_SLASH redirige automatiquement les URLs manquant un slash final vers la bonne adresse, évitant les erreurs 404.

Amélioration de l'expérience utilisateur
Cette fonctionnalité améliore la navigation en réduisant les erreurs et en assurant des routes URL robustes pour les utilisateurs.

Impact en production
APPEND_SLASH empêche environ 10% des requêtes erronées sur des sites Django en production, renforçant la fiabilité du site."""),
            ("texte", "Créer une vue et l'associer à un chemin d'URL", """Rôle des vues Django
Les vues traitent les requêtes HTTP et retournent des réponses dynamiques ou statiques aux utilisateurs.

Association vue et URL
Associer une vue à un chemin d'URL est essentiel pour garantir une navigation efficace dans une application web Django.

Types de vues dans Django
La majorité des projets commencent avec des vues fonctionnelles avant d'adopter des vues basées sur les classes pour plus de fonctionnalités."""),
            ("texte", "Créer et intégrer un template HTML", """Génération de pages dynamiques
Le moteur de templates Django crée des pages HTML dynamiques en combinant structure et contenu efficacement.

Séparation des préoccupations
L'intégration de templates améliore la maintenabilité en séparant clairement contenu, structure et logique de présentation.

Accessibilité pour développeurs back-end
La gestion front-end via templates Django est désormais standard et accessible aux développeurs back-end Python."""),
            ("texte", "Insérer et afficher des données dans un template", """Dynamisme des templates
Les templates Django affichent dynamiquement des données provenant des vues ou bases de données, enrichissant l'expérience utilisateur.

Simplicité et sécurité
Le langage de templates Django est simple à utiliser et protège contre l'injection de code malveillant dans les applications web.

Prévention des vulnérabilités
Django réduit les risques de vulnérabilités web critiques, notamment les injections, qui représentent plus de 60% des failles mondiales."""),
            ("texte", "Créer une application et définir ses propres URL", """Architecture modulaire Django
Django utilise une architecture modulaire avec plusieurs applications indépendantes dans un même projet.

Applications avec URLs propres
Chaque application possède ses propres URLs, simplifiant la gestion et l'extensibilité du site web.

Collaboration et responsabilités claires
Cette organisation facilite la division des responsabilités et améliore la collaboration en équipe."""),
            ("texte", "Développer les vues principales du blog et des articles", """Gestion du contenu dynamique
Les vues de blog et d'articles permettent de gérer efficacement le contenu et les interactions des utilisateurs dans Django.

Modèle MVC appliqué
Ces vues suivent le modèle MVC, contrôlant l'accès aux données et leur affichage via des templates adaptés.

Optimisation des requêtes
L'optimisation des requêtes est essentielle pour améliorer la performance, impactant 60% des sites web populaires."""),
            ("texte", "Ajouter un fichier CSS pour la mise en forme du site", """Séparation style et structure
Utiliser un fichier CSS externe permet de séparer le style du contenu HTML pour un code plus clair et maintenable.

Gestion des fichiers statiques Django
Django gère efficacement les fichiers statiques comme les CSS grâce à une configuration adaptée.

Utilisation de frameworks CSS
Les frameworks CSS populaires, tels que Bootstrap, accélèrent le design avec compatibilité multi-navigateurs.

Conclusion : Maîtriser le développement complet d'un projet Django"""),
        ],
    },
    {
        "titre": "Django 3 · Les formulaires HTML classiques (sans forms.py)",
        "lecons": [
            ("texte", "Formulaire HTML classique sans forms.py", """Formulaires en Django : ici on va commencer par les formulaires classiques.

Avec forms html
Il s'agit d'un formulaire HTML classique, sans utiliser les classes de formulaire de Django (forms.py). Les données saisies sont récupérées manuellement avec request.POST. Comme Django ne gère pas automatiquement la validation ni l'affichage des erreurs dans ce cas, ces opérations doivent être codées à la main, directement dans la vue et le template.

🧾 Formulaire HTML classique sans forms.py dans Django
Un formulaire HTML classique dans Django est un formulaire écrit manuellement en HTML, sans utiliser les classes de formulaire fournies par Django (forms.Form ou forms.ModelForm). Dans ce cas, la récupération des données, la validation et l'affichage des erreurs sont entièrement gérés à la main dans la vue et le template.

⚙️ Fonctionnement
Création du formulaire : le formulaire est codé directement en HTML dans le template (.html), avec des balises <form>, <input>, <textarea>, etc.
Récupération des données : dans la vue Django (dans views.py), on utilise request.POST.get("nom_du_champ") pour récupérer les données envoyées par l'utilisateur.
Validation manuelle : on vérifie chaque champ avec des conditions if, par exemple :
```code
if not sujet:
    erreurs["sujet"] = "Le sujet est obligatoire."
```
Affichage des erreurs : les erreurs sont transmises au template via le contexte, et affichées manuellement à côté des champs concernés.

✅ Avantages
• Contrôle total sur le HTML et le rendu visuel.
• Utile pour des formulaires simples ou très personnalisés.
• Pas besoin de créer une classe Python pour chaque formulaire.

❌ Inconvénients
• Validation répétitive et manuelle (beaucoup de code).
• Risque d'oublier des vérifications importantes (ex. : injection, formats invalides).
• Pas de protection automatique contre les erreurs de saisie.
• Pas de génération automatique des champs."""),
            ("texte", "Notes et étapes à suivre", """📝 NOTES — Formulaire HTML sans forms.py (Django)

🎯 Principe général
• Le formulaire est écrit en HTML pur
• Django ne valide rien automatiquement
• On récupère les données via request.POST
• Toute la validation est manuelle

⚠️ Limites importantes (note importante)
❌ Pas de cleaned_data
❌ Pas de validation automatique
❌ Pas recommandé pour l'authentification
✅ Acceptable pour formulaires simples (contact, feedback)

✅ ÉTAPES À SUIVRE (à apprendre par cœur)

1️⃣ Créer le formulaire HTML
• Utiliser <form method="post">
• Ajouter {% csrf_token %}
• Chaque champ doit avoir un name

2️⃣ Créer la vue Django
• Vérifier request.method == "POST"
• Récupérer les données avec request.POST.get()
• Faire la validation manuellement
• Renvoyer une page de succès ou d'erreur

3️⃣ Créer l'URL
• Lier l'URL à la vue
• Donner un name à l'URL (bonne pratique)"""),
            ("texte", "Exemple : le fichier HTML et la vue", """Le fichier html
```html
<form method="post">
    {% csrf_token %}

    <label>Nom</label>
    <input type="text" name="nom">

    <label>Email</label>
    <input type="email" name="email">

    <label>Message</label>
    <textarea name="message"></textarea>

    <button type="submit">Envoyer</button>
</form>
```

Le fichier view
```code
from django.shortcuts import render

def contact_view(request):
    if request.method == "POST":
        nom = request.POST.get("nom")
        email = request.POST.get("email")
        message = request.POST.get("message")

        # Ici tu peux faire ce que tu veux :
        # - enregistrer en base
        # - envoyer un email
        # - Validation personnaliser
        # - Afficher une page HTML personnalisée
        # - Afficher un message de succès dans la même page
        # - afficher une page de succès
        return render(request, "success.html", {
            "nom": nom
        })
    return render(request, "contact.html")
```"""),
            ("texte", "Les options : validation, base de données et email", """LES OPTIONS QUE VOUS POUVEZ AJOUTER :
• enregistrer en base
• envoyer un email
• validation personnalisée
• afficher une page HTML personnalisée
• afficher un message de succès dans la même page

✅ 1. Ajouter une validation manuelle
Avant d'enregistrer ou d'envoyer l'email, tu peux vérifier :
```code
erreurs = {}
if not nom:
    erreurs["nom"] = "Le nom est obligatoire."
if "@" not in email:
    erreurs["email"] = "Adresse email invalide."
if len(message) < 10:
    erreurs["message"] = "Le message est trop court."
if erreurs:
    return render(request, "contact.html", {
        "erreurs": erreurs, "nom": nom, "email": email,
        "message": message,
    })
```

✅ 2. Enregistrer en base de données
Tu peux créer un modèle ContactMessage dans models.py :
```code
class ContactMessage(models.Model):
    nom = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    date_envoye = models.DateTimeField(auto_now_add=True)
```
Dans le fichier view
```code
from .models import ContactMessage
ContactMessage.objects.create(nom=nom, email=email, message=message)
```

✅ 3. Envoyer un email
Tu peux utiliser send_mail :
```code
from django.core.mail import send_mail

send_mail(
    subject=f"Nouveau message de {nom}",
    message=message,
    from_email=email,
    recipient_list=["tonadresse@exemple.com"],
    fail_silently=False,
)
```"""),
            ("texte", "Les options : page personnalisée, message de succès et erreurs", """✅ 4. Afficher une page HTML personnalisée
Tu peux rendre une page de confirmation avec le nom de la personne :
```code
return render(request, "success.html", {"nom": nom})
```
Ou même rediriger vers une autre URL :
```code
from django.shortcuts import redirect
return redirect("merci")  # si tu as une URL nommée "merci"
```

5. Afficher un message de succès dans la même page
Si tu ne veux pas rediriger, tu peux faire :
```code
return render(request, "contact.html", {
    "success": True,
    "nom": nom
})
```
Et dans le template :
```html
{% if success %}
Merci {{ nom }}, votre message a été envoyé !
{% endif %}
```

4️⃣ Template HTML avec affichage des erreurs
📁 contact.html
```html
<form method="post">
    {% csrf_token %}

    <label>Nom</label><br>
    <input type="text" name="nom" value="{{ valeurs.nom|default:'' }}">
    <div style="color:red">{{ erreurs.nom }}</div><br>

    <label>Email</label><br>
    <input type="email" name="email" value="{{ valeurs.email|default:'' }}">
    <div style="color:red">{{ erreurs.email }}</div><br>

    <label>Message</label><br>
    <textarea name="message">{{ valeurs.message|default:'' }}</textarea>
    <div style="color:red">{{ erreurs.message }}</div><br>

    <button type="submit">Envoyer</button>
</form>
```"""),
        ],
    },
    {
        "titre": "Django 4 · Les formulaires avec forms.Form",
        "lecons": [
            ("texte", "forms.Form avec une vue basée sur une fonction", """Avec forms.Form
Tu définis une classe de formulaire dans forms.py. Django gère la validation et l'affichage.

Le fichier forms.py
```code
from django import forms

class ContactForm(forms.Form):
    nom = forms.CharField(max_length=50, label="Nom")
    email = forms.EmailField(label="Email")
    message = forms.CharField(widget=forms.Textarea, label="Message")
```

Le fichier views.py
```code
from django.shortcuts import render
from .forms import ContactForm

def contact_view(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            nom = form.cleaned_data["nom"]
            return render(request, "success.html", {"nom": nom})
    else:
        form = ContactForm()
    return render(request, "contact.html", {"form": form})
```

Le fichier HTML
```html
<h2>Formulaire de contact</h2>
<form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Envoyer</button>
</form>
{% if form.errors %}
    <div style="color:red;">
        {{ form.errors }}
    </div>
{% endif %}
```"""),
            ("texte", "Les vues basées sur les classes (CBV) et les formulaires HTML", """CBV
Tous les exemples qu'on a faits en haut étaient des vues basées sur des fonctions. Dans cette partie, nous allons voir des exemples pour les vues basées sur les classes. On va travailler avec la même page HTML que pour les FBV.

Avec forms html
Les CBV simples (View, TemplateView) acceptent les formulaires HTML classiques parce qu'elles ne dépendent ni d'un forms.py ni d'un modèle : tout est géré par tes méthodes get() et post().

✔️ Compatible avec les CBV simples
Les CBV suivantes acceptent parfaitement un formulaire HTML classique :
🔹 View
🔹 TemplateView
Pourquoi ? Parce que tu écris toi-même les méthodes :
• get() → afficher le formulaire
• post() → traiter request.POST
Exemple :
```code
class ContactView(TemplateView):
    template_name = "contact.html"

    def post(self, request):
        nom = request.POST.get("nom")
        # validation manuelle
        return render(request, "success.html")
```

📘 TABLEAU 1 — Compatibilité des formulaires HTML classiques
""" + tableau(
                ("Type de vue Django", "Compatible avec formulaire HTML classique", "Pourquoi"),
                ("FBV (Function-Based View) def ma_vue(request):", "✅ OUI", "Contrôle total : validation, logique, affichage écrits à la main"),
                ("View (CBV simple)", "✅ OUI", "Tu écris toi-même get() et post()"),
                ("TemplateView", "✅ OUI", "Même principe que View, très flexible"),
                ("FormView", "⚠️ PARTIELLEMENT", "Prévu pour forms.py, pas naturel pour HTML pur"),
                ("CreateView", "❌ NON", "Nécessite un ModelForm ou fields"),
                ("UpdateView", "❌ NON", "Fonctionne uniquement avec un modèle"),
                ("DeleteView", "❌ NON", "Basé sur un modèle Django"),
            )),
            ("texte", "Exemple : une View avec un formulaire HTML classique", """Le fichier views.py
```code
class ContactView(View):
    def get(self, request):
        # Affiche le formulaire
        return render(request, "contact.html")

    def post(self, request):
        # Récupération des données du formulaire
        nom = request.POST.get("nom", "").strip()
        email = request.POST.get("email", "").strip()
        message = request.POST.get("message", "").strip()

        # Validation manuelle
        erreurs = {}
        if not nom:
            erreurs["nom"] = "Le nom est obligatoire."
        if "@" not in email:
            erreurs["email"] = "Adresse email invalide."
        if len(message) < 5:
            erreurs["message"] = "Le message doit contenir au moins 5 caractères."

        # Si erreurs → renvoyer le formulaire avec les erreurs
        if erreurs:
            return render(request, "contact.html", {
                "erreurs": erreurs,
                "nom": nom,
                "email": email,
                "message": message,
            })

        # Sinon → page de succès
        return render(request, "success.html", {"nom": nom})
```

Le fichier html
```html
<h1>Contact</h1>
<form method="POST">
    {% csrf_token %}
    <label>Nom :</label>
    <input type="text" name="nom" value="{{ nom|default:'' }}">
    {% if erreurs.nom %}
        <p style="color:red;">{{ erreurs.nom }}</p>
    {% endif %}

    <label>Email :</label>
    <input type="email" name="email" value="{{ email|default:'' }}">
    {% if erreurs.email %}
        <p style="color:red;">{{ erreurs.email }}</p>
    {% endif %}

    <label>Message :</label>
    <textarea name="message">{{ message|default:'' }}</textarea>
    {% if erreurs.message %}
        <p style="color:red;">{{ erreurs.message }}</p>
    {% endif %}

    <button type="submit">Envoyer</button>
</form>
```"""),
            ("texte", "forms.Form avec une vue basée sur une classe (FormView)", """Avec forms.Form
Tu définis une classe de formulaire dans forms.py. Django gère la validation et l'affichage.

1️⃣ Principe général
Dans Django, quand on dit :
Formulaire basé sur forms.py + vue basée sur une classe
cela signifie :
• Le formulaire est défini dans forms.py
• La logique de traitement (GET / POST) est gérée par une Class Based View (CBV)
Django s'occupe :
• de l'affichage
• de la validation
• du nettoyage (cleaned_data)
• des erreurs

Le fichier forms.py : créer un formulaire dans forms.py
```code
from django import forms

class ContactForm(forms.Form):
    nom = forms.CharField(max_length=50, label="Nom")
    email = forms.EmailField(label="Email")
    message = forms.CharField(widget=forms.Textarea, label="Message")
```
👉 Ici :
forms.Form = formulaire non lié à un modèle
Django gère :
• validation
• erreurs
• nettoyage des données

Le fichier views.py
```code
# views.py
from django.views.generic.edit import FormView
from .forms import ContactForm

class ContactView(FormView):
    template_name = "mon_app/formulaire.html"
    form_class = ContactForm
    success_url = "/succes/"
```

Le fichier HTML
```html
<h1>Contact</h1>
<form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Envoyer</button>
</form>
```"""),
        ],
    },
    {
        "titre": "Django 5 · Les formulaires basés sur les modèles (ModelForm)",
        "lecons": [
            ("texte", "Les 3 manières de travailler avec un ModelForm", """🟩 2. Formulaire basé sur un modèle (forms.ModelForm)
👉 Ce formulaire est lié à un modèle Django.
👉 Django peut créer automatiquement un objet dans la base.
👉 Compatible avec CreateView, UpdateView, etc.

🧱 FORMULAIRES BASÉS SUR LES MODÈLES (MODEL-BASED FORMS)
🔢 Combien de manières EXISTENT ?
👉 Il y a exactement 3 manières propres et officielles de travailler avec des formulaires basés sur les modèles."""),
            ("texte", "Méthode 1 : ModelForm + CreateView / UpdateView (recommandé)", """🥇 1️⃣ ModelForm + CreateView / UpdateView (RECOMMANDÉ)

📌 Principe
Tu déclares explicitement ton formulaire dans forms.py

🔁 Chaîne logique
```tableau
models.py
   ↓
forms.py (ModelForm)
   ↓
CreateView / UpdateView
   ↓
HTML
```

📄 Exemple
MODELS.PY
```code
from django.db import models

class Article(models.Model):
    titre = models.CharField(max_length=100)
    contenu = models.TextField(blank=True)
```

forms.py
```code
from django import forms
from .models import Article

class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ['titre', 'contenu']
        widgets = {
            'titre': forms.TextInput(),
            'contenu': forms.Textarea(),
        }
```
✅ Avantages
• contrôle total
• validations personnalisées
• widgets personnalisés
👉 C'est la meilleure pratique

views.py
```code
class ArticleCreateView(CreateView):
    form_class = ArticleForm
    template_name = "article_form.html"
    success_url = "/"
```"""),
            ("texte", "Méthode 2 : modèle + fields (sans forms.py)", """🥈 2️⃣ Modèle + fields (sans forms.py)

📌 Principe
Django crée le ModelForm automatiquement.

🔁 Chaîne logique
```tableau
models.py
   ↓
CreateView (model + fields)
   ↓
HTML
```

📄 Exemple
MODELS.PY
```code
from django.db import models

class Article(models.Model):
    titre = models.CharField(max_length=100)
    contenu = models.TextField(blank=True)
```

VIEWS.py
```code
class ArticleCreateView(CreateView):
    model = Article
    fields = ['titre', 'contenu']
    template_name = "article_form.html"
    success_url = "/"
```
✅ Avantages
• rapide
• peu de fichiers
❌ Limites
• peu flexible
• pas de validation avancée"""),
            ("texte", "Méthode 3 : ModelForm + vue fonctionnelle (FBV)", """🥉 3️⃣ ModelForm + vue fonctionnelle (FBV)

📌 Principe
Même formulaire, mais vue classique (fonction)

🔁 Chaîne logique
```tableau
models.py
   ↓
forms.py (ModelForm)
   ↓
Vue fonctionnelle
   ↓
HTML
```

📄 Exemple
MODELS.PY
```code
from django.db import models

class Article(models.Model):
    titre = models.CharField(max_length=100)
    contenu = models.TextField(blank=True)
```

VIEWS.PY
```code
def article_create(request):
    if request.method == "POST":
        form = ArticleForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("/")
    else:
        form = ArticleForm()
    return render(request, "article_form.html", {"form": form})
```"""),
            ("texte", "Le fichier HTML d'un ModelForm", """📄 LE FICHIER HTML (ModelForm + CreateView)
👉 Le fichier HTML ne crée pas les champs.
👉 Il AFFICHE simplement le formulaire que Django a déjà construit depuis le modèle.

✅ Fichier HTML MINIMAL (le plus utilisé)
```html
<!-- createview.html -->
<h2>Créer un objet</h2>

<form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Enregistrer</button>
</form>
```"""),
        ],
    },
    {
        "titre": "Django 6 · Champs, options, widgets et validateurs",
        "lecons": [
            ("texte", "Les champs d'un formulaire ou d'un modèle", """Les différents champs qu'on peut utiliser dans les formulaires classiques ou dans un modèle :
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
            ("texte", "Les options d'un champ de formulaire", """L'ensemble des différentes OPTIONS que le champ d'un formulaire peut prendre :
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
            ("texte", "Les widgets", """Comprendre l'ensemble des paramètres de widget.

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
            ("texte", "Les attributs HTML dans attrs", """📊 L'ensemble des attributs utilisés dans attrs à l'intérieur d'un widget :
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
            ("texte", "Les validateurs (validators)", """Comprendre tout sur le paramètre validators.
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
            ("texte", "Les paramètres d'IntegerField et de FloatField", """Comprendre l'ensemble des paramètres utilisables à l'intérieur de l'IntegerField.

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
            ("texte", "Les paramètres de DecimalField, BooleanField et DateTimeField", """Comprendre l'ensemble des paramètres utilisables à l'intérieur de DecimalField.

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
        ],
    },
]
