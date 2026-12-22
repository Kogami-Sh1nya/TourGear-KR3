import pytest
from django.urls import reverse
from django.core.exceptions import ValidationError
from loans.models import Loan
from equipment.models import Equipment

pytestmark = pytest.mark.django_db


def test_admin_and_inline(admin_client):
    for url in [
        "/admin/",
        reverse("admin:loans_loan_changelist"),
        reverse("admin:equipment_equipment_change", args=[1]),
        reverse("admin:tourists_tourist_change", args=[1]),
    ]:
        assert admin_client.get(url).status_code == 200
    response = admin_client.get(
        reverse("admin:loans_loan_changelist"),
        {"status__exact": "active", "q": "TG-001"},
    )
    assert response.status_code == 200


def test_slug_keeps_legacy_url(client):
    item = Equipment.objects.get(pk=1)
    assert item.slug == "tg-001"
    assert client.get(item.get_absolute_url()).status_code == 200
    assert client.get("/equipment/1/").status_code == 301


def test_status_and_manager():
    loan = Loan.objects.get(pk=1)
    assert loan.status == Loan.Status.ACTIVE
    loan.cancel()
    assert not Loan.objects.active().filter(pk=1).exists()
    with pytest.raises(ValidationError):
        loan.complete()
