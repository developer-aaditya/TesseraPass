from collections import defaultdict

from rest_framework import serializers

from .models import Event, EventSeat, Seat, Venue


class VenueSerializer(serializers.ModelSerializer):
    class Meta:
        model = Venue
        fields = ["id", "name", "address", "city"]


class SeatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Seat
        fields = ["id", "section", "row", "number", "tier"]


class EventSeatMapItemSerializer(serializers.ModelSerializer):
    seat_id = serializers.IntegerField(source="seat.id")
    row = serializers.CharField(source="seat.row")
    number = serializers.IntegerField(source="seat.number")
    tier = serializers.CharField(source="seat.tier")

    class Meta:
        model = EventSeat
        fields = ["id", "seat_id", "row", "number", "tier", "price", "status"]


class EventListSerializer(serializers.ModelSerializer):
    venue_name = serializers.CharField(source="venue.name", read_only=True)
    city = serializers.CharField(source="venue.city", read_only=True)

    class Meta:
        model = Event
        fields = [
            "id",
            "title",
            "venue_name",
            "city",
            "start_time",
            "status",
            "base_price",
        ]


class EventDetailSerializer(serializers.ModelSerializer):
    venue = VenueSerializer(read_only=True)
    organizer_email = serializers.CharField(source="organizer.email", read_only=True)
    seat_map = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id",
            "title",
            "description",
            "venue",
            "start_time",
            "status",
            "base_price",
            "organizer_email",
            "seat_map",
        ]

    def get_seat_map(self, obj):
        """Group EventSeats by section and sort them by row and number.
        For the interactive frontend seat selecor"""
        seats_queryset = (
            obj.event_seats.select_related("seat")
            .all()
            .order_by("seat__section", "seat__row", "seat__number")
        )
        grouped_seats = defaultdict(list)
        for event_seat in seats_queryset:
            serialized_seat = EventSeatMapItemSerializer(event_seat).data
            grouped_seats[event_seat.seat.section].append(serialized_seat)

        return grouped_seats


class EventWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = [
            "id",
            "title",
            "description",
            "venue",
            "start_time",
            "status",
            "base_price",
        ]

    def create(self, validated_data):
        # Ensure that the organizer is set to the currently authenticated user
        validated_data["organizer"] = self.context["request"].user
        return super().create(validated_data)
