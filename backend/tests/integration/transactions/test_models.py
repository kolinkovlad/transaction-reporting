from decimal import Decimal

import pytest
from django.db import IntegrityError

from transactions.models import Status, Transaction, TransactionType


@pytest.mark.django_db
class TestTransaction:
    def test_create_transaction(self) -> None:
        transaction = Transaction.objects.create(
            transaction_type=TransactionType.INVOICE,
            transaction_number="TEST-001",
            amount=Decimal("100.50"),
            status=Status.PAID,
            year=2024,
        )

        assert transaction.id is not None
        assert transaction.transaction_type == "invoice"
        assert transaction.amount == Decimal("100.50")
        assert transaction.status == "paid"
        assert transaction.year == 2024

    def test_transaction_number_unique(self) -> None:
        Transaction.objects.create(
            transaction_type=TransactionType.BILL,
            transaction_number="UNIQUE-001",
            amount=Decimal("50"),
            status=Status.UNPAID,
            year=2023,
        )

        with pytest.raises(IntegrityError):
            Transaction.objects.create(
                transaction_type=TransactionType.BILL,
                transaction_number="UNIQUE-001",
                amount=Decimal("75"),
                status=Status.PAID,
                year=2024,
            )

    def test_negative_amount(self) -> None:
        transaction = Transaction.objects.create(
            transaction_type=TransactionType.BILL,
            transaction_number="NEG-001",
            amount=Decimal("-220.00"),
            status=Status.PAID,
            year=2023,
        )

        assert transaction.amount == Decimal("-220.00")

    def test_str_representation(self) -> None:
        transaction = Transaction.objects.create(
            transaction_type=TransactionType.DIRECT_EXPENSE,
            transaction_number="STR-001",
            amount=Decimal("150"),
            status=Status.PARTIALLY_PAID,
            year=2025,
        )

        assert "direct_expense" in str(transaction)
        assert "STR-001" in str(transaction)
        assert "150" in str(transaction)
