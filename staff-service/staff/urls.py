from django.urls import path
from . import views

urlpatterns = [
    path('staff/register/', views.StaffRegisterView.as_view()),
    path('staff/login/', views.StaffLoginView.as_view()),
    path('staff/', views.StaffListView.as_view()),
    path('staff/books/', views.StaffBookListView.as_view()),
    path('staff/books/<int:book_id>/', views.StaffBookDetailView.as_view()),
    path('staff/books/<int:book_id>/stock/', views.StaffStockUpdateView.as_view()),
]
