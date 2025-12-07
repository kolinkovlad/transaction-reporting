from django.db.models import QuerySet, Sum

from transactions.models import Transaction


class TransactionRepository:
    """Repository for transaction database operations."""

    def get_all(self) -> QuerySet[Transaction]:
        """Return all transactions."""
        return Transaction.objects.all()

    def get_filtered(
        self,
        transaction_type: str | None = None,
        status: str | None = None,
        year: int | None = None,
    ) -> QuerySet[Transaction]:
        """Return transactions filtered by optional criteria."""
        qs = Transaction.objects.all()

        if transaction_type:
            qs = qs.filter(transaction_type=transaction_type)
        if status:
            qs = qs.filter(status=status)
        if year:
            qs = qs.filter(year=year)

        return qs

    def get_aggregated(
        self,
        group_fields: list[str],
        transaction_type: str | None = None,
        status: str | None = None,
        year: int | None = None,
    ) -> QuerySet:
        """
        Return transactions grouped by specified fields with summed amounts.

        Args:
            group_fields: List of field names to group by
            transaction_type: Optional filter
            status: Optional filter
            year: Optional filter

        Returns:
            QuerySet with grouped results containing group fields and amount__sum
        """
        qs = self.get_filtered(transaction_type, status, year)
        return qs.values(*group_fields).annotate(Sum("amount")).order_by(*group_fields)

    def get_distinct_values(self, field: str) -> list:
        """Return distinct values for a given field."""
        return list(
            Transaction.objects.values_list(field, flat=True).distinct().order_by(field)
        )
