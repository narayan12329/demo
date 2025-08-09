from django.contrib import admin
from .models import Student, FeeType, FeeStructure, Invoice, InvoiceLine, Payment


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("admission_number", "first_name", "last_name", "class_name", "section", "is_active")
    search_fields = ("admission_number", "first_name", "last_name")


@admin.register(FeeType)
class FeeTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "is_recurring")


@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = ("academic_year", "class_name", "section", "fee_type", "amount")
    list_filter = ("academic_year", "class_name", "fee_type")


class InvoiceLineInline(admin.TabularInline):
    model = InvoiceLine
    extra = 0


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ("id", "student", "academic_year", "due_date", "status", "total_amount")
    list_filter = ("academic_year", "status")
    inlines = [InvoiceLineInline, PaymentInline]