from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('marketplace/', views.marketplace, name='marketplace'),
    path('card/<slug:slug>/', views.card_detail, name='card_detail'),
    path('card/<slug:slug>/customize/', views.customize_card, name='customize_card'),
    path('cart/', views.cart, name='cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('orders/', views.orders, name='orders'),
    path('orders/<int:pk>/', views.order_detail, name='order_detail'),
    path('register/', views.register_step1, name='register'),
    path('register/step1/', views.register_step1, name='register_step1'),
    path('register/step2/', views.register_step2, name='register_step2'),
    path('register/step2/resend/', views.resend_otp, name='resend_otp'),
    path('register/step3/', views.register_step3, name='register_step3'),
    path('printer-card/', views.printer_card_form, name='printer_card_form'),
    path('printer-card/success/<int:pk>/', views.printer_card_success, name='printer_card_success'),
    path('printer-card/my-orders/', views.my_printer_orders, name='my_printer_orders'),
    # Dashboard & Admin Upload
    path('dashboard/', views.dashboard, name='dashboard'),
    path('admin-upload/', views.admin_upload_collection, name='admin_upload_collection'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', views.custom_logout, name='logout'),
    path('search-suggestions/', views.search_api, name='search_suggestions'),
    path('api/search/', views.search_api, name='api_search'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    # Digital Video Invitation Engine
    path('video-invitations/', views.video_catalog, name='video_catalog'),
    path('video-studio/<int:video_id>/', views.video_studio, name='video_studio'),
    path('video-projects/<int:project_id>/', views.video_project_detail, name='video_project_detail'),
    path('api/video/save-project/', views.api_save_video_project, name='api_save_video_project'),
    path('api/video/render/<int:project_id>/', views.api_render_video_project, name='api_render_video_project'),
    path('api/video/project/<int:project_id>/status/', views.api_video_project_status, name='api_video_project_status'),
    path('api/video/upload-face/', views.api_upload_face, name='api_upload_face'),
    # UI/UX 10-Style Design System Showcase
    path('design-system/', views.design_system_showcase, name='design_system'),
    # Feature 3.3: Bento Grid Wedding Itinerary & RSVP Module
    path('itinerary/', views.bento_itinerary, name='bento_itinerary'),
    path('itinerary/<int:project_id>/', views.bento_itinerary, name='bento_itinerary_project'),
    path('api/rsvp/', views.api_submit_rsvp, name='api_submit_rsvp'),
]
