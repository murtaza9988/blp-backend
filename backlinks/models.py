from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class Backlink(models.Model):
    """Model for backlinks that can be purchased"""
    
    # Basic backlink info
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='backlinks_selling')
    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='backlinks_buying', blank=True, null=True)
    
    # Website and page info
    website = models.ForeignKey('websites.Website', on_delete=models.CASCADE, related_name='backlinks')
    page = models.ForeignKey('websites.WebsitePage', on_delete=models.CASCADE, related_name='backlinks', blank=True, null=True)
    
    # Backlink details
    target_url = models.URLField(help_text="The URL where the backlink will point to")
    anchor_text = models.CharField(max_length=200, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    
    # Pricing
    price = models.DecimalField(max_digits=10, decimal_places=2)
    original_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=[
            ('available', 'Available'),
            ('pending', 'Pending Purchase'),
            ('processing', 'Processing'),
            ('live', 'Live'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
            ('refunded', 'Refunded'),
        ],
        default='available'
    )
    
    # Quality metrics
    domain_authority = models.IntegerField(default=0)
    page_authority = models.IntegerField(default=0)
    spam_score = models.IntegerField(default=0)
    trust_flow = models.IntegerField(default=0)
    citation_flow = models.IntegerField(default=0)
    
    # Content info
    content_type = models.CharField(
        max_length=20,
        choices=[
            ('article', 'Article'),
            ('blog_post', 'Blog Post'),
            ('resource_page', 'Resource Page'),
            ('landing_page', 'Landing Page'),
            ('other', 'Other'),
        ],
        default='article'
    )
    
    # Link attributes
    is_dofollow = models.BooleanField(default=True)
    is_sponsored = models.BooleanField(default=False)
    is_nofollow = models.BooleanField(default=False)
    
    # Placement info
    placement_position = models.CharField(
        max_length=20,
        choices=[
            ('header', 'Header'),
            ('content', 'Content'),
            ('sidebar', 'Sidebar'),
            ('footer', 'Footer'),
            ('other', 'Other'),
        ],
        default='content'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    purchased_at = models.DateTimeField(blank=True, null=True)
    live_date = models.DateTimeField(blank=True, null=True)
    
    # Rating and review
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], blank=True, null=True)
    review = models.TextField(blank=True, null=True)
    reviewed_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        verbose_name = _('backlink')
        verbose_name_plural = _('backlinks')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.website.domain} → {self.target_url}"
    
    @property
    def commission_amount(self):
        """Calculate commission amount for the platform"""
        return (self.price * self.website.commission_rate) / 100
    
    @property
    def seller_amount(self):
        """Calculate amount that goes to the seller"""
        return self.price - self.commission_amount
    
    def save(self, *args, **kwargs):
        # Set original price on first save
        if not self.original_price:
            self.original_price = self.price
        super().save(*args, **kwargs)


class BacklinkOrder(models.Model):
    """Model for tracking backlink orders and payments"""
    
    backlink = models.ForeignKey(Backlink, on_delete=models.CASCADE, related_name='orders')
    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='backlink_orders')
    
    # Order details
    order_number = models.CharField(max_length=50, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    commission = models.DecimalField(max_digits=10, decimal_places=2)
    seller_amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Payment info
    payment_method = models.CharField(max_length=50, blank=True, null=True)
    payment_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('paid', 'Paid'),
            ('failed', 'Failed'),
            ('refunded', 'Refunded'),
        ],
        default='pending'
    )
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('confirmed', 'Confirmed'),
            ('processing', 'Processing'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
        ],
        default='pending'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    paid_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        verbose_name = _('backlink order')
        verbose_name_plural = _('backlink orders')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Order {self.order_number} - {self.backlink}"
    
    def save(self, *args, **kwargs):
        # Generate order number if not provided
        if not self.order_number:
            import uuid
            self.order_number = f"BLP-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)
