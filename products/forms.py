from django import forms
from .models import Ad

class AdForm(forms.ModelForm):
    class Meta:
        model = Ad
        fields = [
            'account_name',
            'town_hall',
            'builder_hall',
            'price',
            'telegram',
            'description',
            'image'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }
