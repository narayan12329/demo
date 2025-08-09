from rest_framework import serializers
from .models import Student, FeeType, FeeStructure, Invoice, InvoiceLine, Payment


class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = "__all__"


class FeeTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeeType
        fields = "__all__"


class FeeStructureSerializer(serializers.ModelSerializer):
    fee_type_detail = FeeTypeSerializer(source="fee_type", read_only=True)

    class Meta:
        model = FeeStructure
        fields = [
            "id",
            "academic_year",
            "class_name",
            "section",
            "fee_type",
            "fee_type_detail",
            "amount",
        ]


class InvoiceLineSerializer(serializers.ModelSerializer):
    fee_type_detail = FeeTypeSerializer(source="fee_type", read_only=True)

    class Meta:
        model = InvoiceLine
        fields = ["id", "fee_type", "fee_type_detail", "description", "amount"]


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ["id", "paid_on", "method", "reference", "amount"]


class InvoiceSerializer(serializers.ModelSerializer):
    lines = InvoiceLineSerializer(many=True)
    payments = PaymentSerializer(many=True, read_only=True)

    class Meta:
        model = Invoice
        fields = [
            "id",
            "student",
            "academic_year",
            "due_date",
            "subtotal_amount",
            "discount_amount",
            "tax_amount",
            "total_amount",
            "status",
            "created_at",
            "lines",
            "payments",
        ]
        read_only_fields = ["subtotal_amount", "total_amount", "status", "created_at"]

    def validate(self, attrs):
        # compute totals from lines
        lines_data = self.initial_data.get("lines", [])
        subtotal = sum([float(l.get("amount", 0)) for l in lines_data])
        discount = float(attrs.get("discount_amount", 0))
        tax = float(attrs.get("tax_amount", 0))
        attrs["subtotal_amount"] = subtotal
        attrs["total_amount"] = round(subtotal - discount + tax, 2)
        return attrs

    def create(self, validated_data):
        lines_data = validated_data.pop("lines", [])
        invoice = Invoice.objects.create(**validated_data)
        for line in lines_data:
            InvoiceLine.objects.create(invoice=invoice, **line)
        self._update_status(invoice)
        return invoice

    def update(self, instance, validated_data):
        lines_data = validated_data.pop("lines", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if lines_data is not None:
            instance.lines.all().delete()
            for line in lines_data:
                InvoiceLine.objects.create(invoice=instance, **line)
        self._update_status(instance)
        return instance

    def _update_status(self, invoice: Invoice):
        paid = sum([p.amount for p in invoice.payments.all()])
        if paid <= 0:
            invoice.status = "DUE"
        elif paid < invoice.total_amount:
            invoice.status = "PARTIAL"
        else:
            invoice.status = "PAID"
        invoice.save(update_fields=["status"])