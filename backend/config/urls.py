from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/auth/', include('apps.users.urls')),
    path('api/body-images/', include('apps.body_images.urls')),
    path('api/clothing/', include('apps.wardrobe.urls')),
    path('api/outfits/', include('apps.outfits.urls')),
    path('api/tryon/', include('apps.tryon.urls')),
    path('api/generation/', include('apps.generation.urls')),
    path('api/health/', include('config.health_urls')),
]
