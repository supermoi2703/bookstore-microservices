from django.urls import path
from . import views

urlpatterns = [
    path('payments/', views.PaymentCreateView.as_view(), name='payment-create'),
    path('payments/list/', views.PaymentListByOrderView.as_view(), name='payment-list'),
    path('payments/<int:pk>/', views.PaymentDetailView.as_view(), name='payment-detail'),
]
