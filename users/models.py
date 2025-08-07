from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """Custom user model for the backlink marketplace"""
    
    # Basic user info
    email = models.EmailField(_('email address'), unique=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    
    # Company/Website info
    company_name = models.CharField(max_length=200, blank=True, null=True)
    website_url = models.URLField(blank=True, null=True)
    
    # User type and verification
    is_verified = models.BooleanField(default=False)
    user_type = models.CharField(
        max_length=20,
        choices=[
            ('buyer', 'Backlink Buyer'),
            ('seller', 'Backlink Seller'),
            ('both', 'Both Buyer & Seller'),
        ],
        default='both'
    )
    
    # Financial info
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_spent = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_earned = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # Profile info
    bio = models.TextField(blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Email preferences
    email_notifications = models.BooleanField(default=True)
    marketing_emails = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')
    
    def __str__(self):
        return self.email
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
    
    @property
    def is_buyer(self):
        return self.user_type in ['buyer', 'both']
    
    @property
    def is_seller(self):
        return self.user_type in ['seller', 'both']
