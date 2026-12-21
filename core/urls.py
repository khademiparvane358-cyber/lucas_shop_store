from django.urls import path
from . import views

urlpatterns = [
    path('robots.txt', views.robots_view, name='robots'),
    path('sitemap.xml', views.sitemap_view, name='sitemap'),
    path('', views.home, name='home'),
    path('explore/', views.explore, name='explore'),
    path('about/', views.about, name='about'),
]
