"""Formation Docker, chapitres 6 à 10 : volumes, réseaux, Compose, bonnes pratiques et mise en ligne.

Chaque notion suit le plan du site : définition, syntaxe, exemples."""

MODULES = [
    {
        "titre": "Docker 6 · Garder ses données avec les volumes",
        "lecons": [
            ("texte", "Pourquoi les données disparaissent", """```definition
Conteneur jetable
Un conteneur est jetable : quand on le supprime, tout ce qui a été écrit à l'intérieur disparaît. Pour une base de données ou des fichiers envoyés par les utilisateurs, c'est un problème.
```

Exemple
```bash
docker run -d --name base -e POSTGRES_PASSWORD=secret postgres:17
docker rm -f base
```
Toutes les tables créées dans cette base sont perdues.

La solution : stocker les données hors du conteneur, dans un volume."""),
            ("texte", "Les volumes nommés", """```definition
Volume
Un volume est un espace de stockage géré par Docker, qui survit à la suppression des conteneurs.
```

Syntaxe
```bash
docker volume create nom
docker run -v nom:/chemin/dans/le/conteneur image
docker volume ls
docker volume rm nom
```

Exemple : une base PostgreSQL qui garde ses données
```bash
docker volume create donnees_base
docker run -d --name base -e POSTGRES_PASSWORD=secret -v donnees_base:/var/lib/postgresql/data postgres:17
```
Supprimez le conteneur puis relancez la même commande : les données sont toujours là."""),
            ("texte", "Les montages de dossier (bind mounts)", """```definition
Montage de dossier (bind mount)
Un montage de dossier relie un dossier de votre ordinateur à un dossier du conteneur. Les deux voient les mêmes fichiers, en direct.
```

Syntaxe
```bash
docker run -v /chemin/sur/ordinateur:/chemin/dans/conteneur image
```

Exemple : servir un dossier de pages avec Nginx
```bash
docker run -d -p 8080:80 -v "$(pwd)/site:/usr/share/nginx/html" nginx
```
Modifiez site/index.html sur votre ordinateur, rechargez la page : le changement apparaît aussitôt.

Volume ou montage ?
```tableau
Volume nommé       données d'une base, fichiers de production
Montage de dossier développement : modifier le code sans reconstruire
```"""),
        ],
    },
    {
        "titre": "Docker 7 · Relier des conteneurs avec les réseaux",
        "lecons": [
            ("texte", "Les réseaux Docker", """```definition
Réseau Docker
Un réseau Docker permet à des conteneurs de se parler. Sur un réseau que vous créez, chaque conteneur est joignable par son nom.
```

Syntaxe
```bash
docker network create nom
docker run --network nom --name service image
docker network ls
```

Exemple
```bash
docker network create monreseau
docker run -d --network monreseau --name base -e POSTGRES_PASSWORD=secret postgres:17
docker run --rm --network monreseau postgres:17 pg_isready -h base
```
Résultat : base:5432 - accepting connections. Le second conteneur a trouvé la base grâce à son nom « base »."""),
            ("texte", "Relier Django à PostgreSQL", """```definition
Adresse de la base (DB_HOST)
Dans un réseau Docker, l'adresse de la base n'est pas localhost (qui désigne le conteneur lui-même) mais le nom du conteneur de la base.
```

Exemple : réglages Django
```code
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": os.environ.get("DB_HOST", "localhost"),
        "NAME": os.environ.get("DB_NAME", "postgres"),
        "USER": os.environ.get("DB_USER", "postgres"),
        "PASSWORD": os.environ["DB_PASSWORD"],
    }
}
```
```bash
docker run -d --network monreseau --name monsite -p 8000:8000 -e DB_HOST=base -e DB_PASSWORD=secret --env-file .env monsite:1.0
```
Ajoutez psycopg[binary] dans requirements.txt pour que Django sache parler à PostgreSQL.

Erreur fréquente
« connection refused » sur localhost : remplacez localhost par le nom du conteneur de la base."""),
            ("texte", "Ports publiés et sécurité", """```definition
Port publié
Sur un même réseau, les conteneurs se parlent sans publier de port. -p ne sert qu'à ouvrir un accès depuis l'extérieur.
```

Bonne pratique
```tableau
Site web        -p 8000:8000   (ou derrière Nginx)   visible de l'extérieur
Base de données  aucun -p                             visible seulement du réseau Docker
```

Exemple
Dans la commande de la leçon précédente, la base n'a pas d'option -p : personne sur Internet ne peut s'y connecter, mais le site la joint par le nom « base ».

À retenir : ne publiez que les ports dont le public a besoin."""),
        ],
    },
    {
        "titre": "Docker 8 · Docker Compose : toute l'application en un fichier",
        "lecons": [
            ("texte", "Pourquoi Docker Compose ?", """```definition
Docker Compose
Docker Compose décrit plusieurs conteneurs (services), leurs volumes et leur réseau dans un seul fichier compose.yaml. Une commande lance tout.
```

Sans Compose : un docker network create, un docker volume create, deux longues commandes docker run, dans le bon ordre.
Avec Compose :
```bash
docker compose up -d
```

Compose est inclus dans Docker Desktop et dans les installations récentes de Docker Engine."""),
            ("texte", "Écrire un fichier compose.yaml", """```definition
compose.yaml
Le fichier est écrit en YAML : des clés, des valeurs, et l'indentation (des espaces, jamais de tabulations) qui montre ce qui est dans quoi.
```

Exemple : le site Django et sa base
```yaml
services:
  web:
    build: .
    ports:
      - "8000:8000"
    env_file: .env
    environment:
      DB_HOST: base
    depends_on:
      - base

  base:
    image: postgres:17
    environment:
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - donnees_base:/var/lib/postgresql/data

volumes:
  donnees_base:
```
• build: . construit l'image du Dockerfile du dossier ;
• depends_on démarre la base avant le site ;
• Compose crée seul un réseau : web joint la base par le nom « base » ;
• ${DB_PASSWORD} est lu dans le fichier .env du dossier."""),
            ("texte", "Les commandes de Compose", """Syntaxe
```bash
docker compose up -d            # construire si besoin et tout démarrer
docker compose ps               # état des services
docker compose logs -f web      # journaux du service web
docker compose exec web python manage.py migrate
docker compose down             # tout arrêter et supprimer les conteneurs
docker compose up -d --build    # reconstruire après une modification du code
```

Exemple : première mise en route
```bash
docker compose up -d
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
```

Attention
docker compose down -v supprime aussi les volumes, donc les données de la base. À n'utiliser que si vous voulez vraiment tout effacer."""),
        ],
    },
    {
        "titre": "Docker 9 · Bonnes pratiques et sécurité",
        "lecons": [
            ("texte", "Des images petites et rapides", """```definition
Image légère
Une image plus petite se télécharge plus vite, démarre plus vite et contient moins de failles possibles.
```

Les règles
• partir d'une image slim ;
• copier requirements.txt et installer avant de copier le code (cache) ;
• pip install --no-cache-dir ;
• regrouper les commandes apt dans un seul RUN et vider le cache :
```dockerfile
RUN apt-get update && apt-get install -y --no-install-recommends libpq5 \\
    && rm -rf /var/lib/apt/lists/*
```

La construction en plusieurs étapes (multi-stage)
```dockerfile
FROM python:3.12 AS construction
COPY requirements.txt .
RUN pip wheel --no-cache-dir -r requirements.txt -w /roues

FROM python:3.12-slim
COPY --from=construction /roues /roues
RUN pip install --no-cache-dir /roues/*
```
Les outils de compilation restent dans la première étape ; l'image finale ne garde que le résultat."""),
            ("texte", "Ne pas tourner en root", """```definition
USER
Par défaut, l'application du conteneur tourne avec l'utilisateur root (administrateur). Si quelqu'un trouve une faille, il a tous les droits dans le conteneur. On crée donc un utilisateur sans privilèges.
```

Syntaxe
```dockerfile
RUN useradd --create-home appli
USER appli
```

Exemple : fin du Dockerfile Django
```dockerfile
COPY . .
RUN python manage.py collectstatic --noinput \\
    && useradd --create-home appli && chown -R appli /app
USER appli
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
```"""),
            ("texte", "Les secrets et le contrôle de santé", """Les secrets
• jamais de mot de passe ni de clé dans le Dockerfile (ENV, COPY .env) : ils resteraient dans l'image ;
• les passer au démarrage : --env-file, env_file dans Compose, ou les secrets de votre hébergeur ;
• .env dans .dockerignore et .gitignore.

```definition
HEALTHCHECK
Une commande que Docker lance régulièrement pour vérifier que l'application répond.
```
```yaml
services:
  web:
    build: .
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/')"]
      interval: 30s
      retries: 3
```
docker compose ps affiche alors healthy ou unhealthy.

Redémarrer seul
```yaml
    restart: unless-stopped
```
Le conteneur redémarre après une panne ou un redémarrage du serveur."""),
        ],
    },
    {
        "titre": "Docker 10 · Publier son image et déployer sur un serveur",
        "lecons": [
            ("texte", "Publier une image sur un registre", """```definition
docker push
Pour utiliser votre image sur un serveur, vous la publiez (push) sur un registre : Docker Hub ou GitHub Container Registry (ghcr.io). Les deux ont une offre gratuite.
```

Syntaxe
```bash
docker login
docker tag monsite:1.0 utilisateur/monsite:1.0
docker push utilisateur/monsite:1.0
```

Exemple avec GitHub
```bash
docker login ghcr.io -u utilisateur
docker tag monsite:1.0 ghcr.io/utilisateur/monsite:1.0
docker push ghcr.io/utilisateur/monsite:1.0
```
Pour se connecter à ghcr.io, on utilise un jeton personnel GitHub, jamais son mot de passe. Une image privée ne peut être récupérée que par les comptes autorisés."""),
            ("texte", "Déployer sur un serveur Linux", """```definition
Déploiement
Sur le serveur, il suffit de Docker et du fichier compose.yaml. On récupère l'image et on lance les services.
```

Exemple : compose.yaml de production
```yaml
services:
  web:
    image: ghcr.io/utilisateur/monsite:1.0
    restart: unless-stopped
    env_file: .env
    ports:
      - "127.0.0.1:8000:8000"
    depends_on:
      - base
  base:
    image: postgres:17
    restart: unless-stopped
    env_file: .env
    volumes:
      - donnees_base:/var/lib/postgresql/data
volumes:
  donnees_base:
```
```bash
docker compose pull
docker compose up -d
docker compose exec web python manage.py migrate
```
• 127.0.0.1:8000 : le site n'est visible que du serveur lui-même ; c'est Nginx (vu dans la formation Django) qui le présente au public en HTTPS ;
• Nginx garde la même configuration : proxy_pass http://127.0.0.1:8000;"""),
            ("texte", "Mettre à jour et aller plus loin", """Mettre à jour l'application
```bash
docker build -t ghcr.io/utilisateur/monsite:1.1 .
docker push ghcr.io/utilisateur/monsite:1.1
```
Sur le serveur, changez l'étiquette dans compose.yaml (1.0 → 1.1), puis :
```bash
docker compose pull
docker compose up -d
```
En cas de problème, remettez 1.0 et relancez : c'est le retour arrière.

Automatiser
Avec GitHub Actions, chaque git push peut construire l'image, lancer les tests et la publier tout seul : c'est la livraison continue (CI/CD), l'étape suivante du métier DevOps.

Ce que vous savez faire maintenant
```tableau
Conteneurs   run, ps, logs, exec, stop, rm
Images       pull, build, tag, push, Dockerfile
Données      volumes et montages
Réseaux      conteneurs joignables par leur nom
Compose      toute l'application en un fichier
Production   image légère, sans root, sans secret, déployée sur un serveur
```"""),
        ],
    },
]
