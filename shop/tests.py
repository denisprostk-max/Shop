from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from shop.forms import ProductForm
from shop.models import (
    Category,
    Customer,
    DeliveryAddress,
    DeliveryMethod,
    Order,
    OrderItem,
    OrderStatus,
    Payment,
    PaymentStatus,
    PaymentMethod,
    Product,
    Review,
)


class ModelTests(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            full_name="Ирина Колесникова",
            phone="+7 777 111 22 33",
            email="irina@example.com",
            password_hash="hash123",
            status="active",
        )

        self.category = Category.objects.create(
            code="AUDIO",
            name="Аудио",
        )

        self.product = Product.objects.create(
            code="P1001",
            name="Беспроводные наушники",
            category=self.category,
            brand="Aurora",
            price=Decimal("5990.00"),
            description="Описание товара",
            stock=10,
        )

        self.order = Order.objects.create(
            customer=self.customer,
            status=OrderStatus.CREATED,
            total_amount=Decimal("5990.00"),
            payment_method=PaymentMethod.CARD,
            delivery_method=DeliveryMethod.COURIER,
        )

    def test_category_str(self):
        self.assertEqual(str(self.category), "Аудио")

    def test_product_str(self):
        self.assertEqual(str(self.product), "Беспроводные наушники (Aurora)")

    def test_customer_str(self):
        self.assertEqual(str(self.customer), "Ирина Колесникова (irina@example.com)")

    def test_delivery_address_str(self):
        address = DeliveryAddress.objects.create(
            customer=self.customer,
            city="Алматы",
            street="Абая",
            house="10",
            apartment="5",
            postal_code="050000",
        )

        self.assertEqual(str(address), "Алматы, Абая 10")

    def test_order_str(self):
        self.assertEqual(str(self.order), f"Заказ №{self.order.number}")

    def test_order_item_str(self):
        item = OrderItem.objects.create(
            order=self.order,
            product=self.product,
            quantity=2,
            price=Decimal("5990.00"),
            total=Decimal("11980.00"),
        )

        self.assertEqual(str(item), "Беспроводные наушники x 2")

    def test_payment_str(self):
        payment = Payment.objects.create(
            order=self.order,
            amount=Decimal("5990.00"),
            status=PaymentStatus.SUCCESS,
            transaction="TRX-123",
        )

        self.assertEqual(str(payment), f"Платеж №{payment.number}")

    def test_review_str(self):
        review = Review.objects.create(
            product=self.product,
            customer=self.customer,
            rating=5,
            text="Хороший товар",
        )

        self.assertEqual(str(review), "Беспроводные наушники — 5/5")


class ViewTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(
            code="AUDIO",
            name="Аудио",
        )

        self.product = Product.objects.create(
            code="P1001",
            name="Беспроводные наушники",
            category=self.category,
            brand="Aurora",
            price=Decimal("5990.00"),
            description="Описание товара",
            stock=10,
        )

    def test_home_view(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)

    def test_product_list_view(self):
        response = self.client.get(reverse("product_list"))
        self.assertEqual(response.status_code, 200)

    def test_product_detail_view(self):
        response = self.client.get(
            reverse("product_detail", kwargs={"code": self.product.code})
        )
        self.assertEqual(response.status_code, 200)

    def test_category_list_view(self):
        response = self.client.get(reverse("category_list"))
        self.assertEqual(response.status_code, 200)

    def test_cart_detail_view(self):
        response = self.client.get(reverse("cart_detail"))
        self.assertEqual(response.status_code, 200)

    def test_review_list_view(self):
        response = self.client.get(reverse("review_list"))
        self.assertEqual(response.status_code, 200)

    def test_order_list_view(self):
        response = self.client.get(reverse("order_list"))
        self.assertEqual(response.status_code, 200)


class PermissionTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(
            code="AUDIO",
            name="Аудио",
        )

        self.product = Product.objects.create(
            code="P1001",
            name="Беспроводные наушники",
            category=self.category,
            brand="Aurora",
            price=Decimal("5990.00"),
            description="Описание товара",
            stock=10,
        )

        self.user = User.objects.create_user(
            username="user",
            password="user123",
        )

        self.staff_user = User.objects.create_user(
            username="operator",
            password="operator123",
            is_staff=True,
        )

    def test_guest_cannot_access_manage_products(self):
        response = self.client.get(reverse("manage_product_list"))
        self.assertEqual(response.status_code, 302)

    def test_regular_user_cannot_access_manage_products(self):
        self.client.login(username="user", password="user123")
        response = self.client.get(reverse("manage_product_list"))
        self.assertEqual(response.status_code, 302)

    def test_staff_user_can_access_manage_products(self):
        self.client.login(username="operator", password="operator123")
        response = self.client.get(reverse("manage_product_list"))
        self.assertEqual(response.status_code, 200)

    def test_staff_user_can_access_product_add_page(self):
        self.client.login(username="operator", password="operator123")
        response = self.client.get(reverse("manage_product_add"))
        self.assertEqual(response.status_code, 200)

    def test_staff_user_can_access_product_edit_page(self):
        self.client.login(username="operator", password="operator123")
        response = self.client.get(
            reverse("manage_product_edit", kwargs={"code": self.product.code})
        )
        self.assertEqual(response.status_code, 200)


class FormTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(
            code="AUDIO",
            name="Аудио",
        )

    def test_valid_product_form(self):
        form_data = {
            "code": "P1001",
            "name": "Беспроводные наушники",
            "category": self.category.code,
            "brand": "Aurora",
            "price": Decimal("5990.00"),
            "description": "Описание товара",
            "stock": 10,
        }

        form = ProductForm(data=form_data)

        self.assertTrue(form.is_valid())

    def test_invalid_product_form_without_code(self):
        form_data = {
            "code": "",
            "name": "Беспроводные наушники",
            "category": self.category.code,
            "brand": "Aurora",
            "price": Decimal("5990.00"),
            "description": "Описание товара",
            "stock": 10,
        }

        form = ProductForm(data=form_data)

        self.assertFalse(form.is_valid())
        self.assertIn("code", form.errors)

    def test_invalid_product_form_without_name(self):
        form_data = {
            "code": "P1001",
            "name": "",
            "category": self.category.code,
            "brand": "Aurora",
            "price": Decimal("5990.00"),
            "description": "Описание товара",
            "stock": 10,
        }

        form = ProductForm(data=form_data)

        self.assertFalse(form.is_valid())
        self.assertIn("name", form.errors)

    def test_code_field_disabled_when_editing_product(self):
        product = Product.objects.create(
            code="P1001",
            name="Беспроводные наушники",
            category=self.category,
            brand="Aurora",
            price=Decimal("5990.00"),
            description="Описание товара",
            stock=10,
        )

        form = ProductForm(instance=product)

        self.assertTrue(form.fields["code"].disabled)


class AdminPanelTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="admin123",
        )

        self.category = Category.objects.create(
            code="AUDIO",
            name="Аудио",
        )

        self.product = Product.objects.create(
            code="P1001",
            name="Беспроводные наушники",
            category=self.category,
            brand="Aurora",
            price=Decimal("5990.00"),
            description="Описание товара",
            stock=10,
        )

    def test_admin_login_page_available(self):
        response = self.client.get(reverse("admin:login"))
        self.assertEqual(response.status_code, 200)

    def test_admin_index_available_for_superuser(self):
        self.client.login(username="admin", password="admin123")
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 200)

    def test_product_admin_changelist_available(self):
        self.client.login(username="admin", password="admin123")
        response = self.client.get(reverse("admin:shop_product_changelist"))
        self.assertEqual(response.status_code, 200)

    def test_category_admin_changelist_available(self):
        self.client.login(username="admin", password="admin123")
        response = self.client.get(reverse("admin:shop_category_changelist"))
        self.assertEqual(response.status_code, 200)