from django.conf import settings
from django.db import models


class Listing(models.Model):
    ACCOUNT = "account"
    CLAN = "clan"

    TYPE_CHOICES = [
        (ACCOUNT, "اکانت کلش آف کلنز"),
        (CLAN, "کلن (قبیله) کلش آف کلنز"),
    ]

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"
    SOLD = "sold"

    STATUS_CHOICES = [
        (PENDING, "در انتظار بررسی"),
        (APPROVED, "تأیید شده"),
        (REJECTED, "رد شده"),
        (EXPIRED, "منقضی شده"),
        (SOLD, "فروخته شده"),
    ]

    RENAME_FREE = "free"
    RENAME_GEMS = "gems"

    RENAME_CHOICES = [
        (RENAME_FREE, "رایگان"),
        (RENAME_GEMS, "با جم"),
    ]

    SUPERCELL_CHOICES = [
        ("connected", "متصل است"),
        ("not_connected", "متصل نیست"),
    ]

    TOWN_HALL_CHOICES = [
        (i, f"تاون هال {i}") for i in range(1, 20)
    ]

    BUILDER_HALL_CHOICES = [
        (i, f"بیلدر هال {i}") for i in range(1, 11)
    ] + [(0, "باز نشده")]

    GEM_CHOICES = [
        (500, "۵۰۰ جم"),
        (1000, "۱۰۰۰ جم"),
        (1500, "۱۵۰۰ جم"),
        (2000, "۲۰۰۰ جم"),
        (2500, "۲۵۰۰ جم"),
        (3000, "۳۰۰۰ جم"),
        (3500, "۳۵۰۰ جم"),
        (4000, "بیشتر از ۳۵۰۰ جم"),
    ]

    WAR_LEAGUE_CHOICES = [
        ("none", "ندارد"),
        ("bronze_3", "برنز ۳"),
        ("bronze_2", "برنز ۲"),
        ("bronze_1", "برنز ۱"),
        ("silver_3", "نقره‌ای ۳"),
        ("silver_2", "نقره‌ای ۲"),
        ("silver_1", "نقره‌ای ۱"),
        ("gold_3", "طلایی ۳"),
        ("gold_2", "طلایی ۲"),
        ("gold_1", "طلایی ۱"),
        ("crystal_3", "کریستالی ۳"),
        ("crystal_2", "کریستالی ۲"),
        ("crystal_1", "کریستالی ۱"),
        ("master_3", "مستر ۳"),
        ("master_2", "مستر ۲"),
        ("master_1", "مستر ۱"),
        ("champion_3", "چمپیون ۳"),
        ("champion_2", "چمپیون ۲"),
        ("champion_1", "چمپیون ۱"),
    ]

    CAPITAL_CHOICES = [
        (0, "ندارد"),
    ] + [
        (i, f"سطح {i}") for i in range(1, 11)
    ]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="marketplace_listings"
    )

    title = models.CharField("عنوان آگهی", max_length=120)

    listing_type = models.CharField(
        "نوع آگهی",
        max_length=20,
        choices=TYPE_CHOICES
    )

    # مشخصات اکانت
    account_name = models.CharField(
        "اسم اکانت",
        max_length=150,
        blank=True,
        default=""
    )

    town_hall = models.PositiveSmallIntegerField(
        "تاون هال",
        choices=TOWN_HALL_CHOICES,
        null=True,
        blank=True
    )

    builder_hall = models.PositiveSmallIntegerField(
        "بیلدر هال",
        choices=BUILDER_HALL_CHOICES,
        null=True,
        blank=True
    )

    account_level = models.PositiveSmallIntegerField(
        "لول اکانت",
        null=True,
        blank=True
    )

    barbarian_king = models.PositiveSmallIntegerField(
        "پادشاه بربر",
        null=True,
        blank=True
    )

    archer_queen = models.PositiveSmallIntegerField(
        "ملکه کماندار",
        null=True,
        blank=True
    )

    grand_warden = models.PositiveSmallIntegerField(
        "نگهبان بزرگ",
        null=True,
        blank=True
    )

    royal_champion = models.PositiveSmallIntegerField(
        "قهرمان سلطنتی",
        null=True,
        blank=True
    )

    rename_type = models.CharField(
        "تغییر نام",
        max_length=10,
        choices=RENAME_CHOICES,
        null=True,
        blank=True
    )

    rename_gems = models.PositiveIntegerField(
        "تعداد جم تغییر نام",
        choices=GEM_CHOICES,
        null=True,
        blank=True
    )

    supercell_status = models.CharField(
        "وضعیت سوپرسل",
        max_length=20,
        choices=SUPERCELL_CHOICES,
        null=True,
        blank=True
    )

    account_tag = models.CharField(
        "تگ اکانت",
        max_length=20,
        blank=True,
        default=""
    )

    # مشخصات کلن
    clan_name = models.CharField(
        "اسم کلن",
        max_length=150,
        blank=True,
        default=""
    )

    clan_tag = models.CharField(
        "تگ کلن",
        max_length=20,
        blank=True,
        default=""
    )

    clan_level = models.PositiveSmallIntegerField(
        "لول کلن",
        null=True,
        blank=True
    )

    war_league = models.CharField(
        "لیگ جنگ کلن",
        max_length=30,
        choices=WAR_LEAGUE_CHOICES,
        blank=True,
        default=""
    )

    capital_level = models.PositiveSmallIntegerField(
        "سطح پایتخت کلن",
        choices=CAPITAL_CHOICES,
        null=True,
        blank=True
    )

    rejection_note = models.TextField(
        "دلیل رد آگهی",
        blank=True,
        default=""
    )

    description = models.CharField(
        "توضیحات",
        max_length=300
    )

    price = models.PositiveBigIntegerField("قیمت به تومان")

    # اطلاعات تماس؛ در فروشگاه عمومی نمایش داده نمی‌شوند
    contact = models.CharField(
        "آیدی تلگرام فروشنده",
        max_length=100
    )

    phone = models.CharField(
        "شماره تلفن فروشنده",
        max_length=20,
        blank=True,
        default=""
    )

    status = models.CharField(
        "وضعیت",
        max_length=20,
        choices=STATUS_CHOICES,
        default=PENDING
    )

    expires_at = models.DateTimeField(
        "تاریخ انقضا",
        null=True,
        blank=True,
        db_index=True
    )

    created_at = models.DateTimeField(
        "زمان ثبت",
        auto_now_add=True
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "آگهی"
        verbose_name_plural = "آگهی‌ها"

    def __str__(self):
        return self.title


class ListingImage(models.Model):
    listing = models.ForeignKey(
        Listing,
        on_delete=models.CASCADE,
        related_name="images"
    )

    SLOT_CHOICES = [
        ("01_main_village", "مپ دهکده اصلی"),
        ("02_builder_village", "مپ دهکده سازنده"),
        ("03_main_profile", "پروفایل دهکده اصلی"),
        ("04_builder_profile", "پروفایل دهکده سازنده"),
        ("05_hero_ability_1", "ایبلیتی قهرمان‌ها - تصویر اول"),
        ("06_hero_ability_2", "ایبلیتی قهرمان‌ها - تصویر دوم"),

        ("clan_profile", "پروفایل کلن"),
        ("clan_capital", "پایتخت کلن"),
        ("clan_war_league", "لیگ جنگ کلن"),
        ("clan_extra", "تصویر دلخواه کلن"),

        ("legacy", "تصویر قدیمی"),
    ]

    slot = models.CharField(
        "جایگاه تصویر",
        max_length=40,
        choices=SLOT_CHOICES,
        default="legacy"
    )

    image = models.ImageField(
        upload_to="listings/%Y/%m/"
    )

    class Meta:
        ordering = ["slot", "id"]

    def __str__(self):
        return f"تصویر آگهی {self.listing_id} - {self.get_slot_display()}"



class TelegramPost(models.Model):
    AD = "ad"
    EDIT = "edit"
    SOLD = "sold"

    KIND_CHOICES = [
        (AD, "انتشار اولیه"),
        (EDIT, "انتشار ویرایش‌شده"),
        (SOLD, "اعلام فروش"),
    ]

    listing = models.ForeignKey(
        Listing,
        on_delete=models.CASCADE,
        related_name="telegram_posts",
        verbose_name="آگهی",
    )
    message_id = models.PositiveBigIntegerField(
        "شناسه پیام تلگرام"
    )
    kind = models.CharField(
        "نوع پیام",
        max_length=10,
        choices=KIND_CHOICES,
    )
    created_at = models.DateTimeField(
        "زمان انتشار",
        auto_now_add=True,
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "پیام تلگرام"
        verbose_name_plural = "پیام‌های تلگرام"

    def __str__(self):
        return f"آگهی #{self.listing_id} - پیام {self.message_id}"
