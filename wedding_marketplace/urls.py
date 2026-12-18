from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Restrict Django admin to staff only
admin.site.login_url = '/login/'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('', include('accounts.urls')),
    path('', include('cards.urls')),
    path('', include('orders.urls')),
    path('', include('payments.urls')),
    path('', include('digital_videos.urls')),
    path('accounts/', include('django.contrib.auth.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler403 = 'core.views.custom_403'
handler404 = 'core.views.custom_404'
