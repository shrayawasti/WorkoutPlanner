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

## Exercise library

After activating the environment, loading .env and starting the database, run
these commands once per new database and again after updating the snapshot.

```sh
python manage.py migrate
python manage.py seed_exercises
```

The command works offline. It imports strength, powerlifting, olympic weightlifting
and strongman exercises as global rows (no owner). It matches by external ID,
updates changed fields and leaves unlisted rows alone. Private exercises have an
owner and can omit the external ID. Conflicts with private IDs, repeated IDs and
malformed records count as invalid. Other categories count as filtered.
An empty database should yield 678 created, 219 filtered and 0 invalid.
Rerunning with the same data should report 678 unchanged.

[Free Exercise DB](https://github.com/yuhonas/free-exercise-db) provides
[the JSON snapshot](https://github.com/yuhonas/free-exercise-db/blob/a304abf2afcf2d2e89db658431f2a1ae52b5ebf1/dist/exercises.json)
stored in `workouts/data/exercises.json` at commit `a304abf2afcf2d2e89db658431f2a1ae52b5ebf1`.
The exercise JSON is public domain under
[The Unlicense](https://github.com/yuhonas/free-exercise-db/blob/a304abf2afcf2d2e89db658431f2a1ae52b5ebf1/LICENSE).
Image rights are separate. The importer ignores image paths and no images are bundled.
Iron Cross and Side Jackknife have empty instruction lists in this snapshot.
