from django.contrib import admin
from loans.admin import LoanInline
from .models import Tourist


@admin.register(Tourist)
class TouristAdmin(admin.ModelAdmin):
    list_display = ("name", "email")
    search_fields = ("name", "email")
    ordering = ("name", "pk")
    inlines = (LoanInline,)
