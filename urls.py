from django.urls import path
from .views import (
    CustomerListCreateView, CustomerDetailView,
    CategoryListCreateView, CategoryDetailView,
    ProductListCreateView, ProductDetailView,
    RegisterView, LoginView, ProtectedTestView,
    CartItemListCreateView, CartItemDetailView, CartDetailView,
    CurrentUserView,
)

urlpatterns = [
    # PRODUCT / CATEGORY / CUSTOMER
    path("customers/", CustomerListCreateView.as_view()),
    path("customers/<uuid:pk>/", CustomerDetailView.as_view()),

    path("categories/", CategoryListCreateView.as_view()),
    path("categories/<uuid:pk>/", CategoryDetailView.as_view()),

    path("products/", ProductListCreateView.as_view()),
    path("products/<uuid:pk>/", ProductDetailView.as_view()),

    # AUTH
    path("auth/register/", RegisterView.as_view()),
    path("auth/login/", LoginView.as_view()),
    path("auth/test/", ProtectedTestView.as_view()),

    # CART
    path("cart/", CartDetailView.as_view()),
    path("cart/items/", CartItemListCreateView.as_view()),
    path("cart/items/<uuid:pk>/", CartItemDetailView.as_view()),

    # USER
    path("me/", CurrentUserView.as_view()),
]

