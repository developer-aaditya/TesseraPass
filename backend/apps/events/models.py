from django.conf import settings
from django.db import models


class Venue(models.Model):
    name = models.CharField(max_length=255)
    city = models.CharField(max_length=100, db_index=True)
    address = models.TextField()
    capacity = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Venue"
        verbose_name_plural = "Venues"
        ordering = ["name"]
        indexes = [
            models.Index(fields=["city"], name="venue_city_idx"),
        ]

    def __str__(self):
        return f"{self.name} - {self.city}"


class Seat(models.Model):
    class Tier(models.TextChoices):
        STANDARD = "standard", "Standard"
        PREMIUM = "premium", "Premium"
        VIP = "vip", "VIP"

    venue = models.ForeignKey(Venue, on_delete=models.CASCADE, related_name="seats")
    section = models.CharField(max_length=50)  # 'Balcony', 'Orchestra', etc.
    row = models.CharField(max_length=10)  # 'A', 'B', 'C', etc.
    number = models.PositiveIntegerField()  # Seat number
    tier = models.CharField(max_length=10, choices=Tier.choices, default=Tier.STANDARD)

    class Meta:
        verbose_name = "Seat"
        verbose_name_plural = "Seats"
        ordering = ["venue", "section", "row", "number"]
        constraints = [
            models.UniqueConstraint(
                fields=["venue", "section", "row", "number"],
                name="unique_seat_per_venue",
            )
        ]
        indexes = [
            models.Index(fields=["venue", "section"], name="seat_venue_section_idx"),
        ]

    def __str__(self):
        return (
            f"{self.venue.name} - [{self.section}] "
            f"Row {self.row}{self.number} ({self.tier})"
        )


class Event(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SCHEDULED = "scheduled", "Scheduled"
        CANCELLED = "cancelled", "Cancelled"
        COMPLETED = "completed", "Completed"

    venue = models.ForeignKey(Venue, on_delete=models.CASCADE, related_name="events")
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="organized_events",
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    start_time = models.DateTimeField(db_index=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.DRAFT, db_index=True
    )
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Event"
        verbose_name_plural = "Events"
        ordering = ["-start_time"]
        indexes = [
            models.Index(fields=["start_time"], name="event_start_time_idx"),
            models.Index(
                fields=["status", "start_time"], name="event_status_start_time_idx"
            ),
        ]

    def __str__(self):
        start = self.start_time.strftime("%Y-%m-%d %H:%M")
        return f"{self.title} @ {self.venue.name} on {start}"


# Model for linking events and seats
class EventSeat(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        RESERVED = "reserved", "Reserved"
        BOOKED = "booked", "Booked"

    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="event_seats"
    )
    seat = models.ForeignKey(
        Seat, on_delete=models.CASCADE, related_name="event_instances"
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.AVAILABLE, db_index=True
    )
    price = models.DecimalField(max_digits=10, decimal_places=2)
    # Optional: time until which the seat is reserved
    reserved_until = models.DateTimeField(null=True, blank=True)
    reserved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reserved_seats",
    )
    # For optimistic concurrency control, we can add a version field
    version = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Event Seat"
        verbose_name_plural = "Event Seats"
        ordering = ["event", "seat"]
        constraints = [
            models.UniqueConstraint(fields=["event", "seat"], name="unique_event_seat")
        ]
        indexes = [
            models.Index(fields=["event", "status"], name="event_seat_status_idx"),
        ]
