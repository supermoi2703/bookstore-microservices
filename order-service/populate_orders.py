#!/usr/bin/env python
"""Populate sample orders into the Order Service database."""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'order_service.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from orders.models import Order, OrderItem


def populate():
    order_data = {
        'customer_id': 1,
        'customer_name': 'Alice',
        'customer_email': 'alice@example.com',
        'shipping_address': '123 Hoàng Văn Thụ, Q. Phú Nhuận, TP.HCM',
        'pay_method': 'cod',
        'ship_method': 'standard',
        'total_amount': 86000 * 2 + 79000,
        'status': 'pending',
        'note': 'Please deliver between 9-12h.',
    }

    order, created = Order.objects.get_or_create(
        customer_id=order_data['customer_id'],
        defaults=order_data,
    )

    if created:
        print(f'Created order #{order.id} for {order.customer_name}')
    else:
        print(f'Order already exists: #{order.id} for {order.customer_name}')

    items = [
        {'book_id': 1, 'book_title': 'Đắc Nhân Tâm', 'price': 86000, 'quantity': 2},
        {'book_id': 2, 'book_title': 'Nhà Giả Kim', 'price': 79000, 'quantity': 1},
    ]

    for item in items:
        oi, created = OrderItem.objects.update_or_create(
            order=order,
            book_id=item['book_id'],
            defaults={
                'book_title': item['book_title'],
                'price': item['price'],
                'quantity': item['quantity'],
            },
        )
        if created:
            print(f'  - Added item {oi.book_title} x{oi.quantity}')
        else:
            print(f'  - Updated item {oi.book_title} x{oi.quantity}')

    print(f'\nTotal orders: {Order.objects.count()}')
    print('Done!')


if __name__ == '__main__':
    populate()
