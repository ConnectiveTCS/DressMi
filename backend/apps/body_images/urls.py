from django.urls import path

from .views import BodyImageListCreateView, BodyImageDetailView

urlpatterns = [
    path('', BodyImageListCreateView.as_view(), name='body-image-list'),
    path('<uuid:pk>/', BodyImageDetailView.as_view(), name='body-image-detail'),
]
