from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    phone = models.CharField(
        "شماره تلفن",
        max_length=20,
        blank=True,
        default=""
    )

    telegram_id = models.CharField(
        "آیدی تلگرام",
        max_length=100,
        blank=True,
        default=""
    )

    created_at = models.DateTimeField(
        "تاریخ ایجاد پروفایل",
        auto_now_add=True
    )

    def __str__(self):
        return self.user.username

    class Meta:
        verbose_name = "پروفایل کاربر"
        verbose_name_plural = "پروفایل کاربران"
