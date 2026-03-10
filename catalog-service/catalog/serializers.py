from rest_framework import serializers
from .models import FeaturedBook


class FeaturedBookSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeaturedBook
        fields = '__all__'
