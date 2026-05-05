from decimal import Decimal

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import ProductForm
from .models import (
    Category,
    Customer,
    DeliveryAddress,
    DeliveryMethod,
    Order,
    OrderItem,
    OrderStatus,
    Payment,
    PaymentMethod,
    PaymentStatus,
    Product,
    Review,
)


def ensure_demo_data() -> None:
    if Category.objects.exists():
        _ensure_demo_users()
        return

    with transaction.atomic():
        customer = Customer.objects.create(
            full_name="Ирина Колесникова",
            phone="+7 (912) 555-22-11",
            email="irina@example.com",
            password_hash="sha256:demo",
            status="active",
        )
        DeliveryAddress.objects.create(
            customer=customer,
            city="Екатеринбург",
            street="Ленина",
            house="10",
            apartment="24",
            postal_code="620000",
            comment="Домофон 24",
        )

        electronics = Category.objects.create(code="ELEC", name="Электроника")
        audio = Category.objects.create(code="AUDIO", name="Аудио", parent=electronics)
        home = Category.objects.create(code="HOME", name="Дом и уют")
        decor = Category.objects.create(code="DECOR", name="Декор", parent=home)

        products = [
            Product.objects.create(
                code="P1001",
                name="Беспроводные наушники Aurora",
                category=audio,
                brand="Aurora",
                price=Decimal("5990.00"),
                description="Чистое звучание, шумоподавление и 30 часов работы.",
                stock=34,
            ),
            Product.objects.create(
                code="P1002",
                name="Смарт-колонка Loft",
                category=audio,
                brand="Loft",
                price=Decimal("4290.00"),
                description="Умное управление домом и насыщенный бас.",
                stock=18,
            ),
            Product.objects.create(
                code="P2001",
                name="Аромадиффузор Cedar",
                category=decor,
                brand="Cedar",
                price=Decimal("1890.00"),
                description="Натуральные масла и мягкий подсвет.",
                stock=50,
            ),
            Product.objects.create(
                code="P2002",
                name="Настольная лампа Glow",
                category=decor,
                brand="Glow",
                price=Decimal("2490.00"),
                description="Теплый свет и три режима яркости.",
                stock=22,
            ),
        ]

        order = Order.objects.create(
            customer=customer,
            status=OrderStatus.PAID,
            total_amount=sum(item.price for item in products[:2]),
            payment_method=PaymentMethod.CARD,
            delivery_method=DeliveryMethod.COURIER,
        )
        OrderItem.objects.create(
            order=order,
            product=products[0],
            quantity=1,
            price=products[0].price,
            total=products[0].price,
        )
        OrderItem.objects.create(
            order=order,
            product=products[1],
            quantity=1,
            price=products[1].price,
            total=products[1].price,
        )
        Payment.objects.create(
            order=order,
            amount=order.total_amount,
            status=PaymentStatus.SUCCESS,
            transaction="TRX-493920",
        )
        Review.objects.create(
            product=products[0],
            customer=customer,
            rating=5,
            text="Отличный звук и мягкие амбушюры. Дизайн тоже супер.",
            date=timezone.now(),
        )
    _ensure_demo_users()


def _ensure_demo_users() -> None:
    if not User.objects.filter(username="admin").exists():
        User.objects.create_superuser("admin", "admin@example.com", "admin123")
    if not User.objects.filter(username="operator").exists():
        User.objects.create_user(
            "operator",
            "operator@example.com",
            "operator123",
            is_staff=True,
        )
    if not User.objects.filter(username="user").exists():
        User.objects.create_user("user", "user@example.com", "user123")


def _get_cart(request):
    cart = request.session.get("cart", {})
    if not isinstance(cart, dict):
        cart = {}
    return cart


def _save_cart(request, cart):
    request.session["cart"] = cart
    request.session.modified = True


def home(request):
    ensure_demo_data()
    categories = Category.objects.filter(parent__isnull=True).prefetch_related("children")
    featured = Product.objects.all()[:6]
    stats = {
        "products": Product.objects.count(),
        "orders": Order.objects.count(),
        "reviews": Review.objects.count(),
    }
    return render(
        request,
        "shop/home.html",
        {
            "categories": categories,
            "featured": featured,
            "stats": stats,
        },
    )


def product_list(request):
    ensure_demo_data()
    category_code = request.GET.get("category")
    products = Product.objects.select_related("category")
    active_category = None
    if category_code:
        active_category = get_object_or_404(Category, code=category_code)
        products = products.filter(category=active_category)
    return render(
        request,
        "shop/products.html",
        {
            "products": products,
            "active_category": active_category,
            "categories": Category.objects.all(),
        },
    )


def product_detail(request, code: str):
    ensure_demo_data()
    product = get_object_or_404(Product.objects.select_related("category"), code=code)
    reviews = product.reviews.select_related("customer").order_by("-date")
    return render(
        request,
        "shop/product_detail.html",
        {"product": product, "reviews": reviews},
    )


def category_list(request):
    ensure_demo_data()
    categories = Category.objects.filter(parent__isnull=True).prefetch_related("children")
    return render(request, "shop/categories.html", {"categories": categories})


def order_list(request):
    ensure_demo_data()
    orders = (
        Order.objects.select_related("customer")
        .prefetch_related("items__product", "payments")
        .order_by("-date")
    )
    return render(request, "shop/orders.html", {"orders": orders})


def review_list(request):
    ensure_demo_data()
    reviews = Review.objects.select_related("product", "customer").order_by("-date")
    return render(request, "shop/reviews.html", {"reviews": reviews})


def cart_detail(request):
    ensure_demo_data()
    cart = _get_cart(request)
    product_map = Product.objects.in_bulk(cart.keys())
    items = []
    total = Decimal("0")
    for code, qty in cart.items():
        product = product_map.get(code)
        if not product:
            continue
        quantity = int(qty)
        line_total = product.price * quantity
        total += line_total
        items.append(
            {
                "product": product,
                "quantity": quantity,
                "line_total": line_total,
            }
        )
    return render(request, "shop/cart.html", {"items": items, "total": total})


def cart_add(request, code: str):
    ensure_demo_data()
    product = get_object_or_404(Product, code=code)
    if request.method == "POST":
        try:
            quantity = int(request.POST.get("quantity", 1))
        except ValueError:
            quantity = 1
        quantity = max(1, quantity)
        cart = _get_cart(request)
        current = int(cart.get(code, 0))
        new_qty = min(product.stock, current + quantity)
        cart[code] = new_qty
        _save_cart(request, cart)
        return redirect("cart_detail")
    return redirect("product_detail", code=code)


def cart_update(request, code: str):
    if request.method == "POST":
        cart = _get_cart(request)
        try:
            quantity = int(request.POST.get("quantity", 1))
        except ValueError:
            quantity = 1
        if quantity <= 0:
            cart.pop(code, None)
        else:
            cart[code] = quantity
        _save_cart(request, cart)
    return redirect("cart_detail")


def cart_remove(request, code: str):
    if request.method == "POST":
        cart = _get_cart(request)
        cart.pop(code, None)
        _save_cart(request, cart)
    return redirect("cart_detail")


def role_login(request):
    ensure_demo_data()
    message = ""
    if request.method == "POST":
        role = request.POST.get("role")
        credentials = {
            "admin": ("admin", "admin123"),
            "operator": ("operator", "operator123"),
            "user": ("user", "user123"),
        }
        if role in credentials:
            username, password = credentials[role]
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                return redirect("home")
        message = "Не удалось войти. Попробуйте еще раз."
    return render(request, "shop/login.html", {"message": message})


def role_logout(request):
    logout(request)
    return redirect("home")


@staff_member_required
def manage_product_list(request):
    ensure_demo_data()
    products = Product.objects.select_related("category").order_by("name")
    return render(request, "shop/manage_products.html", {"products": products})


@staff_member_required
def manage_product_add(request):
    ensure_demo_data()
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("manage_product_list")
    return render(request, "shop/product_form.html", {"form": form, "mode": "add"})


@staff_member_required
def manage_product_edit(request, code: str):
    ensure_demo_data()
    product = get_object_or_404(Product, code=code)
    form = ProductForm(request.POST or None, instance=product)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("manage_product_list")
    return render(
        request,
        "shop/product_form.html",
        {"form": form, "mode": "edit", "product": product},
    )


@staff_member_required
def manage_product_delete(request, code: str):
    product = get_object_or_404(Product, code=code)
    if request.method == "POST":
        product.delete()
        return redirect("manage_product_list")
    return render(request, "shop/product_confirm_delete.html", {"product": product})
