from django.urls import path
from . import views

urlpatterns = [
    path('cart/', views.cart, name='cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('orders/', views.orders, name='orders'),
    path('orders/<int:pk>/', views.order_detail, name='order_detail'),
    path('printer-card/', views.printer_card_form, name='printer_card_form'),
    path('printer-card/success/<int:pk>/', views.printer_card_success, name='printer_card_success'),
    path('printer-card/success/<int:pk>/send-email/', views.send_printer_order_email_view, name='printer_card_send_email'),
    path('printer-card/my-orders/', views.my_printer_orders, name='my_printer_orders'),
]
