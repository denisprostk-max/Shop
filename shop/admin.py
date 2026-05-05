from django.contrib import admin

from .models import (
    Category,
    Customer,
    DeliveryAddress,
    Order,
    OrderItem,
    Payment,
    Product,
    Review,
)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "phone", "status", "date_registered")
    search_fields = ("full_name", "email", "phone")


@admin.register(DeliveryAddress)
class DeliveryAddressAdmin(admin.ModelAdmin):
    list_display = ("customer", "city", "street", "house", "postal_code")
    search_fields = ("city", "street", "postal_code")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "parent")
    search_fields = ("code", "name")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "category", "brand", "price", "stock")
    search_fields = ("code", "name", "brand")
    list_filter = ("category", "brand")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("number", "customer", "status", "total_amount", "date")
    list_filter = ("status", "payment_method", "delivery_method")
    inlines = [OrderItemInline]


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("number", "order", "amount", "status", "date")
    list_filter = ("status",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "customer", "rating", "date")
    list_filter = ("rating",)
