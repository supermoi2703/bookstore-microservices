from django.urls import path
from . import views

urlpatterns = [
    path('catalog/books/', views.CatalogBookListView.as_view()),
    path('catalog/books/<int:book_id>/', views.CatalogBookDetailView.as_view()),
    path('catalog/categories/', views.CatalogCategoriesView.as_view()),
    path('catalog/featured/', views.FeaturedBooksView.as_view()),
]
