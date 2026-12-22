from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction, IntegrityError, OperationalError
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_http_methods, require_POST
from .models import Loan
from .forms import LoanFilterForm, LoanForm
from . import queries as q


def list_view(request):
    form = LoanFilterForm(request.GET)
    qs = (
        q.filtered_loans(form.cleaned_data)
        if form.is_valid()
        else (q.joined_loans().none())
    )
    page = q.page_for(qs, request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    return render(
        request,
        "loans/list.html",
        {
            "form": form,
            "records": page,
            "page_obj": page,
            "query_string": query.urlencode(),
        },
    )


def detail(request, pk):
    return render(
        request,
        "loans/detail.html",
        {"loan": get_object_or_404(q.joined_loans(), pk=pk)},
    )


@require_http_methods(["GET", "POST"])
def create(request):
    return edit_form(request)


@require_http_methods(["GET", "POST"])
def edit(request, pk):
    return edit_form(request, get_object_or_404(Loan, pk=pk))


def edit_form(request, loan=None):
    form = LoanForm(
        request.POST if request.method == "POST" else None, instance=loan
    )
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                saved = form.save()
        except (IntegrityError, OperationalError):
            form.add_error(
                None,
                "Не удалось сохранить выдачу. "
                "Проверьте доступность и повторите попытку.",
            )
        else:
            messages.success(request, "Выдача сохранена")
            return redirect("loans:detail", pk=saved.pk)
    return render(
        request,
        "shared/form.html",
        {
            "form": form,
            "title": "Редактирование выдачи" if loan else "Новая выдача",
            "back_url": "loans:list",
        },
    )


@require_POST
def cancel(request, pk):
    return change_status(request, pk, "cancel")


@require_POST
def complete(request, pk):
    return change_status(request, pk, "complete")


def change_status(request, pk, method):
    loan = get_object_or_404(Loan, pk=pk)
    try:
        with transaction.atomic():
            getattr(loan, method)()
    except ValidationError as error:
        messages.error(request, "; ".join(error.messages))
    else:
        messages.success(request, "Статус выдачи изменен")
    return redirect("loans:detail", pk=loan.pk)
