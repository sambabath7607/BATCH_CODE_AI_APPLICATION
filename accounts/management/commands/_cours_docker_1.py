"""Formation Docker, chapitres 1 à 5 : les conteneurs, les images et le Dockerfile.

Chaque notion suit le plan du site : définition, syntaxe, exemples.
Blocs : ```bash (commandes), ```dockerfile (Dockerfile), ```yaml (Compose), ```tableau (tableaux à chasse fixe)."""

MODULES = [
    {
        "titre": "Docker 1 · Découvrir Docker",
        "lecons": [
            ("texte", "Bienvenue dans la formation Docker", """Cette formation s'adresse aux personnes qui savent déjà écrire un petit programme (par exemple avec notre formation Python) et qui veulent apprendre à le faire tourner partout, de la même façon.

À la fin, vous saurez :
• lancer, arrêter et inspecter des conteneurs ;
• écrire un Dockerfile pour votre propre application ;
• garder vos données avec les volumes et relier plusieurs conteneurs avec les réseaux ;
• décrire toute une application (site + base de données) avec Docker Compose ;
• publier votre image et la déployer sur un serveur Linux.

Le fil rouge : vous allez mettre dans des conteneurs une application Django, celle de notre formation « Django : des bases jusqu'à la mise en ligne sur un serveur ».

Chaque chapitre contient des leçons (définition, syntaxe, exemples), un quiz, et certains chapitres un devoir corrigé par le professeur."""),
            ("texte", "Le problème que Docker résout", """```definition
Docker
Docker est un outil qui emballe une application avec tout ce dont elle a besoin (le bon Python, les bibliothèques, les réglages) dans une boîte appelée conteneur. Cette boîte fonctionne de la même façon sur votre ordinateur, sur celui d'un collègue et sur un serveur.
```

Le problème sans Docker
« Chez moi, ça marche ! » Vous écrivez un site Django avec Python 3.12. Sur le serveur, il y a Python 3.8, une autre version de Django, et une bibliothèque manque : le site plante.

Avec Docker
Vous livrez la boîte entière. Le serveur n'a besoin que de Docker : il lance la boîte, et l'application tourne exactement comme chez vous.

Une image simple : un conteneur, c'est comme un conteneur de bateau. Peu importe ce qu'il y a dedans, la grue (Docker) sait le soulever et le poser partout de la même façon."""),
            ("texte", "Conteneur ou machine virtuelle ?", """```definition
Conteneur et machine virtuelle
Une machine virtuelle (VM) imite un ordinateur complet, avec son propre système d'exploitation. Un conteneur partage le noyau Linux de la machine qui l'accueille : il ne contient que l'application et ses dépendances.
```

Comparaison
```tableau
                     Machine virtuelle        Conteneur
Contient             un système complet       l'application seule
Taille               plusieurs Go             quelques dizaines de Mo
Démarrage            une minute               une seconde
Sur une machine      quelques-unes            des dizaines
```

Exemple
Sur votre serveur, vous pouvez faire tourner côte à côte un conteneur pour votre site Django, un pour la base PostgreSQL et un pour Redis, sans qu'ils se gênent.

À retenir : un conteneur est léger et rapide parce qu'il ne transporte pas tout un système d'exploitation."""),
            ("texte", "Image, conteneur, registre : le vocabulaire", """```definition
Image, conteneur, registre
Trois mots reviennent sans cesse :
• Image : le modèle, en lecture seule. Elle contient le système de fichiers de l'application. Exemple : l'image python:3.12-slim.
• Conteneur : une image en train de tourner. On peut lancer plusieurs conteneurs à partir de la même image.
• Registre : l'endroit où l'on range et partage les images. Le plus connu est Docker Hub (hub.docker.com).
```

Une image simple
L'image est la recette du gâteau ; le conteneur est le gâteau. Avec une recette, on fait autant de gâteaux qu'on veut.

Le cycle
```tableau
Dockerfile  --(docker build)-->  Image  --(docker run)-->  Conteneur
                                   |
                         (docker push / pull)
                                   |
                              Registre (Docker Hub)
```"""),
            ("texte", "Installer Docker et vérifier", """```definition
Docker Desktop
Sur Windows et Mac, on installe Docker Desktop (gratuit pour un usage personnel, les études et les petites entreprises). Sur un serveur Linux, on installe Docker Engine.
```

Syntaxe : vérifier l'installation
```bash
docker --version
docker run hello-world
```

Exemple de résultat
```bash
Docker version 29.0.0, build abc1234
Hello from Docker!
This message shows that your installation appears to be working correctly.
```

Sur Windows
• Docker Desktop utilise WSL2 (un vrai Linux dans Windows) : cochez « Use the WSL 2 based engine » ;
• dans Settings → Resources → WSL integration, activez votre distribution Ubuntu.

Sur un serveur Ubuntu
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
```
La dernière commande permet de lancer docker sans sudo (reconnectez-vous ensuite)."""),
        ],
    },
    {
        "titre": "Docker 2 · Lancer ses premiers conteneurs",
        "lecons": [
            ("texte", "docker run : lancer un conteneur", """```definition
docker run
docker run crée un conteneur à partir d'une image et le démarre. Si l'image n'est pas sur votre machine, Docker la télécharge d'abord.
```

Syntaxe
```bash
docker run [options] image [commande]
```

Exemples
```bash
docker run hello-world
docker run python:3.12-slim python -c "print('Bonjour depuis un conteneur')"
docker run -it ubuntu bash
```
• la 2e commande lance Python dans un conteneur et affiche le message ;
• -it ouvre un terminal interactif : vous êtes « dans » Ubuntu. Tapez exit pour sortir.

Options utiles
```tableau
-d             en arrière-plan (detached)
--name web     donner un nom au conteneur
-p 8080:80     relier le port 8080 de l'ordinateur au port 80 du conteneur
--rm           supprimer le conteneur quand il s'arrête
-e CLE=valeur  passer une variable d'environnement
```"""),
            ("texte", "Publier un port : voir un site dans le navigateur", """```definition
-p (publier un port)
Un conteneur est isolé : son site n'est pas visible de l'extérieur. L'option -p (publish) ouvre une porte entre votre ordinateur et le conteneur.
```

Syntaxe
```bash
docker run -p port_ordinateur:port_conteneur image
```

Exemple : un serveur web Nginx
```bash
docker run -d --name web -p 8080:80 nginx
```
Ouvrez http://localhost:8080 : la page « Welcome to nginx! » s'affiche.
• Nginx écoute sur le port 80 dans le conteneur ;
• vous y accédez par le port 8080 de votre ordinateur.

Erreur fréquente
« port is already allocated » : le port 8080 est déjà pris. Choisissez-en un autre, par exemple -p 8081:80."""),
            ("texte", "Lister, arrêter, supprimer", """```definition
Cycle de vie d'un conteneur
Un conteneur a une vie : il est créé, démarré, arrêté puis supprimé.
```

Syntaxe
```bash
docker ps              # conteneurs qui tournent
docker ps -a           # tous, y compris arrêtés
docker stop web        # arrêter
docker start web       # redémarrer
docker rm web          # supprimer (il doit être arrêté)
docker rm -f web       # arrêter et supprimer d'un coup
```

Exemple de docker ps
```tableau
CONTAINER ID   IMAGE   STATUS         PORTS                  NAMES
3f2a1b9c8d7e   nginx   Up 2 minutes   0.0.0.0:8080->80/tcp   web
```

Faire le ménage
```bash
docker container prune
```
Supprime tous les conteneurs arrêtés (Docker demande confirmation)."""),
            ("texte", "Regarder dans un conteneur : logs et exec", """```definition
docker logs et docker exec
• docker logs affiche ce que l'application écrit (ses messages, ses erreurs) ;
• docker exec lance une commande dans un conteneur qui tourne déjà.
```

Syntaxe
```bash
docker logs web
docker logs -f web            # suivre en direct (Ctrl+C pour quitter)
docker exec -it web bash      # ouvrir un terminal dans le conteneur
docker exec web ls /usr/share/nginx/html
```

Exemple : modifier la page d'accueil de Nginx
```bash
docker exec -it web bash
echo "<h1>Mon premier conteneur</h1>" > /usr/share/nginx/html/index.html
exit
```
Rechargez http://localhost:8080 : votre titre apparaît.

Attention : ce changement disparaît si vous supprimez le conteneur. Pour garder des fichiers, on utilisera les volumes (chapitre 6)."""),
        ],
    },
    {
        "titre": "Docker 3 · Les images",
        "lecons": [
            ("texte", "Télécharger et lister des images", """```definition
docker pull
Une image se télécharge depuis un registre avec docker pull. Les images téléchargées restent sur votre machine et servent à lancer des conteneurs.
```

Syntaxe
```bash
docker pull image:etiquette
docker images
docker rmi image:etiquette
```

Exemples
```bash
docker pull python:3.12-slim
docker images
```
```tableau
REPOSITORY   TAG         IMAGE ID       SIZE
python       3.12-slim   a1b2c3d4e5f6   125MB
nginx        latest      f6e5d4c3b2a1   190MB
```"""),
            ("texte", "Les étiquettes (tags)", """```definition
Étiquette (tag)
L'étiquette (tag) est la version d'une image, écrite après les deux-points. Sans étiquette, Docker prend latest.
```

Syntaxe
```bash
nom:etiquette
```

Exemples
```tableau
python:3.12          Python 3.12, image complète (~1 Go)
python:3.12-slim     Python 3.12, image allégée (~125 Mo)
python:3.12-alpine   très petite, basée sur Alpine Linux
postgres:17          PostgreSQL version 17
nginx:latest         la dernière version publiée
```

Bonne pratique
En production, évitez latest : il change sans prévenir. Fixez une version précise (python:3.12-slim) pour que votre application se construise toujours de la même façon."""),
            ("texte", "Les couches d'une image", """```definition
Couche (layer)
Une image est faite de couches (layers) empilées. Chaque instruction du Dockerfile ajoute une couche. Docker garde ces couches en cache : si une couche ne change pas, elle n'est pas reconstruite.
```

Exemple
```tableau
Couche 4   votre code              (change souvent)
Couche 3   pip install -r ...      (change parfois)
Couche 2   Python 3.12             (ne change pas)
Couche 1   Debian allégé           (ne change pas)
```

Pourquoi c'est important
• deux images basées sur python:3.12-slim partagent les mêmes couches du bas : elles prennent moins de place ;
• en plaçant ce qui change souvent (votre code) en dernier, la construction est beaucoup plus rapide.

Voir les couches
```bash
docker history python:3.12-slim
```"""),
            ("texte", "Docker Hub : trouver une image fiable", """```definition
Docker Hub
Docker Hub est le registre public de Docker. On y trouve des milliers d'images.
```

Comment choisir
• privilégiez les images officielles (badge « Docker Official Image ») : python, postgres, nginx, redis… ;
• regardez la date de mise à jour et le nombre de téléchargements ;
• lisez la page de l'image : elle explique les variables à fournir.

Exemple : la page de postgres indique qu'il faut la variable POSTGRES_PASSWORD
```bash
docker run -d --name base -e POSTGRES_PASSWORD=motdepasse -p 5432:5432 postgres:17
```

Sécurité
Une image inconnue peut contenir n'importe quoi. N'utilisez que des images officielles ou d'éditeurs vérifiés, et les vôtres."""),
        ],
    },
    {
        "titre": "Docker 4 · Écrire un Dockerfile",
        "lecons": [
            ("texte", "Qu'est-ce qu'un Dockerfile ?", """```definition
Dockerfile
Un Dockerfile est un fichier texte (nommé exactement Dockerfile, sans extension) qui contient la recette pour construire une image. Chaque ligne est une instruction en majuscules.
```

Syntaxe
```dockerfile
INSTRUCTION argument
```

Exemple : une image qui affiche un message
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY bonjour.py .
CMD ["python", "bonjour.py"]
```
Avec, dans le même dossier, le fichier bonjour.py :
```python
print("Bonjour depuis mon image !")
```"""),
            ("texte", "Les instructions principales", """```definition
Instructions du Dockerfile
Une dizaine d'instructions suffisent pour la plupart des projets.
```

Syntaxe
```tableau
FROM image          l'image de départ (toujours en premier)
WORKDIR /app        le dossier de travail dans l'image
COPY src dest       copier des fichiers de votre ordinateur vers l'image
RUN commande        exécuter une commande pendant la construction
ENV CLE=valeur      définir une variable d'environnement
EXPOSE 8000         indiquer le port utilisé par l'application
CMD ["prog", ...]   la commande lancée au démarrage du conteneur
```

Exemple
```dockerfile
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["python", "app.py"]
```

RUN ou CMD ?
• RUN s'exécute une fois, pendant la construction (installer des paquets) ;
• CMD s'exécute à chaque démarrage d'un conteneur (lancer l'application)."""),
            ("texte", "Construire et lancer son image", """```definition
docker build
docker build lit le Dockerfile et fabrique l'image. L'option -t lui donne un nom.
```

Syntaxe
```bash
docker build -t nom:etiquette dossier
```
Le point . désigne le dossier courant.

Exemple
```bash
docker build -t bonjour:1.0 .
docker run --rm bonjour:1.0
```
Résultat :
```bash
Bonjour depuis mon image !
```

Reconstruire après une modification
Modifiez bonjour.py, puis relancez docker build : seules les couches qui suivent le COPY modifié sont reconstruites."""),
            ("texte", "Le fichier .dockerignore", """```definition
.dockerignore
Le fichier .dockerignore liste ce que Docker ne doit pas copier dans l'image, comme le .gitignore de Git.
```

Pourquoi
• une image plus petite et une construction plus rapide ;
• surtout : ne jamais mettre de secrets (fichier .env, clés) dans une image.

Exemple pour un projet Python
```code
.git
.venv
__pycache__
*.pyc
.env
db.sqlite3
media/
```

À retenir : une image peut être partagée. Tout ce qui est copié dedans peut être lu par celui qui la récupère."""),
        ],
    },
    {
        "titre": "Docker 5 · Mettre une application Django dans un conteneur",
        "lecons": [
            ("texte", "Préparer le projet Django", """```definition
Dockeriser
Pour « dockeriser » une application, on écrit son Dockerfile et on vérifie qu'elle peut être configurée par des variables d'environnement.
```

Ce qu'il faut (vu dans la formation Django du site)
• un fichier requirements.txt avec Django et gunicorn ;
• les réglages sensibles lus dans l'environnement :
```code
import os
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
DEBUG = os.environ.get("DJANGO_DEBUG") == "1"
ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost").split(",")
```

Exemple de requirements.txt
```code
Django==5.2
gunicorn==23.0.0
```"""),
            ("texte", "Le Dockerfile de l'application", """```definition
Dockerfile de Django
On part d'une image Python allégée, on installe les dépendances, puis on copie le code. gunicorn sert l'application en production (à la place de runserver).
```

Exemple : Dockerfile à la racine du projet (à côté de manage.py)
```dockerfile
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN python manage.py collectstatic --noinput

EXPOSE 8000
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
```
• requirements.txt est copié avant le code : si seul le code change, pip install n'est pas relancé (cache des couches) ;
• --bind 0.0.0.0 : gunicorn écoute sur toutes les adresses, sinon on ne peut pas l'atteindre depuis l'extérieur du conteneur ;
• config est le dossier qui contient settings.py et wsgi.py ; adaptez-le au nom de votre projet."""),
            ("texte", "Construire, lancer, migrer", """Syntaxe
```bash
docker build -t monsite:1.0 .
docker run -d --name monsite -p 8000:8000 -e DJANGO_SECRET_KEY=une-cle-longue -e DJANGO_DEBUG=1 monsite:1.0
docker exec monsite python manage.py migrate
docker exec -it monsite python manage.py createsuperuser
```

Exemple
Ouvrez http://localhost:8000 : votre site Django tourne dans un conteneur.

En cas de problème
```bash
docker logs monsite
```
Les erreurs fréquentes :
• « KeyError: DJANGO_SECRET_KEY » : la variable n'a pas été passée avec -e ;
• « DisallowedHost » : ajoutez l'adresse dans DJANGO_ALLOWED_HOSTS ;
• page inaccessible : vérifiez -p 8000:8000 et --bind 0.0.0.0."""),
            ("texte", "Passer les variables avec un fichier .env", """```definition
--env-file
Au lieu d'écrire chaque -e, on range les variables dans un fichier .env et on le donne à Docker avec --env-file. Ce fichier ne va ni dans l'image (.dockerignore), ni sur GitHub (.gitignore).
```

Syntaxe
```code
DJANGO_SECRET_KEY=une-cle-longue-et-secrete
DJANGO_DEBUG=0
DJANGO_ALLOWED_HOSTS=localhost,monsite.com
```
```bash
docker run -d --name monsite -p 8000:8000 --env-file .env monsite:1.0
```

À retenir
La même image tourne en développement et en production : seules les variables changent."""),
        ],
    },
]
