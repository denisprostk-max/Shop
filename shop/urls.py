from django.urls import path

from . import views


urlpatterns = [
    path("", views.home, name="home"),
    path("products/", views.product_list, name="product_list"),
    path("products/<str:code>/", views.product_detail, name="product_detail"),
    path("categories/", views.category_list, name="category_list"),
    path("orders/", views.order_list, name="order_list"),
    path("reviews/", views.review_list, name="review_list"),
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/<str:code>/", views.cart_add, name="cart_add"),
    path("cart/update/<str:code>/", views.cart_update, name="cart_update"),
    path("cart/remove/<str:code>/", views.cart_remove, name="cart_remove"),
    path("login/", views.role_login, name="role_login"),
    path("logout/", views.role_logout, name="role_logout"),
    path("manage/products/", views.manage_product_list, name="manage_product_list"),
    path("manage/products/add/", views.manage_product_add, name="manage_product_add"),
    path("manage/products/<str:code>/edit/", views.manage_product_edit, name="manage_product_edit"),
    path(
        "manage/products/<str:code>/delete/",
        views.manage_product_delete,
        name="manage_product_delete",
    ),
]
