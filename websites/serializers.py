from rest_framework import serializers
from .models import Website, WebsitePage


class WebsitePageSerializer(serializers.ModelSerializer):
    """Serializer for WebsitePage model"""
    
    available_slots = serializers.ReadOnlyField()
    
    class Meta:
        model = WebsitePage
        fields = [
            'id', 'website', 'url', 'title', 'description', 'page_authority',
            'monthly_traffic', 'content_type', 'is_available', 'max_backlinks',
            'current_backlinks', 'available_slots', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'available_slots']


class WebsiteSerializer(serializers.ModelSerializer):
    """Serializer for Website model"""
    
    pages = WebsitePageSerializer(many=True, read_only=True)
    total_backlinks_sold = serializers.ReadOnlyField()
    total_revenue = serializers.ReadOnlyField()
    average_rating = serializers.ReadOnlyField()
    
    class Meta:
        model = Website
        fields = [
            'id', 'owner', 'domain', 'name', 'description', 'domain_authority',
            'page_authority', 'monthly_traffic', 'alexa_rank', 'language',
            'category', 'niche', 'is_verified', 'is_active', 'commission_rate',
            'total_backlinks_sold', 'total_revenue', 'average_rating', 'pages',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'total_backlinks_sold', 'total_revenue', 'average_rating',
            'created_at', 'updated_at'
        ]


class WebsiteCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a new website"""
    
    class Meta:
        model = Website
        fields = [
            'domain', 'name', 'description', 'language', 'category', 'niche',
            'commission_rate'
        ]


class WebsiteUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating website details"""
    
    class Meta:
        model = Website
        fields = [
            'name', 'description', 'language', 'category', 'niche', 'commission_rate'
        ]


class WebsitePageCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a new website page"""
    
    class Meta:
        model = WebsitePage
        fields = [
            'website', 'url', 'title', 'description', 'content_type',
            'max_backlinks'
        ]


class WebsitePageUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating website page details"""
    
    class Meta:
        model = WebsitePage
        fields = [
            'title', 'description', 'content_type', 'is_available', 'max_backlinks'
        ] 