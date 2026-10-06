#!/usr/bin/env bash
# Mise à jour du site après avoir remplacé le code dans /srv/batchcodeia/app. À lancer en root :
#   bash /srv/batchcodeia/app/deploy/update.sh
set -euo pipefail
BASE=/srv/batchcodeia
APP=$BASE/app
PY=$BASE/venv/bin/python

cd "$APP"
sudo -u batchcode "$PY" manage.py backup_site --dir "$BASE/backups"   # sauvegarde avant la mise à jour
chown -R batchcode:www-data "$APP"
chmod 600 "$APP/.env"
sudo -u batchcode "$BASE/venv/bin/pip" install -q -r requirements.txt
sudo -u batchcode "$PY" manage.py migrate --noinput
sudo -u batchcode "$PY" manage.py collectstatic --noinput
systemctl restart batchcodeia
echo "Mise à jour terminée."
