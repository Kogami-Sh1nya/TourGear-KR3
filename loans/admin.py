from django.contrib import admin, messages
from django.core.exceptions import ValidationError
from .models import Loan


class LoanInline(admin.TabularInline):
    model = Loan
    extra = 0
    fields = ("equipment", "tourist", "loan_date", "status")
    readonly_fields = fields
    can_delete = False
    show_change_link = True

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ("id", "equipment", "tourist", "loan_date", "status")
    list_filter = ("status", "loan_date", "equipment")
    search_fields = (
        "equipment__name",
        "equipment__inventory_code",
        "tourist__name",
        "tourist__email",
    )
    ordering = ("-loan_date", "-pk")
    date_hierarchy = "loan_date"
    list_select_related = ("equipment", "tourist")
    autocomplete_fields = ("equipment", "tourist")
    list_per_page = 20
    actions = ("cancel_selected", "complete_selected")

    def transition(self, request, queryset, method):
        count = 0
        for loan in queryset.active():
            try:
                getattr(loan, method)()
                count += 1
            except ValidationError as error:
                self.message_user(request, str(error), messages.ERROR)
        self.message_user(request, f"Изменено записей: {count}")

    @admin.action(description="Отменить активные выдачи")
    def cancel_selected(self, request, queryset):
        self.transition(request, queryset, "cancel")

    @admin.action(description="Завершить активные выдачи")
    def complete_selected(self, request, queryset):
        self.transition(request, queryset, "complete")
