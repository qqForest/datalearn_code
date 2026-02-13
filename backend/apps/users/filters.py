import django_filters
from django.db.models import Q

from apps.users.models import User


class UserFilter(django_filters.FilterSet):
    role = django_filters.ChoiceFilter(choices=User.ROLE_CHOICES)
    search = django_filters.CharFilter(method="filter_search")

    class Meta:
        model = User
        fields = ["role"]

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(
            Q(username__icontains=value) | Q(email__icontains=value)
        )
