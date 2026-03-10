#!/usr/bin/env python
"""Populate sample customers into the Customer Service database."""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'customer_service.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from customers.models import Customer


def populate():
    users = [
        {
            'email': 'alice@example.com',
            'name': 'Alice',
            'password': 'pass1234',
            'phone': '0909123456',
            'address': '123 Hoàng Văn Thụ, Q. Phú Nhuận, TP.HCM',
        },
        {
            'email': 'bob@example.com',
            'name': 'Bob',
            'password': 'pass1234',
            'phone': '0909234567',
            'address': '456 Lê Lợi, Q.1, TP.HCM',
        },
        {
            'email': 'charlie@example.com',
            'name': 'Charlie',
            'password': 'pass1234',
            'phone': '0909345678',
            'address': '789 Nguyễn Trãi, Q.5, TP.HCM',
        },
    ]

    for u in users:
        user, created = Customer.objects.get_or_create(
            email=u['email'],
            defaults={
                'name': u['name'],
                'phone': u['phone'],
                'address': u['address'],
            },
        )
        if created:
            user.set_password(u['password'])
            user.save()
            print(f'Created: {user.email}')
        else:
            print(f'Already exists: {user.email}')

    print(f'\nTotal customers: {Customer.objects.count()}')
    print('Done!')


if __name__ == '__main__':
    populate()
