from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

User = get_user_model()

class Website(models.Model):
    """Model for websites that users want to sell backlinks from"""
    
    STATUS_CHOICES = [
        ('pending_review', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('active', 'Active'),
        ('inactive', 'Inactive'),
    ]
    
    BACKLINK_TYPE_CHOICES = [
        ('dofollow', 'DoFollow'),
        ('nofollow', 'NoFollow'),
        ('sponsored', 'Sponsored'),
        ('ugc', 'UGC'),
    ]
    
    # Basic info
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='websites')
    url = models.URLField(max_length=500)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    
    # Backlink details
    backlink_type = models.CharField(max_length=20, choices=BACKLINK_TYPE_CHOICES, default='dofollow')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    # SEO metrics (from Ahrefs API)
    domain_authority = models.IntegerField(null=True, blank=True)
    page_authority = models.IntegerField(null=True, blank=True)
    organic_traffic = models.IntegerField(null=True, blank=True)
    referring_domains = models.IntegerField(null=True, blank=True)
    
    # Status and moderation
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending_review')
    rejection_reason = models.TextField(blank=True, null=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_websites')
    reviewed_at = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('website')
        verbose_name_plural = _('websites')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.url} - {self.seller.email}"
    
    @property
    def is_available(self):
        return self.status == 'active'
    
    @property
    def is_pending_review(self):
        return self.status == 'pending_review'


class WebsitePage(models.Model):
    """Model for specific pages on websites where backlinks can be placed"""
    
    website = models.ForeignKey(Website, on_delete=models.CASCADE, related_name='pages')
    url = models.URLField()
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    
    # Page metrics
    page_authority = models.IntegerField(default=0)
    monthly_traffic = models.IntegerField(default=0)
    
    # Content info
    content_type = models.CharField(
        max_length=20,
        choices=[
            ('article', 'Article'),
            ('blog_post', 'Blog Post'),
            ('landing_page', 'Landing Page'),
            ('resource_page', 'Resource Page'),
            ('other', 'Other'),
        ],
        default='article'
    )
    
    # Availability
    is_available = models.BooleanField(default=True)
    max_backlinks = models.IntegerField(default=1)
    current_backlinks = models.IntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('website page')
        verbose_name_plural = _('website pages')
        unique_together = ['website', 'url']
    
    def __str__(self):
        return f"{self.website.domain} - {self.title}"
    
    @property
    def available_slots(self):
        return max(0, self.max_backlinks - self.current_backlinks)
