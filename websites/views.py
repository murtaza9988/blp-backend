from rest_framework import status, generics, permissions, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Website, WebsitePage
from .serializers import (
    WebsiteSerializer, WebsiteCreateSerializer, WebsiteUpdateSerializer,
    WebsitePageSerializer, WebsitePageCreateSerializer, WebsitePageUpdateSerializer
)


class WebsiteListView(generics.ListCreateAPIView):
    """View for listing and creating websites"""
    queryset = Website.objects.filter(is_active=True)
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_verified', 'language', 'category', 'niche']
    search_fields = ['domain', 'name', 'description']
    ordering_fields = ['domain_authority', 'monthly_traffic', 'created_at']
    ordering = ['-domain_authority', '-monthly_traffic']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return WebsiteCreateSerializer
        return WebsiteSerializer
    
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class WebsiteDetailView(generics.RetrieveUpdateDestroyAPIView):
    """View for website details"""
    queryset = Website.objects.all()
    serializer_class = WebsiteSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return WebsiteUpdateSerializer
        return WebsiteSerializer


class UserWebsitesView(generics.ListAPIView):
    """View for listing user's own websites"""
    serializer_class = WebsiteSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Website.objects.filter(owner=self.request.user)


class WebsitePageListView(generics.ListCreateAPIView):
    """View for listing and creating website pages"""
    queryset = WebsitePage.objects.filter(is_available=True)
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['content_type', 'website__is_verified']
    search_fields = ['title', 'description', 'website__domain']
    ordering_fields = ['page_authority', 'monthly_traffic', 'created_at']
    ordering = ['-page_authority', '-monthly_traffic']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return WebsitePageCreateSerializer
        return WebsitePageSerializer


class WebsitePageDetailView(generics.RetrieveUpdateDestroyAPIView):
    """View for website page details"""
    queryset = WebsitePage.objects.all()
    serializer_class = WebsitePageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return WebsitePageUpdateSerializer
        return WebsitePageSerializer


class WebsitePagesView(generics.ListAPIView):
    """View for listing pages of a specific website"""
    serializer_class = WebsitePageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        website_id = self.kwargs.get('website_id')
        return WebsitePage.objects.filter(website_id=website_id, is_available=True)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def website_stats_view(request, pk):
    """View for website statistics"""
    try:
        website = Website.objects.get(pk=pk)
        stats = {
            'total_backlinks_sold': website.total_backlinks_sold,
            'total_revenue': float(website.total_revenue),
            'average_rating': website.average_rating,
            'total_pages': website.pages.count(),
            'available_pages': website.pages.filter(is_available=True).count(),
        }
        return Response(stats)
    except Website.DoesNotExist:
        return Response({'error': 'Website not found'}, status=status.HTTP_404_NOT_FOUND)
