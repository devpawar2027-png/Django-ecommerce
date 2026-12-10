"""
Database population script for ShopNex India E-Commerce.
Populates admin user, customer user, categories, subcategories,
brands, products with Indian Rupee (₹) pricing, coupons, reviews,
sample orders, tax invoices, and tech buying guide blogs.
"""

import os
import django
from decimal import Decimal
from django.utils import timezone
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from core.models import WebsiteSetting, Blog
from store.models import Category, Subcategory, Brand, Product, Review, Coupon
from orders.models import Order, OrderItem, Payment, Return
from invoices.models import Invoice

User = get_user_model()


def populate():
    print("Populating database with production-ready sample data...")

    # 1. Admin & Demo Customer Users
    admin_user, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@shopnex.in',
            'first_name': 'ShopNex',
            'last_name': 'Administrator',
            'phone': '9876543210',
            'is_staff': True,
            'is_superuser': True,
            'city': 'Bengaluru',
            'state': 'Karnataka',
            'pincode': '560001',
            'address': 'Plot 42, Tech Park Phase 2, Whitefield'
        }
    )
    if created:
        admin_user.set_password('admin123')
        admin_user.save()
        print("Created Superuser: admin / admin123")
    else:
        admin_user.set_password('admin123')
        admin_user.save()

    customer_user, created = User.objects.get_or_create(
        username='rahul',
        defaults={
            'email': 'rahul.sharma@example.com',
            'first_name': 'Rahul',
            'last_name': 'Sharma',
            'phone': '9812345678',
            'city': 'Mumbai',
            'state': 'Maharashtra',
            'pincode': '400001',
            'address': 'Flat 402, Sea View Towers, Bandra West'
        }
    )
    if created:
        customer_user.set_password('customer123')
        customer_user.save()
        print("Created Customer: rahul / customer123")

    # 2. Website Settings
    setting = WebsiteSetting.get_settings()
    setting.website_name = "ShopNex India"
    setting.tagline = "India's Ultimate Online Shopping Destination"
    setting.primary_color = "#0d6efd"
    setting.secondary_color = "#ff9900"
    setting.navbar_color = "#131921"
    setting.footer_color = "#232f3e"
    setting.gst_number = "27AAACS1234F1Z9"
    setting.contact_email = "support@shopnex.in"
    setting.contact_phone = "+91 (080) 4123-5678"
    setting.contact_address = "42 Silicon Avenue, Outer Ring Road, Bengaluru, Karnataka, India - 560103"
    setting.footer_text = "© 2026 ShopNex India Private Limited. All Rights Reserved. Built with Django & MySQL."
    setting.banner_text = "🔥 Mega Great Indian Sale Live! Flat 50% Off On Electronics + Extra 10% Instant Bank Discount! Code: FESTIVE10"
    setting.save()
    print("Configured Website Settings.")

    # 3. Categories & Subcategories
    categories_data = [
        {
            'name': 'Mobiles & Tablets',
            'subs': ['Smartphones', 'Tablets', 'Power Banks', 'Cases & Covers']
        },
        {
            'name': 'Electronics & Laptops',
            'subs': ['Gaming Laptops', 'Smart Televisions', 'Computer Monitors', 'Cameras']
        },
        {
            'name': 'Men Fashion',
            'subs': ['Casual Shirts', 'Jeans & Trousers', 'Sneakers', 'Analog Watches']
        },
        {
            'name': 'Women Fashion',
            'subs': ['Designer Sarees', 'Kurtas & Suits', 'Handbags', 'Footwear']
        },
        {
            'name': 'Home & Kitchen',
            'subs': ['Mixer Grinders', 'Air Fryers', 'Bedding & Pillows', 'Cookware']
        },
        {
            'name': 'Audio & Headphones',
            'subs': ['Wireless Earbuds', 'Noise Cancelling Headphones', 'Soundbars', 'Bluetooth Speakers']
        },
    ]

    cat_map = {}
    sub_map = {}
    for c_info in categories_data:
        cat, _ = Category.objects.get_or_create(name=c_info['name'])
        cat_map[c_info['name']] = cat
        for sub_name in c_info['subs']:
            sub, _ = Subcategory.objects.get_or_create(category=cat, name=sub_name)
            sub_map[sub_name] = sub

    print("Created Categories and Subcategories.")

    # 4. Brands
    brands_data = ['Apple', 'Samsung', 'Sony', 'OnePlus', 'Nike', 'boAt', 'Dell', 'Asus']
    brand_map = {}
    for b_name in brands_data:
        brand, _ = Brand.objects.get_or_create(name=b_name)
        brand_map[b_name] = brand

    print("Created Brands.")

    # 5. Products (in ₹ Indian Rupees)
    products_data = [
        {
            'name': 'Apple iPhone 16 Pro (128 GB, Titanium Natural)',
            'category': 'Mobiles & Tablets',
            'subcategory': 'Smartphones',
            'brand': 'Apple',
            'price': Decimal('119900.00'),
            'discount_price': Decimal('109990.00'),
            'stock_quantity': 25,
            'low_stock_threshold': 5,
            'is_featured': True,
            'is_deal_of_the_day': True,
            'short_description': 'Featuring Grade 5 titanium design, A18 Pro Bionic chip, 48MP Fusion camera system, and Camera Control.',
            'description': 'The iPhone 16 Pro introduces aerospace-grade titanium, stunning Super Retina XDR display with ProMotion 120Hz, all-day battery life, and next-generation photographic styles. Supports 4K 120 fps Dolby Vision recording with studio-quality mics.',
        },
        {
            'name': 'Samsung Galaxy S25 Ultra 5G (Titanium Gray, 256 GB)',
            'category': 'Mobiles & Tablets',
            'subcategory': 'Smartphones',
            'brand': 'Samsung',
            'price': Decimal('129999.00'),
            'discount_price': Decimal('114999.00'),
            'stock_quantity': 18,
            'low_stock_threshold': 4,
            'is_featured': True,
            'is_deal_of_the_day': True,
            'short_description': 'Snapdragon 8 Elite Processor, 200MP Quad Telephoto Camera, Built-in S-Pen, and Galaxy AI.',
            'description': 'Galaxy S25 Ultra offers revolutionary Galaxy AI features including Live Translate, Circle to Search, and Generative Photo Edit. 6.8-inch Dynamic AMOLED 2X flat display with Corning Gorilla Armor anti-reflective glass.',
        },
        {
            'name': 'Sony WH-1000XM5 Wireless Active Noise Cancelling Headphones',
            'category': 'Audio & Headphones',
            'subcategory': 'Noise Cancelling Headphones',
            'brand': 'Sony',
            'price': Decimal('34990.00'),
            'discount_price': Decimal('26990.00'),
            'stock_quantity': 12,
            'low_stock_threshold': 3,
            'is_featured': True,
            'is_deal_of_the_day': False,
            'short_description': 'Industry-leading noise cancellation with 8 microphones, 30-hour battery life, and LDAC High-Res Audio.',
            'description': 'Engineered to perfection with two processors and eight microphones, the WH-1000XM5 delivers astonishing sound quality. Ultra-comfortable lightweight design and Speak-to-Chat functionality for effortless hands-free communication.',
        },
        {
            'name': 'boAt Airdopes 141 ANC TWS Earbuds (42H Playtime)',
            'category': 'Audio & Headphones',
            'subcategory': 'Wireless Earbuds',
            'brand': 'boAt',
            'price': Decimal('4490.00'),
            'discount_price': Decimal('1499.00'),
            'stock_quantity': 45,
            'low_stock_threshold': 10,
            'is_featured': False,
            'is_deal_of_the_day': True,
            'short_description': 'Active Noise Cancellation up to 32dB, ENx quad mics, ASAP fast charge, and Beast gaming mode.',
            'description': 'Experience pure bliss with 42 hours total battery life, 10mm dynamic bass drivers, IPX5 water resistance, and crystal clear call clarity powered by ENx Quad Mics. 5 minutes charge delivers 60 minutes playtime.',
        },
        {
            'name': 'Dell XPS 15 Gaming & Creator Laptop (Core i9, 32GB, 1TB SSD, RTX 4070)',
            'category': 'Electronics & Laptops',
            'subcategory': 'Gaming Laptops',
            'brand': 'Dell',
            'price': Decimal('245000.00'),
            'discount_price': Decimal('219990.00'),
            'stock_quantity': 4,  # LOW STOCK TRIGGER
            'low_stock_threshold': 5,
            'is_featured': True,
            'is_deal_of_the_day': False,
            'short_description': '15.6 inch 3.5K OLED InfinityEdge Touchscreen, NVIDIA GeForce RTX 4070 GPU, CNC machined aluminum chassis.',
            'description': 'Masterpiece workstation with high performance Intel Core i9-13900H processor, 32GB DDR5 RAM, and 1TB PCIe NVMe SSD. Featuring four-sided InfinityEdge display with 100% DCI-P3 color gamut.',
        },
        {
            'name': 'Sony Bravia 55 Inch 4K Ultra HD Smart Google TV (Dolby Vision-Atmos)',
            'category': 'Electronics & Laptops',
            'subcategory': 'Smart Televisions',
            'brand': 'Sony',
            'price': Decimal('89900.00'),
            'discount_price': Decimal('57990.00'),
            'stock_quantity': 9,
            'low_stock_threshold': 3,
            'is_featured': True,
            'is_deal_of_the_day': True,
            'short_description': 'X1 4K Processor, Triluminos Pro, Acoustic Multi-Audio, Apple AirPlay, and ALLM Auto HDR.',
            'description': 'Bring theater home with lifelike 4K colors, deep contrasts, Google TV interface with voice remote, and immersive Dolby Atmos multidimensional sound. Ideal for cinema lovers and PS5 gamers.',
        },
        {
            'name': 'Nike Air Zoom Pegasus 41 Men Road Running Shoes',
            'category': 'Men Fashion',
            'subcategory': 'Sneakers',
            'brand': 'Nike',
            'price': Decimal('11895.00'),
            'discount_price': Decimal('8995.00'),
            'stock_quantity': 20,
            'low_stock_threshold': 5,
            'is_featured': True,
            'is_deal_of_the_day': False,
            'short_description': 'Dual Air Zoom units, ReactX foam midsole for 13% more energy return, and breathable engineered mesh.',
            'description': 'The workhorse with wings returns. Pegasus 41 pairs upgraded ReactX foam with forefoot and heel Air Zoom units for the smoothest, most responsive run on roads and tracks.',
        },
        {
            'name': 'OnePlus Watch 2 Smartwatch with Dual-Engine Architecture',
            'category': 'Mobiles & Tablets',
            'subcategory': 'Smartphones',
            'brand': 'OnePlus',
            'price': Decimal('24999.00'),
            'discount_price': Decimal('19999.00'),
            'stock_quantity': 0,  # OUT OF STOCK TRIGGER
            'low_stock_threshold': 5,
            'is_featured': False,
            'is_deal_of_the_day': False,
            'short_description': 'Wear OS 4 by Google, 100-Hour Battery Life in Smart Mode, Dual-Frequency GPS, Stainless Steel Case.',
            'description': 'Featuring Snapdragon W5 + BES2700 dual-chip architecture, 2.5D sapphire crystal glass, 5ATM water resistance, military-grade MIL-STD-810H durability, and advanced sleep & stress tracking.',
        }
    ]

    prod_objs = []
    for p_info in products_data:
        p, _ = Product.objects.get_or_create(
            name=p_info['name'],
            defaults={
                'category': cat_map[p_info['category']],
                'subcategory': sub_map.get(p_info['subcategory']),
                'brand': brand_map.get(p_info['brand']),
                'price': p_info['price'],
                'discount_price': p_info['discount_price'],
                'stock_quantity': p_info['stock_quantity'],
                'low_stock_threshold': p_info['low_stock_threshold'],
                'short_description': p_info['short_description'],
                'description': p_info['description'],
                'is_featured': p_info['is_featured'],
                'is_deal_of_the_day': p_info['is_deal_of_the_day'],
            }
        )
        prod_objs.append(p)

    print(f"Created {len(prod_objs)} Products.")

    # 6. Coupons
    now = timezone.now()
    Coupon.objects.get_or_create(
        code='FESTIVE10',
        defaults={
            'discount_type': 'PERCENTAGE',
            'discount_value': Decimal('10.00'),
            'min_order_amount': Decimal('1000.00'),
            'max_discount_amount': Decimal('5000.00'),
            'valid_from': now - timedelta(days=5),
            'valid_to': now + timedelta(days=60),
            'usage_limit': 500,
            'is_active': True,
        }
    )
    Coupon.objects.get_or_create(
        code='WELCOME500',
        defaults={
            'discount_type': 'FLAT',
            'discount_value': Decimal('500.00'),
            'min_order_amount': Decimal('2000.00'),
            'valid_from': now - timedelta(days=5),
            'valid_to': now + timedelta(days=90),
            'usage_limit': 1000,
            'is_active': True,
        }
    )
    print("Created Coupons: FESTIVE10, WELCOME500.")

    # 7. Customer Reviews
    sample_reviews = [
        ("Amazing flagship phone! Battery lasts 2 full days and camera is peerless.", 5, "Best purchase of 2026"),
        ("Value for money audio quality with punchy bass.", 5, "Super clear sound!"),
        ("Delivered to Mumbai in less than 24 hours in pristine condition.", 4, "Fast Delivery"),
        ("Premium build quality. Highly satisfied with performance.", 5, "Outstanding Quality"),
    ]
    for idx, p in enumerate(prod_objs[:4]):
        rev_text, stars, title = sample_reviews[idx]
        Review.objects.get_or_create(
            product=p,
            user=customer_user,
            defaults={'rating': stars, 'title': title, 'comment': rev_text}
        )
    print("Created Verified Customer Reviews.")

    # 8. Sample Completed Order & Tax Invoice (For Rahul)
    sample_order = Order.objects.filter(user=customer_user).first()
    if not sample_order:
        sample_prod = prod_objs[0]  # iPhone 16 Pro
        sample_order = Order.objects.create(
            user=customer_user,
            full_name="Rahul Sharma",
            email="rahul.sharma@example.com",
            phone="9812345678",
            address_line1="Flat 402, Sea View Towers",
            address_line2="Bandra West",
            city="Mumbai",
            state="Maharashtra",
            pincode="400001",
            subtotal=sample_prod.current_price,
            gst_amount=(sample_prod.current_price * Decimal('0.18')).quantize(Decimal('0.01')),
            delivery_charge=Decimal('0.00'),
            discount_amount=Decimal('500.00'),
            total_amount=sample_prod.current_price + (sample_prod.current_price * Decimal('0.18')).quantize(Decimal('0.01')) - Decimal('500.00'),
            status='DELIVERED',
            tracking_number='DELHIVERY-IND-908123',
            notes="Please leave with building security desk if unavailable."
        )
        OrderItem.objects.create(
            order=sample_order,
            product=sample_prod,
            product_name=sample_prod.name,
            price=sample_prod.current_price,
            quantity=1,
            total_price=sample_prod.current_price
        )
        Payment.objects.create(
            order=sample_order,
            payment_method='UPI',
            transaction_id='TXN-UPI-99882211',
            upi_id='rahul@okhdfcbank',
            amount=sample_order.total_amount,
            status='COMPLETED'
        )
        Invoice.objects.create(
            order=sample_order,
            customer_name=sample_order.full_name,
            customer_email=sample_order.email,
            customer_phone=sample_order.phone,
            customer_address=f"{sample_order.address_line1}, {sample_order.city} - {sample_order.pincode}",
            gst_number=setting.gst_number,
            subtotal=sample_order.subtotal,
            gst_amount=sample_order.gst_amount,
            discount_amount=sample_order.discount_amount,
            delivery_charge=sample_order.delivery_charge,
            total_amount=sample_order.total_amount,
            payment_status='COMPLETED',
            payment_method='UPI'
        )
        print(f"Created Sample Delivered Order #{sample_order.order_number} and Tax Invoice #{sample_order.invoice.invoice_number}!")

    # 9. Tech & Buying Guide Blogs
    blogs_data = [
        {
            'title': 'Best 5G Smartphones Under ₹25,000 in India (2026 Buying Guide)',
            'category': 'Smartphones',
            'content': """Choosing the right 5G smartphone in the sub-₹25,000 segment requires balancing display refresh rate, chipset thermal efficiency, fast charging, and low-light camera capabilities.

In this comprehensive guide, we compare top contenders from OnePlus, Samsung, and Xiaomi. Key criteria evaluated include:
1. AMOLED Displays with HDR10+ certification and 120Hz refresh rate.
2. AnTuTu benchmark scores exceeding 700,000 for effortless gaming.
3. 50MP Sony IMX sensors with Optical Image Stabilization (OIS).
4. Battery longevity with 67W to 100W SuperVOOC rapid charging.""",
            'excerpt': 'Compare top 5G smartphones in India with AMOLED displays, flagship cameras, and superfast charging under ₹25,000.'
        },
        {
            'title': 'How to Claim Input Tax Credit (ITC) with GST Invoices on Online Purchases',
            'category': 'Business & Taxes',
            'content': """When making business purchases online, obtaining a compliant GST tax invoice allows your firm to offset tax liabilities through Input Tax Credit (ITC).

Here is how you can utilize GST invoicing on ShopNex:
1. Ensure your corporate GSTIN is entered accurately during checkout.
2. Verify that the invoice specifies place of supply (State Code) and HSN/SAC codes.
3. Download the official PDF invoice directly from your /my-invoices portal.
4. File GSTR-2B monthly returns with matching invoice details.""",
            'excerpt': 'A step-by-step practical guide on saving up to 18% on business electronics and office equipment using valid GSTIN tax invoices.'
        },
        {
            'title': 'Active Noise Cancellation vs Transparency Mode: Which Do You Need?',
            'category': 'Audio Tech',
            'content': """Noise cancelling headphones have evolved rapidly with hybrid multi-mic architectures and ambient sound passthrough algorithms.

Active Noise Cancellation (ANC) generates inverse soundwaves to silence low-frequency engine rumbles, train commutes, and AC whirs. Meanwhile, Transparency / Ambient mode filters in human voices and vehicle horns for street safety. Explore which mode suits your daily workflow best.""",
            'excerpt': 'Understand the acoustic science behind ANC headphones, ambient passthrough, and LDAC high-resolution sound.'
        }
    ]

    for b_data in blogs_data:
        Blog.objects.get_or_create(
            title=b_data['title'],
            defaults={
                'author': admin_user,
                'category_name': b_data['category'],
                'content': b_data['content'],
                'excerpt': b_data['excerpt'],
                'is_published': True,
                'views_count': 142
            }
        )
    print("Created Tech & Buying Guide Blogs.")

    print("\n=======================================================")
    print("ShopNex India Database Population Completed Successfully!")
    print("=======================================================")


if __name__ == '__main__':
    populate()
