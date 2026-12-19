#!/usr/bin/env bash

set -o errexit

echo "Installing project dependencies..."

python -m pip install -r requirements.txt

echo "Building optimised website assets..."

python manage.py build_assets

echo "Collecting static files..."

python manage.py collectstatic --noinput

echo "Build completed successfully."