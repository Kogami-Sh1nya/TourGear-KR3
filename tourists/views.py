from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from .models import Tourist
from .forms import TouristForm


def list_view(request):
    return render(
        request, "tourists/list.html", {"people": Tourist.objects.all()}
    )


@require_http_methods(["GET", "POST"])
def create(request):
    return tourist_form(request)


@require_http_methods(["GET", "POST"])
def edit(request, pk):
    return tourist_form(request, get_object_or_404(Tourist, pk=pk))


def tourist_form(request, person=None):
    form = TouristForm(
        request.POST if request.method == "POST" else None, instance=person
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Данные туриста сохранены")
        return redirect("tourists:list")
    return render(
        request,
        "shared/form.html",
        {
            "form": form,
            "title": "Редактирование туриста" if person else "Новый турист",
            "back_url": "tourists:list",
        },
    )
