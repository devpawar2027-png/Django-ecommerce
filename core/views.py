from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import user_passes_test
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.contrib.auth import get_user_model
from core.models import Blog, WebsiteSetting
from core.forms import ContactForm, WebsiteSettingForm
from store.models import Category, Product, Brand, Review
from orders.models import Order, Payment, Return
from invoices.models import Invoice

User = get_user_model()


def home_view(request):
    featured_categories = Category.objects.filter(is_active=True).annotate(p_count=Count('products'))[:8]
    deals_of_the_day = Product.objects.filter(is_active=True, is_deal_of_the_day=True)[:8]
    if not deals_of_the_day.exists():
        deals_of_the_day = Product.objects.filter(is_active=True, discount_price__isnull=False)[:8]

    featured_products = Product.objects.filter(is_active=True, is_featured=True)[:8]
    if not featured_products.exists():
        featured_products = Product.objects.filter(is_active=True)[:8]

    latest_blogs = Blog.objects.filter(is_published=True)[:3]
    brands = Brand.objects.filter(is_active=True)[:12]
    recent_reviews = Review.objects.filter(rating__gte=4).select_related('user', 'product')[:6]

    context = {
        'featured_categories': featured_categories,
        'deals_of_the_day': deals_of_the_day,
        'featured_products': featured_products,
        'latest_blogs': latest_blogs,
        'brands': brands,
        'recent_reviews': recent_reviews,
        'title': "Shop Online for Electronics, Fashion, Home & More"
    }
    return render(request, 'core/home.html', context)


def about_view(request):
    return render(request, 'core/about.html', {'title': 'About Us - Our Story & Values'})


def contact_view(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data['name']
            messages.success(request, f"Thank you, {name}! Your message has been received. Our team will contact you within 24 hours.")
            return redirect('core:contact')
    else:
        form = ContactForm()

    return render(request, 'core/contact.html', {'form': form, 'title': 'Contact Us & Customer Support'})


def blog_list_view(request):
    blogs = Blog.objects.filter(is_published=True).select_related('author')
    return render(request, 'core/blog_list.html', {'blogs': blogs, 'title': 'E-Commerce & Tech Insights Blog'})


def blog_detail_view(request, slug):
    blog = get_object_or_404(Blog, slug=slug, is_published=True)
    blog.views_count += 1
    blog.save(update_fields=['views_count'])

    related_blogs = Blog.objects.filter(is_published=True).exclude(id=blog.id)[:3]
    return render(request, 'core/blog_detail.html', {'blog': blog, 'related_blogs': related_blogs, 'title': blog.title})


# ========================================================
# Custom Admin Panel: Dashboard & Dynamic Website Settings
# ========================================================

@user_passes_test(lambda u: u.is_staff)
def admin_dashboard_view(request):
    total_revenue = Order.objects.filter(status__in=['PROCESSING', 'SHIPPED', 'OUT_FOR_DELIVERY', 'DELIVERED']).aggregate(total=Sum('total_amount'))['total'] or 0
    total_orders = Order.objects.count()
    total_products = Product.objects.count()
    total_users = User.objects.count()

    low_stock_products = [p for p in Product.objects.all() if p.is_low_stock or p.is_out_of_stock]
    pending_returns = Return.objects.filter(status='REQUESTED').count()
    total_invoices = Invoice.objects.count()

    recent_orders = Order.objects.all().order_by('-created_at')[:10]
    recent_users = User.objects.all().order_by('-date_joined')[:6]

    context = {
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'total_products': total_products,
        'total_users': total_users,
        'low_stock_count': len(low_stock_products),
        'pending_returns': pending_returns,
        'total_invoices': total_invoices,
        'recent_orders': recent_orders,
        'recent_users': recent_users,
        'title': 'Admin Master Dashboard'
    }
    return render(request, 'core/admin_dashboard.html', context)


@user_passes_test(lambda u: u.is_staff)
def admin_website_settings_view(request):
    settings_obj = WebsiteSetting.get_settings()

    if request.method == 'POST':
        form = WebsiteSettingForm(request.POST, request.FILES, instance=settings_obj)
        if form.is_valid():
            form.save()
            messages.success(request, "Website branding, colors, and configuration updated successfully! Changes are now live across all pages.")
            return redirect('core:admin_settings')
    else:
        form = WebsiteSettingForm(instance=settings_obj)

    context = {
        'form': form,
        'site_settings': settings_obj,
        'title': 'Website Settings & Branding Customizer'
    }
    return render(request, 'core/admin_settings.html', context)
