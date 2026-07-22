import django_filters

from .models import Todo


class TODOFilter(django_filters.FilterSet):
    completed = django_filters.BooleanFilter()
    title = django_filters.CharFilter(lookup_expr='icontains')
    description = django_filters.CharFilter(lookup_expr='icontains')

    class Meta:
        model = Todo
        fields = ['title', 'description', 'completed']


class TODOOrdering:
    ordering_fields = ['id', 'title', 'completed']
    ordering = ['id']
