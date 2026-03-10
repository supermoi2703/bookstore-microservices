from django.urls import path
from . import views

urlpatterns = [
    path('recommend/top-rated/', views.TopRatedRecommendationView.as_view()),
    path('recommend/for-customer/<int:customer_id>/', views.PersonalizedRecommendationView.as_view()),
    path('recommend/similar/<int:book_id>/', views.SimilarBooksView.as_view()),
]
