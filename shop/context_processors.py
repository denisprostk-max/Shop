def cart_count(request):
    cart = request.session.get("cart", {})
    if not isinstance(cart, dict):
        cart = {}
    count = sum(int(value) for value in cart.values())
    return {"cart_count": count}
