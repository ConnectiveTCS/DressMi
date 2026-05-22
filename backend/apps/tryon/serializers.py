from rest_framework import serializers

from .models import GeneratedPreview


class GeneratedPreviewSerializer(serializers.ModelSerializer):
    preview_url = serializers.SerializerMethodField()
    ai_disclaimer = serializers.SerializerMethodField()

    class Meta:
        model = GeneratedPreview
        fields = [
            'id', 'outfit', 'status', 'preview_url', 'is_saved',
            'ai_disclaimer', 'created_at',
        ]
        read_only_fields = [
            'id', 'outfit', 'status', 'preview_url', 'ai_disclaimer', 'created_at',
        ]

    def get_preview_url(self, obj):
        return obj.preview_url or None

    def get_ai_disclaimer(self, obj):
        # BR7: Always include the disclaimer
        return GeneratedPreview.AI_DISCLAIMER
