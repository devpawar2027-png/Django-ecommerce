from store.models import Category, Brand, Cart, Wishlist

def store_context(request):
    """
    Context processor to make categories, cart count, and wishlist count
    globally available across all templates for navbar and header badges.
    """
    categories = Category.objects.filter(is_active=True).prefetch_related('subcategories')
    brands = Brand.objects.filter(is_active=True)[:10]

    cart_count = 0
    wishlist_count = 0

    if request.user.is_authenticated:
        cart_count = sum(item.quantity for item in Cart.objects.filter(user=request.user))
        wishlist_count = Wishlist.objects.filter(user=request.user).count()
    else:
        session_id = request.session.session_key
        if session_id:
            cart_count = sum(item.quantity for item in Cart.objects.filter(session_id=session_id))

    return {
        'nav_categories': categories,
        'nav_brands': brands,
        'cart_count': cart_count,
        'wishlist_count': wishlist_count,
    }
