# WorkoutPlanner

A Django starter for building workouts quickly and tracking lift performance by date.
The project currently includes Django admin, a health endpoint and smoke tests.

## Local setup

Use Python 3.12 and Docker Compose. Run these commands from the repository root on macOS or Linux.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python init_env.py
set -a
source .env
set +a
docker compose up -d --wait db
python manage.py migrate
python manage.py test
python manage.py createsuperuser
python manage.py runserver
```

Visit [health](http://127.0.0.1:8000/health/) or [admin](http://127.0.0.1:8000/admin/).
PostgreSQL uses localhost port 5433. Keep the generated .env private and reuse it with the database volume.
For a separate SQLite development database, replace the Docker command with `export USE_SQLITE=1`.

## Subsequent runs

```sh
source .venv/bin/activate
set -a
source .env
set +a
docker compose up -d --wait db
python manage.py runserver
```

## First milestone

- [ ] Build a reusable, ordered workout from a searchable exercise list.
- [ ] Start an independent dated session from a template or an empty workout.
- [ ] Show previous performance and autosave weight and reps per set.
- [ ] Browse completed sessions by date and review the history of each lift.

Editing a template must preserve every recorded session. Each user should only see their own logs.
