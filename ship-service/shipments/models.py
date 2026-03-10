from django.db import models


class Shipment(models.Model):
    METHOD_CHOICES = [
        ('standard', 'Standard Shipping'),
        ('express', 'Express Shipping'),
        ('same_day', 'Same Day Delivery'),
    ]
    STATUS_CHOICES = [
        ('preparing', 'Preparing'),
        ('in_transit', 'In Transit'),
        ('delivered', 'Delivered'),
        ('returned', 'Returned'),
    ]

    order_id = models.IntegerField()
    customer_id = models.IntegerField()
    customer_name = models.CharField(max_length=200)
    shipping_address = models.TextField()
    ship_method = models.CharField(max_length=30, choices=METHOD_CHOICES, default='standard')
    tracking_code = models.CharField(max_length=50, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='preparing')
    estimated_delivery = models.DateField(null=True, blank=True)
    shipped_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'shipments'
        ordering = ['-created_at']

    def __str__(self):
        return f'Shipment #{self.id} - Order #{self.order_id}'
