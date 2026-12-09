"""Formation Docker : les devoirs du projet, corrigés par le professeur.

Fil rouge : l'élève met son application Django dans des conteneurs, jusqu'à la mise en ligne.
Clés = numéro du chapitre dans la formation (0 = chapitre 1)."""

DEVOIRS = {
    1: ("Devoir 1 : mes premiers conteneurs",
        "Lancez un serveur Nginx en arrière-plan, nommé web, visible sur le port 8080 de votre ordinateur.\n\n"
        "Puis :\n"
        "• changez le titre de sa page d'accueil avec docker exec ;\n"
        "• affichez ses journaux avec docker logs ;\n"
        "• arrêtez-le et supprimez-le.\n\n"
        "Rendez la liste des commandes tapées, dans l'ordre, et la sortie de docker ps pendant qu'il tournait."),
    4: ("Devoir 2 : le Dockerfile de mon application",
        "Écrivez le Dockerfile et le .dockerignore de votre application Django "
        "(celle de la formation Django, ou la vôtre).\n\n"
        "Il doit :\n"
        "• partir d'une image Python slim avec une version fixe ;\n"
        "• installer requirements.txt avant de copier le code ;\n"
        "• lancer l'application avec gunicorn sur 0.0.0.0:8000 ;\n"
        "• lire SECRET_KEY et DEBUG dans les variables d'environnement.\n\n"
        "Rendez le Dockerfile, le .dockerignore et les commandes build et run utilisées."),
    7: ("Devoir 3 : toute l'application avec Compose",
        "Écrivez le compose.yaml de votre application : un service web (votre Dockerfile) "
        "et un service base (PostgreSQL) avec un volume nommé.\n\n"
        "Conditions :\n"
        "• le mot de passe de la base est lu dans .env, jamais écrit dans compose.yaml ;\n"
        "• la base ne publie aucun port ;\n"
        "• les données survivent à docker compose down puis up.\n\n"
        "Rendez compose.yaml, la liste des variables de .env (sans leurs valeurs) et les commandes de mise en route."),
    9: ("Devoir 4 : mise en production (projet final)",
        "Préparez la mise en ligne de votre application :\n"
        "• un Dockerfile qui ne tourne pas en root ;\n"
        "• l'image publiée sur Docker Hub ou ghcr.io avec une étiquette de version ;\n"
        "• un compose.yaml de production avec restart: unless-stopped, un contrôle de santé, "
        "et le site publié sur 127.0.0.1:8000 ;\n"
        "• la procédure de mise à jour et de retour arrière, en quelques lignes.\n\n"
        "Bonus : le site en ligne derrière Nginx en HTTPS, avec son adresse."),
}
