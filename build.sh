#!/usr/bin/env bash
# Run by Render on every deploy.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate

# The free plan has no shell, so the admin account comes from environment variables.
if [ -n "$DJANGO_SUPERUSER_USERNAME" ]; then
    # Fails harmlessly when the account already exists.
    python manage.py createsuperuser --no-input || true
fi
