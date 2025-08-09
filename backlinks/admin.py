from django.contrib import admin
from .models import BacklinkOrder, SavedSearch, Favorite


@admin.register(BacklinkOrder)
class BacklinkOrderAdmin(admin.ModelAdmin):
    """Admin interface for BacklinkOrder model"""
    
    list_display = ('id', 'buyer', 'website', 'price', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('buyer__email', 'buyer__username', 'website__url', 'website__title')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Order Info', {
            'fields': ('buyer', 'website', 'price', 'platform_fee', 'total_amount')
        }),
        ('Buyer Requirements', {
            'fields': ('target_url', 'anchor_text')
        }),
        ('Status & Workflow', {
            'fields': ('status', 'buyer_details_submitted_at', 'seller_confirmed_at', 'completed_at')
        }),
        ('Payment & Escrow', {
            'fields': ('stripe_payment_intent_id', 'escrow_released_at')
        }),
        ('Reviews', {
            'fields': ('buyer_rating', 'buyer_review', 'seller_rating', 'seller_review', 'reviews_published_at')
        }),
        ('Dispute', {
            'fields': ('dispute_reason', 'dispute_filed_at', 'dispute_resolved_at', 'dispute_resolution')
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'buyer_details_submitted_at', 'seller_confirmed_at', 'completed_at', 'escrow_released_at', 'reviews_published_at', 'dispute_filed_at', 'dispute_resolved_at')
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('buyer', 'website', 'website__seller')


@admin.register(SavedSearch)
class SavedSearchAdmin(admin.ModelAdmin):
    """Admin interface for SavedSearch model"""
    
    list_display = ('name', 'user', 'email_alerts_enabled', 'created_at')
    list_filter = ('email_alerts_enabled', 'created_at')
    search_fields = ('name', 'user__email', 'user__username')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Search Info', {
            'fields': ('user', 'name')
        }),
        ('Search Criteria', {
            'fields': ('min_price', 'max_price', 'min_da', 'max_da', 'backlink_type', 'keywords')
        }),
        ('Alerts', {
            'fields': ('email_alerts_enabled', 'last_alert_sent')
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'last_alert_sent')


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    """Admin interface for Favorite model"""
    
    list_display = ('user', 'website', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__email', 'user__username', 'website__url', 'website__title')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Favorite Info', {
            'fields': ('user', 'website')
        }),
    )
    
    readonly_fields = ('created_at',)
