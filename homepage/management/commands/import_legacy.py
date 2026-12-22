"""Однократный перенос SQLite ПР7 → ORM, без записи в исходную базу."""

import sqlite3
from pathlib import Path
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.conf import settings
from equipment.models import Equipment
from tourists.models import Tourist
from loans.models import Loan


class Command(BaseCommand):
    help = "Импорт данных из SQLite ПР7 в пустую базу ORM"

    def add_arguments(self, parser):
        parser.add_argument(
            "--source",
            type=Path,
            default=settings.BASE_DIR / "data/tourgear.sqlite",
        )

    def handle(self, *args, **options):
        source = options["source"].resolve()
        if source == Path(settings.DATABASES["default"]["NAME"]).resolve():
            raise CommandError("Исходная и целевая базы должны различаться")
        conn = sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            with transaction.atomic():
                if (
                    Equipment.objects.exists()
                    or Tourist.objects.exists()
                    or Loan.objects.exists()
                ):
                    raise CommandError("Целевая база уже заполнена")
                for row in conn.execute("SELECT * FROM equipment"):
                    Equipment.objects.create(**dict(row))
                for row in conn.execute("SELECT * FROM tourists"):
                    Tourist.objects.create(**dict(row))
                for row in conn.execute("SELECT * FROM loans"):
                    loan = Loan(**dict(row))
                    loan.full_clean()
                    loan.save()
        finally:
            conn.close()
        self.stdout.write(
            self.style.SUCCESS(
                f"Импортировано: {Equipment.objects.count()} экземпляров, "
                f"{Tourist.objects.count()} туриста, "
                f"{Loan.objects.count()} выдач"
            )
        )
