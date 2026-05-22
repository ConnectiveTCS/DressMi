from django.db import transaction
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from apps.outfits.models import OutfitSelection
from apps.body_images.models import BodyImage
from apps.tryon.models import GeneratedPreview
from .models import GenerationUsage, GenerationJob
from .serializers import (
    GenerationUsageSerializer,
    GenerationJobSerializer,
    StartGenerationSerializer,
)
from .tasks import run_tryon_generation


class GenerationUsageView(generics.RetrieveAPIView):
    """GET /api/generation/usage/ — remaining quota for authenticated user (NFR8)."""
    serializer_class = GenerationUsageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        usage, _ = GenerationUsage.objects.get_or_create(user=self.request.user)
        return usage


class GenerationJobListView(generics.ListAPIView):
    """GET /api/generation/jobs/ — list generation jobs for user."""
    serializer_class = GenerationJobSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return GenerationJob.objects.filter(user=self.request.user).select_related('outfit')


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def start_generation(request):
    """
    POST /api/generation/start/
    Atomically checks and increments the generation quota before queuing.
    Implements BR11–BR12 and generation limit pattern with select_for_update().
    """
    serializer = StartGenerationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    outfit_id = serializer.validated_data['outfit_id']
    body_image_id = serializer.validated_data.get('body_image_id')

    # Validate outfit ownership
    try:
        outfit = OutfitSelection.objects.get(id=outfit_id, user=request.user)
    except OutfitSelection.DoesNotExist:
        raise ValidationError({'outfit_id': 'Outfit not found.'})

    # BR1: Must have a body image
    if body_image_id:
        try:
            body_image = BodyImage.objects.get(
                id=body_image_id, user=request.user,
                validation_status=BodyImage.ValidationStatus.VALID,
            )
        except BodyImage.DoesNotExist:
            raise ValidationError({'body_image_id': 'Valid body image not found.'})
    else:
        body_image = BodyImage.objects.filter(
            user=request.user, validation_status=BodyImage.ValidationStatus.VALID
        ).first()
        if not body_image:
            raise ValidationError(
                'You must have at least one validated body image to generate a try-on. (BR1)'
            )

    # BR12: Atomically check and reserve generation slot
    with transaction.atomic():
        usage = GenerationUsage.objects.select_for_update().get_or_create(user=request.user)[0]
        if usage.is_limit_reached:
            raise ValidationError(
                f'Monthly generation limit of {usage.monthly_limit} reached. (BR12)'
            )
        # Reserve the slot — only counted_against_limit=True after success (BR13)
        preview = GeneratedPreview.objects.create(
            user=request.user, outfit=outfit, status=GeneratedPreview.Status.PENDING
        )
        job = GenerationJob.objects.create(
            user=request.user,
            outfit=outfit,
            preview=preview,
            status=GenerationJob.Status.PENDING,
            counted_against_limit=False,
        )

    # Queue Celery task outside the atomic block
    run_tryon_generation.delay(str(job.id), str(body_image.id))

    return Response(
        GenerationJobSerializer(job).data,
        status=status.HTTP_202_ACCEPTED,
    )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def generation_job_status(request, job_id):
    """GET /api/generation/jobs/<job_id>/status/"""
    try:
        job = GenerationJob.objects.get(id=job_id, user=request.user)
    except GenerationJob.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    return Response(GenerationJobSerializer(job).data)
