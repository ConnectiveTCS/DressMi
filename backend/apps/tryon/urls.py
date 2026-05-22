from django.urls import path

from .views import GeneratedPreviewListView, GeneratedPreviewDetailView, SavedPreviewListView

urlpatterns = [
    path('', GeneratedPreviewListView.as_view(), name='preview-list'),
    path('saved/', SavedPreviewListView.as_view(), name='preview-saved-list'),
    path('<uuid:pk>/', GeneratedPreviewDetailView.as_view(), name='preview-detail'),
]
