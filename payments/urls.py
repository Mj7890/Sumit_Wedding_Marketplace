from django.urls import path
from . import views

urlpatterns = [
    path('payments/', views.payment_history, name='payment_history'),
    path('api/payments/initiate/', views.api_initiate_payment, name='api_initiate_payment'),
    path('api/payments/verify/', views.api_verify_payment, name='api_verify_payment'),
]
