from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin interface for custom User model"""
    
    list_display = ('email', 'username', 'full_name', 'user_type', 'is_verified', 'is_active', 'balance')
    list_filter = ('user_type', 'is_verified', 'is_active', 'created_at')
    search_fields = ('email', 'username', 'first_name', 'last_name', 'company_name')
    ordering = ('-created_at',)
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Personal info'), {'fields': ('username', 'first_name', 'last_name', 'phone', 'bio', 'profile_picture')}),
        (_('Company info'), {'fields': ('company_name', 'website_url')}),
        (_('Account type'), {'fields': ('user_type', 'is_verified')}),
        (_('Financial info'), {'fields': ('balance', 'total_spent', 'total_earned')}),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Email preferences'), {'fields': ('email_notifications', 'marketing_emails')}),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'password1', 'password2', 'user_type'),
        }),
    )
    
    readonly_fields = ('total_spent', 'total_earned', 'created_at', 'updated_at')
