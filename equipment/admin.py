from django.contrib import admin
from loans.admin import LoanInline
from .models import Equipment


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "inventory_code",
        "daily_price",
        "weight_grams",
        "is_usable",
    )
    list_filter = ("is_usable",)
    search_fields = ("name", "inventory_code")
    ordering = ("name", "pk")
    prepopulated_fields = {"slug": ("inventory_code",)}
    inlines = (LoanInline,)
