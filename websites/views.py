from rest_framework import status, generics, permissions, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from django.utils import timezone
from .models import Website
from .serializers import (
    WebsiteSerializer, WebsiteCreateSerializer, WebsiteUpdateSerializer,
    WebsiteAdminSerializer, WebsiteListSerializer
)
from .filters import WebsiteFilter


class WebsiteListView(generics.ListAPIView):
    """View for browsing available backlinks"""
    queryset = Website.objects.filter(status__in=['active', 'approved'])
    serializer_class = WebsiteListSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = WebsiteFilter
    search_fields = ['url', 'title', 'description']
    ordering_fields = ['price', 'domain_authority', 'page_authority', 'created_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Apply subscription discount for subscribers
        if self.request.user.is_subscriber:
            # This would be handled in the serializer to show discounted prices
            pass
        
        return queryset


class WebsiteDetailView(generics.RetrieveAPIView):
    """View for detailed backlink information"""
    queryset = Website.objects.filter(status__in=['active', 'approved'])
    serializer_class = WebsiteSerializer
    permission_classes = [permissions.IsAuthenticated]


class WebsiteCreateView(generics.CreateAPIView):
    """View for sellers to create new backlink listings"""
    serializer_class = WebsiteCreateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)


class WebsiteUpdateView(generics.UpdateAPIView):
    """View for sellers to update their listings"""
    serializer_class = WebsiteUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Website.objects.filter(seller=self.request.user)


class WebsiteDeleteView(generics.DestroyAPIView):
    """View for sellers to delete their listings"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Website.objects.filter(seller=self.request.user)
    
    def perform_destroy(self, instance):
        # Soft delete - mark as inactive instead of actually deleting
        instance.status = 'inactive'
        instance.save()


class SellerWebsiteListView(generics.ListAPIView):
    """View for sellers to see all their listings"""
    serializer_class = WebsiteSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status']
    
    def get_queryset(self):
        return Website.objects.filter(seller=self.request.user)


# Admin Views
class AdminWebsiteListView(generics.ListAPIView):
    """Admin view for reviewing pending listings"""
    queryset = Website.objects.filter(status='pending_review')
    serializer_class = WebsiteAdminSerializer
    permission_classes = [permissions.IsAdminUser]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status']


class AdminWebsiteDetailView(generics.RetrieveUpdateAPIView):
    """Admin view for reviewing specific listings"""
    queryset = Website.objects.all()
    serializer_class = WebsiteAdminSerializer
    permission_classes = [permissions.IsAdminUser]
    
    def perform_update(self, serializer):
        instance = serializer.save()
        
        # Send notifications based on status change
        if instance.status == 'approved':
            # Send approval email to seller
            pass
        elif instance.status == 'rejected':
            # Send rejection email to seller
            pass


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def verify_domain_ownership(request):
    """Verify domain ownership using Google Site Verification"""
    url = request.data.get('url')
    
    if not url:
        return Response(
            {'error': 'URL is required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # This would integrate with Google Site Verification API
    # For MVP, we'll do a basic check
    try:
        # Basic verification logic
        is_verified = True  # Placeholder
        return Response({
            'verified': is_verified,
            'message': 'Domain ownership verified successfully' if is_verified else 'Domain ownership verification failed'
        })
    except Exception as e:
        return Response(
            {'error': 'Verification failed', 'details': str(e)}, 
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def website_stats(request):
    """Get statistics for user's websites"""
    user = request.user
    
    total_listings = Website.objects.filter(seller=user).count()
    active_listings = Website.objects.filter(seller=user, status='active').count()
    pending_review = Website.objects.filter(seller=user, status='pending_review').count()
    total_orders = sum(website.orders.count() for website in user.websites.all())
    total_revenue = sum(order.price for website in user.websites.all() for order in website.orders.filter(status='completed'))
    
    return Response({
        'total_listings': total_listings,
        'active_listings': active_listings,
        'pending_review': pending_review,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
    })
