"""
jobs/filters.py — Advanced filtering for Job listings
"""
import django_filters
from .models import Job


class JobFilter(django_filters.FilterSet):
    title       = django_filters.CharFilter(lookup_expr='icontains')
    location    = django_filters.CharFilter(lookup_expr='icontains')
    salary_min  = django_filters.NumberFilter(field_name='salary_min', lookup_expr='gte')
    salary_max  = django_filters.NumberFilter(field_name='salary_max', lookup_expr='lte')
    posted_after = django_filters.DateFilter(field_name='posted_at', lookup_expr='date__gte')

    class Meta:
        model  = Job
        fields = [
            'job_type', 'experience', 'is_remote',
            'status', 'category', 'employer',
        ]
