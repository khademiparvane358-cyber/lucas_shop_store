from decimal import Decimal, ROUND_HALF_UP
import logging
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import ListingForm, IMAGE_FIELD_SLOTS, CLAN_IMAGE_FIELD_SLOTS
from .models import Listing, ListingImage
from accounts.models import UserProfile


logger = logging.getLogger(__name__)


def queue_telegram_publish(listing_id, kind, old_price=None):
    """
    انتشار پیام تلگرام بعد از ثبت موفق تغییرات دیتابیس.
    خطای تلگرام نباید عملیات سایت را خراب کند.
    """
    def publish():
        try:
            from .services.telegram import (
                send_listing_to_channel,
                send_sold_to_channel,
            )

            listing = Listing.objects.get(pk=listing_id)

            if kind == "sold":
                send_sold_to_channel(listing)
            elif kind in ("ad", "edit"):
                send_listing_to_channel(
                    listing,
                    kind=kind,
                    old_price=old_price,
                )

        except Exception:
            logger.exception(
                "Telegram publishing failed for listing %s (%s)",
                listing_id,
                kind,
            )

    transaction.on_commit(publish)



def save_listing_images(listing, cleaned_data, editing=False):
    image_slots = (
        IMAGE_FIELD_SLOTS
        if listing.listing_type == Listing.ACCOUNT
        else CLAN_IMAGE_FIELD_SLOTS
    )

    for field, slot in image_slots.items():
        image = cleaned_data.get(field)

        if not image:
            continue

        old_image = listing.images.filter(slot=slot).first()

        if old_image:
            old_image.image = image
            old_image.save(update_fields=["image"])
        else:
            ListingImage.objects.create(
                listing=listing,
                slot=slot,
                image=image,
            )


def home(request):
    listings = Listing.objects.filter(
        status=Listing.APPROVED
    ).select_related("owner").prefetch_related("images")

    return render(request, "marketplace/home.html", {
        "listings": listings,
    })


def listing_detail(request, pk):
    listing = get_object_or_404(
        Listing.objects.prefetch_related("images"),
        pk=pk,
        status=Listing.APPROVED,
    )

    return render(request, "marketplace/listing_detail.html", {
        "item": listing,
    })


@login_required
def create_listing(request):
    user_profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    initial = {
        "contact": user_profile.telegram_id,
        "phone": user_profile.phone,
    }

    form = ListingForm(
        request.POST or None,
        request.FILES or None,
        initial=initial if request.method == "GET" else None,
    )

    if request.method == "POST" and request.POST.get("rules_accepted") != "yes":
        messages.error(request, "برای ثبت آگهی ابتدا باید قوانین لوکاس شاپ را تأیید کنید.")

    if request.method == "POST" and request.POST.get("rules_accepted") == "yes" and form.is_valid():
        try:
            with transaction.atomic():
                listing = form.save(commit=False)
                listing.owner = request.user
                listing.status = Listing.PENDING
                listing.rejection_note = ""
                listing.expires_at = timezone.now() + timedelta(days=30)
                listing.save()

                save_listing_images(listing, form.cleaned_data)

        except Exception:
            logger.exception("LISTING CREATION FAILED")
            raise

        messages.success(
            request,
            "آگهی شما ثبت شد و برای تأیید مدیر ارسال گردید."
        )
        return redirect("marketplace:my_listings")

    return render(request, "marketplace/create_listing.html", {
        "form": form,
        "page_title": "ثبت آگهی جدید",
        "submit_text": "ثبت آگهی برای بررسی",
    })


@login_required
def my_listings(request):
    listings = Listing.objects.filter(
        owner=request.user
    ).prefetch_related("images")

    return render(request, "marketplace/my_listings.html", {
        "listings": listings,
    })


@login_required
def edit_listing(request, pk):
    listing = get_object_or_404(Listing, pk=pk)

    is_admin = request.user.is_superuser
    is_owner = listing.owner_id == request.user.id

    if not (is_admin or is_owner):
        messages.error(request, "اجازه ویرایش این آگهی را ندارید.")
        return redirect("marketplace:my_listings")

    if not is_admin and listing.status in [
        Listing.SOLD,
        Listing.EXPIRED,
    ]:
        messages.error(
            request,
            "آگهی فروخته‌شده یا منقضی‌شده قابل ویرایش نیست."
        )
        return redirect("marketplace:my_listings")

    form = ListingForm(
        request.POST or None,
        request.FILES or None,
        instance=listing,
    )

    if request.method == "POST" and form.is_valid():
        old_price = Listing.objects.values_list(
            "price",
            flat=True,
        ).get(pk=listing.pk)

        with transaction.atomic():
            listing = form.save(commit=False)

            if not is_admin:
                listing.status = Listing.PENDING
                listing.rejection_note = ""

            listing.save()

            save_listing_images(
                listing,
                form.cleaned_data,
                editing=True,
            )

            if is_admin and listing.status == Listing.APPROVED:
                queue_telegram_publish(
                    listing.pk,
                    "edit",
                    old_price=old_price,
                )

        messages.success(request, "تغییرات آگهی ذخیره شد.")

        return redirect(
            "marketplace:manage_listings"
            if is_admin else "marketplace:my_listings"
        )

    return render(request, "marketplace/create_listing.html", {
        "form": form,
        "page_title": "ویرایش آگهی",
        "submit_text": "ذخیره تغییرات",
    })


@login_required
@require_POST
def delete_listing(request, pk):
    listing = get_object_or_404(Listing, pk=pk)

    is_admin = request.user.is_superuser
    is_owner = listing.owner_id == request.user.id

    if not (is_admin or is_owner):
        messages.error(request, "اجازه انجام این کار را ندارید.")
        return redirect("marketplace:my_listings")

    if listing.status == Listing.SOLD:
        messages.error(
            request,
            "آگهی فروخته‌شده را نمی‌توان منقضی کرد."
        )
    else:
        listing.status = Listing.EXPIRED
        listing.expires_at = timezone.now()
        listing.save(update_fields=["status", "expires_at"])
        messages.success(
            request,
            "آگهی منقضی شد و ۳۰ روز دیگر به‌طور کامل حذف می‌شود."
        )

    return redirect(
        "marketplace:manage_listings"
        if is_admin else "marketplace:my_listings"
    )


@login_required
@require_POST
def expire_listing(request, pk):
    return delete_listing(request, pk)


def is_main_admin(user):
    return user.is_authenticated and user.is_superuser


@login_required
@user_passes_test(is_main_admin)
def manage_listings(request):
    base = Listing.objects.select_related(
        "owner"
    ).prefetch_related("images")

    pending = base.filter(status=Listing.PENDING)
    approved = base.filter(status=Listing.APPROVED)
    rejected = base.filter(status=Listing.REJECTED)
    expired = base.filter(status=Listing.EXPIRED)
    sold = base.filter(status=Listing.SOLD)

    return render(request, "marketplace/manage_listings.html", {
        "pending_listings": pending,
        "approved_listings": approved,
        "rejected_listings": rejected,
        "expired_listings": expired,
        "sold_listings": sold,
    })


@login_required
@user_passes_test(is_main_admin)
@require_POST
def moderate_listing(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    action = request.POST.get("action")

    if action == "approve":
        if listing.status in [Listing.EXPIRED, Listing.SOLD]:
            messages.error(request, "این آگهی قابل تأیید نیست.")
        elif listing.status == Listing.APPROVED:
            messages.info(request, "این آگهی قبلاً تأیید شده است.")
        else:
            with transaction.atomic():
                listing.status = Listing.APPROVED
                listing.rejection_note = ""
                listing.save(update_fields=["status", "rejection_note"])
                queue_telegram_publish(listing.pk, "ad")

            messages.success(request, "آگهی تأیید شد.")

    elif action == "reject":
        note = request.POST.get("rejection_note", "").strip()

        if not note:
            messages.error(request, "برای رد آگهی دلیل بنویس.")
        elif listing.status in [Listing.EXPIRED, Listing.SOLD]:
            messages.error(request, "این آگهی قابل رد کردن نیست.")
        else:
            listing.status = Listing.REJECTED
            listing.rejection_note = note[:2000]
            listing.save(update_fields=["status", "rejection_note"])
            messages.success(request, "آگهی رد شد.")

    elif action == "expire":
        if listing.status == Listing.SOLD:
            messages.error(request, "آگهی فروخته‌شده قابل انقضا نیست.")
        else:
            listing.status = Listing.EXPIRED
            listing.expires_at = timezone.now()
            listing.save(update_fields=["status", "expires_at"])
            messages.success(request, "آگهی منقضی شد.")

    elif action == "sold":
        if listing.status == Listing.SOLD:
            messages.info(request, "این آگهی قبلاً فروخته‌شده ثبت شده است.")
        else:
            with transaction.atomic():
                listing.status = Listing.SOLD
                listing.save(update_fields=["status"])
                queue_telegram_publish(listing.pk, "sold")

            messages.success(request, "آگهی به‌عنوان فروخته‌شده ثبت شد.")

    else:
        messages.error(request, "درخواست نامعتبر است.")

    return redirect("marketplace:manage_listings")


# =========================
# سبد خرید لوکاس شاپ
# =========================

@require_POST
def add_to_cart(request, pk):
    listing = get_object_or_404(
        Listing,
        pk=pk,
        status=Listing.APPROVED,
    )

    if request.user.is_authenticated and listing.owner_id == request.user.id:
        messages.warning(request, "نمی‌توانید آگهی خودتان را به سبد خرید اضافه کنید.")
        return redirect("marketplace:listing_detail", pk=pk)

    cart = request.session.get("lucas_cart", [])
    cart = [str(x) for x in cart]
    listing_id = str(listing.pk)

    if listing_id not in cart:
        cart.append(listing_id)
        messages.success(request, "آگهی با موفقیت به سبد خرید اضافه شد.")
    else:
        messages.info(request, "این آگهی قبلاً در سبد خرید شما قرار دارد.")

    request.session["lucas_cart"] = cart
    request.session.modified = True
    request.session.save()

    return redirect("/shop/cart/")


def cart_view(request):
    cart_ids = request.session.get("lucas_cart", [])

    listings = list(
        Listing.objects.filter(
            pk__in=cart_ids,
            status=Listing.APPROVED,
        ).prefetch_related("images")
    )

    valid_ids = {str(item.pk) for item in listings}
    request.session["lucas_cart"] = [
        item_id for item_id in cart_ids if item_id in valid_ids
    ]

    # مجموع قیمت آگهی‌ها
    subtotal = sum(
        (Decimal(str(item.price or 0)) for item in listings),
        Decimal("0")
    )

    # کارمزد ۷ درصد خریدار
    fee = (subtotal * Decimal("0.07")).quantize(
        Decimal("1"),
        rounding=ROUND_HALF_UP
    )

    # مبلغ نهایی قابل پرداخت
    total = subtotal + fee

    return render(request, "marketplace/cart.html", {
        "cart_items": listings,
        "cart_subtotal": subtotal,
        "cart_fee": fee,
        "cart_total": total,
    })


@require_POST
def remove_from_cart(request, pk):
    cart = request.session.get("lucas_cart", [])

    # دادهٔ نشست ممکن است قدیمی یا ناقص باشد؛ فقط شناسه‌های معتبر را نگه می‌داریم.
    if not isinstance(cart, list):
        cart = []

    listing_id = str(pk)
    normalized_cart = [str(item_id) for item_id in cart]

    if listing_id in normalized_cart:
        normalized_cart.remove(listing_id)
        messages.success(request, "آگهی از سبد خرید حذف شد.")

    request.session["lucas_cart"] = normalized_cart
    request.session.modified = True
    return redirect("marketplace:cart")
