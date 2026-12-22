from django.core.management.base import BaseCommand
from django.db import connection
from django.test.utils import CaptureQueriesContext
from loans.models import Loan


class Command(BaseCommand):
    help = "Сравнить фактическое количество SQL при доступе к связям"

    def handle(self, *args, **options):
        results = []
        for qs in (Loan.objects.all(), Loan.objects.with_related()):
            with CaptureQueriesContext(connection) as captured:
                for loan in qs:
                    str(loan.equipment)
                    str(loan.tourist)
            results.append(len(captured))
        self.stdout.write(f"Без select_related: {results[0]} запросов")
        self.stdout.write(f"С select_related: {results[1]} запросов")
