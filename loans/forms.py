from django import forms
from django.utils import timezone
from django.db.models import Q
from equipment.models import Equipment
from tourists.models import Tourist
from .models import Loan
from .queries import SORTS


class LoanFilterForm(forms.Form):
    q = forms.CharField(label="Поиск", required=False, max_length=150)
    date = forms.DateField(
        label="Дата",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    equipment = forms.ModelChoiceField(
        label="Снаряжение", required=False, queryset=Equipment.objects.all()
    )
    tourist = forms.ModelChoiceField(
        label="Турист", required=False, queryset=Tourist.objects.all()
    )
    status = forms.ChoiceField(
        label="Статус",
        required=False,
        choices=[("", "Все")] + list(Loan.Status.choices),
    )
    sort = forms.ChoiceField(
        label="Сортировка",
        required=False,
        choices=[
            ("-date", "Сначала новые"),
            ("date", "Сначала старые"),
            ("equipment", "По снаряжению"),
            ("tourist", "По туристу"),
        ],
    )

    def clean_sort(self):
        sort = self.cleaned_data.get("sort") or "-date"
        if sort not in SORTS:
            raise forms.ValidationError("Неизвестная сортировка")
        return sort


class LoanForm(forms.ModelForm):
    class Meta:
        model = Loan
        fields = ("equipment", "tourist", "loan_date", "comment")
        labels = {"loan_date": "Дата выдачи"}
        widgets = {
            "loan_date": forms.DateInput(
                format="%Y-%m-%d", attrs={"type": "date"}
            ),
            "comment": forms.Textarea(attrs={"rows": 3}),
        }
        help_texts = {
            "loan_date": "Один экземпляр выдается на один день.",
            "comment": "Не более 1000 символов.",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["equipment"].queryset = Equipment.objects.filter(
            Q(is_usable=True) | Q(pk=self.instance.equipment_id)
        )

    def clean_loan_date(self):
        day = self.cleaned_data["loan_date"]
        # Историческую дату разрешено сохранить без изменения.
        unchanged = self.instance.pk and day == self.instance.loan_date
        if day < timezone.localdate() and not unchanged:
            raise forms.ValidationError("Дата выдачи не может быть в прошлом")
        return day

    def clean_comment(self):
        return self.cleaned_data.get("comment", "").strip()

    def clean(self):
        data = super().clean()
        item, day = data.get("equipment"), data.get("loan_date")
        if item and day and self.instance.status == Loan.Status.ACTIVE:
            if not item.is_usable:
                self.add_error("equipment", "Снаряжение на ремонте")
            busy = Loan.objects.active().for_date(day).filter(equipment=item)
            if self.instance.pk:
                busy = busy.exclude(pk=self.instance.pk)
            if busy.exists():
                raise forms.ValidationError(
                    "Снаряжение уже выдано на выбранную дату"
                )
        return data
