import django_filters

from apps.courses.models import Course


class CourseFilter(django_filters.FilterSet):
    level = django_filters.ChoiceFilter(choices=Course.LEVEL_CHOICES)
    language = django_filters.ChoiceFilter(choices=Course.LANGUAGE_CHOICES)
    is_published = django_filters.BooleanFilter()
    search = django_filters.CharFilter(field_name="title", lookup_expr="icontains")
    tags = django_filters.CharFilter(field_name="tags__slug", lookup_expr="exact")

    class Meta:
        model = Course
        fields = ["level", "language", "is_published"]
