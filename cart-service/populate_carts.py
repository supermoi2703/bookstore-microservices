#!/usr/bin/env python
"""Populate sample carts into the Cart Service database."""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cart_service.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from carts.models import Cart, CartItem


def populate():
    # Sample carts for customer_ids (must exist in Customer Service if you want realistic data)
    carts = [
        {
            'customer_id': 1,
            'items': [
                {'book_id': 1, 'book_title': 'Đắc Nhân Tâm', 'price': 86000, 'quantity': 2},
                {'book_id': 2, 'book_title': 'Nhà Giả Kim', 'price': 79000, 'quantity': 1},
            ],
        },
        {
            'customer_id': 2,
            'items': [
                {'book_id': 3, 'book_title': 'Sapiens: Lược Sử Loài Người', 'price': 189000, 'quantity': 1},
            ],
        },
    ]

    for c in carts:
        cart, _ = Cart.objects.get_or_create(customer_id=c['customer_id'])
        print(f'Cart for customer_id={cart.customer_id} (id={cart.id})')
        for item in c['items']:
            ci, created = CartItem.objects.update_or_create(
                cart=cart,
                book_id=item['book_id'],
                defaults={
                    'book_title': item['book_title'],
                    'price': item['price'],
                    'quantity': item['quantity'],
                },
            )
            if created:
                print(f'  - Added: {ci.book_title} x{ci.quantity}')
            else:
                print(f'  - Updated: {ci.book_title} x{ci.quantity}')

    print(f'\nTotal carts: {Cart.objects.count()}')
    print('Done!')


if __name__ == '__main__':
    populate()
