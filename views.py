from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token

from .models import (
    Customer,
    Category,
    Product,
    Cart,
    CartItem,
)
from .serializers import (
    CustomerSerializer,
    CategorySerializer,
    ProductSerializer,
    CartSerializer,
    CartItemSerializer,
)


# --- CRUD CBV 
class CustomerListCreateView(generics.ListCreateAPIView):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer


class CustomerDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer


class CategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class ProductListCreateView(generics.ListCreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


# --- AUTH VIEWS ---
class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response(
                {"error": "username and password are required"},
                status=400,
            )

        if User.objects.filter(username=username).exists():
            return Response(
                {"error": "Username already exists"},
                status=400,
            )

        user = User.objects.create_user(username=username, password=password)
        token = Token.objects.create(user=user)

        return Response(
            {
                "message": "User registered successfully!",
                "token": token.key,
            },
            status=201,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response(
                {"error": "username and password are required"},
                status=400,
            )

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({"error": "Invalid credentials"}, status=400)

        if not user.check_password(password):
            return Response({"error": "Invalid credentials"}, status=400)

        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key})


class ProtectedTestView(APIView):
    # pakai default permission dari REST_FRAMEWORK (IsAuthenticated)
    def get(self, request):
        return Response(
            {"message": f"Welcome {request.user.username}, you are authenticated!"}
        )

# === CART VIEWS ===

class CartItemListCreateView(generics.ListCreateAPIView):
    """
    C: Tambah produk ke keranjang
    R: Lihat isi keranjang (list semua item)
    """
    serializer_class = CartItemSerializer

    def get_cart(self):
        cart, _ = Cart.objects.get_or_create(
            user=self.request.user,
            is_active=True,
        )
        return cart

    def get_queryset(self):
        cart = self.get_cart()
        # hanya item cart milik user login
        return cart.items.select_related("product").all()

    def perform_create(self, serializer):
        cart = self.get_cart()
        serializer.save(cart=cart)
        # unit_price akan otomatis diisi dari Product.price oleh model CartItem.save()


class CartItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    U: Update jumlah produk
    D: Hapus produk dari keranjang
    """
    serializer_class = CartItemSerializer

    def get_queryset(self):
        # batasi item yang boleh diakses hanya cart milik user login & aktif
        return CartItem.objects.filter(
            cart__user=self.request.user,
            cart__is_active=True,
        ).select_related("product")


class CartDetailView(APIView):
    """
    R: Lihat ringkasan keranjang (total item, total amount, list item)
    """
    def get(self, request):
        cart, _ = Cart.objects.get_or_create(
            user=request.user,
            is_active=True,
        )
        serializer = CartSerializer(cart)
        return Response(serializer.data)


# === USER VIEW (USERNAME) ===

class CurrentUserView(APIView):
    def get(self, request):
        return Response({
            "username": request.user.username,
        })
