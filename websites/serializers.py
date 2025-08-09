from rest_framework import serializers
from .models import Website
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()


class WebsiteSerializer(serializers.ModelSerializer):
    """Serializer for website listings"""
    seller_name = serializers.CharField(source='seller.full_name', read_only=True)
    seller_email = serializers.CharField(source='seller.email', read_only=True)
    
    class Meta:
        model = Website
        fields = [
            'id', 'url', 'title', 'description', 'backlink_type', 'price',
            'domain_authority', 'page_authority', 'organic_traffic', 'referring_domains',
            'status', 'seller_name', 'seller_email', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'domain_authority', 'page_authority', 'organic_traffic', 
            'referring_domains', 'status', 'seller_name', 'seller_email',
            'created_at', 'updated_at'
        ]


class WebsiteListSerializer(serializers.ModelSerializer):
    """Serializer for website listings in search results"""
    seller_name = serializers.CharField(source='seller.full_name', read_only=True)
    is_favorited = serializers.SerializerMethodField()
    
    class Meta:
        model = Website
        fields = [
            'id', 'url', 'title', 'description', 'backlink_type', 'price',
            'domain_authority', 'page_authority', 'organic_traffic', 'referring_domains',
            'seller_name', 'is_favorited', 'status', 'created_at'
        ]
    
    def get_is_favorited(self, obj):
        user = self.context['request'].user
        if user.is_authenticated:
            return obj.favorited_by.filter(user=user).exists()
        return False


class WebsiteCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new website listings"""
    
    class Meta:
        model = Website
        fields = [
            'url', 'title', 'description', 'backlink_type', 'price'
        ]
    
    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than zero.")
        return value
    
    def validate_url(self, value):
        # Basic URL validation
        if not value.startswith(('http://', 'https://')):
            raise serializers.ValidationError("URL must start with http:// or https://")
        return value
    
    def create(self, validated_data):
        validated_data['seller'] = self.context['request'].user
        return super().create(validated_data)


class WebsiteUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating website listings"""
    
    class Meta:
        model = Website
        fields = [
            'title', 'description', 'backlink_type', 'price'
        ]
    
    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than zero.")
        return value


class WebsiteAdminSerializer(serializers.ModelSerializer):
    """Serializer for admin operations on websites"""
    seller_name = serializers.CharField(source='seller.full_name', read_only=True)
    seller_email = serializers.CharField(source='seller.email', read_only=True)
    
    class Meta:
        model = Website
        fields = [
            'id', 'url', 'title', 'description', 'backlink_type', 'price',
            'domain_authority', 'page_authority', 'organic_traffic', 'referring_domains',
            'status', 'rejection_reason', 'seller_name', 'seller_email',
            'reviewed_by', 'reviewed_at', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'url', 'title', 'description', 'backlink_type', 'price',
            'domain_authority', 'page_authority', 'organic_traffic', 'referring_domains',
            'seller_name', 'seller_email', 'created_at', 'updated_at'
        ]
    
    def update(self, instance, validated_data):
        if 'status' in validated_data:
            if validated_data['status'] == 'rejected' and not validated_data.get('rejection_reason'):
                raise serializers.ValidationError("Rejection reason is required when rejecting a listing.")
            
            if validated_data['status'] in ['approved', 'rejected']:
                validated_data['reviewed_by'] = self.context['request'].user
                validated_data['reviewed_at'] = timezone.now()
        
        return super().update(instance, validated_data) 