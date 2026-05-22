from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import GeneratedPreview
from .serializers import GeneratedPreviewSerializer


class GeneratedPreviewListView(generics.ListAPIView):
    """GET /api/tryon/ — list all previews for the authenticated user."""
    serializer_class = GeneratedPreviewSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return GeneratedPreview.objects.filter(user=self.request.user)


class GeneratedPreviewDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET/PATCH/DELETE /api/tryon/<id>/"""
    serializer_class = GeneratedPreviewSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return GeneratedPreview.objects.filter(user=self.request.user)

    def perform_destroy(self, instance):
        # Deleting a preview should not restore generation quota
        instance.delete()


class SavedPreviewListView(generics.ListAPIView):
    """GET /api/tryon/saved/ — list saved previews only."""
    serializer_class = GeneratedPreviewSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return GeneratedPreview.objects.filter(user=self.request.user, is_saved=True)
