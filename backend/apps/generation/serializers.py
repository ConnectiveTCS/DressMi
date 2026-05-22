from rest_framework import serializers

from .models import GenerationUsage, GenerationJob


class GenerationUsageSerializer(serializers.ModelSerializer):
    generations_remaining = serializers.IntegerField(read_only=True)
    is_limit_reached = serializers.BooleanField(read_only=True)

    class Meta:
        model = GenerationUsage
        fields = [
            'generations_used', 'monthly_limit', 'generations_remaining',
            'is_limit_reached', 'reset_date',
        ]


class GenerationJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = GenerationJob
        fields = [
            'id', 'outfit', 'preview', 'status', 'failure_reason',
            'counted_against_limit', 'created_at',
        ]
        read_only_fields = [
            'id', 'preview', 'status', 'failure_reason',
            'counted_against_limit', 'created_at',
        ]


class StartGenerationSerializer(serializers.Serializer):
    outfit_id = serializers.UUIDField()
    body_image_id = serializers.UUIDField(required=False, allow_null=True)
