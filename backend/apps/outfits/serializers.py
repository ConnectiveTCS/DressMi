from rest_framework import serializers

from apps.wardrobe.models import ClothingItem
from apps.body_images.models import BodyImage
from .models import OutfitSelection


class OutfitSelectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = OutfitSelection
        fields = [
            'id', 'top', 'bottom', 'dress', 'body_image', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def validate(self, data):
        user = self.context['request'].user

        # Validate top ownership
        top = data.get('top')
        if top and top.user != user:
            raise serializers.ValidationError({'top': 'Invalid clothing item.'})

        # Validate bottom ownership
        bottom = data.get('bottom')
        if bottom and bottom.user != user:
            raise serializers.ValidationError({'bottom': 'Invalid clothing item.'})

        # Validate dress ownership
        dress = data.get('dress')
        if dress and dress.user != user:
            raise serializers.ValidationError({'dress': 'Invalid clothing item.'})

        # Validate body_image ownership (OCR6)
        body_image = data.get('body_image')
        if body_image and body_image.user != user:
            raise serializers.ValidationError({'body_image': 'Invalid body image.'})

        return data

    def create(self, validated_data):
        instance = OutfitSelection(**validated_data, user=self.context['request'].user)
        instance.full_clean()  # OCR1–OCR4 enforcement
        instance.save()
        return instance

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.full_clean()
        instance.save()
        return instance
