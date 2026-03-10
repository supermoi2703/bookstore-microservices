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
    """GET /api/manager/dashboard/ — aggregate stats"""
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
    """GET /api/manager/orders/"""
    def get(self, request):
        return Response(_fetch(f"{settings.ORDER_SERVICE_URL}/api/orders/list/"))


class ManagerCustomerListView(APIView):
    """GET /api/manager/customers/"""
    def get(self, request):
        return Response(_fetch(f"{settings.CUSTOMER_SERVICE_URL}/api/customers/"))


class ManagerStaffListView(APIView):
    """GET /api/manager/staff/"""
    def get(self, request):
        return Response(_fetch(f"{settings.STAFF_SERVICE_URL}/api/staff/"))
