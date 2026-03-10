content = """from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Order",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("customer_id", models.IntegerField()),
                ("customer_name", models.CharField(max_length=200)),
                ("customer_email", models.CharField(max_length=200)),
                ("shipping_address", models.TextField()),
                ("pay_method", models.CharField(
                    choices=[("cod", "Cash on Delivery"), ("credit_card", "Credit Card"),
                              ("bank_transfer", "Bank Transfer"), ("e_wallet", "E-Wallet")],
                    default="cod", max_length=30)),
                ("ship_method", models.CharField(
                    choices=[("standard", "Standard Shipping"), ("express", "Express Shipping"),
                              ("same_day", "Same Day Delivery")],
                    default="standard", max_length=30)),
                ("total_amount", models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ("status", models.CharField(
                    choices=[("pending", "Pending"), ("confirmed", "Confirmed"), ("paid", "Paid"),
                              ("shipping", "Shipping"), ("delivered", "Delivered"), ("cancelled", "Cancelled")],
                    default="pending", max_length=20)),
                ("payment_id", models.IntegerField(blank=True, null=True)),
                ("shipment_id", models.IntegerField(blank=True, null=True)),
                ("note", models.TextField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"db_table": "orders", "ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="OrderItem",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("book_id", models.IntegerField()),
                ("book_title", models.CharField(max_length=300)),
                ("book_author", models.CharField(blank=True, max_length=200, null=True)),
                ("price", models.DecimalField(decimal_places=2, max_digits=10)),
                ("quantity", models.PositiveIntegerField(default=1)),
                ("order", models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name="items",
                    to="orders.order")),
            ],
            options={"db_table": "order_items"},
        ),
    ]
"""

with open("order-service/orders/migrations/0001_initial.py", "w", encoding="utf-8") as f:
    f.write(content)
print("Migration file fixed!")
