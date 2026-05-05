from django.db import models


class CustomerStatus(models.TextChoices):
    ACTIVE = "active", "Активен"
    BLOCKED = "blocked", "Заблокирован"
    ARCHIVED = "archived", "Архивный"


class OrderStatus(models.TextChoices):
    CREATED = "created", "Создан"
    PAID = "paid", "Оплачен"
    SHIPPED = "shipped", "Отправлен"
    DELIVERED = "delivered", "Доставлен"
    CANCELED = "canceled", "Отменен"


class PaymentStatus(models.TextChoices):
    PENDING = "pending", "Ожидает"
    SUCCESS = "success", "Успешно"
    FAILED = "failed", "Ошибка"
    REFUNDED = "refunded", "Возврат"


class PaymentMethod(models.TextChoices):
    CARD = "card", "Банковская карта"
    CASH = "cash", "Наличные"
    TRANSFER = "transfer", "Перевод"


class DeliveryMethod(models.TextChoices):
    COURIER = "courier", "Курьер"
    PICKUP = "pickup", "Самовывоз"
    POST = "post", "Почта"


class Customer(models.Model):
    full_name = models.CharField("ФИО", max_length=200)
    phone = models.CharField("Телефон", max_length=30)
    email = models.EmailField("Email")
    password_hash = models.CharField("Хэш_пароля", max_length=256)
    date_registered = models.DateTimeField("Дата_регистрации", auto_now_add=True)
    status = models.CharField(
        "Статус", max_length=20, choices=CustomerStatus.choices, default=CustomerStatus.ACTIVE
    )

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self) -> str:
        return f"{self.full_name} ({self.email})"


class DeliveryAddress(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="addresses")
    city = models.CharField("Город", max_length=120)
    street = models.CharField("Улица", max_length=120)
    house = models.CharField("Дом", max_length=20)
    apartment = models.CharField("Кв", max_length=20, blank=True)
    postal_code = models.CharField("Индекс", max_length=12)
    comment = models.CharField("Комментарий", max_length=200, blank=True)

    class Meta:
        verbose_name = "Адрес доставки"
        verbose_name_plural = "Адреса доставки"

    def __str__(self) -> str:
        return f"{self.city}, {self.street} {self.house}"


class Category(models.Model):
    code = models.CharField("Код", max_length=20, primary_key=True)
    name = models.CharField("Наименование", max_length=120)
    parent = models.ForeignKey(
        "self", on_delete=models.SET_NULL, related_name="children", blank=True, null=True
    )

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self) -> str:
        return self.name


class Product(models.Model):
    code = models.CharField("Код", max_length=20, primary_key=True)
    name = models.CharField("Название", max_length=200)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    brand = models.CharField("Бренд", max_length=120)
    price = models.DecimalField("Цена", max_digits=10, decimal_places=2)
    description = models.TextField("Описание", blank=True)
    stock = models.PositiveIntegerField("Остаток", default=0)

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"

    def __str__(self) -> str:
        return f"{self.name} ({self.brand})"


class Order(models.Model):
    number = models.BigAutoField("№", primary_key=True)
    date = models.DateTimeField("Дата", auto_now_add=True)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="orders")
    status = models.CharField("Статус", max_length=20, choices=OrderStatus.choices)
    total_amount = models.DecimalField("Сумма", max_digits=12, decimal_places=2)
    payment_method = models.CharField(
        "Способ_оплаты", max_length=20, choices=PaymentMethod.choices
    )
    delivery_method = models.CharField(
        "Способ_доставки", max_length=20, choices=DeliveryMethod.choices
    )

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"

    def __str__(self) -> str:
        return f"Заказ №{self.number}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="order_items")
    quantity = models.PositiveIntegerField("Кол-во")
    price = models.DecimalField("Цена", max_digits=10, decimal_places=2)
    total = models.DecimalField("Сумма", max_digits=12, decimal_places=2)

    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"
        unique_together = ("order", "product")

    def __str__(self) -> str:
        return f"{self.product.name} x {self.quantity}"


class Payment(models.Model):
    number = models.BigAutoField("№", primary_key=True)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="payments")
    date = models.DateTimeField("Дата", auto_now_add=True)
    amount = models.DecimalField("Сумма", max_digits=12, decimal_places=2)
    status = models.CharField("Статус", max_length=20, choices=PaymentStatus.choices)
    transaction = models.CharField("Транзакция", max_length=120)

    class Meta:
        verbose_name = "Платеж"
        verbose_name_plural = "Платежи"

    def __str__(self) -> str:
        return f"Платеж №{self.number}"


class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="reviews")
    rating = models.PositiveSmallIntegerField("Рейтинг")
    text = models.TextField("Текст")
    date = models.DateTimeField("Дата", auto_now_add=True)

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"

    def __str__(self) -> str:
        return f"{self.product.name} — {self.rating}/5"
