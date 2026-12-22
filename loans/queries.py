"""Не менее 15 отдельных выражений ORM, используемых страницами проекта."""

import re
from django.core.paginator import Paginator
from django.db.models import Q, Count, Sum, Avg, Min, Max
from equipment.models import Equipment
from tourists.models import Tourist
from .models import Loan

SORTS = {
    "date": ("loan_date", "pk"),
    "-date": ("-loan_date", "-pk"),
    "equipment": ("equipment__name", "loan_date", "pk"),
    "tourist": ("tourist__name", "loan_date", "pk"),
}


def all_equipment():  # O01 получение набора
    return Equipment.objects.all()


def one_equipment(pk):  # O02 отдельный объект
    return Equipment.objects.get(pk=pk)


def usable_equipment():  # O03 одно условие
    return Equipment.objects.filter(is_usable=True)


def light_equipment():  # O04 несколько условий
    return Equipment.objects.filter(is_usable=True, weight_grams__lte=1500)


def active_loans():  # O05 исключение
    return Loan.objects.active()


def equipment_search(query):  # O06 поиск по строке
    return Equipment.objects.filter(inventory_code__icontains=query)


def search_items(query):  # O07 составной поиск, Unicode через Python regex
    return Equipment.objects.filter(
        Q(name__iregex=re.escape(query)) | Q(inventory_code__icontains=query)
    )


def equipment_by_price():  # O08 сортировка по полю
    return Equipment.objects.order_by("daily_price", "pk")


def loans_by_person():  # O09 сортировка по связанному полю
    return Loan.objects.order_by("tourist__name", "loan_date", "pk")


def joined_loans():  # O10 связи с устранением N+1
    return Loan.objects.with_related()


def loans_for_item(item):  # O11 обратная связь
    return item.loans.select_related("tourist", "equipment").all()


def item_totals():  # O12 annotate и Count
    return Equipment.objects.annotate(
        active_count=Count("loans", filter=Q(loans__status="active"))
    )


def totals():  # O13 aggregate
    return Equipment.objects.aggregate(
        count=Count("id"),
        weight=Sum("weight_grams"),
        average=Avg("daily_price"),
        minimum=Min("daily_price"),
        maximum=Max("daily_price"),
    )


def statuses():  # O14 values + GROUP BY
    return (
        Loan.objects.values("status")
        .annotate(total=Count("pk"))
        .order_by("status")
    )


def available_items(day):  # O15 подзапрос
    busy = Loan.objects.active().for_date(day).values("equipment_id")
    return Equipment.objects.filter(is_usable=True).exclude(pk__in=busy)


def by_tourist_name(query):  # O16 фильтр связанного поля
    return Loan.objects.filter(tourist__name__iregex=re.escape(query))


def people_with_loans():  # O17 группировка и фильтр групп
    return Tourist.objects.annotate(total=Count("loans")).filter(total__gte=2)


def catalogue_fields():  # O18 сокращенный набор полей
    return Equipment.objects.values("inventory_code", "name", "daily_price")


def latest_loans():  # O19 ограничение выборки
    return joined_loans().order_by("-loan_date", "-pk")[:5]


def filtered_loans(params):
    qs = joined_loans()
    if params.get("q"):
        pattern = re.escape(params["q"])
        qs = qs.filter(
            Q(equipment__name__iregex=pattern)
            | Q(tourist__name__iregex=pattern)
            | Q(equipment__inventory_code__icontains=params["q"])
        )
    if params.get("status"):
        qs = qs.filter(status=params["status"])
    for field in ("equipment", "tourist"):
        if params.get(field):
            qs = qs.filter(**{field: params[field]})
    if params.get("date"):
        qs = qs.filter(loan_date=params["date"])
    return qs.order_by(*SORTS.get(params.get("sort"), SORTS["-date"]))


def page_for(qs, page):  # O20 Paginator
    return Paginator(qs, 5).get_page(page)
