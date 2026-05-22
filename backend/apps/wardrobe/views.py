import uuid
import boto3
from botocore.exceptions import ClientError
from django.conf import settings
from rest_framework import generics, permissions, status, parsers, filters
from rest_framework.response import Response

from .models import ClothingItem
from .serializers import ClothingItemSerializer, ClothingItemUploadSerializer


def _get_s3_client():
    return boto3.client(
        's3',
        endpoint_url=f"{'https' if settings.MINIO_USE_HTTPS else 'http'}://{settings.MINIO_ENDPOINT}",
        aws_access_key_id=settings.MINIO_ACCESS_KEY,
        aws_secret_access_key=settings.MINIO_SECRET_KEY,
    )


class ClothingItemListCreateView(generics.ListCreateAPIView):
    """GET/POST /api/clothing/"""
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [parsers.MultiPartParser, parsers.FormParser]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at', 'category']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ClothingItemUploadSerializer
        return ClothingItemSerializer

    def get_queryset(self):
        qs = ClothingItem.objects.filter(user=self.request.user)
        # Filter by category if provided
        category = self.request.query_params.get('category')
        if category:
            qs = qs.filter(category=category)
        return qs

    def create(self, request, *args, **kwargs):
        upload_serializer = ClothingItemUploadSerializer(data=request.data)
        upload_serializer.is_valid(raise_exception=True)

        image_file = upload_serializer.validated_data['image']
        s3 = _get_s3_client()
        object_key = f"clothing/{request.user.id}/{uuid.uuid4()}.jpg"
        image_file.seek(0)
        s3.upload_fileobj(
            image_file,
            settings.MINIO_BUCKET_NAME,
            object_key,
            ExtraArgs={'ContentType': image_file.content_type},
        )

        item = ClothingItem.objects.create(
            user=request.user,
            image_key=object_key,
            category=upload_serializer.validated_data['category'],
            colour=upload_serializer.validated_data.get('colour', ''),
            occasions=upload_serializer.validated_data.get('occasions', []),
            seasons=upload_serializer.validated_data.get('seasons', []),
            is_validated=True,
        )
        return Response(ClothingItemSerializer(item).data, status=status.HTTP_201_CREATED)


class ClothingItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET/PATCH/DELETE /api/clothing/<id>/"""
    serializer_class = ClothingItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ClothingItem.objects.filter(user=self.request.user)

    def perform_destroy(self, instance):
        try:
            s3 = _get_s3_client()
            s3.delete_object(Bucket=settings.MINIO_BUCKET_NAME, Key=instance.image_key)
        except ClientError:
            pass
        instance.delete()
