from dataclasses import asdict, dataclass, field
from decimal import Decimal

from transactions.repositories import TransactionRepository


@dataclass
class ColumnHeader:
    """Represents a column header in the pivot table."""

    field_name: str
    value: str | int
    key: str | None = None
    children: list["ColumnHeader"] = field(default_factory=list)


@dataclass
class PivotData:
    """Complete pivot table data structure."""

    row_field: str
    column_fields: list[str]
    rows: list[str | int]
    columns: list[ColumnHeader]
    data: dict[str | int, dict[str, Decimal]]
    row_totals: dict[str | int, Decimal]
    column_totals: dict[str, Decimal]
    grand_total: Decimal

    def to_dict(self) -> dict:
        """Convert to JSON serializable dict"""
        return {
            "row_field": self.row_field,
            "column_fields": self.column_fields,
            "rows": list(self.rows),
            "columns": [asdict(col) for col in self.columns],
            "data": {
                str(row): {col: str(val) for col, val in cols.items()}
                for row, cols in self.data.items()
            },
            "row_totals": {str(k): str(v) for k, v in self.row_totals.items()},
            "column_totals": {k: str(v) for k, v in self.column_totals.items()},
            "grand_total": str(self.grand_total),
        }


class AggregationService:
    """Service for pivot table aggregation logic"""

    def __init__(self, repository: TransactionRepository):
        self.repository = repository

    def get_pivot_data(self, row_field: str, column_fields: list[str]) -> PivotData:
        """
        Generate pivot table data for the given row and column configuration

        Args:
            row_field: Field to use for rows (e.g., "transaction_type")
            column_fields: Fields to use for columns (e.g., ["year", "status"])

        Returns:
            PivotData with rows, columns, aggregated data, and totals
        """
        all_fields = [row_field] + column_fields
        aggregated = self.repository.get_aggregated(all_fields)

        row_values = aggregated.values_list(row_field, flat=True).distinct()
        column_value_sets = {
            f: aggregated.values_list(f, flat=True).distinct() for f in column_fields
        }

        columns = self._build_column_headers(column_fields, column_value_sets)

        data: dict[str | int, dict[str, Decimal]] = {row: {} for row in row_values}
        row_totals: dict[str | int, Decimal] = {row: Decimal("0") for row in row_values}
        column_totals: dict[str, Decimal] = {}
        grand_total = Decimal("0")

        for row in aggregated:
            row_key = row[row_field]
            col_key = self._make_column_key(row, column_fields)
            amount = row["amount__sum"] or Decimal("0")

            data[row_key][col_key] = amount
            row_totals[row_key] += amount
            column_totals[col_key] = column_totals.get(col_key, Decimal("0")) + amount
            grand_total += amount

        return PivotData(
            row_field=row_field,
            column_fields=column_fields,
            rows=row_values,
            columns=columns,
            data=data,
            row_totals=row_totals,
            column_totals=column_totals,
            grand_total=grand_total,
        )

    def _build_column_headers(
        self,
        column_fields: list[str],
        column_value_sets: dict[str, list],
        prefix: str = "",
    ) -> list[ColumnHeader]:
        """Build nested column header structure recursively."""
        if not column_fields:
            return []

        first_field = column_fields[0]
        remaining_fields = column_fields[1:]

        headers = []
        for value in column_value_sets[first_field]:
            key = f"{prefix}|{value}" if prefix else str(value)

            if remaining_fields:
                children = self._build_column_headers(
                    remaining_fields,
                    column_value_sets,
                    prefix=key,
                )
                header = ColumnHeader(
                    field_name=first_field, value=value, children=children
                )
            else:
                header = ColumnHeader(field_name=first_field, value=value, key=key)

            headers.append(header)

        return headers

    def _make_column_key(self, row: dict, column_fields: list[str]) -> str:
        """Create a unique key from column field values."""
        return "|".join(str(row[f]) for f in column_fields)
