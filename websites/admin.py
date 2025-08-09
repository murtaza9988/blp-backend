from django.contrib import admin
from .models import Website


@admin.register(Website)
class WebsiteAdmin(admin.ModelAdmin):
    """Admin interface for Website model"""
    
    list_display = ('url', 'title', 'seller', 'backlink_type', 'price', 'domain_authority', 'status', 'created_at')
    list_filter = ('status', 'backlink_type', 'created_at')
    search_fields = ('url', 'title', 'seller__email', 'seller__username')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('seller', 'url', 'title', 'description')
        }),
        ('Backlink Details', {
            'fields': ('backlink_type', 'price')
        }),
        ('SEO Metrics', {
            'fields': ('domain_authority', 'page_authority', 'organic_traffic', 'referring_domains')
        }),
        ('Status & Moderation', {
            'fields': ('status', 'rejection_reason', 'reviewed_by', 'reviewed_at')
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'reviewed_by', 'reviewed_at')
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('seller', 'reviewed_by')
    
    def save_model(self, request, obj, form, change):
        if 'status' in form.changed_data:
            obj.reviewed_by = request.user
        super().save_model(request, obj, form, change)
