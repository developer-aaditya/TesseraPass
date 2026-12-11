from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from users.permissions import IsOrganizer, IsOwnerOrAdmin

from .filters import EventFilter
from .models import Event, Venue
from .serializers import (
    EventDetailSerializer,
    EventListSerializer,
    EventWriteSerializer,
    VenueSerializer,
)
from .services import generate_event_seats


class VenueViewSet(viewsets.ModelViewSet):
    queryset = Venue.objects.all().order_by("name")
    serializer_class = VenueSerializer

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [AllowAny]
        else:
            return [IsOrganizer()]


class EventViewSet(viewsets.ModelViewSet):
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_class = EventFilter
    search_fields = ["title", "venue__name", "venue__city"]
    ordering_fields = ["start_time", "base_price"]

    def get_queryset(self):
        queryset = Event.objects.select_related("venue", "organizer")
        # Customer and anonymous users can only see scheduled events
        if self.action in ["list", "retrieve"]:
            if not (
                self.request.user.is_authenticated and self.request.user.is_organizer
            ):
                return queryset.filter(status=Event.Status.SCHEDULED)
        return queryset

    def set_serializer_class(self):
        if self.action == "list":
            return EventListSerializer
        elif self.action == "retrieve":
            return EventDetailSerializer
        else:
            return EventWriteSerializer

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [AllowAny()]
        if self.action in ["create"]:
            return [IsOrganizer()]
        return [IsOrganizer(), IsOwnerOrAdmin()]

    @action(
        detail=True, methods=["post"], permission_classes=[IsOrganizer, IsOwnerOrAdmin]
    )
    def schedule(self, request, pk=None):
        """Schedule an event and triggers bulk seat generation."""
        event = self.get_object()
        if event.status == Event.Status.SCHEDULED:
            return Response(
                {"detail": "Event is already scheduled."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        event.status = Event.Status.SCHEDULED
        event.save(update_fields=["status", "updated_at"])

        seats_created = generate_event_seats(event)
        return Response(
            {
                "status": "Event scheduled successfully.",
                "event_seats_created": seats_created,
            },
            status=status.HTTP_200_OK,
        )
