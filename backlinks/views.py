from rest_framework import status, generics, permissions, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from django.utils import timezone
from .models import BacklinkOrder, SavedSearch, Favorite
from .serializers import (
    BacklinkOrderSerializer, BacklinkOrderCreateSerializer, BacklinkOrderUpdateSerializer,
    BacklinkOrderWorkflowSerializer, SavedSearchSerializer, FavoriteSerializer,
    DisputeSerializer, ReviewSerializer
)


# Create your views here.


class BacklinkOrderListView(generics.ListAPIView):
    """View for listing user's backlink orders"""
    serializer_class = BacklinkOrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status']
    ordering_fields = ['created_at', 'price']
    ordering = ['-created_at']
    
    def get_queryset(self):
        user = self.request.user
        # Show orders where user is either buyer or seller
        return BacklinkOrder.objects.filter(
            Q(buyer=user) | Q(website__seller=user)
        )


class BacklinkOrderDetailView(generics.RetrieveAPIView):
    """View for detailed backlink order information"""
    serializer_class = BacklinkOrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        return BacklinkOrder.objects.filter(
            Q(buyer=user) | Q(website__seller=user)
        )


class BacklinkOrderCreateView(generics.CreateAPIView):
    """View for creating new backlink orders"""
    serializer_class = BacklinkOrderCreateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        order = serializer.save()
        # Set initial status
        order.status = 'pending_payment'
        order.save()


class BacklinkOrderUpdateView(generics.UpdateAPIView):
    """View for updating backlink order details"""
    serializer_class = BacklinkOrderUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        return BacklinkOrder.objects.filter(buyer=user)


class BacklinkOrderWorkflowView(generics.UpdateAPIView):
    """View for workflow status updates"""
    serializer_class = BacklinkOrderWorkflowSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        return BacklinkOrder.objects.filter(
            Q(buyer=user) | Q(website__seller=user)
        )
    
    def perform_update(self, serializer):
        order = serializer.save()
        
        # Update timestamps based on status
        if order.status == 'buyer_details_pending':
            order.buyer_details_submitted_at = timezone.now()
        elif order.status == 'seller_review_pending':
            order.seller_confirmed_at = timezone.now()
        elif order.status == 'completed':
            order.completed_at = timezone.now()
        
        order.save()


class SavedSearchListView(generics.ListCreateAPIView):
    """View for user's saved searches"""
    serializer_class = SavedSearchSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return SavedSearch.objects.filter(user=self.request.user)


class SavedSearchDetailView(generics.RetrieveUpdateDestroyAPIView):
    """View for managing saved searches"""
    serializer_class = SavedSearchSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return SavedSearch.objects.filter(user=self.request.user)


class FavoriteListView(generics.ListCreateAPIView):
    """View for user's favorite backlinks"""
    serializer_class = FavoriteSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user)


class FavoriteDetailView(generics.RetrieveDestroyAPIView):
    """View for managing favorites"""
    serializer_class = FavoriteSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user)


class DisputeCreateView(generics.UpdateAPIView):
    """View for filing disputes"""
    serializer_class = DisputeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        return BacklinkOrder.objects.filter(
            Q(buyer=user) | Q(website__seller=user)
        )


class ReviewCreateView(generics.UpdateAPIView):
    """View for submitting reviews"""
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        return BacklinkOrder.objects.filter(
            Q(buyer=user) | Q(website__seller=user)
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def order_stats(request):
    """Get statistics for user's orders"""
    user = request.user
    
    # Buyer stats
    buyer_orders = BacklinkOrder.objects.filter(buyer=user)
    total_purchases = buyer_orders.count()
    completed_purchases = buyer_orders.filter(status='completed').count()
    total_spent = sum(order.total_amount for order in buyer_orders.filter(status='completed'))
    
    # Seller stats
    seller_orders = BacklinkOrder.objects.filter(website__seller=user)
    total_sales = seller_orders.count()
    completed_sales = seller_orders.filter(status='completed').count()
    total_earned = sum(order.seller_payout_amount for order in seller_orders.filter(status='completed'))
    
    # Pending actions
    pending_buyer_actions = buyer_orders.filter(status='buyer_details_pending').count()
    pending_seller_actions = seller_orders.filter(status='seller_review_pending').count()
    
    return Response({
        'buyer': {
            'total_purchases': total_purchases,
            'completed_purchases': completed_purchases,
            'total_spent': total_spent,
            'pending_actions': pending_buyer_actions,
        },
        'seller': {
            'total_sales': total_sales,
            'completed_sales': completed_sales,
            'total_earned': total_earned,
            'pending_actions': pending_seller_actions,
        }
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def toggle_favorite(request, website_id):
    """Toggle favorite status for a website"""
    try:
        from websites.models import Website
        website = Website.objects.get(id=website_id, status='active')
        
        favorite, created = Favorite.objects.get_or_create(
            user=request.user,
            website=website
        )
        
        if not created:
            favorite.delete()
            return Response({'favorited': False})
        
        return Response({'favorited': True})
        
    except Website.DoesNotExist:
        return Response(
            {'error': 'Website not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def confirm_delivery(request, order_id):
    """Buyer confirms delivery of backlink"""
    try:
        order = BacklinkOrder.objects.get(
            id=order_id,
            buyer=request.user,
            status='in_progress'
        )
        
        order.status = 'completed'
        order.completed_at = timezone.now()
        order.save()
        
        # Here you would trigger the escrow release
        # For now, we'll just update the status
        
        return Response({'message': 'Delivery confirmed successfully'})
        
    except BacklinkOrder.DoesNotExist:
        return Response(
            {'error': 'Order not found or cannot be confirmed'}, 
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mark_as_complete(request, order_id):
    """Seller marks order as complete"""
    try:
        order = BacklinkOrder.objects.get(
            id=order_id,
            website__seller=request.user,
            status='seller_review_pending'
        )
        
        order.status = 'in_progress'
        order.save()
        
        return Response({'message': 'Order marked as complete'})
        
    except BacklinkOrder.DoesNotExist:
        return Response(
            {'error': 'Order not found or cannot be marked as complete'}, 
            status=status.HTTP_404_NOT_FOUND
        )
