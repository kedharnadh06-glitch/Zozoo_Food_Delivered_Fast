import io

from django.http import HttpResponse
from django.shortcuts import render

from .permissions import zozoo_admin_required
from .services import (
    get_order_status_breakdown,
    get_recent_orders,
    get_revenue_series,
    get_summary_stats,
    get_top_menu_items,
    get_top_restaurants,
)


@zozoo_admin_required
def dashboard_index(request):
    context = {
        "stats": get_summary_stats(),
        "revenue_series": get_revenue_series(),
        "status_breakdown": get_order_status_breakdown(),
        "top_restaurants": get_top_restaurants(),
        "top_menu_items": get_top_menu_items(),
        "recent_orders": get_recent_orders(),
    }
    return render(request, "admin_dashboard/index.html", context)


@zozoo_admin_required
def export_orders_pdf(request):
    """Generate a simple orders report PDF using reportlab."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = [Paragraph("ZOZOO — Orders Report", styles["Title"]), Spacer(1, 16)]

    orders = get_recent_orders(limit=100)
    data = [["Order #", "Customer", "Restaurant", "Status", "Total (₹)"]]
    for o in orders:
        data.append([o.order_number, o.user.username, o.restaurant.name, o.get_status_display(), str(o.total)])

    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FF6B35")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
    ]))
    elements.append(table)
    doc.build(elements)

    buffer.seek(0)
    response = HttpResponse(buffer, content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="zozoo_orders_report.pdf"'
    return response


@zozoo_admin_required
def export_orders_excel(request):
    """Generate an orders report as an .xlsx workbook using openpyxl."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill

    wb = Workbook()
    ws = wb.active
    ws.title = "Orders"

    headers = ["Order #", "Customer", "Restaurant", "Status", "Payment Method", "Total (₹)", "Placed At"]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(start_color="FF6B35", end_color="FF6B35", fill_type="solid")

    for o in get_recent_orders(limit=500):
        ws.append([
            o.order_number, o.user.username, o.restaurant.name, o.get_status_display(),
            o.get_payment_method_display(), float(o.total), o.placed_at.strftime("%Y-%m-%d %H:%M"),
        ])

    for column_cells in ws.columns:
        length = max(len(str(cell.value)) for cell in column_cells)
        ws.column_dimensions[column_cells[0].column_letter].width = length + 4

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = 'attachment; filename="zozoo_orders_report.xlsx"'
    return response
