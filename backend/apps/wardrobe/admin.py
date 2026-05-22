from django.contrib import admin

from .models import ClothingItem


@admin.register(ClothingItem)
class ClothingItemAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'category', 'colour', 'is_validated', 'created_at']
    list_filter = ['category', 'colour', 'is_validated']
    raw_id_fields = ['user']
