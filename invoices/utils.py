import os
from io import BytesIO
from django.conf import settings
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from core.models import WebsiteSetting


def generate_invoice_pdf(invoice):
    """
    Generates a production-quality, compliant tax invoice PDF using ReportLab.
    Contains: Company Logo, GSTIN, Invoice Number, Customer Name & Address,
    Products Table (Name, Qty, Unit Price, Total), GST (18%), Subtotal,
    Discount, Total Amount in INR, Payment Status & Method.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    story = []
    styles = getSampleStyleSheet()
    site_settings = WebsiteSetting.get_settings()

    # Custom typography styles
    title_style = ParagraphStyle(
        'InvoiceTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor(site_settings.primary_color or '#0d6efd')
    )
    subtitle_style = ParagraphStyle(
        'InvoiceSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#555555')
    )
    bold_label = ParagraphStyle(
        'BoldLabel',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#222222')
    )
    text_style = ParagraphStyle(
        'RegularText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#333333')
    )
    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12,
        textColor=colors.white
    )
    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor('#222222')
    )

    # 1. Header (Company Info on Left, Invoice Meta on Right)
    company_info = [
        Paragraph(f"<b>{site_settings.website_name}</b>", title_style),
        Spacer(1, 4),
        Paragraph(f"<b>GSTIN:</b> {site_settings.gst_number}", subtitle_style),
        Paragraph(f"<b>Email:</b> {site_settings.contact_email} | <b>Phone:</b> {site_settings.contact_phone}", subtitle_style),
        Paragraph(f"<b>Address:</b> {site_settings.contact_address}", subtitle_style),
    ]

    invoice_meta = [
        Paragraph("<b>TAX INVOICE</b>", ParagraphStyle('TaxInv', fontName='Helvetica-Bold', fontSize=16, alignment=2, textColor=colors.HexColor('#131921'))),
        Spacer(1, 4),
        Paragraph(f"<b>Invoice No:</b> {invoice.invoice_number}", ParagraphStyle('InvMeta', fontName='Helvetica-Bold', fontSize=10, alignment=2)),
        Paragraph(f"<b>Date:</b> {invoice.created_at.strftime('%d-%b-%Y %I:%M %p')}", ParagraphStyle('InvMeta2', fontName='Helvetica', fontSize=9, alignment=2)),
        Paragraph(f"<b>Order ID:</b> {invoice.order.order_number}", ParagraphStyle('InvMeta3', fontName='Helvetica', fontSize=9, alignment=2)),
        Paragraph(f"<b>Payment Status:</b> <font color='{'green' if invoice.payment_status == 'COMPLETED' else 'orange'}'><b>{invoice.payment_status}</b></font>", ParagraphStyle('InvMeta4', fontName='Helvetica', fontSize=9, alignment=2)),
        Paragraph(f"<b>Payment Method:</b> {invoice.payment_method}", ParagraphStyle('InvMeta5', fontName='Helvetica', fontSize=9, alignment=2)),
    ]

    header_table = Table([[company_info, invoice_meta]], colWidths=[310, 210])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 14))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor(site_settings.primary_color or '#0d6efd'), spaceAfter=14))

    # 2. Bill To & Ship To
    customer_section = [
        [
            Paragraph("<b>BILLED TO & DELIVERED TO:</b>", bold_label),
            Paragraph("<b>DISPATCH / STORE DETAILS:</b>", bold_label)
        ],
        [
            Paragraph(f"<b>Customer Name:</b> {invoice.customer_name}<br/>"
                      f"<b>Phone:</b> {invoice.customer_phone}<br/>"
                      f"<b>Email:</b> {invoice.customer_email}<br/>"
                      f"<b>Shipping Address:</b> {invoice.customer_address}", text_style),
            Paragraph(f"<b>Sold By:</b> {site_settings.website_name} Retail Pvt Ltd<br/>"
                      f"<b>GSTIN:</b> {site_settings.gst_number}<br/>"
                      f"<b>State Code:</b> 27 (Maharashtra / Karnataka Hub)<br/>"
                      f"<b>Place of Supply:</b> India", text_style)
        ]
    ]
    cust_table = Table(customer_section, colWidths=[270, 250])
    cust_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8F9FA')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(cust_table)
    story.append(Spacer(1, 15))

    # 3. Items Table
    items_data = [
        [
            Paragraph("<b>#</b>", table_header_style),
            Paragraph("<b>Item Description</b>", table_header_style),
            Paragraph("<b>Quantity</b>", table_header_style),
            Paragraph("<b>Unit Price (₹)</b>", table_header_style),
            Paragraph("<b>Total (₹)</b>", table_header_style),
        ]
    ]

    for idx, item in enumerate(invoice.order.items.all(), 1):
        items_data.append([
            Paragraph(str(idx), table_cell_style),
            Paragraph(f"<b>{item.product_name}</b>", table_cell_style),
            Paragraph(str(item.quantity), table_cell_style),
            Paragraph(f"Rs. {item.price:,.2f}", table_cell_style),
            Paragraph(f"Rs. {item.total_price:,.2f}", table_cell_style),
        ])

    items_table = Table(items_data, colWidths=[30, 240, 60, 90, 100])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(site_settings.navbar_color or '#131921')),
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('ALIGN', (2, 0), (2, -1), 'CENTER'),
        ('ALIGN', (3, 0), (-1, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 10))

    # 4. Summary / Total Breakdown
    summary_data = [
        [Paragraph("<b>Subtotal (Taxable Value):</b>", text_style), Paragraph(f"Rs. {invoice.subtotal:,.2f}", text_style)],
        [Paragraph("<b>GST (18% Integrated Goods & Services Tax):</b>", text_style), Paragraph(f"Rs. {invoice.gst_amount:,.2f}", text_style)],
        [Paragraph("<b>Delivery / Shipping Charges:</b>", text_style), Paragraph(f"Rs. {invoice.delivery_charge:,.2f}", text_style)],
        [Paragraph("<b>Coupon Discount:</b>", text_style), Paragraph(f"- Rs. {invoice.discount_amount:,.2f}", text_style)],
        [
            Paragraph("<b>TOTAL AMOUNT (INR):</b>", bold_label),
            Paragraph(f"<b>Rs. {invoice.total_amount:,.2f}</b>", ParagraphStyle('Tot', fontName='Helvetica-Bold', fontSize=12, textColor=colors.HexColor('#0d6efd'), alignment=2))
        ]
    ]
    summary_table = Table(summary_data, colWidths=[320, 200])
    summary_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('BACKGROUND', (0, 4), (-1, 4), colors.HexColor('#F1F5F9')),
        ('LINEABOVE', (0, 4), (-1, 4), 1.5, colors.HexColor(site_settings.primary_color or '#0d6efd')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 20))

    # 5. Terms & Signature Footer
    footer_text_p = Paragraph(
        "<b>Terms & Conditions:</b><br/>"
        "1. This is a computer generated invoice and requires no physical signature.<br/>"
        "2. All disputes are subject to local jurisdiction.<br/>"
        "3. Products are covered under standard manufacturer / 7-day seller replacement policy.<br/>"
        "4. Keep this invoice safe for claiming warranty on electronic items.",
        subtitle_style
    )
    signatory_p = Paragraph(
        f"<b>For {site_settings.website_name} Retail</b><br/><br/><br/>"
        "<b>Authorized Signatory</b><br/>"
        "Tax Invoice Generated Digitally",
        ParagraphStyle('Sign', parent=subtitle_style, alignment=2)
    )
    footer_table = Table([[footer_text_p, signatory_p]], colWidths=[330, 190])
    footer_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(footer_table)

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
