from django import forms
from .models import Tourist


class TouristForm(forms.ModelForm):
    class Meta:
        model = Tourist
        fields = ("name", "email")

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()
