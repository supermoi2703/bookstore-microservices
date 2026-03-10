from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='Shipment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True)),
                ('order_id', models.IntegerField()),
                ('customer_id', models.IntegerField()),
                ('customer_name', models.CharField(max_length=200)),
                ('shipping_address', models.TextField()),
                ('ship_method', models.CharField(default='standard', max_length=30)),
                ('tracking_code', models.CharField(blank=True, max_length=50, null=True)),
                ('status', models.CharField(default='preparing', max_length=20)),
                ('estimated_delivery', models.DateField(blank=True, null=True)),
                ('shipped_at', models.DateTimeField(blank=True, null=True)),
                ('delivered_at', models.DateTimeField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={'db_table': 'shipments', 'ordering': ['-created_at']},
        ),
    ]
