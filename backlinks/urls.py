from django.urls import path
from . import views

urlpatterns = [
    path('', views.BacklinkListView.as_view(), name='backlink-list'),
    path('<int:pk>/', views.BacklinkDetailView.as_view(), name='backlink-detail'),
    path('search/', views.BacklinkSearchView.as_view(), name='backlink-search'),
    path('my/', views.UserBacklinksView.as_view(), name='user-backlinks'),
    path('purchased/', views.UserPurchasedBacklinksView.as_view(), name='purchased-backlinks'),
    path('<int:pk>/purchase/', views.BacklinkPurchaseView.as_view(), name='backlink-purchase'),
    path('<int:pk>/review/', views.BacklinkReviewView.as_view(), name='backlink-review'),
    path('orders/', views.BacklinkOrderListView.as_view(), name='order-list'),
    path('orders/<int:pk>/', views.BacklinkOrderDetailView.as_view(), name='order-detail'),
    path('stats/', views.backlink_stats_view, name='backlink-stats'),
] 