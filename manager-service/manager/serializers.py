from rest_framework import serializers
from .models import ManagerUser


class ManagerSerializer(serializers.ModelSerializer):
    class Meta:
        model = ManagerUser
        exclude = ['password']


class ManagerRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = ManagerUser
        fields = ['name', 'email', 'password']

    def create(self, validated_data):
        return ManagerUser.objects.create_user(**validated_data)


class ManagerLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()
