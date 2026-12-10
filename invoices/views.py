from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponse, Http404
from django.db.models import Q
from invoices.models import Invoice
from invoices.utils import generate_invoice_pdf
from core.models import WebsiteSetting


@login_required
def my_invoices_view(request):
    """
    Customer Route: /my-invoices
    Features: View Invoice, Download PDF, Print Invoice
    """
    invoices = Invoice.objects.filter(order__user=request.user).select_related('order').order_by('-created_at')
    return render(request, 'invoices/my_invoices.html', {'invoices': invoices, 'title': 'My Tax Invoices'})


@login_required
def customer_invoice_detail_view(request, invoice_number):
    """
    View individual invoice with Print & Download options.
    """
    if request.user.is_staff:
        invoice = get_object_or_404(Invoice, invoice_number=invoice_number)
    else:
        invoice = get_object_or_404(Invoice, invoice_number=invoice_number, order__user=request.user)

    site_settings = WebsiteSetting.get_settings()
    return render(request, 'invoices/invoice_detail.html', {
        'invoice': invoice,
        'site_settings': site_settings,
        'title': f"Tax Invoice #{invoice.invoice_number}"
    })


def download_invoice_pdf_view(request, invoice_number):
    """
    Generates and returns the official Tax Invoice PDF.
    """
    if request.user.is_staff:
        invoice = get_object_or_404(Invoice, invoice_number=invoice_number)
    elif request.user.is_authenticated:
        invoice = get_object_or_404(Invoice, invoice_number=invoice_number, order__user=request.user)
    else:
        raise Http404("Invoice not accessible.")

    pdf_bytes = generate_invoice_pdf(invoice)
    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Invoice_{invoice.invoice_number}.pdf"'
    return response


def print_invoice_view(request, invoice_number):
    """
    Returns dedicated print-optimized HTML layout for direct printing from browser.
    """
    if request.user.is_staff:
        invoice = get_object_or_404(Invoice, invoice_number=invoice_number)
    elif request.user.is_authenticated:
        invoice = get_object_or_404(Invoice, invoice_number=invoice_number, order__user=request.user)
    else:
        raise Http404("Invoice not accessible.")

    site_settings = WebsiteSetting.get_settings()
    return render(request, 'invoices/invoice_print.html', {
        'invoice': invoice,
        'site_settings': site_settings,
        'title': f"Print Invoice - {invoice.invoice_number}"
    })


@user_passes_test(lambda u: u.is_staff)
def admin_invoices_view(request):
    """
    Admin Route: /admin/invoices (or /admin-portal/invoices)
    Features: View All Invoices, Search Invoice, Download PDF, Print Invoice
    """
    query = request.GET.get('q', '').strip()
    invoices = Invoice.objects.all().select_related('order', 'order__user').order_by('-created_at')

    if query:
        invoices = invoices.filter(
            Q(invoice_number__icontains=query) |
            Q(customer_name__icontains=query) |
            Q(customer_email__icontains=query) |
            Q(customer_phone__icontains=query) |
            Q(order__order_number__icontains=query)
        )

    context = {
        'invoices': invoices,
        'query': query,
        'title': 'All Invoices (Admin Panel)'
    }
    return render(request, 'invoices/admin_invoices.html', context)
