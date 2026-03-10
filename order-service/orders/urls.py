from django.urls import path
from . import views

urlpatterns = [
    path('orders/', views.PlaceOrderView.as_view(), name='place-order'),
    path('orders/list/', views.OrderListView.as_view(), name='order-list'),
    path('orders/<int:pk>/', views.OrderDetailView.as_view(), name='order-detail'),
    path('orders/<int:pk>/cancel/', views.CancelOrderView.as_view(), name='order-cancel'),
]
