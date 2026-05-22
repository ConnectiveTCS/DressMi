from django.contrib import admin

from .models import GeneratedPreview


@admin.register(GeneratedPreview)
class GeneratedPreviewAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'status', 'is_saved', 'created_at']
    list_filter = ['status', 'is_saved']
    raw_id_fields = ['user', 'outfit']
