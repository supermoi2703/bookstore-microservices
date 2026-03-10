from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer, AddToCartSerializer


class CartView(APIView):
    def get_or_create_cart(self, customer_id):
        cart, _ = Cart.objects.get_or_create(customer_id=customer_id)
        return cart

    def get(self, request, customer_id):
        cart = self.get_or_create_cart(customer_id)
        serializer = CartSerializer(cart)
        return Response(serializer.data)

    def post(self, request, customer_id):
        cart = self.get_or_create_cart(customer_id)
        serializer = AddToCartSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            # Check if book already in cart
            existing = CartItem.objects.filter(cart=cart, book_id=data['book_id']).first()
            if existing:
                existing.quantity += data.get('quantity', 1)
                existing.save()
                item_serializer = CartItemSerializer(existing)
            else:
                item = CartItem.objects.create(
                    cart=cart,
                    book_id=data['book_id'],
                    book_title=data['book_title'],
                    book_author=data.get('book_author', ''),
                    price=data['price'],
                    quantity=data.get('quantity', 1),
                )
                item_serializer = CartItemSerializer(item)
            return Response({
                'message': 'Added to cart',
                'item': item_serializer.data,
                'cart': CartSerializer(cart).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, customer_id):
        """Clear the entire cart"""
        try:
            cart = Cart.objects.get(customer_id=customer_id)
            cart.items.all().delete()
            return Response({'message': 'Cart cleared'})
        except Cart.DoesNotExist:
            return Response({'error': 'Cart not found'}, status=status.HTTP_404_NOT_FOUND)


class CartItemDetailView(APIView):
    def delete(self, request, item_id):
        try:
            item = CartItem.objects.get(pk=item_id)
            item.delete()
            return Response({'message': 'Item removed from cart'}, status=status.HTTP_204_NO_CONTENT)
        except CartItem.DoesNotExist:
            return Response({'error': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)

    def put(self, request, item_id):
        try:
            item = CartItem.objects.get(pk=item_id)
        except CartItem.DoesNotExist:
            return Response({'error': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)

        quantity = request.data.get('quantity')
        if not quantity or int(quantity) < 1:
            return Response({'error': 'Quantity must be at least 1'}, status=status.HTTP_400_BAD_REQUEST)
        item.quantity = int(quantity)
        item.save()
        serializer = CartItemSerializer(item)
        return Response(serializer.data)
