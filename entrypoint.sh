#!/bin/sh

set -e

cp /config/.pgpass /etc/postgresql/.pgpass
chmod 600 /etc/postgresql/.pgpass

python manage.py migrate

exec "$@"