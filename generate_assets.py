"""
Generates clean, aesthetic placeholder graphics for categories, products,
and website logos using PIL (Pillow) to ensure zero missing images.
"""

import os
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MEDIA_DIR = os.path.join(BASE_DIR, 'media')

os.makedirs(os.path.join(MEDIA_DIR, 'products'), exist_ok=True)
os.makedirs(os.path.join(MEDIA_DIR, 'categories'), exist_ok=True)
os.makedirs(os.path.join(MEDIA_DIR, 'settings'), exist_ok=True)


def draw_styled_image(filename, text, subtext, bg_color, accent_color, width=400, height=400):
    img = Image.new('RGB', (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)

    # Draw rounded card rectangle
    margin = 20
    draw.rounded_rectangle([margin, margin, width - margin, height - margin], radius=24, outline=accent_color, width=4)

    # Inner decorative circles
    draw.ellipse([width//2 - 60, height//2 - 90, width//2 + 60, height//2 + 30], fill=accent_color)

    # Text
    draw.text((width // 2, height // 2 + 60), text, fill=(255, 255, 255), anchor="mm")
    draw.text((width // 2, height // 2 + 95), subtext, fill=(220, 220, 220), anchor="mm")

    img.save(filename, 'PNG')
    print(f"Generated: {filename}")


# 1. Product Images
draw_styled_image(
    os.path.join(MEDIA_DIR, 'products', 'iphone16pro.png'),
    "iPhone 16 Pro", "Titanium Natural | A18 Pro", "#111827", "#3b82f6"
)

draw_styled_image(
    os.path.join(MEDIA_DIR, 'products', 's25ultra.png'),
    "Galaxy S25 Ultra", "200MP Quad Cam | Galaxy AI", "#0f172a", "#8b5cf6"
)

draw_styled_image(
    os.path.join(MEDIA_DIR, 'products', 'sonyxm5.png'),
    "Sony WH-1000XM5", "Active Noise Cancelling", "#18181b", "#f59e0b"
)

draw_styled_image(
    os.path.join(MEDIA_DIR, 'products', 'boat141.png'),
    "boAt Airdopes 141", "42H Playtime | ASAP Charge", "#1e1b4b", "#06b6d4"
)

draw_styled_image(
    os.path.join(MEDIA_DIR, 'products', 'dellxps.png'),
    "Dell XPS 15", "OLED 3.5K | Core i9 | RTX 4070", "#09090b", "#3b82f6"
)

draw_styled_image(
    os.path.join(MEDIA_DIR, 'products', 'sonytv.png'),
    "Sony Bravia 55' 4K", "Dolby Vision-Atmos | Google TV", "#1e293b", "#10b981"
)

draw_styled_image(
    os.path.join(MEDIA_DIR, 'products', 'nikepegasus.png'),
    "Nike Pegasus 41", "Air Zoom | ReactX Running", "#311010", "#ef4444"
)

draw_styled_image(
    os.path.join(MEDIA_DIR, 'products', 'onepluswatch.png'),
    "OnePlus Watch 2", "100-Hour Battery | Wear OS", "#172554", "#38bdf8"
)

# 2. Attach images to products in DB
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce_project.settings')
django.setup()
from store.models import Product

product_img_map = {
    'Apple iPhone 16 Pro': 'products/iphone16pro.png',
    'Samsung Galaxy S25 Ultra': 'products/s25ultra.png',
    'Sony WH-1000XM5': 'products/sonyxm5.png',
    'boAt Airdopes 141': 'products/boat141.png',
    'Dell XPS 15': 'products/dellxps.png',
    'Sony Bravia 55': 'products/sonytv.png',
    'Nike Air Zoom Pegasus': 'products/nikepegasus.png',
    'OnePlus Watch 2': 'products/onepluswatch.png',
}

for p in Product.objects.all():
    for name_key, img_path in product_img_map.items():
        if name_key in p.name:
            p.image = img_path
            p.save()
            print(f"Updated product image for: {p.name} -> {img_path}")

print("Assets generated and linked successfully!")
