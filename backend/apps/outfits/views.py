from rest_framework import generics, permissions

from .models import OutfitSelection
from .serializers import OutfitSelectionSerializer


class OutfitListCreateView(generics.ListCreateAPIView):
    """GET/POST /api/outfits/"""
    serializer_class = OutfitSelectionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return (
            OutfitSelection.objects
            .filter(user=self.request.user)
            .select_related('top', 'bottom', 'dress', 'body_image')
        )


class OutfitDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET/PATCH/DELETE /api/outfits/<id>/"""
    serializer_class = OutfitSelectionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return OutfitSelection.objects.filter(user=self.request.user)
