from django import forms
from django.contrib.auth.models import User
from .models import UserProfile


class RegisterForm(forms.ModelForm):
    password1 = forms.CharField(
        label="رمز عبور",
        widget=forms.PasswordInput
    )
    password2 = forms.CharField(
        label="تکرار رمز عبور",
        widget=forms.PasswordInput
    )
    phone = forms.CharField(
        label="شماره همراه",
        max_length=11,
        min_length=11,
        required=True,
        widget=forms.TextInput(attrs={
            "inputmode": "numeric",
            "autocomplete": "tel",
            "placeholder": "09123456789",
            "maxlength": "11",
        })
    )
    telegram_id = forms.CharField(
        label="آیدی تلگرام",
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            "placeholder": "@username",
            "autocomplete": "off",
        })
    )

    class Meta:
        model = User
        fields = ("username", "email")
        widgets = {
            "email": forms.EmailInput(attrs={
                "placeholder": "اختیاری؛ example@gmail.com",
                "autocomplete": "email",
            }),
        }
        labels = {
            "username": "نام کاربری",
            "email": "جیمیل (اختیاری)",
        }

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip()
        if email and not email.lower().endswith("@gmail.com"):
            raise forms.ValidationError(
                "اگر ایمیل وارد می‌کنید، باید آدرس جیمیل و با @gmail.com باشد."
            )
        return email

    def clean_phone(self):
        phone = (self.cleaned_data.get("phone") or "").strip()
        if not phone.isdigit() or len(phone) != 11 or not phone.startswith("09"):
            raise forms.ValidationError(
                "شماره همراه باید دقیقاً ۱۱ رقم و با 09 شروع شود."
            )
        return phone

    def clean_telegram_id(self):
        telegram_id = (self.cleaned_data.get("telegram_id") or "").strip()
        if not telegram_id:
            raise forms.ValidationError("وارد کردن آیدی تلگرام اجباری است.")
        return telegram_id

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            self.add_error("password2", "رمزهای عبور یکسان نیستند.")

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
            UserProfile.objects.update_or_create(
                user=user,
                defaults={
                    "phone": self.cleaned_data["phone"],
                    "telegram_id": self.cleaned_data["telegram_id"],
                }
            )
        return user


class ProfileForm(forms.ModelForm):
    username = forms.CharField(
        label="نام کاربری",
        max_length=150
    )
    email = forms.EmailField(
        label="جیمیل (اختیاری)",
        required=False
    )

    class Meta:
        model = UserProfile
        fields = ("phone", "telegram_id")
        labels = {
            "phone": "شماره همراه",
            "telegram_id": "آیدی تلگرام",
        }
        widgets = {
            "phone": forms.TextInput(attrs={
                "inputmode": "numeric",
                "placeholder": "09123456789",
                "maxlength": "11",
            }),
            "telegram_id": forms.TextInput(attrs={
                "placeholder": "@username",
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.fields["phone"].required = True
        self.fields["telegram_id"].required = True

        if user:
            self.fields["username"].initial = user.username
            self.fields["email"].initial = user.email

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip()
        if email and not email.lower().endswith("@gmail.com"):
            raise forms.ValidationError(
                "اگر ایمیل وارد می‌کنید، باید آدرس جیمیل و با @gmail.com باشد."
            )
        return email

    def clean_phone(self):
        phone = (self.cleaned_data.get("phone") or "").strip()
        if not phone.isdigit() or len(phone) != 11 or not phone.startswith("09"):
            raise forms.ValidationError(
                "شماره همراه باید دقیقاً ۱۱ رقم و با 09 شروع شود."
            )
        return phone

    def clean_telegram_id(self):
        telegram_id = (self.cleaned_data.get("telegram_id") or "").strip()
        if not telegram_id:
            raise forms.ValidationError("وارد کردن آیدی تلگرام اجباری است.")
        return telegram_id

    def clean_username(self):
        username = self.cleaned_data["username"].strip()

        if User.objects.exclude(pk=self.user.pk).filter(
            username__iexact=username
        ).exists():
            raise forms.ValidationError("این نام کاربری قبلاً ثبت شده است.")

        return username

    def save(self, commit=True):
        profile = super().save(commit=False)

        if self.user:
            self.user.username = self.cleaned_data["username"]
            self.user.email = self.cleaned_data["email"]

            if commit:
                self.user.save()
                profile.save()

        return profile
