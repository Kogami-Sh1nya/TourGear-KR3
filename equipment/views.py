from datetime import date
from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from .forms import EquipmentForm
from equipment.models import Equipment
from loans import queries as q


def list_view(request):
    query = request.GET.get("q", "").strip()
    items = q.search_items(query) if query else q.all_equipment()
    return render(request, "equipment/list.html", {"items": items, "q": query})


def detail(request, pk):
    try:
        item = q.one_equipment(pk)
    except Equipment.DoesNotExist as error:
        raise Http404("Снаряжение не найдено") from error
    return redirect(item.get_absolute_url(), permanent=True)


def detail_slug(request, slug):
    item = get_object_or_404(Equipment, slug=slug)
    return render(
        request,
        "equipment/detail.html",
        {"item": item, "history": q.loans_for_item(item)},
    )


def available_view(request):
    day = request.GET.get("date", date.today().isoformat())
    try:
        day = date.fromisoformat(day)
        items, error = q.available_items(day), ""
    except ValueError:
        items, error = [], "Введите существующую дату в формате ГГГГ-ММ-ДД"
    return render(
        request,
        "equipment/available.html",
        {"items": items, "day": str(day), "error": error},
    )


@require_http_methods(["GET", "POST"])
def create(request):
    return equipment_form(request)


@require_http_methods(["GET", "POST"])
def edit(request, pk):
    return equipment_form(request, get_object_or_404(Equipment, pk=pk))


def equipment_form(request, item=None):
    form = EquipmentForm(
        request.POST if request.method == "POST" else None,
        request.FILES if request.method == "POST" else None,
        instance=item,
    )
    if request.method == "POST" and form.is_valid():
        item = form.save()
        messages.success(request, "Снаряжение сохранено")
        return redirect(item.get_absolute_url())
    return render(
        request,
        "shared/form.html",
        {
            "form": form,
            "title": (
                "Редактирование снаряжения" if item else "Новое снаряжение"
            ),
            "back_url": "equipment:list",
        },
    )
