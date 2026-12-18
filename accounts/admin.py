from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "telegram_id", "created_at")
    search_fields = ("user__username", "phone", "telegram_id")
    list_filter = ("created_at",)
