from loans.models import Loan


def project_info(request):
    return {
        "project_name": "TourGear",
        "active_loan_count": Loan.objects.active().count(),
    }
