from django.urls import path

from .views import ClothingItemListCreateView, ClothingItemDetailView

urlpatterns = [
    path('', ClothingItemListCreateView.as_view(), name='clothing-list'),
    path('<uuid:pk>/', ClothingItemDetailView.as_view(), name='clothing-detail'),
]
