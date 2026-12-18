from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_step1, name='register'),
    path('register/step1/', views.register_step1, name='register_step1'),
    path('register/step2/', views.register_step2, name='register_step2'),
    path('register/step2/resend/', views.resend_otp, name='resend_otp'),
    path('register/step3/', views.register_step3, name='register_step3'),
    path('login/', views.login_view, name='login'),
    path('auth/google/login/', views.google_login_start, name='google_login_start'),
    path('auth/google/callback/', views.google_login_callback, name='google_login_callback'),
    path('logout/', views.custom_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
]
