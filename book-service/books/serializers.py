from rest_framework import serializers
from .models import Book, Category


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'description']


class BookSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Book
        fields = [
            'id', 'title', 'author', 'isbn', 'description',
            'price', 'stock', 'category', 'category_name',
            'cover_image', 'published_year', 'publisher',
            'is_active', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class BookStockSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ['id', 'stock']
