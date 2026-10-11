"""Formation Django : exercices de code et devoirs du projet de blog.

Les exercices s'exécutent dans le navigateur en Python seul (Django n'y est pas disponible) : chacun reproduit en Python
la logique que Django applique (validation, cleaned_data, slug, filtrage, redirection, décorateur).
Clés = numéro du chapitre dans la formation (0 = chapitre 1). SOLUTIONS sert aux tests, pas aux étudiants."""

EXERCICES = {
    1: [
        ("code", "Exercice : simuler APPEND_SLASH",
         "Le paramètre APPEND_SLASH ajoute le slash final quand il manque à une URL.\n"
         "Complétez la fonction ajouter_slash(url) : si l'URL ne se termine pas par « / », elle renvoie l'URL suivie de « / » ; "
         "sinon elle la renvoie telle quelle.",
         "def ajouter_slash(url):\n    # si url ne se termine pas par \"/\", ajoutez-le\n    return url\n\n\n"
         "print(ajouter_slash(\"/articles\"))\nprint(ajouter_slash(\"/contact/\"))\n",
         "/articles/\n/contact/"),
    ],
    2: [
        ("code", "Exercice : la validation manuelle",
         "Comme dans la vue d'un formulaire HTML classique, complétez valider(nom, email, message). Elle renvoie le dictionnaire erreurs :\n"
         "• nom vide → erreurs[\"nom\"] = \"Le nom est obligatoire.\"\n"
         "• email sans « @ » → erreurs[\"email\"] = \"Adresse email invalide.\"\n"
         "• message de moins de 10 caractères → erreurs[\"message\"] = \"Le message est trop court.\"\n"
         "Le programme affiche les erreurs de deux envois.",
         "def valider(nom, email, message):\n    erreurs = {}\n    # ajoutez les trois vérifications ici\n    return erreurs\n\n\n"
         "print(valider(\"\", \"samba.com\", \"Bonjour\"))\nprint(valider(\"Samba\", \"samba@exemple.com\", \"Bonjour à toute l'équipe\"))\n",
         "{'nom': 'Le nom est obligatoire.', 'email': 'Adresse email invalide.', 'message': 'Le message est trop court.'}\n{}"),
    ],
    3: [
        ("code", "Exercice : nettoyer les données (cleaned_data)",
         "Après form.is_valid(), Django range des valeurs nettoyées dans cleaned_data.\n"
         "Complétez nettoyer(donnees) : chaque valeur doit être sans espaces au début et à la fin, et l'email doit être en minuscules.",
         "def nettoyer(donnees):\n    propres = {}\n    for champ, valeur in donnees.items():\n"
         "        # enlevez les espaces ; mettez l'email en minuscules\n        propres[champ] = valeur\n    return propres\n\n\n"
         "print(nettoyer({\"nom\": \"  Samba \", \"email\": \" Samba@Exemple.COM \", \"message\": \" Bonjour \"}))\n",
         "{'nom': 'Samba', 'email': 'samba@exemple.com', 'message': 'Bonjour'}"),
    ],
    5: [
        ("code", "Exercice : les règles d'un DecimalField",
         "Un DecimalField(max_digits=6, decimal_places=2) accepte au plus 2 chiffres après la virgule, "
         "et au plus 4 chiffres avant (6 − 2).\n"
         "Complétez accepte(valeur) : elle reçoit un texte comme \"1234.56\" et renvoie True si les deux règles sont respectées, sinon False.",
         "def accepte(valeur, max_digits=6, decimal_places=2):\n    entier, _, decimales = valeur.partition(\".\")\n"
         "    # comptez les chiffres avant et après le point\n    return False\n\n\n"
         "for v in [\"1234.56\", \"12345.6\", \"12.345\", \"99.9\"]:\n    print(v, accepte(v))\n",
         "1234.56 True\n12345.6 False\n12.345 False\n99.9 True"),
    ],
    6: [
        ("code", "Exercice : fabriquer un slug",
         "slugify transforme un titre en slug pour les URL. Écrivez une version simple : "
         "le titre en minuscules, sans espaces au début et à la fin, et les espaces remplacés par des tirets.",
         "def faire_slug(titre):\n    # minuscules, strip(), puis remplacez \" \" par \"-\"\n    return titre\n\n\n"
         "print(faire_slug(\"  Mon Premier Article Django \"))\n",
         "mon-premier-article-django"),
    ],
    7: [
        ("code", "Exercice : filtrer et trier comme un QuerySet",
         "Sans base de données, reproduisez Article.objects.filter(est_pub=True).order_by(\"-nbre_vues\") sur une liste de dictionnaires.\n"
         "Complétez publies_par_vues(articles) : elle garde les articles publiés et les trie du plus vu au moins vu. "
         "Le programme affiche les titres, puis le nombre de résultats (comme count()).",
         "articles = [\n    {\"titre\": \"Les vues\", \"est_pub\": True, \"nbre_vues\": 120},\n"
         "    {\"titre\": \"Les modèles\", \"est_pub\": False, \"nbre_vues\": 300},\n"
         "    {\"titre\": \"Les formulaires\", \"est_pub\": True, \"nbre_vues\": 450},\n"
         "    {\"titre\": \"Les signaux\", \"est_pub\": True, \"nbre_vues\": 80},\n]\n\n\n"
         "def publies_par_vues(articles):\n    # gardez est_pub == True, puis triez par nbre_vues décroissant\n    return articles\n\n\n"
         "resultat = publies_par_vues(articles)\nfor a in resultat:\n    print(a[\"titre\"])\nprint(len(resultat))\n",
         "Les formulaires\nLes vues\nLes signaux\n3"),
    ],
    9: [
        ("code", "Exercice : la page après connexion",
         "LoginView choisit la page après connexion dans cet ordre : next (dans l'URL), puis next_page (dans la vue), "
         "puis LOGIN_REDIRECT_URL (dans settings.py).\n"
         "Complétez page_apres_connexion() : elle renvoie la première de ces valeurs qui n'est pas vide.",
         "LOGIN_REDIRECT_URL = \"/\"\n\n\ndef page_apres_connexion(next_url, next_page):\n"
         "    # renvoyez next_url s'il existe, sinon next_page, sinon LOGIN_REDIRECT_URL\n    return LOGIN_REDIRECT_URL\n\n\n"
         "print(page_apres_connexion(\"/panier/\", \"/tableau-de-bord/\"))\nprint(page_apres_connexion(\"\", \"/tableau-de-bord/\"))\n"
         "print(page_apres_connexion(\"\", None))\n",
         "/panier/\n/tableau-de-bord/\n/"),
    ],
    10: [
        ("code", "Exercice : vérifier deux mots de passe",
         "UserCreationForm vérifie les deux mots de passe saisis à l'inscription. Complétez verifier(password1, password2), "
         "qui renvoie la liste des erreurs, dans cet ordre :\n"
         "1. « Les deux mots de passe ne correspondent pas. » s'ils sont différents ;\n"
         "2. « Ce mot de passe est trop court. » s'il fait moins de 8 caractères ;\n"
         "3. « Ce mot de passe est entièrement numérique. » s'il ne contient que des chiffres.",
         "def verifier(password1, password2):\n    erreurs = []\n    # 1. les deux mots de passe sont-ils identiques ?\n"
         "    # 2. au moins 8 caractères ?\n    # 3. pas uniquement des chiffres ?\n    return erreurs\n\n\n"
         "print(verifier(\"abc\", \"abd\"))\nprint(verifier(\"12345678\", \"12345678\"))\nprint(verifier(\"Django-2026\", \"Django-2026\"))\n",
         "['Les deux mots de passe ne correspondent pas.', 'Ce mot de passe est trop court.']\n"
         "['Ce mot de passe est entièrement numérique.']\n[]"),
    ],
    11: [
        ("code", "Exercice : un décorateur comme login_required",
         "@login_required protège une vue : un visiteur non connecté est envoyé vers la page de connexion.\n"
         "Complétez le décorateur connexion_requise : si utilisateur[\"connecte\"] vaut False, la vue n'est pas appelée "
         "et le décorateur renvoie « Redirection vers /login/ ».",
         "def connexion_requise(vue):\n    def enveloppe(utilisateur):\n"
         "        # si l'utilisateur n'est pas connecté, renvoyez \"Redirection vers /login/\"\n        return vue(utilisateur)\n"
         "    return enveloppe\n\n\n@connexion_requise\ndef tableau_de_bord(utilisateur):\n    return \"Bienvenue \" + utilisateur[\"nom\"]\n\n\n"
         "print(tableau_de_bord({\"nom\": \"Samba\", \"connecte\": True}))\nprint(tableau_de_bord({\"nom\": \"Visiteur\", \"connecte\": False}))\n",
         "Bienvenue Samba\nRedirection vers /login/"),
    ],
}

SOLUTIONS = {
    "Exercice : simuler APPEND_SLASH":
        "def ajouter_slash(url):\n    return url if url.endswith(\"/\") else url + \"/\"\n\n"
        "print(ajouter_slash(\"/articles\"))\nprint(ajouter_slash(\"/contact/\"))\n",
    "Exercice : la validation manuelle":
        "def valider(nom, email, message):\n    erreurs = {}\n    if not nom:\n        erreurs[\"nom\"] = \"Le nom est obligatoire.\"\n"
        "    if \"@\" not in email:\n        erreurs[\"email\"] = \"Adresse email invalide.\"\n"
        "    if len(message) < 10:\n        erreurs[\"message\"] = \"Le message est trop court.\"\n    return erreurs\n\n"
        "print(valider(\"\", \"samba.com\", \"Bonjour\"))\nprint(valider(\"Samba\", \"samba@exemple.com\", \"Bonjour à toute l'équipe\"))\n",
    "Exercice : nettoyer les données (cleaned_data)":
        "def nettoyer(donnees):\n    propres = {}\n    for champ, valeur in donnees.items():\n        valeur = valeur.strip()\n"
        "        propres[champ] = valeur.lower() if champ == \"email\" else valeur\n    return propres\n\n"
        "print(nettoyer({\"nom\": \"  Samba \", \"email\": \" Samba@Exemple.COM \", \"message\": \" Bonjour \"}))\n",
    "Exercice : les règles d'un DecimalField":
        "def accepte(valeur, max_digits=6, decimal_places=2):\n    entier, _, decimales = valeur.partition(\".\")\n"
        "    return len(decimales) <= decimal_places and len(entier) <= max_digits - decimal_places\n\n"
        "for v in [\"1234.56\", \"12345.6\", \"12.345\", \"99.9\"]:\n    print(v, accepte(v))\n",
    "Exercice : fabriquer un slug":
        "def faire_slug(titre):\n    return titre.strip().lower().replace(\" \", \"-\")\n\n"
        "print(faire_slug(\"  Mon Premier Article Django \"))\n",
    "Exercice : filtrer et trier comme un QuerySet":
        "articles = [\n    {\"titre\": \"Les vues\", \"est_pub\": True, \"nbre_vues\": 120},\n"
        "    {\"titre\": \"Les modèles\", \"est_pub\": False, \"nbre_vues\": 300},\n"
        "    {\"titre\": \"Les formulaires\", \"est_pub\": True, \"nbre_vues\": 450},\n"
        "    {\"titre\": \"Les signaux\", \"est_pub\": True, \"nbre_vues\": 80},\n]\n\n"
        "def publies_par_vues(articles):\n    publies = [a for a in articles if a[\"est_pub\"]]\n"
        "    return sorted(publies, key=lambda a: a[\"nbre_vues\"], reverse=True)\n\n"
        "resultat = publies_par_vues(articles)\nfor a in resultat:\n    print(a[\"titre\"])\nprint(len(resultat))\n",
    "Exercice : la page après connexion":
        "LOGIN_REDIRECT_URL = \"/\"\n\ndef page_apres_connexion(next_url, next_page):\n"
        "    return next_url or next_page or LOGIN_REDIRECT_URL\n\n"
        "print(page_apres_connexion(\"/panier/\", \"/tableau-de-bord/\"))\nprint(page_apres_connexion(\"\", \"/tableau-de-bord/\"))\n"
        "print(page_apres_connexion(\"\", None))\n",
    "Exercice : vérifier deux mots de passe":
        "def verifier(password1, password2):\n    erreurs = []\n    if password1 != password2:\n"
        "        erreurs.append(\"Les deux mots de passe ne correspondent pas.\")\n    if len(password1) < 8:\n"
        "        erreurs.append(\"Ce mot de passe est trop court.\")\n    if password1.isdigit():\n"
        "        erreurs.append(\"Ce mot de passe est entièrement numérique.\")\n    return erreurs\n\n"
        "print(verifier(\"abc\", \"abd\"))\nprint(verifier(\"12345678\", \"12345678\"))\nprint(verifier(\"Django-2026\", \"Django-2026\"))\n",
    "Exercice : un décorateur comme login_required":
        "def connexion_requise(vue):\n    def enveloppe(utilisateur):\n        if not utilisateur[\"connecte\"]:\n"
        "            return \"Redirection vers /login/\"\n        return vue(utilisateur)\n    return enveloppe\n\n"
        "@connexion_requise\ndef tableau_de_bord(utilisateur):\n    return \"Bienvenue \" + utilisateur[\"nom\"]\n\n"
        "print(tableau_de_bord({\"nom\": \"Samba\", \"connecte\": True}))\nprint(tableau_de_bord({\"nom\": \"Visiteur\", \"connecte\": False}))\n",
}

PROJET = ("Projet fil rouge : le blog décrit dans la dernière leçon de la formation (inscription, articles, "
          "modification de ses propres articles, commentaires, profil). Chaque devoir ajoute une étape au même projet.\n\n")

DEVOIRS = {
    4: ("Devoir : le modèle et le formulaire des articles du blog", PROJET +
        "Dans votre application blogapp :\n"
        "1. Dans models.py, créez le modèle Article avec : titre (CharField de 200 caractères), contenu (TextField), "
        "auteur (ForeignKey vers l'utilisateur, on_delete=models.CASCADE), date_pub (DateTimeField rempli automatiquement "
        "à la création, auto_now_add=True) et une méthode __str__ qui renvoie le titre.\n"
        "2. Dans forms.py, créez ArticleForm (ModelForm) avec les champs titre et contenu, et des widgets qui ont la classe CSS "
        "« form-control ».\n"
        "3. Créez et appliquez les migrations : python manage.py makemigrations, puis python manage.py migrate.\n\n"
        "À rendre : le code de models.py et de forms.py, et une phrase qui explique pourquoi le champ auteur n'est pas dans "
        "les champs du formulaire."),
    6: ("Devoir : les pages du blog avec les vues basées sur les classes", PROJET +
        "Avec le modèle Article et ArticleForm du devoir précédent :\n"
        "1. ArticleListView (ListView) : les articles du plus récent au plus ancien (ordering = [\"-date_pub\"]), 5 par page "
        "(paginate_by = 5).\n"
        "2. ArticleDetailView (DetailView) : la page d'un article.\n"
        "3. ArticleCreateView (CreateView avec form_class = ArticleForm) : dans form_valid, l'utilisateur connecté devient "
        "l'auteur (form.instance.auteur = self.request.user).\n"
        "4. ArticleUpdateView et ArticleDeleteView : leur get_queryset ne renvoie que les articles de l'utilisateur connecté, "
        "pour qu'on ne puisse modifier ou supprimer que ses propres articles. N'oubliez pas success_url.\n"
        "5. Les URLs (avec <int:pk> pour le détail, la modification et la suppression) et les templates : liste, détail, "
        "formulaire et confirmation de suppression.\n\n"
        "À rendre : le code de views.py et de urls.py, et la liste des templates créés."),
    10: ("Devoir : l'inscription et la connexion du blog", PROJET +
         "1. Inscription : une SignupView (CreateView avec UserCreationForm) sur l'URL signup/, qui redirige vers la page de "
         "connexion.\n"
         "2. Connexion et déconnexion avec les vues de Django (LoginView, LogoutView) et leurs templates.\n"
         "3. Dans settings.py : LOGIN_REDIRECT_URL et LOGOUT_REDIRECT_URL renvoient vers la liste des articles.\n"
         "4. Dans le menu : si l'utilisateur est connecté, son nom et un bouton « Déconnecter » (formulaire POST avec "
         "{% csrf_token %}) ; sinon, les liens Connexion et Inscription.\n\n"
         "À rendre : le code de views.py, urls.py, les lignes ajoutées dans settings.py et le template du menu."),
    11: ("Devoir final : le blog complet", PROJET +
         "Terminez le blog :\n"
         "1. Protection : seuls les utilisateurs connectés peuvent créer, modifier ou supprimer un article (LoginRequiredMixin).\n"
         "2. Commentaires : un modèle Commentaire (article, auteur, texte, date) et un formulaire sur la page de détail. "
         "Tout le monde peut lire les commentaires ; seuls les utilisateurs connectés autres que l'auteur de l'article "
         "peuvent commenter (vérifiez-le dans la vue, pas seulement dans le template).\n"
         "3. Profil : une page simple par utilisateur, avec son nom et la liste de ses articles (ListView filtrée par auteur).\n"
         "4. Publiez le projet sur GitHub (git init, git add, git commit, git push), sans la base de données ni les secrets.\n\n"
         "À rendre : le lien de votre dépôt GitHub et un court texte (5 à 10 lignes) qui explique comment vous empêchez "
         "un utilisateur de commenter son propre article."),
}
