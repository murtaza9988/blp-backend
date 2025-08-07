from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Serializer for basic user information"""
    full_name = serializers.ReadOnlyField()
    is_buyer = serializers.ReadOnlyField()
    is_seller = serializers.ReadOnlyField()
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'username', 'first_name', 'last_name', 'full_name',
            'phone', 'company_name', 'website_url', 'is_verified', 'user_type',
            'balance', 'total_spent', 'total_earned', 'bio', 'profile_picture',
            'created_at', 'updated_at', 'email_notifications', 'marketing_emails',
            'is_buyer', 'is_seller'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'balance', 'total_spent', 
            'total_earned', 'is_verified'
        ]


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'email', 'username', 'password', 'password_confirm', 'first_name', 
            'last_name', 'phone', 'company_name', 'website_url', 'user_type',
            'bio', 'email_notifications', 'marketing_emails'
        ]
        extra_kwargs = {
            'email': {'required': True},
            'username': {'required': True},
            'password': {'required': True},
            'password_confirm': {'required': True},
        }
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user profile"""
    
    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'phone', 'company_name', 'website_url',
            'user_type', 'bio', 'profile_picture', 'email_notifications',
            'marketing_emails'
        ]
    
    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class UserStatsSerializer(serializers.ModelSerializer):
    """Serializer for user statistics"""
    full_name = serializers.ReadOnlyField()
    is_buyer = serializers.ReadOnlyField()
    is_seller = serializers.ReadOnlyField()
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'full_name', 'user_type', 'balance', 'total_spent',
            'total_earned', 'is_verified', 'created_at', 'is_buyer', 'is_seller'
        ]
        read_only_fields = [
            'id', 'email', 'full_name', 'user_type', 'balance', 'total_spent',
            'total_earned', 'is_verified', 'created_at', 'is_buyer', 'is_seller'
        ] 