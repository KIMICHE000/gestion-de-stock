#!/bin/bash

# Arrêter en cas d'erreur
set -e

echo "En attente de la base de données..."
while ! nc -z $DB_HOST $DB_PORT; do
  sleep 0.1
done
echo "Base de données démarrée"

# Exécuter les migrations
echo "Exécution des migrations..."
python manage.py migrate --noinput

# Collecter les fichiers statiques
echo "Collecte des fichiers statiques..."
python manage.py collectstatic --noinput

# Créer un superutilisateur si les variables sont définies
if [ "$DJANGO_SUPERUSER_USERNAME" ] && [ "$DJANGO_SUPERUSER_PASSWORD" ] && [ "$DJANGO_SUPERUSER_EMAIL" ]; then
    echo "Création du superutilisateur..."
    python manage.py createsuperuser --noinput || true
fi

# Exécuter la commande passée en argument
exec "$@"
