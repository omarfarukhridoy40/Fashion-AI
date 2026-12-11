#!/bin/sh
# HD-3: the app as it runs on Render (DEBUG off, gunicorn.conf.py, database cache, WhiteNoise), on a throwaway database.
set -e
python manage.py createcachetable
python manage.py migrate --noinput -v 0
python manage.py load_initial_data -v 0
python manage.py load_fashion_data -v 0
python manage.py fetch_mediapipe || echo "fetch_mediapipe failed: the camera loads MediaPipe from the CDN"
python manage.py collectstatic --noinput -v 0
python manage.py shell -c "exec(open('/perf/seed_perf.py').read())"
exec gunicorn core.wsgi:application -c gunicorn.conf.py --bind 0.0.0.0:8001
