from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('', views.index, name='index'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),

    # Books & Catalog
    path('books/', views.books_view, name='books'),
    path('books/<int:book_id>/', views.book_detail_view, name='book_detail'),

    # Cart  (FR3)
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:book_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:item_id>/', views.update_cart_item, name='update_cart_item'),
    path('cart/clear/', views.clear_cart, name='clear_cart'),

    # Checkout & Orders  (FR4)
    path('checkout/', views.checkout_view, name='checkout'),
    path('orders/', views.my_orders_view, name='my_orders'),
    path('orders/<int:order_id>/', views.order_detail_view, name='order_detail'),
    path('orders/<int:order_id>/cancel/', views.cancel_order_view, name='cancel_order'),

    # Reviews  (FR5)
    path('books/<int:book_id>/review/', views.add_review_view, name='add_review'),

    # Recommendations  (AI)
    path('recommendations/', views.recommendations_view, name='recommendations'),
]

