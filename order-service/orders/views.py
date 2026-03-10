from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from decimal import Decimal
import requests

from .models import Order, OrderItem
from .serializers import OrderSerializer, PlaceOrderSerializer


class PlaceOrderView(APIView):
    """POST /api/orders/ — place a new order, trigger pay & ship."""

    def post(self, request):
        serializer = PlaceOrderSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        items_data = data['items']

        if not items_data:
            return Response({'error': 'Order must have at least one item.'}, status=status.HTTP_400_BAD_REQUEST)

        # Calculate total
        total = Decimal('0')
        for item in items_data:
            total += Decimal(str(item['price'])) * int(item['quantity'])

        # Create order
        order = Order.objects.create(
            customer_id=data['customer_id'],
            customer_name=data['customer_name'],
            customer_email=data['customer_email'],
            shipping_address=data['shipping_address'],
            pay_method=data['pay_method'],
            ship_method=data['ship_method'],
            total_amount=total,
            note=data.get('note', ''),
            status='pending',
        )

        for item in items_data:
            OrderItem.objects.create(
                order=order,
                book_id=item['book_id'],
                book_title=item['book_title'],
                book_author=item.get('book_author', ''),
                price=Decimal(str(item['price'])),
                quantity=int(item['quantity']),
            )

        # Trigger payment service
        payment_id = None
        try:
            pay_resp = requests.post(
                f"{settings.PAY_SERVICE_URL}/api/payments/",
                json={
                    'order_id': order.id,
                    'customer_id': order.customer_id,
                    'amount': str(order.total_amount),
                    'method': order.pay_method,
                },
                timeout=5,
            )
            if pay_resp.status_code == 201:
                payment_id = pay_resp.json().get('id')
                order.payment_id = payment_id
                order.status = 'paid'
        except Exception:
            pass  # payment service unavailable — order still created

        # Trigger shipping service
        shipment_id = None
        try:
            ship_resp = requests.post(
                f"{settings.SHIP_SERVICE_URL}/api/shipments/",
                json={
                    'order_id': order.id,
                    'customer_id': order.customer_id,
                    'customer_name': order.customer_name,
                    'shipping_address': order.shipping_address,
                    'ship_method': order.ship_method,
                },
                timeout=5,
            )
            if ship_resp.status_code == 201:
                shipment_id = ship_resp.json().get('id')
                order.shipment_id = shipment_id
                if order.status == 'paid':
                    order.status = 'shipping'
        except Exception:
            pass

        order.save()

        # Clear cart after successful order
        try:
            requests.delete(
                f"{settings.CART_SERVICE_URL}/api/carts/{data['customer_id']}/",
                timeout=5,
            )
        except Exception:
            pass

        return Response(
            {'message': 'Order placed successfully.', 'order': OrderSerializer(order).data},
            status=status.HTTP_201_CREATED,
        )


class OrderListView(APIView):
    """GET /api/orders/?customer_id=<id>"""

    def get(self, request):
        customer_id = request.query_params.get('customer_id')
        if customer_id:
            orders = Order.objects.filter(customer_id=customer_id)
        else:
            orders = Order.objects.all()
        return Response(OrderSerializer(orders, many=True).data)


class OrderDetailView(APIView):
    """GET/PUT /api/orders/<pk>/"""

    def _get_order(self, pk):
        try:
            return Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return None

    def get(self, request, pk):
        order = self._get_order(pk)
        if not order:
            return Response({'error': 'Order not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(OrderSerializer(order).data)

    def put(self, request, pk):
        order = self._get_order(pk)
        if not order:
            return Response({'error': 'Order not found.'}, status=status.HTTP_404_NOT_FOUND)
        new_status = request.data.get('status')
        if new_status and new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
        return Response(OrderSerializer(order).data)


class CancelOrderView(APIView):
    """POST /api/orders/<pk>/cancel/"""

    def post(self, request, pk):
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found.'}, status=status.HTTP_404_NOT_FOUND)

        if order.status in ('delivered', 'cancelled'):
            return Response({'error': f'Cannot cancel an order with status "{order.status}".'}, status=status.HTTP_400_BAD_REQUEST)

        order.status = 'cancelled'
        order.save()
        return Response({'message': 'Order cancelled.', 'order': OrderSerializer(order).data})
