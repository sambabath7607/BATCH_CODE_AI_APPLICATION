#!/usr/bin/env bash
# Installation de Batch Code IA sur un Droplet DigitalOcean Ubuntu 24.04 neuf.
# Le code doit déjà être dans /srv/batchcodeia/app. À lancer en root :
#   bash /srv/batchcodeia/app/deploy/install.sh votre-domaine.com
# Rejouable : un fichier .env existant n'est jamais écrasé.
set -euo pipefail

DOMAINE="${1:?Usage : bash install.sh votre-domaine.com}"
BASE=/srv/batchcodeia
APP=$BASE/app
PY=$BASE/venv/bin/python
[ -f "$APP/manage.py" ] || { echo "Le code doit être dans $APP (manage.py introuvable)."; exit 1; }

echo "== Paquets du système"
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y python3-venv python3-dev build-essential \
    postgresql nginx certbot python3-certbot-nginx ufw unzip

echo "== Utilisateur et dossiers"
id batchcode >/dev/null 2>&1 || useradd --system --home "$BASE" --shell /usr/sbin/nologin batchcode
mkdir -p "$BASE/media" "$BASE/backups"

if [ ! -f "$APP/.env" ]; then
    echo "== Base PostgreSQL et fichier .env (mot de passe et clé secrète aléatoires)"
    DBPASS=$(python3 -c 'import secrets; print(secrets.token_urlsafe(24))')
    SECRET=$(python3 -c 'import secrets; print(secrets.token_urlsafe(50))')
    sudo -u postgres psql -v ON_ERROR_STOP=1 -c "CREATE USER batchcode WITH PASSWORD '$DBPASS';"
    sudo -u postgres psql -v ON_ERROR_STOP=1 -c "CREATE DATABASE batchcodeia OWNER batchcode;"
    cat > "$APP/.env" <<EOF
DJANGO_DEBUG=0
DJANGO_SECRET_KEY=$SECRET
DJANGO_ALLOWED_HOSTS=$DOMAINE,www.$DOMAINE
DJANGO_CSRF_TRUSTED_ORIGINS=https://$DOMAINE,https://www.$DOMAINE
SITE_URL=https://$DOMAINE
DATABASE_URL=postgres://batchcode:$DBPASS@localhost:5432/batchcodeia
DJANGO_MEDIA_ROOT=$BASE/media
# À compléter ensuite (voir .env.example) : Stripe, courriel SMTP, ANTHROPIC_API_KEY, Mux, entreprise…
EOF
fi
chown -R batchcode:www-data "$BASE"
chmod 600 "$APP/.env"

echo "== Environnement Python et dépendances"
[ -x "$PY" ] || sudo -u batchcode python3 -m venv "$BASE/venv"
sudo -u batchcode "$BASE/venv/bin/pip" install -q --upgrade pip
sudo -u batchcode "$BASE/venv/bin/pip" install -q -r "$APP/requirements.txt"

echo "== Base de données et fichiers statiques"
cd "$APP"
sudo -u batchcode "$PY" manage.py migrate --noinput
sudo -u batchcode "$PY" manage.py collectstatic --noinput

echo "== Service du site (gunicorn)"
install -m 644 "$APP/deploy/gunicorn.service" /etc/systemd/system/batchcodeia.service
systemctl daemon-reload
systemctl enable batchcodeia
systemctl restart batchcodeia

echo "== Nginx"
sed "s/DOMAINE/$DOMAINE/g" "$APP/deploy/nginx.conf" > /etc/nginx/sites-available/batchcodeia
ln -sf /etc/nginx/sites-available/batchcodeia /etc/nginx/sites-enabled/batchcodeia
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl reload nginx

echo "== Pare-feu (SSH, HTTP, HTTPS)"
ufw allow OpenSSH
ufw allow "Nginx Full"
ufw --force enable

echo "== Tâches planifiées"
cat > /etc/cron.d/batchcodeia <<EOF
*/10 * * * * batchcode cd $APP && $PY manage.py send_live_reminders >/dev/null 2>&1
0 8 * * * batchcode cd $APP && $PY manage.py send_reminders --days 7 >/dev/null 2>&1
30 3 * * * batchcode cd $APP && $PY manage.py backup_site --dir $BASE/backups >/dev/null 2>&1 && find $BASE/backups -name 'sauvegarde-*.zip' -mtime +14 -delete
EOF

echo
echo "Installation terminée. Étapes suivantes :"
echo "  1. HTTPS :            certbot --nginx -d $DOMAINE -d www.$DOMAINE"
echo "  2. Compte admin :     cd $APP && sudo -u batchcode $PY manage.py createsuperuser"
echo "  3. Clés (Stripe, courriel…) : nano $APP/.env  puis  systemctl restart batchcodeia"
