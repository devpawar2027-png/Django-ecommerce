from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from store.models import Cart, Coupon, Product
from orders.models import Order, OrderItem, Payment, Return
from orders.forms import CheckoutForm, ReturnRequestForm
from orders.utils import generate_upi_qr
from invoices.models import Invoice
from core.models import WebsiteSetting


@login_required
def checkout_view(request):
    cart_items = Cart.objects.filter(user=request.user).select_related('product')
    if not cart_items.exists():
        messages.warning(request, "Your cart is empty. Add products before checkout.")
        return redirect('store:product_list')

    # Calculate financial totals
    subtotal = sum(item.total_price for item in cart_items)
    gst_rate = Decimal('0.18')
    gst_amount = (subtotal * gst_rate).quantize(Decimal('0.01'))
    delivery_charge = Decimal('0.00') if subtotal >= Decimal('499.00') else Decimal('40.00')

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
            pass

    grand_total = max(Decimal('0.00'), subtotal + gst_amount + delivery_charge - coupon_discount)

    # Initial form data from user profile
    initial_data = {
        'full_name': request.user.get_full_name() or request.user.username,
        'email': request.user.email,
        'phone': request.user.phone or '',
        'address_line1': request.user.address or '',
        'city': request.user.city or '',
        'state': request.user.state or '',
        'pincode': request.user.pincode or '',
        'payment_method': 'COD'
    }

    # Generate UPI QR preview
    qr_data_url, upi_url = generate_upi_qr(grand_total, f"TMP-{request.user.id}")

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                order = form.save(commit=False)
                order.user = request.user
                order.subtotal = subtotal
                order.gst_amount = gst_amount
                order.delivery_charge = delivery_charge
                order.discount_amount = coupon_discount
                order.total_amount = grand_total
                order.coupon = applied_coupon
                order.status = 'PROCESSING'
                order.save()

                # Create Order Items and decrease stock
                for item in cart_items:
                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        product_name=item.product.name,
                        price=item.product.current_price,
                        quantity=item.quantity,
                        total_price=item.total_price
                    )
                    # Deduct inventory
                    item.product.stock_quantity = max(0, item.product.stock_quantity - item.quantity)
                    item.product.save()

                # Process Payment Record
                pm = form.cleaned_data['payment_method']
                upi_val = form.cleaned_data.get('upi_id')
                pay_status = 'COMPLETED' if pm in ['RAZORPAY', 'UPI', 'QR_CODE'] else 'PENDING'

                Payment.objects.create(
                    order=order,
                    payment_method=pm,
                    transaction_id=f"TXN-{order.order_number[-8:]}",
                    upi_id=upi_val if pm == 'UPI' else None,
                    amount=grand_total,
                    status=pay_status
                )

                # Increment coupon usage
                if applied_coupon:
                    applied_coupon.times_used += 1
                    applied_coupon.save()
                    if 'coupon_code' in request.session:
                        del request.session['coupon_code']

                # Automatically create Tax Invoice
                site_settings = WebsiteSetting.get_settings()
                Invoice.objects.create(
                    order=order,
                    customer_name=order.full_name,
                    customer_email=order.email,
                    customer_phone=order.phone,
                    customer_address=f"{order.address_line1}, {order.address_line2 or ''}, {order.city}, {order.state} - {order.pincode}",
                    gst_number=site_settings.gst_number,
                    subtotal=order.subtotal,
                    gst_amount=order.gst_amount,
                    discount_amount=order.discount_amount,
                    delivery_charge=order.delivery_charge,
                    total_amount=order.total_amount,
                    payment_status=pay_status,
                    payment_method=pm
                )

                # Clear Cart
                cart_items.delete()

                messages.success(request, f"Order #{order.order_number} placed successfully!")
                return redirect('orders:order_success', order_number=order.order_number)
    else:
        form = CheckoutForm(initial=initial_data)

    context = {
        'form': form,
        'cart_items': cart_items,
        'subtotal': subtotal,
        'gst_amount': gst_amount,
        'delivery_charge': delivery_charge,
        'coupon_discount': coupon_discount,
        'applied_coupon': applied_coupon,
        'grand_total': grand_total,
        'qr_data_url': qr_data_url,
        'title': 'Secure Checkout'
    }
    return render(request, 'orders/checkout.html', context)


@login_required
def order_success_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, 'orders/order_success.html', {'order': order, 'title': 'Order Confirmed!'})


@login_required
def order_detail_view(request, order_number):
    if request.user.is_staff:
        order = get_object_or_404(Order, order_number=order_number)
    else:
        order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, 'orders/order_detail.html', {'order': order, 'title': f"Order #{order.order_number}"})


def order_tracking_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'orders/order_tracking.html', {'order': order, 'title': f"Track Order #{order.order_number}"})


@login_required
def order_return_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)

    # Check if return already exists
    existing_return = Return.objects.filter(order=order).first()
    if existing_return:
        messages.info(request, f"A return request is already {existing_return.get_status_display()} for this order.")
        return redirect('orders:order_detail', order_number=order.order_number)

    if request.method == 'POST':
        form = ReturnRequestForm(request.POST)
        if form.is_valid():
            ret = form.save(commit=False)
            ret.order = order
            ret.user = request.user
            ret.refund_amount = order.total_amount
            ret.save()

            order.status = 'RETURNED'
            order.save()

            messages.success(request, f"Return request submitted for Order #{order.order_number}. Our support team will review within 24 hours.")
            return redirect('orders:order_detail', order_number=order.order_number)
    else:
        form = ReturnRequestForm()

    context = {
        'form': form,
        'order': order,
        'title': f"Request Return for #{order.order_number}"
    }
    return render(request, 'orders/order_return.html', context)


@user_passes_test(lambda u: u.is_staff)
def admin_returns_view(request):
    returns_list = Return.objects.all().select_related('order', 'user').order_by('-created_at')

    if request.method == 'POST':
        return_id = request.POST.get('return_id')
        action = request.POST.get('action')
        admin_notes = request.POST.get('admin_notes', '')

        ret = get_object_or_404(Return, id=return_id)
        if action == 'APPROVE':
            ret.status = 'APPROVED'
            messages.success(request, f"Return #{ret.id} approved successfully.")
        elif action == 'REJECT':
            ret.status = 'REJECTED'
            messages.warning(request, f"Return #{ret.id} rejected.")
        elif action == 'PROCESS_REFUND':
            ret.status = 'REFUND_PROCESSED'
            # Mark payment as refunded
            if hasattr(ret.order, 'payment'):
                ret.order.payment.status = 'REFUNDED'
                ret.order.payment.save()
            messages.success(request, f"Refund of ₹{ret.refund_amount} processed for Return #{ret.id}.")

        ret.admin_notes = admin_notes
        ret.save()
        return redirect('orders:admin_returns')

    return render(request, 'orders/admin_returns.html', {'returns_list': returns_list, 'title': 'Return & Refund Management'})
