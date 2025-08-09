import django_filters
from .models import Website


class WebsiteFilter(django_filters.FilterSet):
    """Filter for website listings"""
    
    # Price range filters
    min_price = django_filters.NumberFilter(field_name='price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='price', lookup_expr='lte')
    
    # Domain Authority range filters
    min_da = django_filters.NumberFilter(field_name='domain_authority', lookup_expr='gte')
    max_da = django_filters.NumberFilter(field_name='domain_authority', lookup_expr='lte')
    
    # Page Authority range filters
    min_pa = django_filters.NumberFilter(field_name='page_authority', lookup_expr='gte')
    max_pa = django_filters.NumberFilter(field_name='page_authority', lookup_expr='lte')
    
    # Organic traffic range filters
    min_traffic = django_filters.NumberFilter(field_name='organic_traffic', lookup_expr='gte')
    max_traffic = django_filters.NumberFilter(field_name='organic_traffic', lookup_expr='lte')
    
    # Referring domains range filters
    min_ref_domains = django_filters.NumberFilter(field_name='referring_domains', lookup_expr='gte')
    max_ref_domains = django_filters.NumberFilter(field_name='referring_domains', lookup_expr='lte')
    
    # Search filter
    search = django_filters.CharFilter(method='search_filter')
    
    # Date range filters
    created_after = django_filters.DateFilter(field_name='created_at', lookup_expr='gte')
    created_before = django_filters.DateFilter(field_name='created_at', lookup_expr='lte')
    
    class Meta:
        model = Website
        fields = {
            'backlink_type': ['exact'],
            'status': ['exact'],
        }
    
    def search_filter(self, queryset, name, value):
        """Custom search filter that searches across multiple fields"""
        return queryset.filter(
            django_filters.Q(url__icontains=value) |
            django_filters.Q(title__icontains=value) |
            django_filters.Q(description__icontains=value)
        ) 