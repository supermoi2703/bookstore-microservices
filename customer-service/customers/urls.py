from django.urls import path
from .views import CustomerRegisterView, CustomerLoginView, CustomerListView, CustomerDetailView

urlpatterns = [
    path('customers/register/', CustomerRegisterView.as_view(), name='customer-register'),
    path('customers/login/', CustomerLoginView.as_view(), name='customer-login'),
    path('customers/', CustomerListView.as_view(), name='customer-list'),
    path('customers/<int:pk>/', CustomerDetailView.as_view(), name='customer-detail'),
]
