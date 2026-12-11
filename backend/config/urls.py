from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


def health_check(request):
    return JsonResponse(
        {
            "status": "healthy",
            "service": "tessera-pass",
            "version": "1.0.0",
        },
        status=200,
    )


urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health_check, name="health_check"),
    # OpenAPI schema and documentation endpoints
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(), name="swagger-ui"),
    # API v1 routes
    path("api/v1/auth/", include("users.urls")),
    path("api/v1/", include("events.urls")),
]
