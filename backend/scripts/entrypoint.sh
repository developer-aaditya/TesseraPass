#!/bin/bash
set -e


echo "Waiting for database to be ready..."
while ! nc -z -v -w30 $POSTGRES_HOST $POSTGRES_PORT; do
  sleep 0.5
done
echo "Database is ready!"

# Apply database migrations before starting the server
echo "Applying database migrations..."
python manage.py migrate --noinput

if [ "$DJANGO_SETTINGS_MODULE" = "config.settings.prod" ]; then
    echo "Collecting static files..."
    python manage.py collectstatic --noinput
fi


exec "$@"