from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from marketplace.models import Listing


class Command(BaseCommand):
    help = "انقضا و حذف خودکار آگهی‌های قدیمی"

    def handle(self, *args, **options):
        now = timezone.now()

        # تعیین تاریخ انقضا برای آگهی‌های قدیمی
        old_listings = Listing.objects.filter(
            expires_at__isnull=True
        ).exclude(status=Listing.SOLD)

        for listing in old_listings.iterator():
            listing.expires_at = listing.created_at + timedelta(days=30)
            listing.save(update_fields=["expires_at"])

        # منقضی کردن آگهی‌های فروخته‌نشده پس از ۳۰ روز
        expired_count = Listing.objects.filter(
            status__in=[
                Listing.PENDING,
                Listing.APPROVED,
                Listing.REJECTED,
            ],
            expires_at__lte=now,
        ).update(status=Listing.EXPIRED)

        # حذف کامل آگهی‌هایی که ۳۰ روز از انقضایشان گذشته
        delete_listings = Listing.objects.filter(
            status=Listing.EXPIRED,
            expires_at__lte=now - timedelta(days=30),
        ).prefetch_related("images")

        deleted_count = 0

        for listing in delete_listings:
            # پاک کردن فایل واقعی تصاویر
            for listing_image in listing.images.all():
                if listing_image.image:
                    listing_image.image.delete(save=False)

            listing.delete()
            deleted_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"آگهی‌های منقضی‌شده: {expired_count}"
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"آگهی‌های حذف‌شده: {deleted_count}"
            )
        )
