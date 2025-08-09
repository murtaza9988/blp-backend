from django.urls import path
from . import views

urlpatterns = [
    # Public marketplace endpoints
    path('', views.WebsiteListView.as_view(), name='website-list'),
    path('<int:pk>/', views.WebsiteDetailView.as_view(), name='website-detail'),
    
    # Seller endpoints
    path('create/', views.WebsiteCreateView.as_view(), name='website-create'),
    path('my/', views.SellerWebsiteListView.as_view(), name='seller-websites'),
    path('my/<int:pk>/', views.WebsiteUpdateView.as_view(), name='website-update'),
    path('my/<int:pk>/delete/', views.WebsiteDeleteView.as_view(), name='website-delete'),
    
    # Admin endpoints
    path('admin/', views.AdminWebsiteListView.as_view(), name='admin-website-list'),
    path('admin/<int:pk>/', views.AdminWebsiteDetailView.as_view(), name='admin-website-detail'),
    
    # Utility endpoints
    path('verify-domain/', views.verify_domain_ownership, name='verify-domain'),
    path('stats/', views.website_stats, name='website-stats'),
] 