from django.urls import path
from . import views

urlpatterns = [
    path('reviews/', views.BookReviewListView.as_view(), name='review-list'),
    path('reviews/add/', views.ReviewCreateView.as_view(), name='review-create'),
    path('reviews/avg/', views.BookAverageRatingView.as_view(), name='review-avg'),
    path('reviews/<int:pk>/', views.ReviewDetailView.as_view(), name='review-detail'),
]
