import json
from decimal import Decimal

from django.conf import settings
from django.core.management.base import BaseCommand

from transactions.models import Transaction


class Command(BaseCommand):
    help = "Seed the database with sample transaction data"

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing transactions before seeding",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            deleted_count, _ = Transaction.objects.all().delete()
            self.stdout.write(
                self.style.WARNING(f"Deleted {deleted_count} existing transactions")
            )

        fixtures_path = settings.BASE_DIR / "fixtures" / "seed_data.json"

        with open(fixtures_path, "r") as f:
            transactions_data = json.load(f)

        created_count = 0
        skipped_count = 0

        for data in transactions_data:
            _, created = Transaction.objects.get_or_create(
                transaction_number=data["transaction_number"],
                defaults={
                    "transaction_type": data["transaction_type"],
                    "amount": Decimal(data["amount"]),
                    "status": data["status"],
                    "year": int(data["year"]),
                },
            )
            if created:
                created_count += 1
            else:
                skipped_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {created_count} transactions (skipped {skipped_count} existing)"
            )
        )
