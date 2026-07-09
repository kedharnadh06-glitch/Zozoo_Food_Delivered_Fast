from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.dashboard_index, name="index"),
    path("export/pdf/", views.export_orders_pdf, name="export-pdf"),
    path("export/excel/", views.export_orders_excel, name="export-excel"),
]
