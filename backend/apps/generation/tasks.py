import logging
import requests
from celery import shared_task
from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.utils import timezone

logger = logging.getLogger(__name__)


FASHN_CATEGORY_MAP = {
    'top': 'tops',
    'bottom': 'bottoms',
    'dress': 'one-pieces',
}


@shared_task(bind=True, max_retries=3, default_retry_delay=30)
def run_tryon_generation(self, job_id: str, body_image_id: str):
    """
    Celery task: calls Fashn.ai, polls for result, saves preview.
    BR13: Only marks counted_against_limit=True on success.
    """
    from apps.generation.models import GenerationJob, GenerationUsage
    from apps.tryon.models import GeneratedPreview
    from apps.body_images.models import BodyImage

    try:
        job = GenerationJob.objects.select_related('outfit', 'outfit__top', 'outfit__bottom', 'outfit__dress', 'preview').get(id=job_id)
        body_image = BodyImage.objects.get(id=body_image_id)
    except Exception as exc:
        logger.error("run_tryon_generation: could not load job/body_image: %s", exc)
        return

    job.status = GenerationJob.Status.PROCESSING
    job.save(update_fields=['status'])
    job.preview.status = GeneratedPreview.Status.PROCESSING
    job.preview.save(update_fields=['status'])

    outfit = job.outfit
    if outfit.dress:
        garment_key = outfit.dress.image_key
        category = FASHN_CATEGORY_MAP['dress']
    elif outfit.top:
        garment_key = outfit.top.image_key
        category = FASHN_CATEGORY_MAP['top']
    else:
        _fail_job(job, "Outfit has no garment.")
        return

    fashn_base = getattr(settings, 'FASHN_API_BASE_URL', 'https://api.fashn.ai/v1')
    headers = {
        'Authorization': f"Bearer {settings.FASHN_API_KEY}",
        'Content-Type': 'application/json',
    }

    try:
        # Submit generation request to Fashn.ai
        response = requests.post(
            f"{fashn_base}/run",
            json={
                'model_image': _get_presigned_url(body_image.image_key),
                'garment_image': _get_presigned_url(garment_key),
                'category': category,
            },
            headers=headers,
            timeout=30,
        )
        response.raise_for_status()
        prediction_id = response.json()['id']
    except Exception as exc:
        logger.error("Fashn.ai submit failed for job %s: %s", job_id, exc)
        _fail_job(job, f"API submission failed: {exc}")
        return

    job.fashn_prediction_id = prediction_id
    job.save(update_fields=['fashn_prediction_id'])

    # Poll for result (up to 20 attempts, 5s apart)
    import time
    for attempt in range(20):
        time.sleep(5)
        try:
            status_resp = requests.get(
                f"{fashn_base}/status/{prediction_id}",
                headers=headers,
                timeout=15,
            )
            status_resp.raise_for_status()
            data = status_resp.json()
        except Exception as exc:
            logger.warning("Fashn.ai poll failed (attempt %d): %s", attempt, exc)
            continue

        fashn_status = data.get('status')
        if fashn_status == 'completed':
            output_url = data.get('output', [None])[0]
            if not output_url:
                _fail_job(job, "No output URL in Fashn.ai response.")
                return
            # Save preview URL and mark success
            with transaction.atomic():
                job.preview.preview_url = output_url
                job.preview.status = GeneratedPreview.Status.COMPLETE
                job.preview.save(update_fields=['preview_url', 'status'])
                job.status = GenerationJob.Status.COMPLETE
                job.counted_against_limit = True  # BR13: counted only on success
                job.save(update_fields=['status', 'counted_against_limit'])
                # Increment usage count atomically
                GenerationUsage.objects.filter(user=job.user).update(
                    generations_used=F('generations_used') + 1
                )
            logger.info("Generation job %s completed successfully.", job_id)
            return
        elif fashn_status in ('failed', 'error'):
            _fail_job(job, data.get('error', 'Unknown Fashn.ai error.'))
            return

    _fail_job(job, "Generation timed out waiting for Fashn.ai.")


def _fail_job(job, reason: str):
    from apps.tryon.models import GeneratedPreview
    job.status = job.Status.FAILED
    job.failure_reason = reason
    job.counted_against_limit = False  # BR13: failed jobs don't count
    job.save(update_fields=['status', 'failure_reason', 'counted_against_limit'])
    job.preview.status = GeneratedPreview.Status.FAILED
    job.preview.save(update_fields=['status'])
    logger.error("Generation job %s failed: %s", job.id, reason)


def _get_presigned_url(object_key: str) -> str:
    import boto3
    from django.conf import settings
    s3 = boto3.client(
        's3',
        endpoint_url=f"{'https' if settings.MINIO_USE_HTTPS else 'http'}://{settings.MINIO_ENDPOINT}",
        aws_access_key_id=settings.MINIO_ACCESS_KEY,
        aws_secret_access_key=settings.MINIO_SECRET_KEY,
    )
    return s3.generate_presigned_url(
        'get_object',
        Params={'Bucket': settings.MINIO_BUCKET_NAME, 'Key': object_key},
        ExpiresIn=3600,
    )


@shared_task
def reset_monthly_generation_limits():
    """
    Celery Beat task: runs 1st of each month at midnight.
    Resets generations_used to 0 for all users.
    """
    from apps.generation.models import GenerationUsage
    updated = GenerationUsage.objects.all().update(
        generations_used=0,
        reset_date=_next_reset_date(),
    )
    logger.info("Reset generation limits for %d users.", updated)


def _next_reset_date():
    from dateutil.relativedelta import relativedelta
    today = timezone.now().date()
    return today.replace(day=1) + relativedelta(months=1)
