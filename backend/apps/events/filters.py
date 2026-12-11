import django_filters

from .models import Event


class EventFilter(django_filters.FilterSet):
    city = django_filters.CharFilter(field_name="venue__city", lookup_expr="iexact")
    min_date = django_filters.DateFilter(field_name="date", lookup_expr="gte")
    max_date = django_filters.DateFilter(field_name="date", lookup_expr="lte")
    min_price = django_filters.NumberFilter(field_name="base_price", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="base_price", lookup_expr="lte")

    class Meta:
        model = Event
        fields = ["city", "status", "min_date", "max_date", "min_price", "max_price"]
