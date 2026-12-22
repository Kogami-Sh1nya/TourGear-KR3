from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
from .querysets import LoanQuerySet


class Loan(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Активна"
        CANCELLED = "cancelled", "Отменена"
        COMPLETED = "completed", "Завершена"

    objects = LoanQuerySet.as_manager()

    equipment = models.ForeignKey(
        "equipment.Equipment",
        verbose_name="Снаряжение",
        on_delete=models.PROTECT,
        related_name="loans",
    )
    tourist = models.ForeignKey(
        "tourists.Tourist",
        verbose_name="Турист",
        on_delete=models.PROTECT,
        related_name="loans",
    )
    loan_date = models.DateField("Дата выдачи", default=timezone.localdate)
    status = models.CharField(
        "Статус", max_length=12, choices=Status.choices, default="active"
    )
    comment = models.TextField("Комментарий", blank=True, max_length=1000)

    class Meta:
        verbose_name = "Выдача"
        verbose_name_plural = "Выдачи"
        ordering = ["-loan_date", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["equipment", "loan_date"],
                condition=models.Q(status="active"),
                name="one_active_loan_day",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    status__in=["active", "cancelled", "completed"]
                ),
                name="valid_loan_status",
            ),
        ]
        indexes = [
            models.Index(
                fields=["loan_date", "status"], name="loan_date_status_idx"
            )
        ]

    def clean(self):
        super().clean()
        if self.is_active() and self.equipment_id:
            if not self.equipment.is_usable:
                raise ValidationError({"equipment": "Снаряжение на ремонте"})
            if (
                self.loan_date
                and Loan.objects.filter(
                    equipment_id=self.equipment_id,
                    loan_date=self.loan_date,
                    status="active",
                )
                .exclude(pk=self.pk)
                .exists()
            ):
                raise ValidationError(
                    "Снаряжение уже выдано на выбранную дату"
                )
    def is_active(self) -> bool:
        """Проверить, что выдача еще активна."""
        return self.status == self.Status.ACTIVE
    
    def cancel(self):
        if not self.is_active():
            raise ValidationError("Отменить можно только активную выдачу")
        self.status = "cancelled"
        self.save(update_fields=["status"])

    def complete(self):
        if not self.is_active():
            raise ValidationError("Завершить можно только активную выдачу")
        self.status = "completed"
        self.save(update_fields=["status"])

    def __str__(self):
        return f"Выдача {self.pk}: {self.equipment} · {self.loan_date}"
