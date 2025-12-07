from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from transactions.api.serializers import PivotRequestSerializer, TransactionSerializer
from transactions.repositories import TransactionRepository
from transactions.services.aggregation import AggregationService


class TransactionListView(APIView):
    """
    GET /api/transactions/
    Returns list of all transactions with optional filtering.
    """

    def get(self, request: Request) -> Response:
        repository = TransactionRepository()

        transaction_type = request.query_params.get("transaction_type")
        status_filter = request.query_params.get("status")
        year = request.query_params.get("year")
        year_int = int(year) if year else None

        transactions = repository.get_filtered(
            transaction_type=transaction_type,
            status=status_filter,
            year=year_int,
        )

        serializer = TransactionSerializer(transactions, many=True)
        return Response(serializer.data)


class PivotView(APIView):
    """
    GET /api/transactions/pivot/
    Returns aggregated pivot table data.

    Query params:
        row_field: Field to group by for rows
        column_fields: Comma-separated fields to group by for columns
    """

    def get(self, request: Request) -> Response:
        serializer = PivotRequestSerializer(data=request.query_params)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        row_field = serializer.validated_data["row_field"]
        column_fields = serializer.validated_data["column_fields"]

        service = AggregationService(TransactionRepository())
        pivot_data = service.get_pivot_data(row_field, column_fields)

        return Response(pivot_data.to_dict())
