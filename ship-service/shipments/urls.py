from django.urls import path
from . import views

urlpatterns = [
    path('shipments/', views.ShipmentCreateView.as_view(), name='shipment-create'),
    path('shipments/list/', views.ShipmentListView.as_view(), name='shipment-list'),
    path('shipments/<int:pk>/', views.ShipmentDetailView.as_view(), name='shipment-detail'),
]
