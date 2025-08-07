from django.contrib import admin
from .models import Website, WebsitePage


@admin.register(Website)
class WebsiteAdmin(admin.ModelAdmin):
    """Admin interface for Website model"""
    
    list_display = ('domain', 'name', 'owner', 'domain_authority', 'monthly_traffic', 'is_verified', 'is_active', 'commission_rate')
    list_filter = ('is_verified', 'is_active', 'language', 'category', 'created_at')
    search_fields = ('domain', 'name', 'owner__email', 'owner__username')
    ordering = ('-domain_authority', '-monthly_traffic')
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('owner', 'domain', 'name', 'description')
        }),
        ('Metrics', {
            'fields': ('domain_authority', 'page_authority', 'monthly_traffic', 'alexa_rank')
        }),
        ('Content Info', {
            'fields': ('language', 'category', 'niche')
        }),
        ('Status', {
            'fields': ('is_verified', 'is_active', 'verification_date')
        }),
        ('Commission', {
            'fields': ('commission_rate',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('owner')


@admin.register(WebsitePage)
class WebsitePageAdmin(admin.ModelAdmin):
    """Admin interface for WebsitePage model"""
    
    list_display = ('website', 'title', 'url', 'page_authority', 'monthly_traffic', 'is_available', 'available_slots')
    list_filter = ('is_available', 'content_type', 'website__is_verified')
    search_fields = ('website__domain', 'title', 'url')
    ordering = ('-page_authority', '-monthly_traffic')
    
    fieldsets = (
        ('Page Info', {
            'fields': ('website', 'url', 'title', 'description')
        }),
        ('Metrics', {
            'fields': ('page_authority', 'monthly_traffic')
        }),
        ('Content Type', {
            'fields': ('content_type',)
        }),
        ('Availability', {
            'fields': ('is_available', 'max_backlinks', 'current_backlinks')
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'available_slots')
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('website')
