from datetime import timedelta
from io import BytesIO
from unittest.mock import patch
import pytest
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError
from django.test import Client, override_settings
from django.utils import timezone
from equipment.models import Equipment
from loans.models import Loan
from loans.forms import LoanForm, LoanFilterForm

pytestmark = pytest.mark.django_db


def tomorrow():
    return timezone.localdate() + timedelta(days=1)


def data(**kwargs):
    return (
        dict(equipment=1, tourist=1, loan_date=str(tomorrow()), comment="Тест")
        | kwargs
    )


def test_create_and_redirect(client):
    response = client.post("/loans/create/", data())
    assert response.status_code == 302
    loan = Loan.objects.get(loan_date=tomorrow(), equipment_id=1)
    assert loan.status == "active"
    assert client.get(response.url).status_code == 200


def test_invalid_and_conflicting_date(client):
    before = Loan.objects.count()
    for payload, message in [
        (
            data(loan_date=str(timezone.localdate() - timedelta(days=1))),
            "прошлом",
        ),
        (data(loan_date="2030-06-15"), "уже выдано"),
        (data(loan_date="wrong"), "правильную дату"),
    ]:
        response = client.post("/loans/create/", payload)
        assert response.status_code == 200
        assert message in response.content.decode()
    assert Loan.objects.count() == before


def test_edit_excludes_self_and_keeps_status(client):
    loan = Loan.objects.get(pk=1)
    before = Loan.objects.count()
    payload = data(loan_date=str(loan.loan_date))
    assert client.post("/loans/1/edit/", payload).status_code == 302
    assert Loan.objects.count() == before
    # Дата чужой активной выдачи того же экземпляра вызывает конфликт.
    future = tomorrow()
    Loan.objects.create(equipment_id=1, tourist_id=2, loan_date=future)
    response = client.post("/loans/1/edit/", data(loan_date=str(future)))
    assert "уже выдано" in response.content.decode()
    loan.refresh_from_db()
    assert str(loan.loan_date) == "2030-06-15"


def test_cancel_frees_date_and_uses_post(client):
    assert client.get("/loans/1/cancel/").status_code == 405
    assert Loan.objects.get(pk=1).status == "active"
    assert client.post("/loans/1/cancel/").status_code == 302
    assert Loan.objects.get(pk=1).status == "cancelled"
    assert LoanForm(data(loan_date="2030-06-15")).is_valid()


def test_complete(client):
    assert client.get("/loans/1/complete/").status_code == 405
    client.post("/loans/1/complete/")
    assert Loan.objects.get(pk=1).status == "completed"


def test_csrf():
    client = Client(enforce_csrf_checks=True)
    assert client.post("/loans/1/cancel/").status_code == 403
    response = client.get("/loans/create/")
    assert response.status_code == 200
    token = client.cookies["csrftoken"].value
    payload = data() | {"csrfmiddlewaretoken": token}
    assert client.post("/loans/create/", payload).status_code == 302


def test_filter_validation_and_preserved_query(client):
    for payload in [
        {"date": "bad"},
        {"equipment": "999"},
        {"status": "fake"},
        {"sort": "arbitrary_sql"},
    ]:
        assert not LoanFilterForm(payload).is_valid()
        assert client.get("/loans/", payload).status_code == 200
    response = client.get("/loans/?status=active&sort=date&page=2")
    assert response.context["page_obj"].number == 2
    assert "status=active" in response.context["query_string"]
    assert all(x.status == "active" for x in response.context["records"])


def test_save_race_is_form_error(client):
    before = Loan.objects.count()
    with patch("loans.forms.LoanForm.save", side_effect=IntegrityError):
        response = client.post("/loans/create/", data())
    assert response.status_code == 200
    assert "Не удалось сохранить выдачу" in response.content.decode()
    assert Loan.objects.count() == before


def test_image_upload_and_invalid_file(client, tmp_path):
    stream = BytesIO()
    Image.new("RGB", (40, 30), "#174d3a").save(stream, format="PNG")
    payload = dict(
        name="Палатка",
        inventory_code="TG-001",
        weight_grams=2500,
        daily_price=500,
        is_usable="on",
    )
    with override_settings(MEDIA_ROOT=tmp_path):
        image = SimpleUploadedFile(
            "tent.png", stream.getvalue(), content_type="image/png"
        )
        response = client.post(
            "/equipment/1/edit/", payload | {"image": image}
        )
        assert response.status_code == 302
        item = Equipment.objects.get(pk=1)
        assert (tmp_path / item.image.name).exists()
        assert (
            item.image.url
            in client.get(item.get_absolute_url()).content.decode()
        )
        bad = SimpleUploadedFile(
            "bad.png", b"not image", content_type="image/png"
        )
        response = client.post("/equipment/1/edit/", payload | {"image": bad})
        assert response.status_code == 200
        assert response.context["form"].errors


def test_tourist_forms(client):
    assert (
        client.post(
            "/tourists/create/", {"name": "Тест", "email": "new@example.com"}
        ).status_code
        == 302
    )
    assert (
        client.post(
            "/tourists/1/edit/", {"name": "Анна", "email": "bad"}
        ).status_code
        == 200
    )


def test_missing_form_objects(client):
    for url in [
        "/loans/99999/edit/",
        "/equipment/99999/edit/",
        "/tourists/99999/edit/",
    ]:
        assert client.get(url).status_code == 404
    assert client.post("/loans/99999/cancel/").status_code == 404
