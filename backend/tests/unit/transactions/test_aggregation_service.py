from decimal import Decimal
from unittest.mock import Mock

from transactions.services.aggregation import (
    AggregationService,
    ColumnHeader,
    PivotData,
)


class MockQuerySet(list):
    """A list that also supports QuerySet-like methods for mocking"""

    def values_list(self, field: str, flat: bool = False) -> Mock:
        mock = Mock()
        if field == "transaction_type":
            mock.distinct.return_value = ["bill", "invoice"]
        elif field == "year":
            mock.distinct.return_value = [2023]
        return mock


class TestAggregationService:
    def test_get_pivot_data_returns_pivot_data(self) -> None:
        mock_repo = Mock()

        mock_aggregated = MockQuerySet(
            [
                {
                    "transaction_type": "bill",
                    "year": 2023,
                    "amount__sum": Decimal("100"),
                },
                {
                    "transaction_type": "invoice",
                    "year": 2023,
                    "amount__sum": Decimal("200"),
                },
            ]
        )
        mock_repo.get_aggregated.return_value = mock_aggregated

        service = AggregationService(mock_repo)

        result = service.get_pivot_data(
            row_field="transaction_type",
            column_fields=["year"],
        )

        assert isinstance(result, PivotData)
        assert result.row_field == "transaction_type"
        assert result.column_fields == ["year"]

    def test_build_column_headers_single_field(self) -> None:
        mock_repo = Mock()
        service = AggregationService(mock_repo)

        column_value_sets: dict[str, list] = {"year": [2023, 2024]}

        result = service._build_column_headers(["year"], column_value_sets)

        assert len(result) == 2
        assert result[0].field_name == "year"
        assert result[0].value == 2023
        assert result[0].key == "2023"
        assert result[1].value == 2024

    def test_build_column_headers_nested(self) -> None:
        mock_repo = Mock()
        service = AggregationService(mock_repo)

        column_value_sets: dict[str, list] = {
            "year": [2023, 2024],
            "status": ["paid", "unpaid"],
        }

        result = service._build_column_headers(["year", "status"], column_value_sets)

        assert len(result) == 2  # 2023, 2024
        assert result[0].value == 2023
        assert len(result[0].children) == 2  # paid, unpaid
        assert result[0].children[0].key == "2023|paid"
        assert result[0].children[1].key == "2023|unpaid"

    def test_build_column_headers_empty(self) -> None:
        mock_repo = Mock()
        service = AggregationService(mock_repo)

        result = service._build_column_headers([], {})

        assert result == []

    def test_make_column_key_single_field(self) -> None:
        mock_repo = Mock()
        service = AggregationService(mock_repo)

        row = {"year": 2023}
        result = service._make_column_key(row, ["year"])

        assert result == "2023"

    def test_make_column_key_multiple_fields(self) -> None:
        mock_repo = Mock()
        service = AggregationService(mock_repo)

        row = {"year": 2023, "status": "paid"}
        result = service._make_column_key(row, ["year", "status"])

        assert result == "2023|paid"

    def test_pivot_data_to_dict(self) -> None:
        pivot_data = PivotData(
            row_field="transaction_type",
            column_fields=["year"],
            rows=["bill", "invoice"],
            columns=[
                ColumnHeader(field_name="year", value=2023, key="2023"),
            ],
            data={
                "bill": {"2023": Decimal("100")},
                "invoice": {"2023": Decimal("200")},
            },
            row_totals={"bill": Decimal("100"), "invoice": Decimal("200")},
            column_totals={"2023": Decimal("300")},
            grand_total=Decimal("300"),
        )

        result = pivot_data.to_dict()

        assert result["row_field"] == "transaction_type"
        assert result["grand_total"] == "300"
        assert result["data"]["bill"]["2023"] == "100"
        assert isinstance(result["columns"], list)
