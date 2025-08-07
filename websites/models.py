from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class Website(models.Model):
    """Model for websites that sell backlinks"""
    
    # Basic website info
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='websites')
    domain = models.CharField(max_length=255, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    
    # Website metrics
    domain_authority = models.IntegerField(default=0)
    page_authority = models.IntegerField(default=0)
    monthly_traffic = models.IntegerField(default=0)
    alexa_rank = models.IntegerField(default=0)
    
    # Content info
    language = models.CharField(max_length=10, default='en')
    category = models.CharField(max_length=100, blank=True, null=True)
    niche = models.CharField(max_length=100, blank=True, null=True)
    
    # Status and verification
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    verification_date = models.DateTimeField(blank=True, null=True)
    
    # Commission settings
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2, default=20.00)  # Default 20%
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('website')
        verbose_name_plural = _('websites')
        ordering = ['-domain_authority', '-monthly_traffic']
    
    def __str__(self):
        return self.domain
    
    @property
    def total_backlinks_sold(self):
        return self.backlinks.filter(status='completed').count()
    
    @property
    def total_revenue(self):
        return sum(backlink.price for backlink in self.backlinks.filter(status='completed'))
    
    @property
    def average_rating(self):
        ratings = self.backlinks.filter(status='completed').exclude(rating__isnull=True)
        if ratings.exists():
            return sum(backlink.rating for backlink in ratings) / ratings.count()
        return 0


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
