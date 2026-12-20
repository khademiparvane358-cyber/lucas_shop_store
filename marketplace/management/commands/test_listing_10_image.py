import tempfile
from pathlib import Path

from django.core.management.base import BaseCommand
from PIL import Image

from marketplace.models import Listing
from marketplace.services import telegram as telegram_service


class Command(BaseCommand):
    help = "Safely test image generation for listing 10 without Telegram sending"

    def handle(self, *args, **options):
        listing = Listing.objects.filter(pk=10).first()

        if listing is None:
            self.stdout.write(self.style.WARNING(
                "LISTING 10 NOT FOUND"
            ))
            return

        self.stdout.write("Listing 10 found.")
        self.stdout.write("Generating image without sending to Telegram...")

        try:
            with tempfile.TemporaryDirectory(
                prefix="lucas-listing10-test-"
            ) as temp_dir:

                telegram_service.OUTPUT_DIR = Path(temp_dir)

                output = telegram_service.make_listing_image(listing)

                with Image.open(output) as image:
                    image.verify()

                size = Path(output).stat().st_size

                self.stdout.write(self.style.SUCCESS(
                    f"IMAGE SUCCESS: {size} bytes"
                ))

                self.stdout.write(self.style.SUCCESS(
                    "IMAGE GENERATION TEST PASSED"
                ))

        except Exception as exc:
            self.stdout.write(self.style.ERROR(
                f"IMAGE GENERATION FAILED: {type(exc).__name__}: {exc}"
            ))
