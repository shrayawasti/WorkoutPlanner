import json
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import Exercise


class SmokeTests(TestCase):
    def test_health(self):
        response = self.client.get("/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_admin_requires_login(self):
        self.assertRedirects(self.client.get("/admin/"), "/admin/login/?next=/admin/")


class ExerciseTests(TestCase):
    def test_global_exercise(self):
        exercise = Exercise.objects.create(name="Squat", category="strength")
        self.assertIsNone(exercise.created_by)
        self.assertEqual(str(exercise), "Squat")
        self.assertIsNotNone(exercise.created_at)

    def test_private_exercises_without_external_ids(self):
        user = get_user_model().objects.create_user(username="lifter")
        for name in ("Squat", "Row"):
            Exercise.objects.create(name=name, category="strength", created_by=user)
        self.assertEqual(Exercise.objects.filter(created_by=user, external_id=None).count(), 2)

    def test_unique_external_id(self):
        fields = dict(name="Row", category="strength", external_id="row")
        Exercise.objects.create(**fields)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Exercise.objects.create(**fields)

    def test_independent_defaults(self):
        first, second = Exercise(), Exercise()
        for field in ("primary_muscles", "secondary_muscles", "instructions"):
            getattr(first, field).append("example")
            self.assertEqual(getattr(second, field), [])


class SeedExerciseTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "data.json"
        patcher = patch("workouts.management.commands.seed_exercises.DATA_FILE", self.path)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.row = {
            "id": "row",
            "name": "Row",
            "category": "strength",
            "equipment": "barbell",
            "primaryMuscles": ["middle back"],
            "secondaryMuscles": ["biceps"],
            "instructions": ["Pull."],
        }

    def seed(self, records):
        self.path.write_text(json.dumps(records), encoding="utf-8")
        output = StringIO()
        call_command("seed_exercises", stdout=output, stderr=StringIO())
        return output.getvalue().strip()

    def test_categories_and_mapping(self):
        categories = ["strength", "powerlifting", "olympic weightlifting", "strongman", "cardio"]
        records = [dict(self.row, id=c, category=c) for c in categories]
        self.assertEqual(self.seed(records), "created=4, updated=0, unchanged=0, filtered=1, invalid=0")
        self.assertFalse(Exercise.objects.filter(category="cardio").exists())
        row = Exercise.objects.get(external_id="strength")
        self.assertIsNone(row.created_by)
        self.assertEqual(row.primary_muscles, ["middle back"])
        self.assertEqual(row.secondary_muscles, ["biceps"])
        self.assertEqual(row.instructions, ["Pull."])
        self.assertEqual(row.equipment, "barbell")

    def test_repeat_and_update(self):
        self.seed([self.row])
        row = Exercise.objects.get()
        self.assertIn("unchanged=1", self.seed([self.row]))
        self.assertIn("updated=1", self.seed([dict(self.row, name="Bent Row")]))
        self.assertEqual(Exercise.objects.get().pk, row.pk)
        row.refresh_from_db()
        self.assertEqual(row.name, "Bent Row")

    def test_preserves_private_exercises_and_unlisted_globals(self):
        user = get_user_model().objects.create_user(username="owner")
        for owner, key in ((user, None), (user, "row"), (None, "old")):
            Exercise.objects.create(name="Mine", category="strength", created_by=owner, external_id=key)
        self.assertIn("invalid=1", self.seed([self.row]))
        self.assertEqual(Exercise.objects.filter(name="Mine").count(), 3)
        self.assertEqual(Exercise.objects.filter(created_by=user).count(), 2)

    def test_skips_bad_records(self):
        records = [None, {}, dict(self.row, name=" "), dict(self.row, instructions=[1]),
                   dict(self.row, equipment=False), self.row, self.row]
        self.assertIn("invalid=6", self.seed(records))
        self.assertEqual(Exercise.objects.get().name, "Row")

    def test_file_errors(self):
        with self.assertRaises(CommandError):
            call_command("seed_exercises")
        for content in ("{", "{}"):
            self.path.write_text(content, encoding="utf-8")
            with self.assertRaises(CommandError):
                call_command("seed_exercises")
