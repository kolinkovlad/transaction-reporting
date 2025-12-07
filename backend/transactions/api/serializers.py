from rest_framework import serializers

from transactions.models import Transaction


class TransactionSerializer(serializers.ModelSerializer):
    """Serializer for Transaction model"""

    class Meta:
        model = Transaction
        fields = [
            "id",
            "transaction_type",
            "transaction_number",
            "amount",
            "status",
            "year",
        ]
        read_only_fields = fields


class PivotRequestSerializer(serializers.Serializer):
    """Validates pivot table request parameters."""

    ALLOWED_FIELDS = {"transaction_type", "status", "year"}

    row_field = serializers.ChoiceField(choices=ALLOWED_FIELDS)
    column_fields = serializers.CharField(
        help_text="Comma-separated list of fields for columns"
    )

    def validate_column_fields(self, value: str) -> list[str]:
        fields = [f.strip() for f in value.split(",") if f.strip()]

        for field in fields:
            if field not in self.ALLOWED_FIELDS:
                raise serializers.ValidationError(
                    f"Invalid field: {field}. Allowed: {self.ALLOWED_FIELDS}"
                )

        return fields

    def validate(self, data: dict) -> dict:
        row_field = data["row_field"]
        column_fields = data["column_fields"]

        if row_field in column_fields:
            raise serializers.ValidationError("row_field cannot be in column_fields")

        return data
