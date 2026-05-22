from django.contrib import admin

from .models import GenerationUsage, GenerationJob


@admin.register(GenerationUsage)
class GenerationUsageAdmin(admin.ModelAdmin):
    list_display = ['user', 'generations_used', 'monthly_limit', 'reset_date']
    raw_id_fields = ['user']


@admin.register(GenerationJob)
class GenerationJobAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'status', 'counted_against_limit', 'created_at']
    list_filter = ['status', 'counted_against_limit']
    raw_id_fields = ['user', 'outfit']
