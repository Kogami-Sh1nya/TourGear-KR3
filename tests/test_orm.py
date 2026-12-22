from datetime import date
import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from equipment.models import Equipment
from tourists.models import Tourist
from loans.models import Loan
from loans import queries as q

pytestmark = pytest.mark.django_db


def test_conflict_cancel_complete():
    old = Loan.objects.get(pk=1)
    duplicate = Loan(
        equipment=old.equipment, tourist=old.tourist, loan_date=old.loan_date
    )
    with pytest.raises(ValidationError):
        duplicate.full_clean()
    old.cancel()
    duplicate.full_clean()
    duplicate.save()
    duplicate.complete()
    assert 1 in q.available_items(date(2030, 6, 15)).values_list(
        "pk", flat=True
    )


def test_database_constraint():
    with pytest.raises(IntegrityError), transaction.atomic():
        Loan.objects.create(
            equipment_id=1, tourist_id=1, loan_date="2030-06-15"
        )


def test_protect():
    with pytest.raises(ProtectedError):
        Equipment.objects.get(pk=1).delete()


def test_crud():
    obj = Tourist.objects.create(name="Тест", email="test@example.com")
    obj.name = "Изменено"
    obj.save()
    assert Tourist.objects.get(pk=obj.pk).name == "Изменено"
    obj.delete()
    assert not Tourist.objects.filter(email="test@example.com").exists()


def test_filters_pagination_and_errors(client):
    response = client.get("/loans/?status=active&sort=date&page=2")
    assert response.status_code == 200
    assert response.context["page_obj"].number == 2
    assert all(x.status == "active" for x in response.context["records"])
    for url in [
        "/loans/?date=bad",
        "/loans/?equipment=-1",
        "/loans/?sort=invalid",
        "/equipment/available/?date=wrong",
    ]:
        assert client.get(url).status_code == 200
    for url in [
        "/loans/?page=banana",
        "/loans/?page=99999",
        "/statistics/",
        "/equipment/?q=палатка",
    ]:
        assert client.get(url).status_code == 200
    assert len(q.search_items("палатка")) == 2


def test_join_optimization(django_assert_num_queries):
    with django_assert_num_queries(1):
        for loan in q.joined_loans():
            assert loan.equipment.name and loan.tourist.name


def test_twenty_query_expressions():
    item = q.one_equipment(1)
    selections = [
        q.all_equipment(),
        q.usable_equipment(),
        q.light_equipment(),
        q.active_loans(),
        q.equipment_search("TG-"),
        q.search_items("Палатка"),
        q.equipment_by_price(),
        q.loans_by_person(),
        q.joined_loans(),
        q.loans_for_item(item),
        q.item_totals(),
        q.statuses(),
        q.available_items(date(2030, 6, 15)),
        q.by_tourist_name("Анна"),
        q.people_with_loans(),
        q.catalogue_fields(),
        q.latest_loans(),
    ]
    for selection in selections:
        list(selection)
    assert q.totals()["count"] == 8
    assert q.page_for(q.joined_loans(), 2).number == 2
