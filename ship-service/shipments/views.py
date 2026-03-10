import uuid
import datetime
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Shipment
from .serializers import ShipmentSerializer, CreateShipmentSerializer

DELIVERY_DAYS = {'standard': 5, 'express': 2, 'same_day': 0}


class ShipmentCreateView(APIView):
    def post(self, request):
        ser = CreateShipmentSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)
        d = ser.validated_data
        days = DELIVERY_DAYS.get(d['ship_method'], 5)
        estimated = datetime.date.today() + datetime.timedelta(days=days)
        shipment = Shipment.objects.create(
            order_id=d['order_id'],
            customer_id=d['customer_id'],
            customer_name=d['customer_name'],
            shipping_address=d['shipping_address'],
            ship_method=d['ship_method'],
            tracking_code='TRK-' + str(uuid.uuid4())[:8].upper(),
            estimated_delivery=estimated,
            status='preparing',
        )
        return Response(ShipmentSerializer(shipment).data, status=status.HTTP_201_CREATED)


class ShipmentDetailView(APIView):
    def get(self, request, pk):
        try:
            s = Shipment.objects.get(pk=pk)
        except Shipment.DoesNotExist:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(ShipmentSerializer(s).data)

    def put(self, request, pk):
        try:
            s = Shipment.objects.get(pk=pk)
        except Shipment.DoesNotExist:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        new_status = request.data.get('status')
        if new_status:
            s.status = new_status
            if new_status == 'in_transit':
                import django.utils.timezone as tz
                s.shipped_at = tz.now()
            elif new_status == 'delivered':
                import django.utils.timezone as tz
                s.delivered_at = tz.now()
            s.save()
        return Response(ShipmentSerializer(s).data)


class ShipmentListView(APIView):
    def get(self, request):
        order_id = request.query_params.get('order_id')
        customer_id = request.query_params.get('customer_id')
        qs = Shipment.objects.all()
        if order_id:
            qs = qs.filter(order_id=order_id)
        if customer_id:
            qs = qs.filter(customer_id=customer_id)
        return Response(ShipmentSerializer(qs, many=True).data)
