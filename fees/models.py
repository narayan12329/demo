from djongo import models
from django.utils import timezone


class Student(models.Model):
    # Basic student info
    admission_number = models.CharField(max_length=32, unique=True)
    first_name = models.CharField(max_length=64)
    last_name = models.CharField(max_length=64)
    class_name = models.CharField(max_length=64)
    section = models.CharField(max_length=16, blank=True)
    guardian_name = models.CharField(max_length=128, blank=True)
    guardian_phone = models.CharField(max_length=32, blank=True)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self) -> str:
        return f"{self.admission_number} - {self.first_name} {self.last_name}"


class FeeType(models.Model):
    # e.g. Tuition, Transport, Lab, Library
    name = models.CharField(max_length=64, unique=True)
    description = models.TextField(blank=True)
    is_recurring = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.name


class FeeStructure(models.Model):
    # Defines amount per class/section for a fee type in an academic year
    academic_year = models.CharField(max_length=16)  # e.g. 2024-2025
    class_name = models.CharField(max_length=64)
    section = models.CharField(max_length=16, blank=True)
    fee_type = models.ForeignKey(FeeType, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        unique_together = ("academic_year", "class_name", "section", "fee_type")

    def __str__(self) -> str:
        return f"{self.academic_year} {self.class_name}-{self.section or '-'} {self.fee_type.name}: {self.amount}"


class Invoice(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    academic_year = models.CharField(max_length=16)
    due_date = models.DateField()

    # Totals
    subtotal_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    status = models.CharField(
        max_length=16, choices=[("DUE", "DUE"), ("PARTIAL", "PARTIAL"), ("PAID", "PAID")], default="DUE"
    )

    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self) -> str:
        return f"INV-{self.id} {self.student} {self.academic_year} {self.status} {self.total_amount}"


class InvoiceLine(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="lines")
    fee_type = models.ForeignKey(FeeType, on_delete=models.PROTECT)
    description = models.CharField(max_length=128, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self) -> str:
        return f"{self.fee_type.name}: {self.amount}"


class Payment(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="payments")
    paid_on = models.DateField(default=timezone.now)
    method = models.CharField(
        max_length=16,
        choices=[("CASH", "CASH"), ("CARD", "CARD"), ("BANK", "BANK"), ("UPI", "UPI")],
        default="CASH",
    )
    reference = models.CharField(max_length=128, blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self) -> str:
        return f"PMT-{self.id} {self.amount} on {self.paid_on}"