from django.db import models


class Tourist(models.Model):
    name = models.CharField("ФИО", max_length=150)
    email = models.EmailField("Электронная почта", unique=True)

    class Meta:
        verbose_name = "Турист"
        verbose_name_plural = "Туристы"
        ordering = ["name", "id"]

    def __str__(self):
        return self.name
