from rest_framework import serializers
from .models import Backlink, BacklinkOrder
from websites.serializers import WebsiteSerializer, WebsitePageSerializer


class BacklinkSerializer(serializers.ModelSerializer):
    """Serializer for Backlink model"""
    
    website = WebsiteSerializer(read_only=True)
    page = WebsitePageSerializer(read_only=True)
    seller = serializers.StringRelatedField()
    buyer = serializers.StringRelatedField()
    commission_amount = serializers.ReadOnlyField()
    seller_amount = serializers.ReadOnlyField()
    
    class Meta:
        model = Backlink
        fields = [
            'id', 'seller', 'buyer', 'website', 'page', 'target_url', 'anchor_text',
            'description', 'price', 'original_price', 'status', 'domain_authority',
            'page_authority', 'spam_score', 'trust_flow', 'citation_flow',
            'content_type', 'is_dofollow', 'is_sponsored', 'is_nofollow',
            'placement_position', 'commission_amount', 'seller_amount',
            'created_at', 'updated_at', 'purchased_at', 'live_date',
            'rating', 'review', 'reviewed_at'
        ]
        read_only_fields = [
            'id', 'commission_amount', 'seller_amount', 'created_at', 'updated_at',
            'purchased_at', 'live_date', 'reviewed_at'
        ]


class BacklinkCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a new backlink"""
    
    class Meta:
        model = Backlink
        fields = [
            'website', 'page', 'target_url', 'anchor_text', 'description',
            'price', 'content_type', 'is_dofollow', 'is_sponsored', 'is_nofollow',
            'placement_position'
        ]


class BacklinkUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating backlink details"""
    
    class Meta:
        model = Backlink
        fields = [
            'target_url', 'anchor_text', 'description', 'price', 'content_type',
            'is_dofollow', 'is_sponsored', 'is_nofollow', 'placement_position'
        ]


class BacklinkPurchaseSerializer(serializers.ModelSerializer):
    """Serializer for purchasing a backlink"""
    
    class Meta:
        model = Backlink
        fields = ['target_url', 'anchor_text']


class BacklinkReviewSerializer(serializers.ModelSerializer):
    """Serializer for reviewing a backlink"""
    
    class Meta:
        model = Backlink
        fields = ['rating', 'review']


class BacklinkOrderSerializer(serializers.ModelSerializer):
    """Serializer for BacklinkOrder model"""
    
    backlink = BacklinkSerializer(read_only=True)
    buyer = serializers.StringRelatedField()
    
    class Meta:
        model = BacklinkOrder
        fields = [
            'id', 'backlink', 'buyer', 'order_number', 'amount', 'commission',
            'seller_amount', 'payment_method', 'payment_status', 'status',
            'created_at', 'updated_at', 'paid_at', 'completed_at'
        ]
        read_only_fields = [
            'id', 'order_number', 'commission', 'seller_amount', 'created_at',
            'updated_at', 'paid_at', 'completed_at'
        ]


class BacklinkOrderCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a new backlink order"""
    
    class Meta:
        model = BacklinkOrder
        fields = ['backlink', 'payment_method']


class BacklinkSearchSerializer(serializers.Serializer):
    """Serializer for backlink search filters"""
    
    min_da = serializers.IntegerField(required=False, min_value=0, max_value=100)
    max_da = serializers.IntegerField(required=False, min_value=0, max_value=100)
    min_price = serializers.DecimalField(required=False, max_digits=10, decimal_places=2)
    max_price = serializers.DecimalField(required=False, max_digits=10, decimal_places=2)
    content_type = serializers.ChoiceField(required=False, choices=Backlink.content_type.field.choices)
    placement_position = serializers.ChoiceField(required=False, choices=Backlink.placement_position.field.choices)
    is_dofollow = serializers.BooleanField(required=False)
    category = serializers.CharField(required=False)
    niche = serializers.CharField(required=False)
    language = serializers.CharField(required=False)
    search = serializers.CharField(required=False) 