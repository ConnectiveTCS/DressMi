import uuid
import boto3
from botocore.exceptions import ClientError
from django.conf import settings
from rest_framework import generics, permissions, status, parsers
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import BodyImage
from .serializers import BodyImageSerializer, BodyImageUploadSerializer
from .validation import validate_body_image


def _get_s3_client():
    return boto3.client(
        's3',
        endpoint_url=f"{'https' if settings.MINIO_USE_HTTPS else 'http'}://{settings.MINIO_ENDPOINT}",
        aws_access_key_id=settings.MINIO_ACCESS_KEY,
        aws_secret_access_key=settings.MINIO_SECRET_KEY,
    )


class BodyImageListCreateView(generics.ListCreateAPIView):
    """GET/POST /api/body-images/"""
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [parsers.MultiPartParser, parsers.FormParser]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return BodyImageUploadSerializer
        return BodyImageSerializer

    def get_queryset(self):
        # NFR2: user-scoped access only
        return BodyImage.objects.filter(user=self.request.user).select_related('user')

    def create(self, request, *args, **kwargs):
        # NFR12: require consent before storing body image
        if not request.user.has_body_image_consent():
            raise ValidationError(
                'You must provide consent before uploading body images.'
            )
        upload_serializer = BodyImageUploadSerializer(data=request.data)
        upload_serializer.is_valid(raise_exception=True)
        image_file = upload_serializer.validated_data['image']
        label = upload_serializer.validated_data.get('label', '')

        # Validate image quality (BR9)
        is_valid, message = validate_body_image(image_file)

        # Upload to MinIO with UUID key to prevent enumeration
        s3 = _get_s3_client()
        object_key = f"body-images/{request.user.id}/{uuid.uuid4()}.jpg"
        image_file.seek(0)
        s3.upload_fileobj(
            image_file,
            settings.MINIO_BUCKET_NAME,
            object_key,
            ExtraArgs={'ContentType': image_file.content_type},
        )

        body_image = BodyImage.objects.create(
            user=request.user,
            image_key=object_key,
            label=label,
            validation_status=BodyImage.ValidationStatus.VALID if is_valid else BodyImage.ValidationStatus.INVALID,
            validation_message=message,
        )
        return Response(
            BodyImageSerializer(body_image).data,
            status=status.HTTP_201_CREATED,
        )


class BodyImageDetailView(generics.RetrieveDestroyAPIView):
    """GET/DELETE /api/body-images/<id>/"""
    serializer_class = BodyImageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return BodyImage.objects.filter(user=self.request.user)

    def perform_destroy(self, instance):
        # Delete from MinIO then DB (BR8)
        try:
            s3 = _get_s3_client()
            s3.delete_object(Bucket=settings.MINIO_BUCKET_NAME, Key=instance.image_key)
        except ClientError:
            pass  # Continue deletion even if MinIO fails
        instance.delete()
