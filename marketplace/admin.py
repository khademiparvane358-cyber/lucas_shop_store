import logging

from django.contrib import admin
from django.db import transaction

from .models import Listing
from .views import queue_telegram_publish


logger = logging.getLogger(__name__)


@admin.action(description="تأیید آگهی‌های انتخاب‌شده")
def approve_listings(modeladmin, request, queryset):
    approved_count = 0
    skipped_count = 0

    for listing in queryset:
        if listing.status in (Listing.EXPIRED, Listing.SOLD):
            skipped_count += 1
            continue

        if listing.status == Listing.APPROVED:
            skipped_count += 1
            continue

        with transaction.atomic():
            listing.status = Listing.APPROVED
            listing.rejection_note = ""
            listing.save(update_fields=["status", "rejection_note"])

            queue_telegram_publish(listing.pk, "ad")

        approved_count += 1

    modeladmin.message_user(
        request,
        f"{approved_count} آگهی تأیید شد؛ {skipped_count} آگهی قبلاً تأیید شده یا قابل تأیید نبود."
    )


@admin.action(description="رد آگهی‌های انتخاب‌شده")
def reject_listings(modeladmin, request, queryset):
    rejected_count = 0

    for listing in queryset:
        if listing.status in (Listing.EXPIRED, Listing.SOLD):
            continue

        listing.status = Listing.REJECTED
        listing.save(update_fields=["status"])
        rejected_count += 1

    modeladmin.message_user(
        request,
        f"{rejected_count} آگهی رد شد."
    )


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "listing_type",
        "owner",
        "price",
        "contact",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "listing_type",
        "created_at",
    )

    search_fields = (
        "title",
        "description",
        "owner__username",
        "contact",
    )

    readonly_fields = ("created_at", "owner")

    actions = (
        approve_listings,
        reject_listings,
    )

    list_per_page = 30
