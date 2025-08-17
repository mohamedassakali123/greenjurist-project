#!/bin/bash

# ============================================================================
# Script d'entrée Docker pour GreenJurist Django
# ============================================================================

set -e

echo "🚀 Démarrage de GreenJurist..."

# Attendre que PostgreSQL soit prêt
echo "⏳ Attente de PostgreSQL..."
while ! pg_isready -h $DB_HOST -p $DB_PORT -U $DB_USER; do
    echo "PostgreSQL n'est pas encore prêt, attente..."
    sleep 2
done
echo "✅ PostgreSQL est prêt !"

# Attendre que MongoDB soit prêt
echo "⏳ Attente de MongoDB..."
while ! nc -z $MONGODB_HOST $MONGODB_PORT; do
    echo "MongoDB n'est pas encore prêt, attente..."
    sleep 2
done
echo "✅ MongoDB est prêt !"

# Appliquer les migrations Django
echo "🔄 Application des migrations..."
python manage.py migrate --noinput

# Collecter les fichiers statiques
echo "📦 Collecte des fichiers statiques..."
python manage.py collectstatic --noinput

# Créer un superutilisateur si nécessaire
if [ "$CREATE_SUPERUSER" = "true" ]; then
    echo "👤 Création du superutilisateur..."
    python manage.py createsuperuser --noinput || true
fi

# Démarrer l'application
echo "🌐 Démarrage du serveur Django..."
exec python manage.py runserver 0.0.0.0:8000
