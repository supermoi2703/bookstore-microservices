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
    """GET  /api/staff/books/         — list books
       POST /api/staff/books/         — add book"""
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
    """GET/PUT/DELETE /api/staff/books/<book_id>/"""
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
    """PATCH /api/staff/books/<book_id>/stock/"""
    def patch(self, request, book_id):
        try:
            r = requests.patch(f'{BOOK_URL}/api/books/{book_id}/stock/', json=request.data, timeout=5)
            return Response(r.json(), status=r.status_code)
        except Exception:
            return Response({'error': 'book-service unavailable'}, status=503)
