import re
from django import forms
from .models import Listing


HERO_MAX_LEVELS = {
    1: {}, 2: {}, 3: {},
    4: {"barbarian_king": 1},
    5: {"barbarian_king": 1},
    6: {"barbarian_king": 1},
    7: {"barbarian_king": 10},
    8: {"barbarian_king": 20, "archer_queen": 10},
    9: {"barbarian_king": 30, "archer_queen": 30},
    10: {"barbarian_king": 40, "archer_queen": 40},
    11: {"barbarian_king": 50, "archer_queen": 50, "grand_warden": 20},
    12: {"barbarian_king": 65, "archer_queen": 65, "grand_warden": 40},
    13: {"barbarian_king": 75, "archer_queen": 75, "grand_warden": 50, "royal_champion": 25},
    14: {"barbarian_king": 85, "archer_queen": 85, "grand_warden": 60, "royal_champion": 30},
    15: {"barbarian_king": 90, "archer_queen": 90, "grand_warden": 65, "royal_champion": 40},
    16: {"barbarian_king": 95, "archer_queen": 95, "grand_warden": 70, "royal_champion": 45},
    17: {"barbarian_king": 100, "archer_queen": 100, "grand_warden": 75, "royal_champion": 50},
    18: {"barbarian_king": 110, "archer_queen": 110, "grand_warden": 85, "royal_champion": 55},
    19: {"barbarian_king": 115, "archer_queen": 115, "grand_warden": 90, "royal_champion": 60},
}

HERO_LABELS = {
    "barbarian_king": "پادشاه بربر",
    "archer_queen": "ملکه کماندار",
    "grand_warden": "نگهبان بزرگ",
    "royal_champion": "قهرمان سلطنتی",
}

IMAGE_FIELD_SLOTS = {
    "image_main_village": "01_main_village",
    "image_builder_village": "02_builder_village",
    "image_main_profile": "03_main_profile",
    "image_builder_profile": "04_builder_profile",
    "image_hero_ability_1": "05_hero_ability_1",
    "image_hero_ability_2": "06_hero_ability_2",
}

CLAN_IMAGE_FIELD_SLOTS = {
    "clan_profile_image": "clan_profile",
    "clan_capital_image": "clan_capital",
    "clan_war_image": "clan_war_league",
    "clan_extra_image": "clan_extra",
}


class ListingForm(forms.ModelForm):

    price = forms.CharField(
        label="قیمت به تومان",
        required=True,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "inputmode": "numeric",
            "dir": "ltr",
            "placeholder": "100,000",
            "autocomplete": "off",
        })
    )

    image_main_village = forms.ImageField(
        label="۱. مپ دهکده اصلی (تاون هال)", required=False
    )
    image_builder_village = forms.ImageField(
        label="۲. مپ دهکده سازنده (بیلدر هال)", required=False
    )
    image_main_profile = forms.ImageField(
        label="۳. پروفایل دهکده اصلی", required=False
    )
    image_builder_profile = forms.ImageField(
        label="۴. پروفایل دهکده سازنده", required=False
    )
    image_hero_ability_1 = forms.ImageField(
        label="۵. ایبلیتی قهرمان‌ها - تصویر اول", required=False
    )
    image_hero_ability_2 = forms.ImageField(
        label="۶. ایبلیتی قهرمان‌ها - تصویر دوم", required=False
    )

    clan_profile_image = forms.ImageField(
        label="۱. عکس پروفایل کلن (اجباری)", required=False
    )
    clan_capital_image = forms.ImageField(
        label="۲. عکس پایتخت کلن (اجباری)", required=False
    )
    clan_war_image = forms.ImageField(
        label="۳. عکس لیگ جنگ کلن (اجباری)", required=False
    )
    clan_extra_image = forms.ImageField(
        label="۴. عکس دلخواه (اختیاری)", required=False
    )

    # برای سازگاری با عکس‌های قدیمی کلن
    images = forms.FileField(required=False)

    class Meta:
        model = Listing
        fields = [
            "title", "listing_type",
            "account_name", "town_hall", "builder_hall", "account_level",
            "barbarian_king", "archer_queen",
            "grand_warden", "royal_champion",
            "account_tag", "rename_type", "rename_gems",
            "supercell_status",
            "clan_name", "clan_tag", "clan_level",
            "war_league", "capital_level",
            "price", "description", "contact", "phone",
        ]

        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "عنوان آگهی",
            }),
            "listing_type": forms.Select(attrs={
                "class": "form-control",
                "id": "id_listing_type",
            }),
            "account_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "اسم اکانت",
            }),
            "town_hall": forms.Select(attrs={
                "class": "form-control",
                "id": "id_town_hall",
            }),
            "builder_hall": forms.Select(attrs={"class": "form-control"}),
            "account_level": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 1,
                "placeholder": "لول اکانت",
            }),
            "barbarian_king": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "archer_queen": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "grand_warden": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "royal_champion": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "account_tag": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "#abcdefg",
                "dir": "ltr",
                "maxlength": 20,
            }),
            "rename_type": forms.Select(attrs={
                "class": "form-control",
                "id": "id_rename_type",
            }),
            "rename_gems": forms.Select(attrs={"class": "form-control"}),
            "supercell_status": forms.Select(attrs={"class": "form-control"}),
            "clan_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "اسم کلن",
            }),
            "clan_tag": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "#ClanTag",
                "dir": "ltr",
                "maxlength": 20,
            }),
            "clan_level": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 1,
                "max": 50,
            }),
            "war_league": forms.Select(attrs={"class": "form-control"}),
            "capital_level": forms.Select(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "maxlength": 300,
                "placeholder": "حداکثر ۳۰۰ کاراکتر...",
            }),
            "contact": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "@YourTelegramID",
                "dir": "ltr",
            }),
            "phone": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "شماره تلفن",
                "dir": "ltr",
                "inputmode": "tel",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["town_hall"].choices = [
            ("", "ابتدا تاون هال را انتخاب کنید")
        ] + list(Listing.TOWN_HALL_CHOICES)

        self.fields["builder_hall"].choices = [
            ("", "انتخاب بیلدر هال")
        ] + list(Listing.BUILDER_HALL_CHOICES)

        self.fields["rename_gems"].choices = [
            ("", "تعداد جم را انتخاب کنید")
        ] + list(Listing.GEM_CHOICES)

        self.fields["war_league"].choices = [
            ("", "لیگ جنگ را انتخاب کنید")
        ] + list(Listing.WAR_LEAGUE_CHOICES)

        self.fields["capital_level"].choices = [
            ("", "سطح پایتخت را انتخاب کنید")
        ] + list(Listing.CAPITAL_CHOICES)

        if self.is_bound:
            listing_type = self.data.get("listing_type")
        elif self.instance and self.instance.pk:
            listing_type = self.instance.listing_type
        else:
            listing_type = Listing.ACCOUNT

        for field in HERO_LABELS:
            self.fields[field].required = False
            self.fields[field].widget.attrs["placeholder"] = "سطح قهرمان"

        for field, slot in IMAGE_FIELD_SLOTS.items():
            saved_image = (
                self.instance.images.filter(slot=slot).first()
                if self.instance.pk else None
            )

            self.fields[field].required = (
                listing_type == Listing.ACCOUNT and not saved_image
            )
            self.fields[field].widget.attrs.update({
                "accept": "image/*",
                "class": "form-control",
                "data-current-image": (
                    saved_image.image.url
                    if saved_image and saved_image.image else ""
                ),
            })

        for field, slot in CLAN_IMAGE_FIELD_SLOTS.items():
            saved_image = (
                self.instance.images.filter(slot=slot).first()
                if self.instance.pk else None
            )

            self.fields[field].required = (
                listing_type == Listing.CLAN
                and field != "clan_extra_image"
                and not saved_image
            )
            self.fields[field].widget.attrs.update({
                "accept": "image/*",
                "class": "form-control",
                "data-current-image": (
                    saved_image.image.url
                    if saved_image and saved_image.image else ""
                ),
            })

        for field in [
            "account_name", "account_tag",
            "clan_name", "clan_tag", "clan_level",
            "war_league", "capital_level",
            "contact", "phone",
        ]:
            self.fields[field].required = False

    def clean_price(self):
        price = str(self.cleaned_data["price"]).strip()
        price = price.translate(str.maketrans(
            "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
            "01234567890123456789"
        ))
        price = price.replace(",", "").replace("٬", "").replace(" ", "")

        if not price.isdigit():
            raise forms.ValidationError("قیمت را فقط به‌صورت عدد وارد کنید.")

        price = int(price)

        if price < 1:
            raise forms.ValidationError("قیمت باید بیشتر از صفر باشد.")
        if price > 50000000:
            raise forms.ValidationError("حداکثر قیمت ۵۰ میلیون تومان است.")

        return price

    def clean_description(self):
        description = self.cleaned_data["description"].strip()
        if len(description) > 300:
            raise forms.ValidationError("توضیحات نباید بیشتر از ۳۰۰ کاراکتر باشد.")
        return description

    def clean_contact(self):
        contact = self.cleaned_data["contact"].strip()
        if not contact:
            raise forms.ValidationError("آیدی تلگرام الزامی است.")
        if len(contact) > 100:
            raise forms.ValidationError("آیدی تلگرام معتبر نیست.")
        return contact

    def clean_phone(self):
        phone = self.cleaned_data.get("phone", "").strip()
        digits = phone.translate(str.maketrans(
            "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
            "01234567890123456789"
        ))
        digits = re.sub(r"[\s\-()]", "", digits)

        if not digits:
            raise forms.ValidationError("شماره تلفن الزامی است.")
        if not re.fullmatch(r"\+?[0-9]{8,15}", digits):
            raise forms.ValidationError("شماره تلفن معتبر وارد کنید.")

        return digits

    def clean(self):
        cleaned = super().clean()
        listing_type = cleaned.get("listing_type")

        if listing_type == Listing.ACCOUNT:
            account_level = cleaned.get("account_level")
            if account_level is None or not 1 <= account_level <= 400:
                self.add_error("account_level", "لول اکانت را وارد کنید.")


            if not cleaned.get("account_name", "").strip():
                self.add_error("account_name", "اسم اکانت را وارد کنید.")

            tag = cleaned.get("account_tag", "").strip()
            if not tag:
                self.add_error("account_tag", "تگ اکانت الزامی است.")
            elif not re.fullmatch(r"#[A-Za-z0-9]{3,15}", tag):
                self.add_error("account_tag", "تگ اکانت باید با # و ۳ تا ۱۵ حرف یا عدد باشد.")

            town_hall = cleaned.get("town_hall")
            if not town_hall:
                self.add_error("town_hall", "تاون هال را انتخاب کنید.")
            else:
                for field, label in HERO_LABELS.items():
                    level = cleaned.get(field)
                    maximum = HERO_MAX_LEVELS.get(town_hall, {}).get(field)

                    if maximum is None:
                        if level not in (None, 0):
                            self.add_error(field, f"{label} در این تاون هال باز نشده است.")
                    elif level is None:
                        self.add_error(field, f"سطح {label} را وارد کنید.")
                    elif level < 0 or level > maximum:
                        self.add_error(field, f"حداکثر سطح {label} در این تاون هال {maximum} است.")

            if cleaned.get("builder_hall") is None:
                self.add_error("builder_hall", "بیلدر هال را انتخاب کنید.")

            if not cleaned.get("rename_type"):
                self.add_error("rename_type", "وضعیت تغییر نام را انتخاب کنید.")

            if cleaned.get("rename_type") == Listing.RENAME_GEMS and not cleaned.get("rename_gems"):
                self.add_error("rename_gems", "تعداد جم تغییر نام را انتخاب کنید.")

            if cleaned.get("rename_type") == Listing.RENAME_FREE:
                cleaned["rename_gems"] = None

            if not cleaned.get("supercell_status"):
                self.add_error("supercell_status", "وضعیت سوپرسل را انتخاب کنید.")

            for field in [
                "clan_name", "clan_tag", "clan_level",
                "war_league", "capital_level",
            ]:
                cleaned[field] = None if field in [
                    "clan_level", "capital_level"
                ] else ""

        elif listing_type == Listing.CLAN:
            cleaned["account_level"] = None

            if not cleaned.get("clan_name", "").strip():
                self.add_error("clan_name", "اسم کلن را وارد کنید.")

            tag = cleaned.get("clan_tag", "").strip()
            if not tag:
                self.add_error("clan_tag", "تگ کلن الزامی است.")
            elif not re.fullmatch(r"#[A-Za-z0-9]{3,15}", tag):
                self.add_error("clan_tag", "تگ کلن باید با # و ۳ تا ۱۵ حرف یا عدد باشد.")

            level = cleaned.get("clan_level")
            if level is None or not 1 <= level <= 50:
                self.add_error("clan_level", "لول کلن باید بین ۱ تا ۵۰ باشد.")

            if not cleaned.get("war_league"):
                self.add_error("war_league", "لیگ جنگ کلن را انتخاب کنید.")

            if cleaned.get("capital_level") is None:
                self.add_error("capital_level", "سطح پایتخت را انتخاب کنید.")

            for field in [
                "account_name", "account_tag", "town_hall",
                "builder_hall", "barbarian_king", "archer_queen",
                "grand_warden", "royal_champion", "rename_type",
                "rename_gems", "supercell_status",
            ]:
                cleaned[field] = None if field in [
                    "town_hall", "builder_hall", "barbarian_king",
                    "archer_queen", "grand_warden", "royal_champion",
                    "rename_type", "rename_gems", "supercell_status",
                ] else ""

        return cleaned
