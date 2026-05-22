from django.contrib import admin

from .models import BodyImage


@admin.register(BodyImage)
class BodyImageAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'validation_status', 'label', 'created_at']
    list_filter = ['validation_status']
    raw_id_fields = ['user']
