from django.urls import path
from . import views

urlpatterns = [
    # Order management
    path('orders/', views.BacklinkOrderListView.as_view(), name='order-list'),
    path('orders/create/', views.BacklinkOrderCreateView.as_view(), name='order-create'),
    path('orders/<int:pk>/', views.BacklinkOrderDetailView.as_view(), name='order-detail'),
    path('orders/<int:pk>/update/', views.BacklinkOrderUpdateView.as_view(), name='order-update'),
    path('orders/<int:pk>/workflow/', views.BacklinkOrderWorkflowView.as_view(), name='order-workflow'),
    
    # Favorites
    path('favorites/', views.FavoriteListView.as_view(), name='favorite-list'),
    path('favorites/<int:pk>/', views.FavoriteDetailView.as_view(), name='favorite-detail'),
    path('favorites/toggle/<int:website_id>/', views.toggle_favorite, name='toggle-favorite'),
    
    # Saved searches
    path('saved-searches/', views.SavedSearchListView.as_view(), name='saved-search-list'),
    path('saved-searches/<int:pk>/', views.SavedSearchDetailView.as_view(), name='saved-search-detail'),
    
    # Disputes and reviews
    path('orders/<int:pk>/dispute/', views.DisputeCreateView.as_view(), name='create-dispute'),
    path('orders/<int:pk>/review/', views.ReviewCreateView.as_view(), name='create-review'),
    
    # Workflow actions
    path('orders/<int:order_id>/confirm-delivery/', views.confirm_delivery, name='confirm-delivery'),
    path('orders/<int:order_id>/mark-complete/', views.mark_as_complete, name='mark-complete'),
    
    # Statistics
    path('stats/', views.order_stats, name='order-stats'),
] 