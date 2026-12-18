from django.db import models
from django.contrib.auth.models import User

class Ad(models.Model):
    seller = models.ForeignKey(User, on_delete=models.CASCADE)
    account_name = models.CharField(max_length=150)
    town_hall = models.PositiveIntegerField()
    builder_hall = models.PositiveIntegerField()
    price = models.PositiveBigIntegerField()
    telegram = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='ads/')
    created_at = models.DateTimeField(auto_now_add=True)
    approved = models.BooleanField(default=False)

    def __str__(self):
        return self.account_name
