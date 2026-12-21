from django.contrib import admin

from .models import Exercise


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ("name", "equipment", "category", "created_by")
    search_fields = ("name",)
    list_filter = ("category", "equipment")
