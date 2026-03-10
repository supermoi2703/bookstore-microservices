"""
One-shot scaffold script — creates pay-service, ship-service,
comment-rate-service, staff-service, manager-service, catalog-service,
and recommender-ai-service.

Run from the repo root:
    python scaffold_services.py
"""
import os

BASE = os.path.dirname(os.path.abspath(__file__))


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)


def touch(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'a').close()


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def make_manage(svc_dir, module):
    write(f'{svc_dir}/manage.py', f"""\
#!/usr/bin/env python
import os, sys

def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', '{module}.settings')
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)

if __name__ == '__main__':
    main()
""")


def make_wsgi(svc_dir, pkg, module):
    write(f'{svc_dir}/{pkg}/wsgi.py', f"""\
import os
from django.core.wsgi import get_wsgi_application
os.environ.setdefault('DJANGO_SETTINGS_MODULE', '{module}.settings')
application = get_wsgi_application()
""")


def make_urls_root(svc_dir, pkg, app):
    write(f'{svc_dir}/{pkg}/urls.py', f"""\
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('{app}.urls')),
]
""")


def make_settings(svc_dir, pkg, module, db_name, extra='', app_name=None):
    if app_name is None:
        app_name = pkg.split('_')[0] if '_' in pkg else pkg
    content = (
        "from pathlib import Path\n\n"
        f"BASE_DIR = Path(__file__).resolve().parent.parent\n"
        f"SECRET_KEY = 'django-insecure-{module}-secret-key-bookstore-2025'\n"
        "DEBUG = True\n"
        "ALLOWED_HOSTS = ['*']\n\n"
        "INSTALLED_APPS = [\n"
        "    'django.contrib.admin',\n"
        "    'django.contrib.auth',\n"
        "    'django.contrib.contenttypes',\n"
        "    'django.contrib.sessions',\n"
        "    'django.contrib.messages',\n"
        "    'django.contrib.staticfiles',\n"
        "    'rest_framework',\n"
        "    'corsheaders',\n"
        f"    '{app_name}',\n"
        "]\n\n"
        "MIDDLEWARE = [\n"
        "    'corsheaders.middleware.CorsMiddleware',\n"
        "    'django.middleware.security.SecurityMiddleware',\n"
        "    'django.contrib.sessions.middleware.SessionMiddleware',\n"
        "    'django.middleware.common.CommonMiddleware',\n"
        "    'django.middleware.csrf.CsrfViewMiddleware',\n"
        "    'django.contrib.auth.middleware.AuthenticationMiddleware',\n"
        "    'django.contrib.messages.middleware.MessageMiddleware',\n"
        "    'django.middleware.clickjacking.XFrameOptionsMiddleware',\n"
        "]\n\n"
        f"ROOT_URLCONF = '{module}.urls'\n"
        "TEMPLATES = [{'BACKEND': 'django.template.backends.django.DjangoTemplates', 'DIRS': [], 'APP_DIRS': True,\n"
        "    'OPTIONS': {'context_processors': ['django.template.context_processors.debug',\n"
        "        'django.template.context_processors.request', 'django.contrib.auth.context_processors.auth',\n"
        "        'django.contrib.messages.context_processors.messages']}}]\n\n"
        f"WSGI_APPLICATION = '{module}.wsgi.application'\n\n"
        "DATABASES = {\n"
        "    'default': {\n"
        "        'ENGINE': 'django.db.backends.mysql',\n"
        f"        'NAME': '{db_name}',\n"
        "        'USER': 'root',\n"
        "        'PASSWORD': 'root123456',\n"
        "        'HOST': '127.0.0.1',\n"
        "        'PORT': '3306',\n"
        "        'OPTIONS': {'charset': 'utf8mb4'},\n"
        "    }\n"
        "}\n\n"
        "LANGUAGE_CODE = 'en-us'\n"
        "TIME_ZONE = 'Asia/Ho_Chi_Minh'\n"
        "USE_I18N = True\n"
        "USE_TZ = True\n"
        "STATIC_URL = 'static/'\n"
        "DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'\n"
        "CORS_ALLOW_ALL_ORIGINS = True\n"
        "REST_FRAMEWORK = {\n"
        "    'DEFAULT_AUTHENTICATION_CLASSES': [],\n"
        "    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.AllowAny'],\n"
        "}\n"
        + (extra + "\n" if extra else "")
    )
    write(f'{svc_dir}/{pkg}/settings.py', content)


# ─────────────────────────────────────────────────────────────────────────────
# pay-service  (port 8005)
# ─────────────────────────────────────────────────────────────────────────────
def build_pay_service():
    svc = f'{BASE}/pay-service'
    pkg = 'pay_service'
    app = 'payments'
    module = 'pay_service'

    make_manage(svc, module)
    touch(f'{svc}/{pkg}/__init__.py')
    make_wsgi(svc, pkg, module)
    make_urls_root(svc, pkg, app)
    make_settings(svc, pkg, module, 'pay_db', app_name=app)

    touch(f'{svc}/{app}/__init__.py')
    touch(f'{svc}/{app}/migrations/__init__.py')

    write(f'{svc}/{app}/apps.py', """\
from django.apps import AppConfig
class PaymentsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'payments'
""")

    write(f'{svc}/{app}/models.py', """\
from django.db import models


class Payment(models.Model):
    METHOD_CHOICES = [
        ('cod', 'Cash on Delivery'),
        ('credit_card', 'Credit Card'),
        ('bank_transfer', 'Bank Transfer'),
        ('e_wallet', 'E-Wallet'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    order_id = models.IntegerField()
    customer_id = models.IntegerField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    method = models.CharField(max_length=30, choices=METHOD_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    transaction_ref = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'payments'
        ordering = ['-created_at']

    def __str__(self):
        return f'Payment #{self.id} - Order #{self.order_id}'
""")

    write(f'{svc}/{app}/serializers.py', """\
from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'


class CreatePaymentSerializer(serializers.Serializer):
    order_id = serializers.IntegerField()
    customer_id = serializers.IntegerField()
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    method = serializers.ChoiceField(choices=['cod', 'credit_card', 'bank_transfer', 'e_wallet'])
""")

    write(f'{svc}/{app}/views.py', """\
import uuid
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Payment
from .serializers import PaymentSerializer, CreatePaymentSerializer


class PaymentCreateView(APIView):
    \"\"\"POST /api/payments/ — initiate a payment\"\"\"
    def post(self, request):
        ser = CreatePaymentSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)
        d = ser.validated_data
        payment = Payment.objects.create(
            order_id=d['order_id'],
            customer_id=d['customer_id'],
            amount=d['amount'],
            method=d['method'],
            status='completed' if d['method'] != 'cod' else 'pending',
            transaction_ref=str(uuid.uuid4())[:12].upper(),
        )
        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)


class PaymentDetailView(APIView):
    \"\"\"GET /api/payments/<pk>/\"\"\"
    def get(self, request, pk):
        try:
            p = Payment.objects.get(pk=pk)
        except Payment.DoesNotExist:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(PaymentSerializer(p).data)


class PaymentListByOrderView(APIView):
    \"\"\"GET /api/payments/?order_id=<id>\"\"\"
    def get(self, request):
        order_id = request.query_params.get('order_id')
        qs = Payment.objects.filter(order_id=order_id) if order_id else Payment.objects.all()
        return Response(PaymentSerializer(qs, many=True).data)
""")

    write(f'{svc}/{app}/urls.py', """\
from django.urls import path
from . import views

urlpatterns = [
    path('payments/', views.PaymentCreateView.as_view(), name='payment-create'),
    path('payments/list/', views.PaymentListByOrderView.as_view(), name='payment-list'),
    path('payments/<int:pk>/', views.PaymentDetailView.as_view(), name='payment-detail'),
]
""")

    write(f'{svc}/{app}/admin.py', """\
from django.contrib import admin
from .models import Payment
admin.site.register(Payment)
""")

    write(f'{svc}/{app}/migrations/0001_initial.py', """\
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='Payment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True)),
                ('order_id', models.IntegerField()),
                ('customer_id', models.IntegerField()),
                ('amount', models.DecimalField(decimal_places=2, max_digits=12)),
                ('method', models.CharField(max_length=30)),
                ('status', models.CharField(default='pending', max_length=20)),
                ('transaction_ref', models.CharField(blank=True, max_length=100, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={'db_table': 'payments', 'ordering': ['-created_at']},
        ),
    ]
""")
    print("pay-service done")


# ─────────────────────────────────────────────────────────────────────────────
# ship-service  (port 8006)
# ─────────────────────────────────────────────────────────────────────────────
def build_ship_service():
    svc = f'{BASE}/ship-service'
    pkg = 'ship_service'
    app = 'shipments'
    module = 'ship_service'

    make_manage(svc, module)
    touch(f'{svc}/{pkg}/__init__.py')
    make_wsgi(svc, pkg, module)
    make_urls_root(svc, pkg, app)
    make_settings(svc, pkg, module, 'ship_db', app_name=app)

    touch(f'{svc}/{app}/__init__.py')
    touch(f'{svc}/{app}/migrations/__init__.py')

    write(f'{svc}/{app}/apps.py', """\
from django.apps import AppConfig
class ShipmentsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'shipments'
""")

    write(f'{svc}/{app}/models.py', """\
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
""")

    write(f'{svc}/{app}/serializers.py', """\
from rest_framework import serializers
from .models import Shipment


class ShipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipment
        fields = '__all__'


class CreateShipmentSerializer(serializers.Serializer):
    order_id = serializers.IntegerField()
    customer_id = serializers.IntegerField()
    customer_name = serializers.CharField()
    shipping_address = serializers.CharField()
    ship_method = serializers.ChoiceField(choices=['standard', 'express', 'same_day'])
""")

    write(f'{svc}/{app}/views.py', """\
import uuid
import datetime
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Shipment
from .serializers import ShipmentSerializer, CreateShipmentSerializer

DELIVERY_DAYS = {'standard': 5, 'express': 2, 'same_day': 0}


class ShipmentCreateView(APIView):
    def post(self, request):
        ser = CreateShipmentSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)
        d = ser.validated_data
        days = DELIVERY_DAYS.get(d['ship_method'], 5)
        estimated = datetime.date.today() + datetime.timedelta(days=days)
        shipment = Shipment.objects.create(
            order_id=d['order_id'],
            customer_id=d['customer_id'],
            customer_name=d['customer_name'],
            shipping_address=d['shipping_address'],
            ship_method=d['ship_method'],
            tracking_code='TRK-' + str(uuid.uuid4())[:8].upper(),
            estimated_delivery=estimated,
            status='preparing',
        )
        return Response(ShipmentSerializer(shipment).data, status=status.HTTP_201_CREATED)


class ShipmentDetailView(APIView):
    def get(self, request, pk):
        try:
            s = Shipment.objects.get(pk=pk)
        except Shipment.DoesNotExist:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(ShipmentSerializer(s).data)

    def put(self, request, pk):
        try:
            s = Shipment.objects.get(pk=pk)
        except Shipment.DoesNotExist:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        new_status = request.data.get('status')
        if new_status:
            s.status = new_status
            if new_status == 'in_transit':
                import django.utils.timezone as tz
                s.shipped_at = tz.now()
            elif new_status == 'delivered':
                import django.utils.timezone as tz
                s.delivered_at = tz.now()
            s.save()
        return Response(ShipmentSerializer(s).data)


class ShipmentListView(APIView):
    def get(self, request):
        order_id = request.query_params.get('order_id')
        customer_id = request.query_params.get('customer_id')
        qs = Shipment.objects.all()
        if order_id:
            qs = qs.filter(order_id=order_id)
        if customer_id:
            qs = qs.filter(customer_id=customer_id)
        return Response(ShipmentSerializer(qs, many=True).data)
""")

    write(f'{svc}/{app}/urls.py', """\
from django.urls import path
from . import views

urlpatterns = [
    path('shipments/', views.ShipmentCreateView.as_view(), name='shipment-create'),
    path('shipments/list/', views.ShipmentListView.as_view(), name='shipment-list'),
    path('shipments/<int:pk>/', views.ShipmentDetailView.as_view(), name='shipment-detail'),
]
""")

    write(f'{svc}/{app}/admin.py', """\
from django.contrib import admin
from .models import Shipment
admin.site.register(Shipment)
""")

    write(f'{svc}/{app}/migrations/0001_initial.py', """\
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
""")
    print("ship-service done")


# ─────────────────────────────────────────────────────────────────────────────
# comment-rate-service  (port 8007)
# ─────────────────────────────────────────────────────────────────────────────
def build_comment_rate_service():
    svc = f'{BASE}/comment-rate-service'
    pkg = 'comment_rate_service'
    app = 'reviews'
    module = 'comment_rate_service'

    make_manage(svc, module)
    touch(f'{svc}/{pkg}/__init__.py')
    make_wsgi(svc, pkg, module)
    make_urls_root(svc, pkg, app)
    make_settings(svc, pkg, module, 'review_db', app_name=app)

    touch(f'{svc}/{app}/__init__.py')
    touch(f'{svc}/{app}/migrations/__init__.py')

    write(f'{svc}/{app}/apps.py', """\
from django.apps import AppConfig
class ReviewsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'reviews'
""")

    write(f'{svc}/{app}/models.py', """\
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Review(models.Model):
    book_id = models.IntegerField()
    customer_id = models.IntegerField()
    customer_name = models.CharField(max_length=200)
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True, null=True)
    verified_purchase = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'reviews'
        unique_together = ('book_id', 'customer_id')
        ordering = ['-created_at']

    def __str__(self):
        return f'Review by {self.customer_name} on book {self.book_id} ({self.rating}★)'
""")

    write(f'{svc}/{app}/serializers.py', """\
from rest_framework import serializers
from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = '__all__'


class CreateReviewSerializer(serializers.Serializer):
    book_id = serializers.IntegerField()
    customer_id = serializers.IntegerField()
    customer_name = serializers.CharField(max_length=200)
    rating = serializers.IntegerField(min_value=1, max_value=5)
    comment = serializers.CharField(required=False, allow_blank=True)
""")

    write(f'{svc}/{app}/views.py', """\
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Avg
from .models import Review
from .serializers import ReviewSerializer, CreateReviewSerializer


class BookReviewListView(APIView):
    \"\"\"GET /api/reviews/?book_id=<id>  — list reviews for a book\"\"\"
    def get(self, request):
        book_id = request.query_params.get('book_id')
        qs = Review.objects.filter(book_id=book_id) if book_id else Review.objects.all()
        avg = qs.aggregate(avg_rating=Avg('rating'))['avg_rating']
        return Response({
            'count': qs.count(),
            'average_rating': round(avg, 2) if avg else None,
            'reviews': ReviewSerializer(qs, many=True).data,
        })


class ReviewCreateView(APIView):
    \"\"\"POST /api/reviews/ — add a review\"\"\"
    def post(self, request):
        ser = CreateReviewSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)
        d = ser.validated_data
        review, created = Review.objects.update_or_create(
            book_id=d['book_id'],
            customer_id=d['customer_id'],
            defaults={
                'customer_name': d['customer_name'],
                'rating': d['rating'],
                'comment': d.get('comment', ''),
            }
        )
        st = status.HTTP_201_CREATED if created else status.HTTP_200_OK
        return Response(ReviewSerializer(review).data, status=st)


class ReviewDetailView(APIView):
    \"\"\"GET/DELETE /api/reviews/<pk>/\"\"\"
    def get(self, request, pk):
        try:
            r = Review.objects.get(pk=pk)
        except Review.DoesNotExist:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(ReviewSerializer(r).data)

    def delete(self, request, pk):
        try:
            Review.objects.get(pk=pk).delete()
        except Review.DoesNotExist:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


class BookAverageRatingView(APIView):
    \"\"\"GET /api/reviews/avg/?book_id=<id>\"\"\"
    def get(self, request):
        book_id = request.query_params.get('book_id')
        qs = Review.objects.filter(book_id=book_id) if book_id else Review.objects.all()
        return Response({
            'book_id': book_id,
            'count': qs.count(),
            'average_rating': round(qs.aggregate(avg=Avg('rating'))['avg'] or 0, 2),
        })
""")

    write(f'{svc}/{app}/urls.py', """\
from django.urls import path
from . import views

urlpatterns = [
    path('reviews/', views.BookReviewListView.as_view(), name='review-list'),
    path('reviews/add/', views.ReviewCreateView.as_view(), name='review-create'),
    path('reviews/avg/', views.BookAverageRatingView.as_view(), name='review-avg'),
    path('reviews/<int:pk>/', views.ReviewDetailView.as_view(), name='review-detail'),
]
""")

    write(f'{svc}/{app}/admin.py', """\
from django.contrib import admin
from .models import Review
admin.site.register(Review)
""")

    write(f'{svc}/{app}/migrations/0001_initial.py', """\
from django.db import migrations, models
import django.core.validators


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='Review',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True)),
                ('book_id', models.IntegerField()),
                ('customer_id', models.IntegerField()),
                ('customer_name', models.CharField(max_length=200)),
                ('rating', models.PositiveSmallIntegerField(
                    validators=[django.core.validators.MinValueValidator(1),
                                django.core.validators.MaxValueValidator(5)])),
                ('comment', models.TextField(blank=True, null=True)),
                ('verified_purchase', models.BooleanField(default=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={'db_table': 'reviews', 'ordering': ['-created_at']},
        ),
        migrations.AlterUniqueTogether(name='review', unique_together={('book_id', 'customer_id')}),
    ]
""")
    print("comment-rate-service done")


# ─────────────────────────────────────────────────────────────────────────────
# staff-service  (port 8008)
# ─────────────────────────────────────────────────────────────────────────────
def build_staff_service():
    svc = f'{BASE}/staff-service'
    pkg = 'staff_service'
    app = 'staff'
    module = 'staff_service'

    make_manage(svc, module)
    touch(f'{svc}/{pkg}/__init__.py')
    make_wsgi(svc, pkg, module)
    make_urls_root(svc, pkg, app)
    make_settings(svc, pkg, module, 'staff_db',
                  extra="BOOK_SERVICE_URL = 'http://127.0.0.1:8001'")

    touch(f'{svc}/{app}/__init__.py')
    touch(f'{svc}/{app}/migrations/__init__.py')

    write(f'{svc}/{app}/apps.py', """\
from django.apps import AppConfig
class StaffConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'staff'
""")

    write(f'{svc}/{app}/models.py', """\
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class StaffManager(BaseUserManager):
    def create_user(self, email, name, password=None, **extra_fields):
        email = self.normalize_email(email)
        user = self.model(email=email, name=name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, name, password, **extra_fields)


class Staff(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ('staff', 'Staff'),
        ('senior_staff', 'Senior Staff'),
    ]
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='staff')
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = StaffManager()
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']

    class Meta:
        db_table = 'staff'

    def __str__(self):
        return f'{self.name} ({self.role})'
""")

    write(f'{svc}/{app}/serializers.py', """\
from rest_framework import serializers
from .models import Staff


class StaffSerializer(serializers.ModelSerializer):
    class Meta:
        model = Staff
        exclude = ['password']


class StaffRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = Staff
        fields = ['name', 'email', 'password', 'role']

    def create(self, validated_data):
        return Staff.objects.create_user(**validated_data)


class StaffLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()
""")

    write(f'{svc}/{app}/views.py', """\
import requests
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.hashers import check_password
from django.conf import settings
from .models import Staff
from .serializers import StaffSerializer, StaffRegisterSerializer, StaffLoginSerializer

BOOK_URL = settings.BOOK_SERVICE_URL


class StaffRegisterView(APIView):
    def post(self, request):
        ser = StaffRegisterSerializer(data=request.data)
        if ser.is_valid():
            staff = ser.save()
            return Response(StaffSerializer(staff).data, status=status.HTTP_201_CREATED)
        return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)


class StaffLoginView(APIView):
    def post(self, request):
        ser = StaffLoginSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            staff = Staff.objects.get(email=ser.validated_data['email'])
        except Staff.DoesNotExist:
            return Response({'error': 'Staff not found'}, status=status.HTTP_404_NOT_FOUND)
        if not check_password(ser.validated_data['password'], staff.password):
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        return Response({'message': 'Login successful', 'staff': StaffSerializer(staff).data})


class StaffListView(APIView):
    def get(self, request):
        return Response(StaffSerializer(Staff.objects.all(), many=True).data)


# ── Book management via book-service proxy ──

class StaffBookListView(APIView):
    \"\"\"GET  /api/staff/books/         — list books
       POST /api/staff/books/         — add book\"\"\"
    def get(self, request):
        try:
            r = requests.get(f'{BOOK_URL}/api/books/', params=request.query_params, timeout=5)
            return Response(r.json(), status=r.status_code)
        except Exception:
            return Response({'error': 'book-service unavailable'}, status=503)

    def post(self, request):
        try:
            r = requests.post(f'{BOOK_URL}/api/books/', json=request.data, timeout=5)
            return Response(r.json(), status=r.status_code)
        except Exception:
            return Response({'error': 'book-service unavailable'}, status=503)


class StaffBookDetailView(APIView):
    \"\"\"GET/PUT/DELETE /api/staff/books/<book_id>/\"\"\"
    def get(self, request, book_id):
        try:
            r = requests.get(f'{BOOK_URL}/api/books/{book_id}/', timeout=5)
            return Response(r.json(), status=r.status_code)
        except Exception:
            return Response({'error': 'book-service unavailable'}, status=503)

    def put(self, request, book_id):
        try:
            r = requests.put(f'{BOOK_URL}/api/books/{book_id}/', json=request.data, timeout=5)
            return Response(r.json(), status=r.status_code)
        except Exception:
            return Response({'error': 'book-service unavailable'}, status=503)

    def delete(self, request, book_id):
        try:
            r = requests.delete(f'{BOOK_URL}/api/books/{book_id}/', timeout=5)
            return Response(status=r.status_code)
        except Exception:
            return Response({'error': 'book-service unavailable'}, status=503)


class StaffStockUpdateView(APIView):
    \"\"\"PATCH /api/staff/books/<book_id>/stock/\"\"\"
    def patch(self, request, book_id):
        try:
            r = requests.patch(f'{BOOK_URL}/api/books/{book_id}/stock/', json=request.data, timeout=5)
            return Response(r.json(), status=r.status_code)
        except Exception:
            return Response({'error': 'book-service unavailable'}, status=503)
""")

    write(f'{svc}/{app}/urls.py', """\
from django.urls import path
from . import views

urlpatterns = [
    path('staff/register/', views.StaffRegisterView.as_view()),
    path('staff/login/', views.StaffLoginView.as_view()),
    path('staff/', views.StaffListView.as_view()),
    path('staff/books/', views.StaffBookListView.as_view()),
    path('staff/books/<int:book_id>/', views.StaffBookDetailView.as_view()),
    path('staff/books/<int:book_id>/stock/', views.StaffStockUpdateView.as_view()),
]
""")

    write(f'{svc}/{app}/admin.py', """\
from django.contrib import admin
from .models import Staff
admin.site.register(Staff)
""")

    write(f'{svc}/{app}/migrations/0001_initial.py', """\
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='Staff',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True)),
                ('password', models.CharField(max_length=128)),
                ('last_login', models.DateTimeField(blank=True, null=True)),
                ('is_superuser', models.BooleanField(default=False)),
                ('name', models.CharField(max_length=200)),
                ('email', models.EmailField(unique=True)),
                ('role', models.CharField(default='staff', max_length=20)),
                ('is_active', models.BooleanField(default=True)),
                ('is_staff', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={'db_table': 'staff'},
        ),
    ]
""")
    print("staff-service done")


# ─────────────────────────────────────────────────────────────────────────────
# manager-service  (port 8009)
# ─────────────────────────────────────────────────────────────────────────────
def build_manager_service():
    svc = f'{BASE}/manager-service'
    pkg = 'manager_service'
    app = 'manager'
    module = 'manager_service'

    extra = """\
BOOK_SERVICE_URL     = 'http://127.0.0.1:8001'
CART_SERVICE_URL     = 'http://127.0.0.1:8002'
CUSTOMER_SERVICE_URL = 'http://127.0.0.1:8003'
ORDER_SERVICE_URL    = 'http://127.0.0.1:8004'
PAY_SERVICE_URL      = 'http://127.0.0.1:8005'
SHIP_SERVICE_URL     = 'http://127.0.0.1:8006'
REVIEW_SERVICE_URL   = 'http://127.0.0.1:8007'
STAFF_SERVICE_URL    = 'http://127.0.0.1:8008'
"""
    make_manage(svc, module)
    touch(f'{svc}/{pkg}/__init__.py')
    make_wsgi(svc, pkg, module)
    make_urls_root(svc, pkg, app)
    make_settings(svc, pkg, module, 'manager_db', extra=extra)

    touch(f'{svc}/{app}/__init__.py')
    touch(f'{svc}/{app}/migrations/__init__.py')

    write(f'{svc}/{app}/apps.py', """\
from django.apps import AppConfig
class ManagerConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'manager'
""")

    write(f'{svc}/{app}/models.py', """\
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class ManagerUserManager(BaseUserManager):
    def create_user(self, email, name, password=None, **extra):
        user = self.model(email=self.normalize_email(email), name=name, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, password=None, **extra):
        extra.setdefault('is_staff', True)
        extra.setdefault('is_superuser', True)
        return self.create_user(email, name, password, **extra)


class ManagerUser(AbstractBaseUser, PermissionsMixin):
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ManagerUserManager()
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']

    class Meta:
        db_table = 'managers'
""")

    write(f'{svc}/{app}/serializers.py', """\
from rest_framework import serializers
from .models import ManagerUser


class ManagerSerializer(serializers.ModelSerializer):
    class Meta:
        model = ManagerUser
        exclude = ['password']


class ManagerRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = ManagerUser
        fields = ['name', 'email', 'password']

    def create(self, validated_data):
        return ManagerUser.objects.create_user(**validated_data)


class ManagerLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()
""")

    write(f'{svc}/{app}/views.py', """\
import requests
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.hashers import check_password
from django.conf import settings
from .models import ManagerUser
from .serializers import ManagerSerializer, ManagerRegisterSerializer, ManagerLoginSerializer


class ManagerRegisterView(APIView):
    def post(self, request):
        ser = ManagerRegisterSerializer(data=request.data)
        if ser.is_valid():
            return Response(ManagerSerializer(ser.save()).data, status=status.HTTP_201_CREATED)
        return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)


class ManagerLoginView(APIView):
    def post(self, request):
        ser = ManagerLoginSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            mgr = ManagerUser.objects.get(email=ser.validated_data['email'])
        except ManagerUser.DoesNotExist:
            return Response({'error': 'Manager not found'}, status=status.HTTP_404_NOT_FOUND)
        if not check_password(ser.validated_data['password'], mgr.password):
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        return Response({'message': 'Login successful', 'manager': ManagerSerializer(mgr).data})


def _fetch(url):
    try:
        r = requests.get(url, timeout=5)
        return r.json() if r.status_code == 200 else []
    except Exception:
        return []


class DashboardView(APIView):
    \"\"\"GET /api/manager/dashboard/ — aggregate stats\"\"\"
    def get(self, request):
        orders = _fetch(f"{settings.ORDER_SERVICE_URL}/api/orders/list/")
        customers = _fetch(f"{settings.CUSTOMER_SERVICE_URL}/api/customers/")
        books = _fetch(f"{settings.BOOK_SERVICE_URL}/api/books/")
        return Response({
            'total_orders': len(orders),
            'total_customers': len(customers),
            'total_books': len(books),
            'recent_orders': orders[:5] if isinstance(orders, list) else [],
        })


class ManagerOrderListView(APIView):
    \"\"\"GET /api/manager/orders/\"\"\"
    def get(self, request):
        return Response(_fetch(f"{settings.ORDER_SERVICE_URL}/api/orders/list/"))


class ManagerCustomerListView(APIView):
    \"\"\"GET /api/manager/customers/\"\"\"
    def get(self, request):
        return Response(_fetch(f"{settings.CUSTOMER_SERVICE_URL}/api/customers/"))


class ManagerStaffListView(APIView):
    \"\"\"GET /api/manager/staff/\"\"\"
    def get(self, request):
        return Response(_fetch(f"{settings.STAFF_SERVICE_URL}/api/staff/"))
""")

    write(f'{svc}/{app}/urls.py', """\
from django.urls import path
from . import views

urlpatterns = [
    path('manager/register/', views.ManagerRegisterView.as_view()),
    path('manager/login/', views.ManagerLoginView.as_view()),
    path('manager/dashboard/', views.DashboardView.as_view()),
    path('manager/orders/', views.ManagerOrderListView.as_view()),
    path('manager/customers/', views.ManagerCustomerListView.as_view()),
    path('manager/staff/', views.ManagerStaffListView.as_view()),
]
""")

    write(f'{svc}/{app}/admin.py', """\
from django.contrib import admin
from .models import ManagerUser
admin.site.register(ManagerUser)
""")

    write(f'{svc}/{app}/migrations/0001_initial.py', """\
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='ManagerUser',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True)),
                ('password', models.CharField(max_length=128)),
                ('last_login', models.DateTimeField(blank=True, null=True)),
                ('is_superuser', models.BooleanField(default=False)),
                ('name', models.CharField(max_length=200)),
                ('email', models.EmailField(unique=True)),
                ('is_active', models.BooleanField(default=True)),
                ('is_staff', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={'db_table': 'managers'},
        ),
    ]
""")
    print("manager-service done")


# ─────────────────────────────────────────────────────────────────────────────
# catalog-service  (port 8010)
# ─────────────────────────────────────────────────────────────────────────────
def build_catalog_service():
    svc = f'{BASE}/catalog-service'
    pkg = 'catalog_service'
    app = 'catalog'
    module = 'catalog_service'

    make_manage(svc, module)
    touch(f'{svc}/{pkg}/__init__.py')
    make_wsgi(svc, pkg, module)
    make_urls_root(svc, pkg, app)
    make_settings(svc, pkg, module, 'catalog_db',
                  extra="BOOK_SERVICE_URL = 'http://127.0.0.1:8001'\nREVIEW_SERVICE_URL = 'http://127.0.0.1:8007'")

    touch(f'{svc}/{app}/__init__.py')
    touch(f'{svc}/{app}/migrations/__init__.py')

    write(f'{svc}/{app}/apps.py', """\
from django.apps import AppConfig
class CatalogConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'catalog'
""")

    write(f'{svc}/{app}/models.py', """\
# Catalog service aggregates data from book-service and review-service.
# No local DB models are strictly needed; using Django's ORM only for
# any persisted catalogue metadata if required in the future.
from django.db import models


class FeaturedBook(models.Model):
    \"\"\"Admin-curated featured books (book_id reference).\"\"\"
    book_id = models.IntegerField(unique=True)
    display_order = models.PositiveIntegerField(default=0)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'featured_books'
        ordering = ['display_order']

    def __str__(self):
        return f'Featured book #{self.book_id}'
""")

    write(f'{svc}/{app}/serializers.py', """\
from rest_framework import serializers
from .models import FeaturedBook


class FeaturedBookSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeaturedBook
        fields = '__all__'
""")

    write(f'{svc}/{app}/views.py', """\
import requests
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from .models import FeaturedBook
from .serializers import FeaturedBookSerializer

BOOK_URL   = settings.BOOK_SERVICE_URL
REVIEW_URL = settings.REVIEW_SERVICE_URL


def _get_book(book_id):
    try:
        r = requests.get(f'{BOOK_URL}/api/books/{book_id}/', timeout=5)
        return r.json() if r.status_code == 200 else None
    except Exception:
        return None


def _get_avg_rating(book_id):
    try:
        r = requests.get(f'{REVIEW_URL}/api/reviews/avg/', params={'book_id': book_id}, timeout=5)
        return r.json() if r.status_code == 200 else {}
    except Exception:
        return {}


class CatalogBookListView(APIView):
    \"\"\"GET /api/catalog/books/ — books with ratings\"\"\"
    def get(self, request):
        params = request.query_params.dict()
        try:
            r = requests.get(f'{BOOK_URL}/api/books/', params=params, timeout=5)
            books = r.json() if r.status_code == 200 else []
        except Exception:
            books = []
        return Response(books)


class CatalogBookDetailView(APIView):
    \"\"\"GET /api/catalog/books/<book_id>/ — book + avg rating\"\"\"
    def get(self, request, book_id):
        book = _get_book(book_id)
        if not book:
            return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
        rating_info = _get_avg_rating(book_id)
        book['average_rating'] = rating_info.get('average_rating')
        book['review_count'] = rating_info.get('count', 0)
        return Response(book)


class CatalogCategoriesView(APIView):
    \"\"\"GET /api/catalog/categories/\"\"\"
    def get(self, request):
        try:
            r = requests.get(f'{BOOK_URL}/api/categories/', timeout=5)
            return Response(r.json() if r.status_code == 200 else [])
        except Exception:
            return Response([])


class FeaturedBooksView(APIView):
    \"\"\"GET /api/catalog/featured/  POST /api/catalog/featured/\"\"\"
    def get(self, request):
        featured = FeaturedBook.objects.all()
        result = []
        for fb in featured:
            book = _get_book(fb.book_id)
            if book:
                book['display_order'] = fb.display_order
                result.append(book)
        return Response(result)

    def post(self, request):
        ser = FeaturedBookSerializer(data=request.data)
        if ser.is_valid():
            ser.save()
            return Response(ser.data, status=status.HTTP_201_CREATED)
        return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)
""")

    write(f'{svc}/{app}/urls.py', """\
from django.urls import path
from . import views

urlpatterns = [
    path('catalog/books/', views.CatalogBookListView.as_view()),
    path('catalog/books/<int:book_id>/', views.CatalogBookDetailView.as_view()),
    path('catalog/categories/', views.CatalogCategoriesView.as_view()),
    path('catalog/featured/', views.FeaturedBooksView.as_view()),
]
""")

    write(f'{svc}/{app}/admin.py', """\
from django.contrib import admin
from .models import FeaturedBook
admin.site.register(FeaturedBook)
""")

    write(f'{svc}/{app}/migrations/0001_initial.py', """\
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='FeaturedBook',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True)),
                ('book_id', models.IntegerField(unique=True)),
                ('display_order', models.PositiveIntegerField(default=0)),
                ('added_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={'db_table': 'featured_books', 'ordering': ['display_order']},
        ),
    ]
""")
    print("catalog-service done")


# ─────────────────────────────────────────────────────────────────────────────
# recommender-ai-service  (port 8011)
# ─────────────────────────────────────────────────────────────────────────────
def build_recommender_service():
    svc = f'{BASE}/recommender-ai-service'
    pkg = 'recommender_service'
    app = 'recommender'
    module = 'recommender_service'

    extra = """\
BOOK_SERVICE_URL   = 'http://127.0.0.1:8001'
ORDER_SERVICE_URL  = 'http://127.0.0.1:8004'
REVIEW_SERVICE_URL = 'http://127.0.0.1:8007'
"""
    make_manage(svc, module)
    touch(f'{svc}/{pkg}/__init__.py')
    make_wsgi(svc, pkg, module)
    make_urls_root(svc, pkg, app)
    make_settings(svc, pkg, module, 'recommender_db', extra=extra)

    touch(f'{svc}/{app}/__init__.py')
    touch(f'{svc}/{app}/migrations/__init__.py')

    write(f'{svc}/{app}/apps.py', """\
from django.apps import AppConfig
class RecommenderConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'recommender'
""")

    write(f'{svc}/{app}/models.py', """\
# No persistent model needed - recommendations are computed at request time.
from django.db import models


class RecommendationLog(models.Model):
    \"\"\"Audit log of recommendations served.\"\"\"
    customer_id = models.IntegerField()
    recommended_book_ids = models.JSONField(default=list)
    strategy = models.CharField(max_length=50, default='top_rated')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'recommendation_logs'
        ordering = ['-created_at']
""")

    write(f'{svc}/{app}/serializers.py', """\
from rest_framework import serializers
from .models import RecommendationLog


class RecommendationLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecommendationLog
        fields = '__all__'
""")

    write(f'{svc}/{app}/views.py', """\
import requests
from collections import Counter
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from .models import RecommendationLog

BOOK_URL   = settings.BOOK_SERVICE_URL
ORDER_URL  = settings.ORDER_SERVICE_URL
REVIEW_URL = settings.REVIEW_SERVICE_URL


def _fetch(url, params=None):
    try:
        r = requests.get(url, params=params, timeout=5)
        return r.json() if r.status_code == 200 else []
    except Exception:
        return []


class TopRatedRecommendationView(APIView):
    \"\"\"GET /api/recommend/top-rated/?limit=10
    Returns books sorted by average rating.\"\"\"
    def get(self, request):
        limit = int(request.query_params.get('limit', 10))
        books = _fetch(f'{BOOK_URL}/api/books/')
        if not isinstance(books, list):
            return Response([])
        rated = []
        for book in books:
            avg_data = _fetch(f'{REVIEW_URL}/api/reviews/avg/', params={'book_id': book['id']})
            avg = avg_data.get('average_rating', 0) or 0
            count = avg_data.get('count', 0) or 0
            rated.append({**book, 'average_rating': avg, 'review_count': count})
        rated.sort(key=lambda b: (b['average_rating'], b['review_count']), reverse=True)
        return Response(rated[:limit])


class PersonalizedRecommendationView(APIView):
    \"\"\"GET /api/recommend/for-customer/<customer_id>/
    Recommends books from categories the customer has purchased most.\"\"\"
    def get(self, request, customer_id):
        limit = int(request.query_params.get('limit', 8))

        # Get customer order history
        orders = _fetch(f'{ORDER_URL}/api/orders/list/', params={'customer_id': customer_id})
        if not isinstance(orders, list):
            orders = []

        # Count purchased book_ids
        purchased_ids = set()
        for order in orders:
            for item in order.get('items', []):
                purchased_ids.add(item['book_id'])

        # Fetch all books
        all_books = _fetch(f'{BOOK_URL}/api/books/')
        if not isinstance(all_books, list):
            return Response([])

        # Filter out already purchased
        not_purchased = [b for b in all_books if b['id'] not in purchased_ids]

        # Attach ratings
        result = []
        for book in not_purchased:
            avg_data = _fetch(f'{REVIEW_URL}/api/reviews/avg/', params={'book_id': book['id']})
            avg = avg_data.get('average_rating', 0) or 0
            result.append({**book, 'average_rating': avg})

        result.sort(key=lambda b: b['average_rating'], reverse=True)

        # Log
        RecommendationLog.objects.create(
            customer_id=customer_id,
            recommended_book_ids=[b['id'] for b in result[:limit]],
            strategy='personalized',
        )

        return Response(result[:limit])


class SimilarBooksView(APIView):
    \"\"\"GET /api/recommend/similar/<book_id>/ — books in the same category\"\"\"
    def get(self, request, book_id):
        limit = int(request.query_params.get('limit', 6))
        book = _fetch(f'{BOOK_URL}/api/books/{book_id}/')
        if not book or not isinstance(book, dict):
            return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
        cat_id = book.get('category')
        if not cat_id:
            return Response([])
        all_books = _fetch(f'{BOOK_URL}/api/books/', params={'category': cat_id})
        similar = [b for b in all_books if b['id'] != int(book_id)]
        return Response(similar[:limit])
""")

    write(f'{svc}/{app}/urls.py', """\
from django.urls import path
from . import views

urlpatterns = [
    path('recommend/top-rated/', views.TopRatedRecommendationView.as_view()),
    path('recommend/for-customer/<int:customer_id>/', views.PersonalizedRecommendationView.as_view()),
    path('recommend/similar/<int:book_id>/', views.SimilarBooksView.as_view()),
]
""")

    write(f'{svc}/{app}/admin.py', """\
from django.contrib import admin
from .models import RecommendationLog
admin.site.register(RecommendationLog)
""")

    write(f'{svc}/{app}/migrations/0001_initial.py', """\
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='RecommendationLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True)),
                ('customer_id', models.IntegerField()),
                ('recommended_book_ids', models.JSONField(default=list)),
                ('strategy', models.CharField(default='top_rated', max_length=50)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={'db_table': 'recommendation_logs', 'ordering': ['-created_at']},
        ),
    ]
""")
    print("recommender-ai-service done")


if __name__ == '__main__':
    build_pay_service()
    build_ship_service()
    build_comment_rate_service()
    build_staff_service()
    build_manager_service()
    build_catalog_service()
    build_recommender_service()
    print("\nAll services scaffolded successfully!")
