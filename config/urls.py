from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # صفحه اصلی اختصاصی لوکاس شاپ
    path('', include('core.urls')),

    # فروشگاه و فهرست آگهی‌ها
    path('shop/', include('marketplace.urls')),

    # سایر بخش‌ها
    path('', include('products.urls')),
    path('', include('accounts.urls')),
    path('', include('support.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
