import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-gateway-secret-key-bookstore-2025'

DEBUG = True

ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'store',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'gateway_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'gateway_project.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Ho_Chi_Minh'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

SESSION_ENGINE = 'django.contrib.sessions.backends.db'
SESSION_COOKIE_AGE = 86400  # 1 day

# Microservice URLs
CUSTOMER_SERVICE_URL    = os.environ.get('CUSTOMER_SERVICE_URL', 'http://customer:8000')
BOOK_SERVICE_URL        = os.environ.get('BOOK_SERVICE_URL', 'http://book:8000')
CART_SERVICE_URL        = os.environ.get('CART_SERVICE_URL', 'http://cart:8000')
ORDER_SERVICE_URL       = os.environ.get('ORDER_SERVICE_URL', 'http://order:8000')
PAY_SERVICE_URL         = os.environ.get('PAY_SERVICE_URL', 'http://pay:8000')
SHIP_SERVICE_URL        = os.environ.get('SHIP_SERVICE_URL', 'http://ship:8000')
REVIEW_SERVICE_URL      = os.environ.get('REVIEW_SERVICE_URL', 'http://review:8000')
STAFF_SERVICE_URL       = os.environ.get('STAFF_SERVICE_URL', 'http://staff:8000')
MANAGER_SERVICE_URL     = os.environ.get('MANAGER_SERVICE_URL', 'http://manager:8000')
CATALOG_SERVICE_URL     = os.environ.get('CATALOG_SERVICE_URL', 'http://catalog:8000')
RECOMMENDER_SERVICE_URL = os.environ.get('RECOMMENDER_SERVICE_URL', 'http://recommender:8000')
