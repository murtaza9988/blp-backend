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
    
    # Subscription and billing
    stripe_customer_id = models.CharField(max_length=255, blank=True, null=True)
    stripe_payment_method_id = models.CharField(max_length=255, blank=True, null=True)
    stripe_connect_account_id = models.CharField(max_length=255, blank=True, null=True)
    
    # Subscription info
    is_subscriber = models.BooleanField(default=False)
    subscription_id = models.CharField(max_length=255, blank=True, null=True)
    subscription_status = models.CharField(
        max_length=20,
        choices=[
            ('active', 'Active'),
            ('canceled', 'Canceled'),
            ('past_due', 'Past Due'),
            ('unpaid', 'Unpaid'),
        ],
        blank=True,
        null=True
    )
    subscription_end_date = models.DateTimeField(blank=True, null=True)
    
    # Legal agreements
    terms_accepted = models.BooleanField(default=False)
    terms_accepted_at = models.DateTimeField(blank=True, null=True)
    privacy_accepted = models.BooleanField(default=False)
    privacy_accepted_at = models.DateTimeField(blank=True, null=True)
    
    # Account status
    is_banned = models.BooleanField(default=False)
    banned_reason = models.TextField(blank=True, null=True)
    banned_at = models.DateTimeField(blank=True, null=True)
    
    # Geolocation
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    country = models.CharField(max_length=2, blank=True, null=True)
    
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
    
    @property
    def has_payment_method(self):
        return bool(self.stripe_payment_method_id)
    
    @property
    def has_connect_account(self):
        return bool(self.stripe_connect_account_id)
    
    @property
    def can_receive_payouts(self):
        return self.is_seller and self.has_connect_account
    
    @property
    def subscription_discount_percentage(self):
        """Return the discount percentage for subscribers"""
        return 10 if self.is_subscriber else 0
