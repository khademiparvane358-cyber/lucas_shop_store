from django.urls import path
from . import views

app_name = "marketplace"

urlpatterns = [
    path("", views.home, name="home"),

    path("cart/", views.cart_view, name="cart"),
    path("cart/add/<int:pk>/", views.add_to_cart, name="add_to_cart"),
    path("cart/remove/<int:pk>/", views.remove_from_cart, name="remove_from_cart"),

    path("listing/<int:pk>/", views.listing_detail, name="listing_detail"),
    path("listing/new/", views.create_listing, name="create_listing"),
    path("listing/<int:pk>/edit/", views.edit_listing, name="edit_listing"),
    path("listing/<int:pk>/delete/", views.delete_listing, name="delete_listing"),
    path("listing/<int:pk>/expire/", views.expire_listing, name="expire_listing"),
    path("my-listings/", views.my_listings, name="my_listings"),
    path("manage-listings/", views.manage_listings, name="manage_listings"),
    path("manage-listings/<int:pk>/action/", views.moderate_listing, name="moderate_listing"),
]
