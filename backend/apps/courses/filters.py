import django_filters
from django.db.models import Q

from apps.courses.models import Course, Tag


class CourseFilter(django_filters.FilterSet):
    level = django_filters.ChoiceFilter(choices=Course.LEVEL_CHOICES)
    language = django_filters.ChoiceFilter(choices=Course.LANGUAGE_CHOICES)
    tags = django_filters.ModelMultipleChoiceFilter(
        queryset=Tag.objects.all(),
        field_name="tags",
        conjoined=False,
    )
    search = django_filters.CharFilter(method="filter_search")

    class Meta:
        model = Course
        fields = ["level", "language", "tags"]

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(
            Q(title__icontains=value) | Q(description__icontains=value)
        )
