import os
import logging
from io import BytesIO
from pathlib import Path

import requests
import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont, ImageOps

from django.conf import settings
from django.utils import timezone

from marketplace.models import Listing, ListingImage, TelegramPost


logger = logging.getLogger(__name__)

BASE_DIR = Path(settings.BASE_DIR)
TEMPLATE_PATH = BASE_DIR / "telegram_template.jpg"
OUTPUT_DIR = Path(settings.MEDIA_ROOT) / "telegram_generated"

FONT_REG = BASE_DIR / "marketplace" / "fonts" / "NotoNaskhArabic-Regular.ttf"
FONT_BOLD = BASE_DIR / "marketplace" / "fonts" / "NotoNaskhArabic-Bold.ttf"

SITE_URL = "https://www.clashlucas.shop"
CHANNEL_ID = getattr(
    settings,
    "TELEGRAM_CHANNEL_ID",
    "@LUCAS_SHOP_LS1",
)

BUTTON_TEXT = "خرید اینترنتی و مشاهده اطلاعات بیشتر ( درگاه امن بانکی ) 🛒"

def telegram_request(method, data=None, files=None):
    """ارسال درخواست امن به Telegram Bot API."""
    token = (
        getattr(settings, "TELEGRAM_BOT_TOKEN", "")
        or os.getenv("LUCAS_TELEGRAM_BOT_TOKEN", "")
    )

    if not token:
        raise RuntimeError("توکن ربات تلگرام تنظیم نشده است.")

    url = f"https://api.telegram.org/bot{token}/{method}"

    try:
        response = requests.post(
            url,
            data=data or {},
            files=files,
            timeout=45,
        )
        response.raise_for_status()
        result = response.json()

        if not result.get("ok"):
            raise RuntimeError(
                result.get("description", "خطای نامشخص تلگرام")
            )

        return result["result"]

    except requests.RequestException:
        logger.error("ارتباط با Telegram API ناموفق بود.")
        raise RuntimeError("ارتباط با تلگرام برقرار نشد.") from None



def fa(value):
    text = str(value if value is not None else "")
    try:
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text


def get_font(size, bold=False):
    path = FONT_BOLD if bold else FONT_REG
    return ImageFont.truetype(path, size)


def draw_center(draw, text, box, size=40, bold=True):
    x1, y1, x2, y2 = box
    raw_text = str(text)

    if raw_text.startswith("#"):
        font = ImageFont.truetype(BASE_DIR / "marketplace" / "fonts" / "Roboto-Regular.ttf", size)
        bounds = draw.textbbox((0, 0), raw_text, font=font)

        width = bounds[2] - bounds[0]
        height = bounds[3] - bounds[1]

        x = x1 + (x2 - x1 - width) / 2 - bounds[0]
        y = y1 + (y2 - y1 - height) / 2 - bounds[1]

        draw.text(
            (int(x), int(y)),
            raw_text,
            font=font,
            fill=(245, 250, 255),
            stroke_width=1,
            stroke_fill=(0, 0, 0),
        )
        return

    text = fa(raw_text)

    max_width = x2 - x1 - 24
    max_height = y2 - y1 - 16

    chosen_font = None
    bounds = None

    for current_size in range(size, 9, -1):
        font = get_font(current_size, bold)
        b = draw.textbbox((0, 0), text, font=font)
        width = b[2] - b[0]
        height = b[3] - b[1]

        if width <= max_width and height <= max_height:
            chosen_font = font
            bounds = b
            break

    if chosen_font is None:
        chosen_font = get_font(10, bold)
        bounds = draw.textbbox((0, 0), text, font=chosen_font)

    width = bounds[2] - bounds[0]
    height = bounds[3] - bounds[1]

    x = x1 + (x2 - x1 - width) / 2 - bounds[0]
    y = y1 + (y2 - y1 - height) / 2 - bounds[1]

    draw.text(
        (int(x), int(y)),
        text,
        font=chosen_font,
        fill=(245, 250, 255),
        stroke_width=1,
        stroke_fill=(0, 0, 0),
    )


def image_for_slot(listing, slot):
    item = listing.images.filter(slot=slot).first()
    if item and item.image:
        try:
            item.image.open("rb")
            return Image.open(item.image).convert("RGB")
        except Exception:
            logger.exception("Cannot open listing image: %s", slot)
    return None


def paste_image(base, photo, box, radius=18):
    if photo is None:
        return

    x1, y1, x2, y2 = box
    width, height = x2 - x1, y2 - y1

    photo = ImageOps.fit(
        photo,
        (width, height),
        method=Image.Resampling.LANCZOS,
    )

    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, width - 1, height - 1),
        radius=radius,
        fill=255,
    )
    base.paste(photo, (x1, y1), mask)



def make_listing_image(listing):
    is_account = listing.listing_type == Listing.ACCOUNT

    template_path = (
        BASE_DIR / "telegram_template.jpg"
        if is_account
        else BASE_DIR / "telegram_clan_template.png"
    )

    if not template_path.exists():
        raise FileNotFoundError(
            f"قالب تصویر پیدا نشد: {template_path.name}"
        )

    base = Image.open(template_path).convert("RGB")
    base = base.resize((1536, 1536), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(base)

    if is_account:
        slots = [
            "01_main_village",
            "02_builder_village",
            "03_main_profile",
            "04_builder_profile",
            "05_hero_ability_1",
            "06_hero_ability_2",
        ]

        photos = []
        for slot in slots:
            photo = image_for_slot(listing, slot)
            if photo is not None:
                photos.append(photo)

        if len(photos) >= 2:
            paste_image(base, photos[0], (24, 25, 900, 652))
            paste_image(base, photos[1], (24, 665, 900, 1280))
        elif len(photos) == 1:
            paste_image(base, photos[0], (24, 25, 900, 1280))

        values = [
            (f"#{listing.pk}", (1190, 35, 1505, 105), 44),
            (str(listing.town_hall) if listing.town_hall else "-", (1325, 164, 1510, 264), 42),
            (str(listing.builder_hall) if listing.builder_hall is not None else "-", (1325, 304, 1510, 404), 42),
            (listing.barbarian_king or "-", (1325, 440, 1510, 540), 40),
            (listing.archer_queen or "-", (1325, 576, 1510, 676), 40),
            (listing.grand_warden or "-", (1325, 712, 1510, 812), 40),
            (listing.royal_champion or "-", (1325, 848, 1510, 948), 40),
            (
                "رایگان" if listing.rename_type == Listing.RENAME_FREE
                else str(listing.rename_gems) if listing.rename_type == Listing.RENAME_GEMS and listing.rename_gems is not None
                else "-",
                (1325, 984, 1510, 1084),
                34,
            ),
            (listing.get_supercell_status_display() if listing.supercell_status else "-", (1325, 1104, 1510, 1204), 34),
            (listing.account_level or "-", (1325, 1220, 1510, 1320), 38),
        ]

        for text, box, size in values:
            draw_center(draw, text, box, size)

        draw_center(
            draw,
            f"{listing.price:,} تومان",
            (1100, 1330, 1510, 1402),
            38,
        )

    else:
        # قالب اختصاصی کلن؛ دو عکس در نیمه بالا و پایین کادر سمت چپ.
        clan_slots = [
            "clan_profile",
            "clan_capital",
            "clan_war_league",
            "clan_extra",
        ]

        photos = []
        for slot in clan_slots:
            photo = image_for_slot(listing, slot)
            if photo is not None:
                photos.append(photo)

        if len(photos) >= 2:
            # عکس اول: نیمه بالایی قاب سمت چپ
            paste_image(base, photos[0], (28, 25, 905, 660))

            # عکس دوم: نیمه پایینی همان قاب
            paste_image(base, photos[1], (28, 675, 905, 1318))

        elif len(photos) == 1:
            paste_image(base, photos[0], (28, 25, 905, 660))

        values = [
            (f"#{listing.pk}", (1190, 35, 1505, 100), 42),
            (listing.clan_name or "-", (1350, 175, 1510, 278), 29),
            ("پنهان", (1350, 345, 1510, 462), 28),
            (str(listing.clan_level) if listing.clan_level is not None else "-", (1350, 533, 1510, 648), 34),
            (
                listing.get_war_league_display() if listing.war_league else "-",
                (1350, 726, 1510, 840),
                25,
            ),
            (
                listing.get_capital_level_display() if listing.capital_level is not None else "-",
                (1350, 911, 1510, 1032),
                25,
            ),
            (f"{listing.price:,} تومان", (1195, 1105, 1508, 1185), 34),
        ]

        for text, box, size in values:
            draw_center(draw, text, box, size)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output = OUTPUT_DIR / f"listing_{listing.pk}.jpg"
    base.save(output, "JPEG", quality=94, optimize=True)

    return output



def make_caption(listing, kind, old_price=None):
    from html import escape

    title = escape(str(listing.title or "-"))
    description = str(listing.description or "توضیحی ثبت نشده است.")
    ad_url = f"{SITE_URL}/shop/listing/{listing.pk}/"
    button_text = escape(BUTTON_TEXT)

    if listing.listing_type == Listing.CLAN:
        name = escape(str(listing.clan_name or "-"))

        if kind == "edit":
            heading = "📉 تغییر قیمت و مشخصات 📈"

            if old_price is not None and old_price != listing.price:
                price_text = (
                    f"💰 قیمت قبلی: {old_price:,} تومان\n"
                    f"💵 قیمت جدید: {listing.price:,} تومان"
                )
            else:
                price_text = f"💰 قیمت: {listing.price:,} تومان"

            fixed = (
                f"{heading}\n\n"
                f"🔴 کد آگهی {listing.pk}#\n\n"
                f"💡نام کلن : {name}\n\n"
                f"توضیحات ⬇️\n"
            )
        else:
            price_text = f"💰قیمت 👈 {listing.price:,} تومان"
            fixed = (
                f"🔴 {title}\n\n"
                f"🔴 کد آگهی {listing.pk}#\n\n"
                f"💡نام کلن : {name}\n\n"
                f"توضیحات ⬇️\n"
            )

        ending = (
            f"\n\n{price_text}"
            f'\n\n<a href="{ad_url}">{button_text}</a>'
            f"\n\n▪️▪️▪️▪️▪️▪️▪️▪️▪️"
            f"\n🆔 {CHANNEL_ID}"
        )

    else:
        name_label = "🎮 اسم اکانت"
        name = escape(str(listing.account_name or "-"))

        if kind == "edit":
            heading = "📉 تغییر مشخصات 📈"
            if old_price is not None and old_price != listing.price:
                price_text = (
                    f"💰 قیمت قبلی: {old_price:,} تومان\n"
                    f"💵 قیمت جدید: {listing.price:,} تومان"
                )
            else:
                price_text = f"💰 قیمت: {listing.price:,} تومان"
        else:
            heading = f"🔴 {title}"
            price_text = f"💰 قیمت: {listing.price:,} تومان"

        fixed = (
            f"{heading}\n\n"
            f"🔖 کد آگهی: #{listing.pk}\n\n"
            f"{name_label}: {name}\n\n"
            f"{price_text}\n\n"
            f"📝 توضیحات فروشنده:\n"
        )

        ending = (
            f'\n\n<a href="{ad_url}">{button_text}</a>'
            f"\n\n{CHANNEL_ID}"
        )

    available = max(0, 1024 - len(fixed) - len(ending))
    description = description[:available]

    return fixed + escape(description) + ending


def send_listing_to_channel(listing, kind=None, old_price=None):
    listing = (
        Listing.objects
        .prefetch_related("images")
        .get(pk=listing.pk)
    )

    if kind is None:
        previous_posts = listing.telegram_posts.filter(
            kind__in=[TelegramPost.AD, TelegramPost.EDIT]
        ).exists()
        kind = "edit" if previous_posts else "ad"

    image = make_listing_image(listing)
    caption = make_caption(listing, kind, old_price)

    with open(image, "rb") as photo:
        result = telegram_request(
            "sendPhoto",
            data={
                "chat_id": CHANNEL_ID,
                "caption": caption,
                "parse_mode": "HTML",
            },
            files={"photo": photo},
        )

    message_id = result["message_id"]

    TelegramPost.objects.create(
        listing=listing,
        message_id=message_id,
        kind=TelegramPost.EDIT if kind == "edit" else TelegramPost.AD,
    )

    return message_id



def send_sold_to_channel(listing):
    listing = (
        Listing.objects
        .prefetch_related("images")
        .get(pk=listing.pk)
    )

    existing_post = listing.telegram_posts.filter(
        kind=TelegramPost.SOLD
    ).first()

    if existing_post:
        return existing_post.message_id

    image = make_listing_image(listing)

    elapsed = timezone.now() - listing.created_at
    elapsed_days = max(1, elapsed.days + 1)

    if listing.listing_type == Listing.CLAN:
        caption = (
            f"✅ کلن با کد {listing.pk}# خریداری شد.\n\n"
            f"💵 کلن فوق با قیمت {listing.price:,} تومان فروخته شد.\n\n"
            f"⏳ این آگهی در کمتر از {elapsed_days} روز پس از ثبت به فروش رسید.\n\n"
            f"{CHANNEL_ID}"
        )
    else:
        name = listing.account_name or "-"
        caption = (
            "🔻🔻🔻🔻🔻\n"
            f"✅ آگهی #{listing.pk} فروخته شد.\n\n"
            f"🎮 اکانت: {name}\n\n"
            f"💵 قیمت فروش: {listing.price:,} تومان\n\n"
            f"⏳ زمان فروش: {elapsed_days} روز پس از ثبت آگهی\n\n"
            f"{CHANNEL_ID}\n"
            "🔺🔺🔺🔺🔺"
        )

    with open(image, "rb") as photo:
        result = telegram_request(
            "sendPhoto",
            data={
                "chat_id": CHANNEL_ID,
                "caption": caption,
            },
            files={"photo": photo},
        )

    message_id = result["message_id"]

    TelegramPost.objects.create(
        listing=listing,
        message_id=message_id,
        kind=TelegramPost.SOLD,
    )

    return message_id
