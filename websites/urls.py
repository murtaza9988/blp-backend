from django.urls import path
from . import views

urlpatterns = [
    path('', views.WebsiteListView.as_view(), name='website-list'),
    path('<int:pk>/', views.WebsiteDetailView.as_view(), name='website-detail'),
    path('my/', views.UserWebsitesView.as_view(), name='user-websites'),
    path('<int:pk>/stats/', views.website_stats_view, name='website-stats'),
    path('pages/', views.WebsitePageListView.as_view(), name='page-list'),
    path('pages/<int:pk>/', views.WebsitePageDetailView.as_view(), name='page-detail'),
    path('<int:website_id>/pages/', views.WebsitePagesView.as_view(), name='website-pages'),
] 