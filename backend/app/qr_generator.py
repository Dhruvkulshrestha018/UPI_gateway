import qrcode
from io import BytesIO
import base64
from PIL import Image

def generate_upi_qr_code(upi_id: str, merchant_name: str, amount: float, order_id: str) -> str:
    """
    Generate UPI payment link and QR code
    Returns: Base64 encoded PNG image
    """
    # Format amount to 2 decimal places
    formatted_amount = f"{amount:.2f}"
    
    # Create UPI payment link
    upi_link = f"upi://pay?pa={upi_id}&pn={merchant_name}&am={formatted_amount}&tn={order_id}&cu=INR"
    
    # Generate QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(upi_link)
    qr.make(fit=True)
    
    # Create image
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64
    buffered = BytesIO()
    img.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    
    return f"data:image/png;base64,{img_str}", upi_link