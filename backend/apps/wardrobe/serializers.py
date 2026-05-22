from rest_framework import serializers

from .models import ClothingItem


class ClothingItemSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ClothingItem
        fields = [
            'id', 'category', 'colour', 'occasions', 'seasons',
            'image_url', 'is_validated', 'created_at',
        ]
        read_only_fields = ['id', 'is_validated', 'image_url', 'created_at']

    def get_image_url(self, obj):
        return obj.image_url or None


class ClothingItemUploadSerializer(serializers.Serializer):
    image = serializers.ImageField()
    category = serializers.ChoiceField(choices=ClothingItem.category.field.choices if hasattr(ClothingItem, '_meta') else [])
    colour = serializers.CharField(max_length=15, required=False, allow_blank=True)
    occasions = serializers.ListField(
        child=serializers.CharField(max_length=10),
        required=False,
        default=list,
    )
    seasons = serializers.ListField(
        child=serializers.CharField(max_length=15),
        required=False,
        default=list,
    )

    def validate_category(self, value):
        from .models import ClothingCategory
        if value not in ClothingCategory.values:
            raise serializers.ValidationError('Invalid category.')
        return value

    def validate_colour(self, value):
        from .models import ClothingColour
        if value and value not in ClothingColour.values:
            raise serializers.ValidationError('Invalid colour choice.')
        return value

    def validate_occasions(self, value):
        from .models import ClothingOccasion
        for item in value:
            if item not in ClothingOccasion.values:
                raise serializers.ValidationError(f'Invalid occasion: {item}')
        return value

    def validate_seasons(self, value):
        from .models import ClothingSeason
        for item in value:
            if item not in ClothingSeason.values:
                raise serializers.ValidationError(f'Invalid season: {item}')
        return value
