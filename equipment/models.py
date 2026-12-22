from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from rules import check_weight_limit, format_daily_price, get_equipment_status

class Equipment(models.Model):
    image = models.ImageField(
        "Изображение", upload_to="equipment/", blank=True
    )
    slug = models.SlugField("Адрес", max_length=60, unique=True, blank=True)
    name = models.CharField("Название", max_length=150)
    inventory_code = models.CharField(
        "Инвентарный номер", max_length=30, unique=True
    )
    weight_grams = models.PositiveIntegerField(
        "Масса в граммах", validators=[MinValueValidator(1)]
    )
    daily_price = models.PositiveIntegerField(
        "Цена за день в рублях", default=0
    )
    is_usable = models.BooleanField("Исправно", default=True)

    class Meta:
        verbose_name = "Снаряжение"
        verbose_name_plural = "Снаряжение"
        ordering = ["name", "id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(weight_grams__gt=0), name="positive_weight"
            )
        ]
    def is_suitable_for(self, max_grams: int) -> bool:
        """Подходит ли снаряжение по массе."""
        return check_weight_limit(self.weight_grams, max_grams)

    def status_label(self) -> str:
        """Вернуть название технического состояния."""
        return get_equipment_status(self.is_usable)

    def price_label(self) -> str:
        """Вернуть цену в представлении для пользователя."""
        return format_daily_price(self.daily_price)
    
    def __str__(self):
        return f"{self.name} [{self.inventory_code}]"

    def get_absolute_url(self):
        return reverse("equipment:detail_slug", kwargs={"slug": self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.inventory_code)
        super().save(*args, **kwargs)
