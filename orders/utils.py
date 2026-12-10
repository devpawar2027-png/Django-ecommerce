import io
import base64
import qrcode
from django.conf import settings
from core.models import WebsiteSetting

def generate_upi_qr(amount, order_number):
    """
    Generates a real UPI dynamic QR code encoded as a Base64 data URL.
    Scannable with any Indian UPI app: Google Pay, PhonePe, Paytm, BHIM, etc.
    """
    site_settings = WebsiteSetting.get_settings()
    merchant_vpa = getattr(settings, 'UPI_MERCHANT_VPA', 'shopnex@upi')
    merchant_name = getattr(settings, 'UPI_MERCHANT_NAME', site_settings.website_name)

    # Standard NPCI UPI URI Scheme
    upi_url = (
        f"upi://pay?pa={merchant_vpa}"
        f"&pn={merchant_name.replace(' ', '+')}"
        f"&am={amount:.2f}"
        f"&cu=INR"
        f"&tr={order_number}"
        f"&tn=Order+{order_number}"
    )

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=3,
    )
    qr.add_data(upi_url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="#131921", back_color="white")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    b64_qr = base64.b64encode(buffer.getvalue()).decode('utf-8')

    return f"data:image/png;base64,{b64_qr}", upi_url
