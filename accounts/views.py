from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.models import User
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from .forms import RegisterForm, ProfileForm
from .models import UserProfile
from marketplace.models import Listing


def register(request):
    form = RegisterForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.save()
        UserProfile.objects.get_or_create(user=user)
        login(request, user)
        return redirect("accounts:profile")

    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile(request):
    user_profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    listings = Listing.objects.filter(
        owner=request.user
    ).prefetch_related("images")

    return render(
        request,
        "accounts/profile.html",
        {
            "listings": listings,
            "user_profile": user_profile,
            "is_main_admin": request.user.is_superuser,
            "pending_count": Listing.objects.filter(
                status=Listing.PENDING
            ).count() if request.user.is_superuser else 0,
        }
    )


@login_required
def edit_profile(request):
    user_profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    form = ProfileForm(
        request.POST or None,
        instance=user_profile,
        user=request.user
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "اطلاعات حساب شما با موفقیت ذخیره شد.")
        return redirect("accounts:profile")

    return render(
        request,
        "accounts/edit_profile.html",
        {"form": form}
    )


def is_main_admin(user):
    return user.is_authenticated and user.is_superuser


@user_passes_test(is_main_admin)
def users_list(request):
    users = User.objects.all().order_by("-date_joined")

    for user in users:
        UserProfile.objects.get_or_create(user=user)

    return render(
        request,
        "accounts/users_list.html",
        {"users": users}
    )


@user_passes_test(is_main_admin)
def user_detail(request, user_id):
    selected_user = get_object_or_404(User, pk=user_id)

    user_profile, created = UserProfile.objects.get_or_create(
        user=selected_user
    )

    listings = Listing.objects.filter(
        owner=selected_user
    ).prefetch_related("images").order_by("-created_at")

    return render(
        request,
        "accounts/user_detail.html",
        {
            "selected_user": selected_user,
            "user_profile": user_profile,
            "listings": listings,
        }
    )


@user_passes_test(is_main_admin)
def admin_reset_password(request, user_id):
    selected_user = get_object_or_404(User, pk=user_id)

    form = SetPasswordForm(
        selected_user,
        request.POST or None
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(
            request,
            "رمز عبور کاربر با موفقیت بازنشانی شد."
        )
        return redirect(
            "accounts:user_detail",
            user_id=selected_user.pk
        )

    return render(
        request,
        "accounts/admin_reset_password.html",
        {
            "form": form,
            "selected_user": selected_user,
        }
    )
