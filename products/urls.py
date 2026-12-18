from django.urls import path
from . import views

urlpatterns = [
    path('create-ad/', views.create_ad, name='create_ad'),
    path('my-ads/', views.my_ads, name='my_ads'),
]
