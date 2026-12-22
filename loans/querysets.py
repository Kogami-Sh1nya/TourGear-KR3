from django.db import models


class LoanQuerySet(models.QuerySet):
    def active(self):
        return self.filter(status="active")

    def for_date(self, day):
        return self.filter(loan_date=day)

    def with_related(self):
        return self.select_related("equipment", "tourist")
