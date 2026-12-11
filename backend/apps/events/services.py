from decimal import Decimal

from django.db import transaction

from .models import Event, EventSeat, Seat

TIER_PRICE_MULTIPLIERS = {
    Seat.Tier.STANDARD: Decimal("1.0"),
    Seat.Tier.PREMIUM: Decimal("1.5"),
    Seat.Tier.VIP: Decimal("2.0"),
}


@transaction.atomic
def generate_event_seats(event: Event) -> int:
    """
    Bulk generates EventSeat rows for all physical seats in the event's venue.
    The price for each EventSeat is calculated based on the seat's tier and
    the event's base price.
    """
    if event.event_seats.exists():
        raise ValueError("Event seats have already been generated for this event.")

    seats = Seat.objects.filter(venue=event.venue)
    event_seats_to_create = []
    for seat in seats:
        multiplier = TIER_PRICE_MULTIPLIERS.get(seat.tier, Decimal("1.0"))
        calculated_price = event.base_price * multiplier
        event_seats_to_create.append(
            EventSeat(
                event=event,
                seat=seat,
                price=calculated_price,
                status=EventSeat.Status.AVAILABLE,
                version=0,
            )
        )

    # Bulk create all EventSeat instances in a single query
    created_records = EventSeat.objects.bulk_create(
        event_seats_to_create, batch_size=1000
    )
    return len(created_records)
