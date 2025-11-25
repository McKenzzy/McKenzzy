from decimal import Decimal
import uuid

from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import (
    Customer,
    Category,
    Product,
    Cart,
    CartItem,
    Order,
    OrderItem,
    Address,
    Payment,
)

User = get_user_model()


# ========== CUSTOMER & CATEGORY ==========

class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = [
            "id",
            "user",
            "display_name",
            "phone",
            "created_at",
            "updated_at",
        ]


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "slug",
            "parent",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "slug", "created_at", "updated_at"]


# ========== PRODUCT ==========

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "id",
            "owner",
            "category",
            "sku",
            "slug",
            "picture",
            "product_title",
            "description",
            "price",
            "stock",
            "is_active",
            "rating",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "slug", "created_at", "updated_at"]

    def create(self, validated_data):
        # kalau owner tidak dikirim, pakai user yang sedang login
        if "owner" not in validated_data:
            request = self.context.get("request")
            if request and request.user and request.user.is_authenticated:
                validated_data["owner"] = request.user

        # kalau SKU kosong, generate otomatis
        if not validated_data.get("sku"):
            validated_data["sku"] = uuid.uuid4().hex[:10].upper()

        return super().create(validated_data)


# ========== ADDRESS ==========

class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = [
            "id",
            "type",
            "label",
            "line1",
            "line2",
            "city",
            "province",
            "postal_code",
            "country",
            "is_default",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


# ========== CART ==========

class CartItemSerializer(serializers.ModelSerializer):
    product_title = serializers.CharField(
        source="product.product_title", read_only=True
    )
    sku = serializers.CharField(source="product.sku", read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = [
            "id",
            "product",
            "product_title",
            "sku",
            "quantity",
            "unit_price",
            "subtotal",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "unit_price",
            "subtotal",
            "created_at",
            "updated_at",
        ]

    def get_subtotal(self, obj):
        return (obj.unit_price * obj.quantity).quantize(Decimal("0.01"))

    def validate(self, attrs):
        product = attrs["product"]
        qty = attrs["quantity"]
        if qty < 1:
            raise serializers.ValidationError("Quantity minimal 1.")
        if product.stock < qty:
            raise serializers.ValidationError("Stock tidak cukup.")
        return attrs

    def create(self, validated_data):
        # snapshot harga produk saat ini
        if not validated_data.get("unit_price"):
            validated_data["unit_price"] = validated_data["product"].price
        return super().create(validated_data)


class CartSerializer(serializers.ModelSerializer):
    user = serializers.CharField(source="user.username", read_only=True)
    total_items = serializers.IntegerField(read_only=True)
    total_amount = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True
    )
    items = CartItemSerializer(many=True, read_only=True)

    class Meta:
        model = Cart
        fields = [
            "id",
            "user",
            "session_key",
            "is_active",
            "total_items",
            "total_amount",
            "items",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "user",
            "total_items",
            "total_amount",
            "created_at",
            "updated_at",
        ]


# ========== ORDER & PAYMENT (bonus, kalau diperlukan) ==========

class OrderItemSerializer(serializers.ModelSerializer):
    product = serializers.CharField(source="product.product_title", read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "product",
            "quantity",
            "unit_price",
            "subtotal",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "unit_price",
            "subtotal",
            "created_at",
            "updated_at",
        ]

    def get_subtotal(self, obj):
        return (obj.unit_price * obj.quantity).quantize(Decimal("0.01"))


class OrderSerializer(serializers.ModelSerializer):
    user = serializers.CharField(source="user.username", read_only=True)
    shipping_address = AddressSerializer(read_only=True)
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "code",
            "user",
            "status",
            "shipping_address",
            "note",
            "items_total",
            "shipping_fee",
            "discount",
            "grand_total",
            "paid_at",
            "items",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "code",
            "user",
            "status",
            "items_total",
            "grand_total",
            "paid_at",
            "items",
            "created_at",
            "updated_at",
        ]


class PaymentSerializer(serializers.ModelSerializer):
    order = serializers.CharField(source="order.code", read_only=True)

    class Meta:
        model = Payment
        fields = [
            "id",
            "order",
            "method",
            "status",
            "amount",
            "transaction_id",
            "raw_payload",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "status", "created_at", "updated_at"]
