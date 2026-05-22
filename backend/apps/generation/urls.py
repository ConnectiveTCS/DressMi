from django.urls import path

from .views import (
    GenerationUsageView,
    GenerationJobListView,
    start_generation,
    generation_job_status,
)

urlpatterns = [
    path('usage/', GenerationUsageView.as_view(), name='generation-usage'),
    path('start/', start_generation, name='generation-start'),
    path('jobs/', GenerationJobListView.as_view(), name='generation-jobs'),
    path('jobs/<uuid:job_id>/status/', generation_job_status, name='generation-job-status'),
]
