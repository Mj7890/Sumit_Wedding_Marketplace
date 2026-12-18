from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('design-system/', views.design_system_showcase, name='design_system'),
    path('api/krishna-chat/', views.krishna_chat_api, name='krishna_chat_api'),
]
