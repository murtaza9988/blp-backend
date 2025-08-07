from rest_framework import status, generics, permissions, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from django.utils import timezone
from .models import Backlink, BacklinkOrder
from .serializers import (
    BacklinkSerializer, BacklinkCreateSerializer, BacklinkUpdateSerializer,
    BacklinkPurchaseSerializer, BacklinkReviewSerializer, BacklinkOrderSerializer,
    BacklinkOrderCreateSerializer, BacklinkSearchSerializer
)


# Create your views here.


class BacklinkListView(generics.ListCreateAPIView):
    """View for listing and creating backlinks"""
    queryset = Backlink.objects.filter(status='available')
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['content_type', 'placement_position', 'is_dofollow', 'is_sponsored']
    search_fields = ['target_url', 'anchor_text', 'description', 'website__domain']
    ordering_fields = ['price', 'domain_authority', 'page_authority', 'created_at']
    ordering = ['-domain_authority', '-page_authority']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return BacklinkCreateSerializer
        return BacklinkSerializer
    
    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)


class BacklinkDetailView(generics.RetrieveUpdateDestroyAPIView):
    """View for backlink details"""
    queryset = Backlink.objects.all()
    serializer_class = BacklinkSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return BacklinkUpdateSerializer
        return BacklinkSerializer


class BacklinkSearchView(generics.ListAPIView):
    """View for advanced backlink search"""
    serializer_class = BacklinkSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = Backlink.objects.filter(status='available')
        
        # Get search parameters
        min_da = self.request.query_params.get('min_da')
        max_da = self.request.query_params.get('max_da')
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')
        content_type = self.request.query_params.get('content_type')
        placement_position = self.request.query_params.get('placement_position')
        is_dofollow = self.request.query_params.get('is_dofollow')
        category = self.request.query_params.get('category')
        niche = self.request.query_params.get('niche')
        language = self.request.query_params.get('language')
        search = self.request.query_params.get('search')
        
        # Apply filters
        if min_da:
            queryset = queryset.filter(domain_authority__gte=min_da)
        if max_da:
            queryset = queryset.filter(domain_authority__lte=max_da)
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        if content_type:
            queryset = queryset.filter(content_type=content_type)
        if placement_position:
            queryset = queryset.filter(placement_position=placement_position)
        if is_dofollow is not None:
            queryset = queryset.filter(is_dofollow=is_dofollow.lower() == 'true')
        if category:
            queryset = queryset.filter(website__category__icontains=category)
        if niche:
            queryset = queryset.filter(website__niche__icontains=niche)
        if language:
            queryset = queryset.filter(website__language=language)
        if search:
            queryset = queryset.filter(
                Q(target_url__icontains=search) |
                Q(anchor_text__icontains=search) |
                Q(description__icontains=search) |
                Q(website__domain__icontains=search) |
                Q(website__name__icontains=search)
            )
        
        return queryset.order_by('-domain_authority', '-page_authority')


class UserBacklinksView(generics.ListAPIView):
    """View for listing user's backlinks (as seller)"""
    serializer_class = BacklinkSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Backlink.objects.filter(seller=self.request.user)


class UserPurchasedBacklinksView(generics.ListAPIView):
    """View for listing user's purchased backlinks (as buyer)"""
    serializer_class = BacklinkSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Backlink.objects.filter(buyer=self.request.user)


class BacklinkPurchaseView(generics.UpdateAPIView):
    """View for purchasing a backlink"""
    queryset = Backlink.objects.filter(status='available')
    serializer_class = BacklinkPurchaseSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def update(self, request, *args, **kwargs):
        backlink = self.get_object()
        
        # Check if user has enough balance
        if request.user.balance < backlink.price:
            return Response({
                'error': 'Insufficient balance'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Update backlink
        backlink.buyer = request.user
        backlink.status = 'pending'
        backlink.purchased_at = timezone.now()
        backlink.save()
        
        # Create order
        order = BacklinkOrder.objects.create(
            backlink=backlink,
            buyer=request.user,
            amount=backlink.price,
            commission=backlink.commission_amount,
            seller_amount=backlink.seller_amount,
            payment_method='balance'
        )
        
        # Deduct from user balance
        request.user.balance -= backlink.price
        request.user.total_spent += backlink.price
        request.user.save()
        
        # Add to seller balance
        seller = backlink.seller
        seller.balance += backlink.seller_amount
        seller.total_earned += backlink.seller_amount
        seller.save()
        
        return Response({
            'message': 'Backlink purchased successfully',
            'order': BacklinkOrderSerializer(order).data
        })


class BacklinkReviewView(generics.UpdateAPIView):
    """View for reviewing a backlink"""
    queryset = Backlink.objects.filter(status='completed')
    serializer_class = BacklinkReviewSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def update(self, request, *args, **kwargs):
        backlink = self.get_object()
        
        # Check if user is the buyer
        if backlink.buyer != request.user:
            return Response({
                'error': 'You can only review backlinks you purchased'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Update review
        backlink.rating = request.data.get('rating')
        backlink.review = request.data.get('review')
        backlink.reviewed_at = timezone.now()
        backlink.save()
        
        return Response({
            'message': 'Review submitted successfully'
        })


class BacklinkOrderListView(generics.ListAPIView):
    """View for listing backlink orders"""
    serializer_class = BacklinkOrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return BacklinkOrder.objects.filter(buyer=self.request.user)


class BacklinkOrderDetailView(generics.RetrieveAPIView):
    """View for backlink order details"""
    queryset = BacklinkOrder.objects.all()
    serializer_class = BacklinkOrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return BacklinkOrder.objects.filter(buyer=self.request.user)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def backlink_stats_view(request):
    """View for backlink statistics"""
    user = request.user
    
    # As seller
    selling_stats = {
        'total_listed': Backlink.objects.filter(seller=user).count(),
        'total_sold': Backlink.objects.filter(seller=user, status='completed').count(),
        'total_earned': float(sum(
            backlink.seller_amount for backlink in 
            Backlink.objects.filter(seller=user, status='completed')
        )),
        'pending_orders': Backlink.objects.filter(seller=user, status='pending').count(),
    }
    
    # As buyer
    buying_stats = {
        'total_purchased': Backlink.objects.filter(buyer=user).count(),
        'total_spent': float(sum(
            backlink.price for backlink in 
            Backlink.objects.filter(buyer=user)
        )),
        'completed_orders': Backlink.objects.filter(buyer=user, status='completed').count(),
        'pending_orders': Backlink.objects.filter(buyer=user, status='pending').count(),
    }
    
    return Response({
        'selling': selling_stats,
        'buying': buying_stats
    })
