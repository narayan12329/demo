from datetime import date
from django.db import transaction
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Student, FeeType, FeeStructure, Invoice, InvoiceLine, Payment
from .serializers import (
    StudentSerializer,
    FeeTypeSerializer,
    FeeStructureSerializer,
    InvoiceSerializer,
    PaymentSerializer,
)


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    filterset_fields = ["class_name", "section", "is_active"]
    search_fields = ["admission_number", "first_name", "last_name", "guardian_name", "guardian_phone"]


class FeeTypeViewSet(viewsets.ModelViewSet):
    queryset = FeeType.objects.all()
    serializer_class = FeeTypeSerializer


class FeeStructureViewSet(viewsets.ModelViewSet):
    queryset = FeeStructure.objects.all()
    serializer_class = FeeStructureSerializer
    filterset_fields = ["academic_year", "class_name", "section", "fee_type"]


class InvoiceViewSet(viewsets.ModelViewSet):
    queryset = Invoice.objects.all().order_by("-created_at")
    serializer_class = InvoiceSerializer
    filterset_fields = ["academic_year", "student", "status"]

    @action(detail=False, methods=["post"], url_path="generate")
    def generate_invoices(self, request):
        """
        Generate invoices for a set of students from fee structures.
        Expected payload:
        {
          "student_ids": [1, 2, ...],
          "academic_year": "2024-2025",
          "due_date": "2025-01-31"
        }
        """
        student_ids = request.data.get("student_ids", [])
        academic_year = request.data.get("academic_year")
        due_date_str = request.data.get("due_date")

        if not student_ids or not academic_year or not due_date_str:
            return Response({"detail": "student_ids, academic_year, due_date are required"}, status=400)

        try:
            due_date = date.fromisoformat(due_date_str)
        except ValueError:
            return Response({"detail": "Invalid due_date"}, status=400)

        created_invoices = []
        with transaction.atomic():
            for student in Student.objects.filter(id__in=student_ids):
                structures = FeeStructure.objects.filter(
                    academic_year=academic_year, class_name=student.class_name, section=student.section
                )
                if not structures.exists():
                    continue
                lines_data = [
                    {"fee_type": s.fee_type_id, "description": s.fee_type.name, "amount": s.amount}
                    for s in structures
                ]
                serializer = self.get_serializer(
                    data={
                        "student": student.id,
                        "academic_year": academic_year,
                        "due_date": due_date,
                        "discount_amount": 0,
                        "tax_amount": 0,
                        "lines": lines_data,
                    }
                )
                serializer.is_valid(raise_exception=True)
                invoice = serializer.save()
                created_invoices.append(invoice.id)

        return Response({"created_invoices": created_invoices}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="pay")
    def pay(self, request, pk=None):
        invoice = self.get_object()
        serializer = PaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payment = serializer.save(invoice=invoice)

        # Update invoice status
        inv_serializer = self.get_serializer(instance=invoice)
        inv_serializer._update_status(invoice)

        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)