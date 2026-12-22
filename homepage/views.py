from django.shortcuts import render
from equipment.models import Equipment
from tourists.models import Tourist
from loans.models import Loan
from loans import queries as q


def index(request):
    return render(
        request,
        "homepage/index.html",
        {
            "equipment_count": Equipment.objects.count(),
            "tourist_count": Tourist.objects.count(),
            "loan_count": Loan.objects.count(),
            "recent": q.latest_loans(),
        },
    )


def statistics(request):
    return render(
        request,
        "homepage/orm_statistics.html",
        {
            "totals": q.totals(),
            "usable_count": q.usable_equipment().count(),
            "statuses": q.statuses(),
            "items": q.item_totals(),
            "light": q.light_equipment(),
            "active_count": q.active_loans().count(),
            "people": q.people_with_loans(),
            "codes": q.equipment_search("TG-"),
            "price_order": q.equipment_by_price()[:3],
            "person_order": q.loans_by_person().select_related(
                "equipment", "tourist"
            )[:3],
            "fields": q.catalogue_fields(),
            "named_count": q.by_tourist_name("Анна").count(),
        },
    )


def not_found(request, exception):
    return render(request, "404.html", status=404)
