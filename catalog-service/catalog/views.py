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
    """GET /api/catalog/books/ — books with ratings"""
    def get(self, request):
        params = request.query_params.dict()
        try:
            r = requests.get(f'{BOOK_URL}/api/books/', params=params, timeout=5)
            books = r.json() if r.status_code == 200 else []
        except Exception:
            books = []
        return Response(books)


class CatalogBookDetailView(APIView):
    """GET /api/catalog/books/<book_id>/ — book + avg rating"""
    def get(self, request, book_id):
        book = _get_book(book_id)
        if not book:
            return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
        rating_info = _get_avg_rating(book_id)
        book['average_rating'] = rating_info.get('average_rating')
        book['review_count'] = rating_info.get('count', 0)
        return Response(book)


class CatalogCategoriesView(APIView):
    """GET /api/catalog/categories/"""
    def get(self, request):
        try:
            r = requests.get(f'{BOOK_URL}/api/categories/', timeout=5)
            return Response(r.json() if r.status_code == 200 else [])
        except Exception:
            return Response([])


class FeaturedBooksView(APIView):
    """GET /api/catalog/featured/  POST /api/catalog/featured/"""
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
