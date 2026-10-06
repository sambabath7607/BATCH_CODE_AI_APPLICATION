# Mise en ligne sur DigitalOcean (Droplet Ubuntu)

Les commandes marquées **[Windows]** se tapent dans PowerShell, dans le dossier du projet.
Celles marquées **[Serveur]** se tapent sur le Droplet, une fois connecté en SSH.

## 1. Clé SSH [Windows] — une seule fois

```
ssh-keygen -t ed25519
type $env:USERPROFILE\.ssh\id_ed25519.pub
```
Copiez la ligne affichée (elle commence par `ssh-ed25519`) : c'est la clé **publique**, elle peut être partagée.
Ne partagez jamais le fichier `id_ed25519` sans `.pub`.

## 2. Créer le Droplet (site de DigitalOcean)

- Create → Droplets → image **Ubuntu 24.04 LTS**
- Région proche de vos élèves (ex. Toronto)
- Taille : au moins 2 Go de mémoire (le site, PostgreSQL et Nginx tournent sur la même machine)
- Authentication : **SSH Key** → collez la clé publique de l'étape 1
- Activez les sauvegardes du Droplet (option payante, recommandée)
- Notez l'**adresse IP** du Droplet.

## 3. Nom de domaine

Chez votre registraire (ou dans DigitalOcean → Networking → Domains), créez deux enregistrements **A** :
`@` → IP du Droplet, et `www` → IP du Droplet. La propagation peut prendre de quelques minutes à quelques heures.

## 4. Envoyer le code [Windows]

```
git archive --format=zip -o batchcodeia.zip HEAD
scp batchcodeia.zip root@IP_DU_DROPLET:/root/
```
L'archive contient seulement le code : ni la base `db.sqlite3`, ni `.env`, ni `media/`, ni `.venv`.

## 5. Installer [Serveur]

```
ssh root@IP_DU_DROPLET
apt-get update && apt-get install -y unzip
mkdir -p /srv/batchcodeia/app && unzip -o /root/batchcodeia.zip -d /srv/batchcodeia/app
bash /srv/batchcodeia/app/deploy/install.sh votre-domaine.com
certbot --nginx -d votre-domaine.com -d www.votre-domaine.com
```

## 6. Transférer vos données actuelles (comptes, cours, fichiers)

[Windows], dans le dossier Documents du projet :
```
.venv\Scripts\python.exe manage.py backup_site --dir sauvegarde
scp sauvegarde\sauvegarde-*.zip root@IP_DU_DROPLET:/root/
```
[Serveur] :
```
cd /root && mkdir -p restauration && unzip -o sauvegarde-*.zip -d restauration
cd /srv/batchcodeia/app
sudo -u batchcode /srv/batchcodeia/venv/bin/python manage.py loaddata /root/restauration/donnees.json
cp -r /root/restauration/media/. /srv/batchcodeia/media/ && chown -R batchcode:www-data /srv/batchcodeia/media
```
Sinon, sans transfert, créez un compte administrateur :
`sudo -u batchcode /srv/batchcodeia/venv/bin/python manage.py createsuperuser`

## 7. Compléter les réglages [Serveur]

```
nano /srv/batchcodeia/app/.env
systemctl restart batchcodeia
```
À ajouter selon `.env.example` : clés Stripe, courriel SMTP (`EMAIL_BACKEND`, `EMAIL_HOST`…), `ANTHROPIC_API_KEY`, Mux, informations de l'entreprise.

## Mettre à jour le site plus tard

[Windows] refaire l'étape 4, puis [Serveur] :
```
unzip -o /root/batchcodeia.zip -d /srv/batchcodeia/app
bash /srv/batchcodeia/app/deploy/update.sh
```

## En cas de problème [Serveur]

```
systemctl status batchcodeia        # le site tourne-t-il ?
journalctl -u batchcodeia -n 50     # dernières erreurs du site
nginx -t                            # configuration Nginx valide ?
```
