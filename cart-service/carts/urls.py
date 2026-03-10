from django.urls import path
from .views import CartView, CartItemDetailView

urlpatterns = [
    path('carts/<int:customer_id>/', CartView.as_view(), name='cart'),
    path('carts/items/<int:item_id>/', CartItemDetailView.as_view(), name='cart-item-delete'),
    path('carts/items/<int:item_id>/update/', CartItemDetailView.as_view(), name='cart-item-update'),
]
