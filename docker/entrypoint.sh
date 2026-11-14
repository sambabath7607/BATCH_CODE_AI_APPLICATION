#!/bin/sh
# Démarrage du conteneur : attend la base de données, applique les migrations (service web seulement), puis lance la commande.
set -e

if [ -n "$DATABASE_URL" ]; then
  echo "Attente de la base de données…"
  python - <<'PY'
import os, sys, time
import psycopg
url = os.environ["DATABASE_URL"]
for attempt in range(30):
    try:
        psycopg.connect(url, connect_timeout=2).close()
        sys.exit(0)
    except psycopg.OperationalError:
        time.sleep(2)
print("Base de données injoignable", file=sys.stderr)
sys.exit(1)
PY
fi

if [ "${RUN_MIGRATIONS:-0}" = "1" ]; then
  python manage.py migrate --noinput
fi

exec "$@"
