from django.urls import path
from .views import BookListView, BookDetailView, BookStockUpdateView, CategoryListView

urlpatterns = [
    path('books/', BookListView.as_view(), name='book-list'),
    path('books/<int:pk>/', BookDetailView.as_view(), name='book-detail'),
    path('books/<int:pk>/stock/', BookStockUpdateView.as_view(), name='book-stock'),
    path('categories/', CategoryListView.as_view(), name='category-list'),
]
