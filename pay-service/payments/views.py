import uuid
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Payment
from .serializers import PaymentSerializer, CreatePaymentSerializer


class PaymentCreateView(APIView):
    """POST /api/payments/ — initiate a payment"""
    def post(self, request):
        ser = CreatePaymentSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)
        d = ser.validated_data
        payment = Payment.objects.create(
            order_id=d['order_id'],
            customer_id=d['customer_id'],
            amount=d['amount'],
            method=d['method'],
            status='completed' if d['method'] != 'cod' else 'pending',
            transaction_ref=str(uuid.uuid4())[:12].upper(),
        )
        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)


class PaymentDetailView(APIView):
    """GET /api/payments/<pk>/"""
    def get(self, request, pk):
        try:
            p = Payment.objects.get(pk=pk)
        except Payment.DoesNotExist:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(PaymentSerializer(p).data)


class PaymentListByOrderView(APIView):
    """GET /api/payments/?order_id=<id>"""
    def get(self, request):
        order_id = request.query_params.get('order_id')
        qs = Payment.objects.filter(order_id=order_id) if order_id else Payment.objects.all()
        return Response(PaymentSerializer(qs, many=True).data)
