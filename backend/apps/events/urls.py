from rest_framework.routers import DefaultRouter

from .views import EventViewSet, VenueViewSet

router = DefaultRouter()
router.register(r"venues", VenueViewSet, basename="venue")
router.register(r"events", EventViewSet, basename="event")

urlpatterns = router.urls
