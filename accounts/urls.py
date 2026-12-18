from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = "accounts"

urlpatterns = [
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="accounts/login.html",
            redirect_authenticated_user=True
        ),
        name="login"
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("register/", views.register, name="register"),
    path("profile/", views.profile, name="profile"),
    path("account/", views.profile, name="account"),

    path("profile/edit/", views.edit_profile, name="edit_profile"),

    path(
        "profile/password/",
        auth_views.PasswordChangeView.as_view(
            template_name="accounts/change_password.html",
            success_url="/profile/"
        ),
        name="change_password"
    ),

    path("users/", views.users_list, name="users_list"),
    path(
        "users/<int:user_id>/",
        views.user_detail,
        name="user_detail"
    ),
    path(
        "users/<int:user_id>/reset-password/",
        views.admin_reset_password,
        name="admin_reset_password"
    ),
]
