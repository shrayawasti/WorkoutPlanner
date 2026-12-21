from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


def validate_string_list(value):
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ValidationError("Expected a list of strings.")


class Exercise(models.Model):
    external_id = models.CharField(max_length=255, unique=True, null=True, blank=True)
    name = models.CharField(max_length=255)
    equipment = models.CharField(max_length=100, blank=True)
    primary_muscles = models.JSONField(default=list, blank=True, validators=[validate_string_list])
    secondary_muscles = models.JSONField(default=list, blank=True, validators=[validate_string_list])
    instructions = models.JSONField(default=list, blank=True, validators=[validate_string_list])
    category = models.CharField(max_length=100)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
