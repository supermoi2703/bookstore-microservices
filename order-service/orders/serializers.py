from rest_framework import serializers
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    subtotal = serializers.ReadOnlyField()

    class Meta:
        model = OrderItem
        fields = ['id', 'book_id', 'book_title', 'book_author', 'price', 'quantity', 'subtotal']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = '__all__'


class PlaceOrderSerializer(serializers.Serializer):
    customer_id = serializers.IntegerField()
    customer_name = serializers.CharField(max_length=200)
    customer_email = serializers.EmailField()
    shipping_address = serializers.CharField()
    pay_method = serializers.ChoiceField(choices=['cod', 'credit_card', 'bank_transfer', 'e_wallet'])
    ship_method = serializers.ChoiceField(choices=['standard', 'express', 'same_day'])
    note = serializers.CharField(required=False, allow_blank=True)
    items = serializers.ListField(child=serializers.DictField())
