from django.core.management.base import BaseCommand
from pathlib import Path
from PIL import Image, ImageDraw

from marketplace.services.telegram import (
    BASE_DIR,
    FONT_REG,
    FONT_BOLD,
    get_font,
    draw_center,
)


class Command(BaseCommand):
    help = "Safely test Telegram fonts and templates without sending messages"

    def handle(self, *args, **options):
        files = [
            FONT_REG,
            FONT_BOLD,
            BASE_DIR / "marketplace/fonts/Roboto-Regular.ttf",
            BASE_DIR / "telegram_template.jpg",
            BASE_DIR / "telegram_clan_template.png",
        ]

        for path in files:
            if not Path(path).is_file():
                raise FileNotFoundError(f"MISSING: {path}")
            self.stdout.write(self.style.SUCCESS(f"FOUND: {path.name}"))

        get_font(32)
        get_font(32, bold=True)

        for template in [
            "telegram_template.jpg",
            "telegram_clan_template.png",
        ]:
            path = BASE_DIR / template
            image = Image.open(path).convert("RGB")
            image = image.resize((1536, 1536))
            draw = ImageDraw.Draw(image)

            draw_center(
                draw,
                "آزمایش فونت فارسی لوکاس شاپ",
                (20, 20, 880, 130),
                42,
            )

            output = BASE_DIR / f"render-test-{template}.jpg"
            image.save(output, "JPEG", quality=90)

            self.stdout.write(
                self.style.SUCCESS(f"IMAGE SUCCESS: {output.name}")
            )

        self.stdout.write(
            self.style.SUCCESS("ALL RENDER TESTS PASSED")
        )
