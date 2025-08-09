from rest_framework import serializers
from .models import BacklinkOrder, SavedSearch, Favorite
from websites.models import Website
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()


class BacklinkOrderSerializer(serializers.ModelSerializer):
    """Serializer for backlink orders"""
    buyer_name = serializers.CharField(source='buyer.full_name', read_only=True)
    buyer_email = serializers.CharField(source='buyer.email', read_only=True)
    seller_name = serializers.CharField(source='seller.full_name', read_only=True)
    seller_email = serializers.CharField(source='seller.email', read_only=True)
    website_url = serializers.CharField(source='website.url', read_only=True)
    website_title = serializers.CharField(source='website.title', read_only=True)
    
    class Meta:
        model = BacklinkOrder
        fields = [
            'id', 'buyer', 'buyer_name', 'buyer_email', 'seller_name', 'seller_email',
            'website', 'website_url', 'website_title', 'price', 'platform_fee', 'total_amount',
            'target_url', 'anchor_text', 'status', 'buyer_details_submitted_at',
            'seller_confirmed_at', 'completed_at', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'buyer_name', 'buyer_email', 'seller_name', 'seller_email',
            'website_url', 'website_title', 'platform_fee', 'total_amount',
            'buyer_details_submitted_at', 'seller_confirmed_at', 'completed_at',
            'created_at', 'updated_at'
        ]


class BacklinkOrderCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating backlink orders"""
    
    class Meta:
        model = BacklinkOrder
        fields = ['website', 'target_url', 'anchor_text']
    
    def validate_website(self, value):
        if not value.is_available:
            raise serializers.ValidationError("This backlink is not available for purchase.")
        return value
    
    def create(self, validated_data):
        validated_data['buyer'] = self.context['request'].user
        validated_data['price'] = validated_data['website'].price
        validated_data['platform_fee'] = validated_data['price'] * 0.10  # 10% platform fee
        validated_data['total_amount'] = validated_data['price'] + validated_data['platform_fee']
        return super().create(validated_data)


class BacklinkOrderUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating backlink orders"""
    
    class Meta:
        model = BacklinkOrder
        fields = ['target_url', 'anchor_text']
    
    def validate(self, attrs):
        if self.instance.status not in ['paid', 'buyer_details_pending']:
            raise serializers.ValidationError("Cannot update order details in current status.")
        return attrs


class BacklinkOrderWorkflowSerializer(serializers.ModelSerializer):
    """Serializer for workflow updates on backlink orders"""
    
    class Meta:
        model = BacklinkOrder
        fields = ['status']
    
    def validate_status(self, value):
        current_status = self.instance.status
        valid_transitions = {
            'paid': ['buyer_details_pending'],
            'buyer_details_pending': ['seller_review_pending'],
            'seller_review_pending': ['in_progress'],
            'in_progress': ['completed'],
        }
        
        if value not in valid_transitions.get(current_status, []):
            raise serializers.ValidationError(f"Invalid status transition from {current_status} to {value}")
        
        return value


class SavedSearchSerializer(serializers.ModelSerializer):
    """Serializer for saved searches"""
    
    class Meta:
        model = SavedSearch
        fields = [
            'id', 'name', 'min_price', 'max_price', 'min_da', 'max_da',
            'backlink_type', 'keywords', 'email_alerts_enabled', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class FavoriteSerializer(serializers.ModelSerializer):
    """Serializer for favorites"""
    website_url = serializers.CharField(source='website.url', read_only=True)
    website_title = serializers.CharField(source='website.title', read_only=True)
    website_price = serializers.DecimalField(source='website.price', max_digits=10, decimal_places=2, read_only=True)
    website_da = serializers.IntegerField(source='website.domain_authority', read_only=True)
    
    class Meta:
        model = Favorite
        fields = [
            'id', 'website', 'website_url', 'website_title', 'website_price',
            'website_da', 'created_at'
        ]
        read_only_fields = ['id', 'website_url', 'website_title', 'website_price', 'website_da', 'created_at']
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class WebsiteListSerializer(serializers.ModelSerializer):
    """Serializer for website listings in search results"""
    seller_name = serializers.CharField(source='seller.full_name', read_only=True)
    is_favorited = serializers.SerializerMethodField()
    
    class Meta:
        model = Website
        fields = [
            'id', 'url', 'title', 'description', 'backlink_type', 'price',
            'domain_authority', 'page_authority', 'organic_traffic', 'referring_domains',
            'seller_name', 'is_favorited', 'created_at'
        ]
    
    def get_is_favorited(self, obj):
        user = self.context['request'].user
        if user.is_authenticated:
            return obj.favorited_by.filter(user=user).exists()
        return False


class DisputeSerializer(serializers.ModelSerializer):
    """Serializer for filing disputes"""
    
    class Meta:
        model = BacklinkOrder
        fields = ['dispute_reason']
    
    def validate_dispute_reason(self, value):
        if len(value.strip()) < 10:
            raise serializers.ValidationError("Dispute reason must be at least 10 characters long.")
        return value
    
    def update(self, instance, validated_data):
        if not instance.can_be_disputed:
            raise serializers.ValidationError("This order cannot be disputed.")
        
        validated_data['status'] = 'disputed'
        validated_data['dispute_filed_at'] = timezone.now()
        return super().update(instance, validated_data)


class ReviewSerializer(serializers.ModelSerializer):
    """Serializer for submitting reviews"""
    
    class Meta:
        model = BacklinkOrder
        fields = ['buyer_rating', 'buyer_review', 'seller_rating', 'seller_review']
    
    def validate_buyer_rating(self, value):
        if value and (value < 1 or value > 5):
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value
    
    def validate_seller_rating(self, value):
        if value and (value < 1 or value > 5):
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value
    
    def update(self, instance, validated_data):
        if not instance.is_completed:
            raise serializers.ValidationError("Reviews can only be submitted for completed orders.")
        
        # Check if reviews are already published
        if instance.reviews_published_at:
            raise serializers.ValidationError("Reviews have already been published for this order.")
        
        return super().update(instance, validated_data) 