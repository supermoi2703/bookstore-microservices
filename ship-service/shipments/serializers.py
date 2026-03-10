from rest_framework import serializers
from .models import Shipment


class ShipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipment
        fields = '__all__'


class CreateShipmentSerializer(serializers.Serializer):
    order_id = serializers.IntegerField()
    customer_id = serializers.IntegerField()
    customer_name = serializers.CharField()
    shipping_address = serializers.CharField()
    ship_method = serializers.ChoiceField(choices=['standard', 'express', 'same_day'])
