from django.contrib import admin

from .models import OutfitSelection


@admin.register(OutfitSelection)
class OutfitSelectionAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'top', 'bottom', 'dress', 'created_at']
    raw_id_fields = ['user', 'top', 'bottom', 'dress', 'body_image']
