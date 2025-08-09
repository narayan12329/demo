from rest_framework import routers
from django.urls import path, include
from .views import StudentViewSet, FeeTypeViewSet, FeeStructureViewSet, InvoiceViewSet

router = routers.DefaultRouter()
router.register(r"students", StudentViewSet)
router.register(r"fee-types", FeeTypeViewSet)
router.register(r"fee-structures", FeeStructureViewSet)
router.register(r"invoices", InvoiceViewSet)

urlpatterns = [
    path("", include(router.urls)),
]