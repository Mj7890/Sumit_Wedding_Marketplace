from django.urls import path
from . import views

urlpatterns = [
    path('marketplace/', views.marketplace, name='marketplace'),
    path('card/<slug:slug>/', views.card_detail, name='card_detail'),
    path('card/<slug:slug>/customize/', views.customize_card, name='customize_card'),
    path('admin-upload/', views.admin_upload_collection, name='admin_upload_collection'),
    path('search-suggestions/', views.search_api, name='search_suggestions'),
    path('api/search/', views.search_api, name='api_search'),
]
