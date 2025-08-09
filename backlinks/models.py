from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from websites.models import Website

User = get_user_model()

class BacklinkOrder(models.Model):
    """Model for backlink purchase orders"""
    
    STATUS_CHOICES = [
        ('pending_payment', 'Pending Payment'),
        ('paid', 'Paid'),
        ('buyer_details_pending', 'Buyer Details Pending'),
        ('seller_review_pending', 'Seller Review Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('disputed', 'Disputed'),
        ('cancelled', 'Cancelled'),
    ]
    
    # Order details
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='purchased_backlinks')
    website = models.ForeignKey(Website, on_delete=models.CASCADE, related_name='orders')
    
    # Transaction details
    price = models.DecimalField(max_digits=10, decimal_places=2)
    platform_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Buyer requirements
    target_url = models.URLField(max_length=500, blank=True, null=True)
    anchor_text = models.CharField(max_length=200, blank=True, null=True)
    
    # Status and workflow
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending_payment')
    buyer_details_submitted_at = models.DateTimeField(null=True, blank=True)
    seller_confirmed_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Payment and escrow
    stripe_payment_intent_id = models.CharField(max_length=255, blank=True, null=True)
    escrow_released_at = models.DateTimeField(null=True, blank=True)
    
    # Ratings and reviews
    buyer_rating = models.IntegerField(null=True, blank=True)
    buyer_review = models.TextField(blank=True, null=True)
    seller_rating = models.IntegerField(null=True, blank=True)
    seller_review = models.TextField(blank=True, null=True)
    reviews_published_at = models.DateTimeField(null=True, blank=True)
    
    # Dispute handling
    dispute_reason = models.TextField(blank=True, null=True)
    dispute_filed_at = models.DateTimeField(null=True, blank=True)
    dispute_resolved_at = models.DateTimeField(null=True, blank=True)
    dispute_resolution = models.TextField(blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('backlink order')
        verbose_name_plural = _('backlink orders')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Order #{self.id} - {self.buyer.email} -> {self.website.url}"
    
    @property
    def seller(self):
        return self.website.seller
    
    @property
    def is_completed(self):
        return self.status == 'completed'
    
    @property
    def is_disputed(self):
        return self.status == 'disputed'
    
    @property
    def can_be_disputed(self):
        return self.status in ['paid', 'buyer_details_pending', 'seller_review_pending', 'in_progress']
    
    @property
    def seller_payout_amount(self):
        """Calculate the amount the seller receives after platform fees"""
        return self.price - self.platform_fee

class SavedSearch(models.Model):
    """Model for user's saved searches"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_searches')
    name = models.CharField(max_length=100)
    
    # Search criteria
    min_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    max_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    min_da = models.IntegerField(null=True, blank=True)
    max_da = models.IntegerField(null=True, blank=True)
    backlink_type = models.CharField(max_length=20, choices=Website.BACKLINK_TYPE_CHOICES, blank=True, null=True)
    keywords = models.CharField(max_length=500, blank=True, null=True)
    
    # Alert settings
    email_alerts_enabled = models.BooleanField(default=False)
    last_alert_sent = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('saved search')
        verbose_name_plural = _('saved searches')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.user.email}"

class Favorite(models.Model):
    """Model for user's favorite backlinks"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    website = models.ForeignKey(Website, on_delete=models.CASCADE, related_name='favorited_by')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('favorite')
        verbose_name_plural = _('favorites')
        unique_together = ['user', 'website']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.email} -> {self.website.url}"
