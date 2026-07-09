def cart_summary(request):
    """Expose {{ cart_total_items }} / {{ cart_subtotal }} to every template."""
    if request.user.is_authenticated:
        cart = getattr(request.user, "cart", None)
        if cart:
            return {"cart_total_items": cart.total_items, "cart_subtotal": cart.subtotal}
    return {"cart_total_items": 0, "cart_subtotal": 0}
