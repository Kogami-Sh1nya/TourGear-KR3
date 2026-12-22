from django import forms
from .models import Equipment


class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment
        fields = (
            "name",
            "inventory_code",
            "weight_grams",
            "daily_price",
            "is_usable",
            "image",
        )
        help_texts = {"image": "Изображение JPEG или PNG до 5 МБ."}

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if image and hasattr(image, "size") and image.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Размер изображения превышает 5 МБ")
        return image
