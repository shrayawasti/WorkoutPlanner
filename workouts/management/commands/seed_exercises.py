import json
from collections import Counter
from pathlib import Path

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from workouts.models import Exercise, validate_string_list

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "exercises.json"
CATEGORIES = {"strength", "powerlifting", "olympic weightlifting", "strongman"}


def parse_record(record):
    if not isinstance(record, dict):
        raise ValidationError("Expected an object.")

    for key in ("id", "name", "category"):
        if not isinstance(record.get(key), str) or not record[key].strip():
            raise ValidationError(f"Missing or invalid {key}.")
    equipment = record.get("equipment")
    if equipment is not None and not isinstance(equipment, str):
        raise ValidationError("Invalid equipment.")
    for key in ("primaryMuscles", "secondaryMuscles", "instructions"):
        validate_string_list(record.get(key))

    fields = {
        "name": record["name"],
        "equipment": equipment or "",
        "category": record["category"],
        "primary_muscles": record["primaryMuscles"],
        "secondary_muscles": record["secondaryMuscles"],
        "instructions": record["instructions"],
    }
    exercise = Exercise(external_id=record["id"], **fields)
    exercise.full_clean(validate_unique=False)
    return exercise.external_id, fields


class Command(BaseCommand):
    help = "Import global lifting exercises from the bundled Free Exercise DB snapshot."

    def handle(self, *args, **options):
        try:
            records = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            raise CommandError(f"Cannot read {DATA_FILE}: {error}") from error
        if not isinstance(records, list):
            raise CommandError("Expected a JSON array of exercises.")

        counts = Counter()
        seen = set()
        with transaction.atomic():
            for index, record in enumerate(records, start=1):
                try:
                    external_id, fields = parse_record(record)
                except ValidationError as error:
                    self.stderr.write(f"Record {index}: {error}")
                    counts["invalid"] += 1
                    continue

                if fields["category"] not in CATEGORIES:
                    counts["filtered"] += 1
                    continue
                if external_id in seen:
                    counts["invalid"] += 1
                    continue
                seen.add(external_id)

                exercise, created = Exercise.objects.get_or_create(
                    external_id=external_id, defaults=fields
                )
                if created:
                    counts["created"] += 1
                elif exercise.created_by_id is not None:
                    counts["invalid"] += 1
                elif all(getattr(exercise, key) == value for key, value in fields.items()):
                    counts["unchanged"] += 1
                else:
                    for key, value in fields.items():
                        setattr(exercise, key, value)
                    exercise.save(update_fields=fields.keys())
                    counts["updated"] += 1

        labels = ("created", "updated", "unchanged", "filtered", "invalid")
        self.stdout.write(", ".join(f"{key}={counts[key]}" for key in labels))
