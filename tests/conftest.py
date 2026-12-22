import pytest
from storage import load_json


@pytest.fixture(autouse=True)
def domain_data(request):
    if request.node.get_closest_marker("django_db"):
        from equipment.models import Equipment
        from tourists.models import Tourist
        from loans.models import Loan

        for row in load_json("equipment"):
            Equipment.objects.create(**row)
        for row in load_json("tourists"):
            Tourist.objects.create(**row)
        for row in load_json("loans"):
            Loan.objects.create(**row)
