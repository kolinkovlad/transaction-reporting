from django.db import models


class TransactionType(models.TextChoices):
    INVOICE = "invoice", "Invoice"
    BILL = "bill", "Bill"
    DIRECT_EXPENSE = "direct_expense", "Direct Expense"


class Status(models.TextChoices):
    PAID = "paid", "Paid"
    UNPAID = "unpaid", "Unpaid"
    PARTIALLY_PAID = "partially_paid", "Partially Paid"


class Currency(models.TextChoices):
    USD = "USD", "US Dollar"
    EUR = "EUR", "Euro"
    GBP = "GBP", "British Pound"


class Transaction(models.Model):
    """
    Represents a financial transaction with type, status, amount, and year.
    Used for pivot table aggregation and reporting.
    """

    transaction_type = models.CharField(
        max_length=50,
        choices=TransactionType.choices,
        db_index=True,
    )
    transaction_number = models.CharField(
        max_length=50,
        unique=True,
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="Transaction amount (can be positive or negative)",
    )
    currency = models.CharField(
        max_length=3,
        choices=Currency.choices,
        default=Currency.USD,
    )
    status = models.CharField(
        max_length=50,
        choices=Status.choices,
        db_index=True,
    )
    year = models.PositiveIntegerField(
        db_index=True,
        help_text="Calendar year of the transaction",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.transaction_type} #{self.transaction_number}: {self.amount}"
