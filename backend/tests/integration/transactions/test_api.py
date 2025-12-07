from decimal import Decimal

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from transactions.models import Status as TxStatus
from transactions.models import Transaction, TransactionType


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.fixture(autouse=True)
def sample_transactions(db: None) -> list[Transaction]:
    transactions = [
        Transaction(
            transaction_type=TransactionType.BILL,
            transaction_number="1",
            amount=Decimal("100"),
            status=TxStatus.PAID,
            year=2023,
        ),
        Transaction(
            transaction_type=TransactionType.INVOICE,
            transaction_number="2",
            amount=Decimal("200"),
            status=TxStatus.UNPAID,
            year=2024,
        ),
    ]
    Transaction.objects.bulk_create(transactions)
    return transactions


@pytest.mark.django_db
class TestTransactionListView:
    def test_list_all_transactions(self, api_client: APIClient) -> None:
        response = api_client.get("/api/transactions/")

        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 2

    def test_list_transactions_filter_by_type(self, api_client: APIClient) -> None:
        response = api_client.get("/api/transactions/?transaction_type=bill")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1
        assert data[0]["transaction_type"] == "bill"

    def test_list_transactions_filter_by_year(self, api_client: APIClient) -> None:
        response = api_client.get("/api/transactions/?year=2024")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1
        assert data[0]["year"] == 2024

    def test_transaction_excludes_currency(self, api_client: APIClient) -> None:
        response = api_client.get("/api/transactions/")

        data = response.json()[0]
        assert "currency" not in data


@pytest.mark.django_db
class TestPivotView:
    def test_pivot_success(self, api_client: APIClient) -> None:
        response = api_client.get(
            "/api/transactions/pivot/?row_field=transaction_type&column_fields=year"
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["row_field"] == "transaction_type"
        assert data["column_fields"] == ["year"]
        assert "rows" in data
        assert "columns" in data
        assert "data" in data
        assert "grand_total" in data

    def test_pivot_missing_row_field(self, api_client: APIClient) -> None:
        response = api_client.get("/api/transactions/pivot/?column_fields=year")

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_pivot_missing_column_fields(self, api_client: APIClient) -> None:
        response = api_client.get("/api/transactions/pivot/?row_field=transaction_type")

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_pivot_invalid_row_field(self, api_client: APIClient) -> None:
        response = api_client.get(
            "/api/transactions/pivot/?row_field=invalid&column_fields=year"
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_pivot_row_field_in_column_fields(self, api_client: APIClient) -> None:
        response = api_client.get(
            "/api/transactions/pivot/?row_field=year&column_fields=year,status"
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_pivot_multiple_column_fields(self, api_client: APIClient) -> None:
        response = api_client.get(
            "/api/transactions/pivot/?row_field=transaction_type&column_fields=year,status"
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["column_fields"] == ["year", "status"]
