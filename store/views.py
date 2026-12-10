from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Avg, Count
from django.http import JsonResponse
from django.utils import timezone
from store.models import Category, Subcategory, Brand, Product, Review, Cart, Wishlist, Coupon
from store.forms import ReviewForm, CouponApplyForm


def get_or_create_session_key(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def product_list_view(request):
    products = Product.objects.filter(is_active=True).select_related('category', 'brand')

    # Search Query
    query = request.GET.get('q', '').strip()
    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query) |
            Q(brand__name__icontains=query) |
            Q(sku__icontains=query)
        )

    # Category Filter
    category_slug = request.GET.get('category', '').strip()
    selected_category = None
    if category_slug:
        selected_category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=selected_category)

    # Subcategory Filter
    subcategory_slug = request.GET.get('subcategory', '').strip()
    selected_subcategory = None
    if subcategory_slug:
        selected_subcategory = get_object_or_404(Subcategory, slug=subcategory_slug)
        products = products.filter(subcategory=selected_subcategory)

    # Brand Filter
    brand_slug = request.GET.get('brand', '').strip()
    selected_brand = None
    if brand_slug:
        selected_brand = get_object_or_404(Brand, slug=brand_slug)
        products = products.filter(brand=selected_brand)

    # Price Range Filter
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        try:
            products = products.filter(price__gte=Decimal(min_price))
        except Exception:
            pass
    if max_price:
        try:
            products = products.filter(price__lte=Decimal(max_price))
        except Exception:
            pass

    # Rating Filter
    rating = request.GET.get('rating')
    if rating:
        try:
            r_val = float(rating)
            products = products.annotate(avg_r=Avg('reviews__rating')).filter(avg_r__gte=r_val)
        except Exception:
            pass

    # In-stock Filter
    in_stock = request.GET.get('in_stock')
    if in_stock == '1':
        products = products.filter(stock_quantity__gt=0)

    # Sorting
    sort_by = request.GET.get('sort', 'featured')
    if sort_by == 'price_low':
        products = products.order_by('discount_price', 'price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    elif sort_by == 'newest':
        products = products.order_by('-created_at')
    elif sort_by == 'rating':
        products = products.annotate(avg_r=Avg('reviews__rating')).order_by('-avg_r')
    else:  # featured
        products = products.order_by('-is_featured', '-is_deal_of_the_day', '-created_at')

    # Pagination
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.filter(is_active=True).annotate(p_count=Count('products'))
    brands = Brand.objects.filter(is_active=True).annotate(p_count=Count('products'))

    context = {
        'products': page_obj,
        'categories': categories,
        'brands': brands,
        'selected_category': selected_category,
        'selected_subcategory': selected_subcategory,
        'selected_brand': selected_brand,
        'query': query,
        'sort_by': sort_by,
        'min_price': min_price,
        'max_price': max_price,
        'total_results': paginator.count,
        'title': f"Search: {query}" if query else "All Products & Deals"
    }
    return render(request, 'store/product_list.html', context)


def category_list_view(request):
    categories = Category.objects.filter(is_active=True).prefetch_related('subcategories').annotate(p_count=Count('products'))
    return render(request, 'store/category_list.html', {'categories': categories, 'title': 'All Categories'})


def brand_list_view(request):
    brands = Brand.objects.filter(is_active=True).annotate(p_count=Count('products'))
    return render(request, 'store/brand_list.html', {'brands': brands, 'title': 'Top Brands'})


def product_detail_view(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    reviews = product.reviews.select_related('user').order_by('-created_at')
    related_products = Product.objects.filter(category=product.category, is_active=True).exclude(id=product.id)[:4]

    # Review form submission
    user_review = None
    if request.user.is_authenticated:
        user_review = Review.objects.filter(product=product, user=request.user).first()

    if request.method == 'POST' and request.user.is_authenticated:
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            if user_review:
                user_review.rating = review_form.cleaned_data['rating']
                user_review.title = review_form.cleaned_data['title']
                user_review.comment = review_form.cleaned_data['comment']
                user_review.save()
                messages.success(request, "Your product review has been updated.")
            else:
                review = review_form.save(commit=False)
                review.product = product
                review.user = request.user
                review.save()
                messages.success(request, "Thank you! Your verified review has been posted.")
            return redirect('store:product_detail', slug=product.slug)
    else:
        review_form = ReviewForm(instance=user_review) if user_review else ReviewForm()

    context = {
        'product': product,
        'reviews': reviews,
        'related_products': related_products,
        'review_form': review_form,
        'user_review': user_review,
        'title': f"{product.name} - Buy at Best Price in India"
    }
    return render(request, 'store/product_detail.html', context)


def add_to_cart_view(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    quantity = int(request.POST.get('quantity', 1) or 1)

    if product.stock_quantity < quantity:
        messages.error(request, f"Sorry, only {product.stock_quantity} units available in stock.")
        return redirect('store:product_detail', slug=product.slug)

    if request.user.is_authenticated:
        cart_item, created = Cart.objects.get_or_create(user=request.user, product=product)
    else:
        session_id = get_or_create_session_key(request)
        cart_item, created = Cart.objects.get_or_create(session_id=session_id, product=product)

    if not created:
        if cart_item.quantity + quantity > product.stock_quantity:
            cart_item.quantity = product.stock_quantity
            messages.warning(request, f"Reached maximum available stock ({product.stock_quantity}) for {product.name}.")
        else:
            cart_item.quantity += quantity
            messages.success(request, f"Updated quantity for {product.name} in your cart.")
    else:
        cart_item.quantity = quantity
        messages.success(request, f"Added {product.name} to your shopping cart!")

    cart_item.save()

    if request.POST.get('action') == 'buy_now':
        return redirect('orders:checkout')

    return redirect('store:cart')


def update_cart_view(request, item_id):
    if request.user.is_authenticated:
        cart_item = get_object_or_404(Cart, id=item_id, user=request.user)
    else:
        session_id = get_or_create_session_key(request)
        cart_item = get_object_or_404(Cart, id=item_id, session_id=session_id)

    action = request.POST.get('action')
    if action == 'increase':
        if cart_item.quantity < cart_item.product.stock_quantity:
            cart_item.quantity += 1
            cart_item.save()
        else:
            messages.warning(request, f"Cannot add more. Only {cart_item.product.stock_quantity} in stock.")
    elif action == 'decrease':
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()
            messages.info(request, "Item removed from cart.")
    elif action == 'set':
        qty = int(request.POST.get('quantity', 1) or 1)
        if 1 <= qty <= cart_item.product.stock_quantity:
            cart_item.quantity = qty
            cart_item.save()

    return redirect('store:cart')


def remove_from_cart_view(request, item_id):
    if request.user.is_authenticated:
        cart_item = get_object_or_404(Cart, id=item_id, user=request.user)
    else:
        session_id = get_or_create_session_key(request)
        cart_item = get_object_or_404(Cart, id=item_id, session_id=session_id)

    cart_item.delete()
    messages.success(request, "Item removed from your cart.")
    return redirect('store:cart')


def cart_view(request):
    if request.user.is_authenticated:
        cart_items = Cart.objects.filter(user=request.user).select_related('product')
    else:
        session_id = get_or_create_session_key(request)
        cart_items = Cart.objects.filter(session_id=session_id).select_related('product')

    subtotal = sum(item.total_price for item in cart_items)
    gst_rate = Decimal('0.18')  # 18% GST standard in India
    gst_amount = (subtotal * gst_rate).quantize(Decimal('0.01'))
    delivery_charge = Decimal('0.00') if subtotal >= Decimal('499.00') or not cart_items else Decimal('40.00')

    # Check Coupon
    coupon_code = request.session.get('coupon_code')
    coupon_discount = Decimal('0.00')
    applied_coupon = None

    if coupon_code:
        try:
            now = timezone.now()
            coupon = Coupon.objects.get(code__iexact=coupon_code, is_active=True, valid_from__lte=now, valid_to__gte=now)
            coupon_discount = coupon.calculate_discount(subtotal)
            applied_coupon = coupon
        except Coupon.DoesNotExist:
            request.session.pop('coupon_code', None)

    grand_total = max(Decimal('0.00'), subtotal + gst_amount + delivery_charge - coupon_discount)

    coupon_form = CouponApplyForm()

    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'gst_amount': gst_amount,
        'delivery_charge': delivery_charge,
        'coupon_discount': coupon_discount,
        'applied_coupon': applied_coupon,
        'grand_total': grand_total,
        'coupon_form': coupon_form,
        'title': 'Shopping Cart'
    }
    return render(request, 'store/cart.html', context)


def apply_coupon_view(request):
    if request.method == 'POST':
        form = CouponApplyForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['code'].strip()
            now = timezone.now()
            try:
                coupon = Coupon.objects.get(code__iexact=code, is_active=True, valid_from__lte=now, valid_to__gte=now)
                request.session['coupon_code'] = coupon.code
                messages.success(request, f"Coupon '{coupon.code}' applied successfully!")
            except Coupon.DoesNotExist:
                messages.error(request, "Invalid or expired coupon code.")
    return redirect('store:cart')


def remove_coupon_view(request):
    if 'coupon_code' in request.session:
        del request.session['coupon_code']
        messages.info(request, "Coupon has been removed.")
    return redirect('store:cart')


@login_required
def wishlist_view(request):
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('product')
    return render(request, 'store/wishlist.html', {'wishlist_items': wishlist_items, 'title': 'My Wishlist'})


@login_required
def toggle_wishlist_view(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist_entry = Wishlist.objects.filter(user=request.user, product=product).first()

    if wishlist_entry:
        wishlist_entry.delete()
        messages.info(request, f"Removed {product.name} from your Wishlist.")
    else:
        Wishlist.objects.create(user=request.user, product=product)
        messages.success(request, f"Added {product.name} to your Wishlist!")

    next_url = request.META.get('HTTP_REFERER') or 'store:product_list'
    return redirect(next_url)


@user_passes_test(lambda u: u.is_staff)
def stock_reports_view(request):
    all_products = Product.objects.all().select_related('category', 'brand').order_by('stock_quantity')
    low_stock = [p for p in all_products if p.is_low_stock]
    out_of_stock = [p for p in all_products if p.is_out_of_stock]
    in_stock = [p for p in all_products if not p.is_low_stock and not p.is_out_of_stock]

    context = {
        'all_products': all_products,
        'low_stock_products': low_stock,
        'out_of_stock_products': out_of_stock,
        'in_stock_products': in_stock,
        'total_count': all_products.count(),
        'low_stock_count': len(low_stock),
        'out_of_stock_count': len(out_of_stock),
        'title': 'Stock Management & Inventory Reports'
    }
    return render(request, 'store/stock_reports.html', context)
