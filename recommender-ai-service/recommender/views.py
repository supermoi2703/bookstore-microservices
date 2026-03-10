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
    """GET /api/recommend/top-rated/?limit=10
    Returns books sorted by average rating."""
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
    """GET /api/recommend/for-customer/<customer_id>/
    Recommends books from categories the customer has purchased most."""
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
    """GET /api/recommend/similar/<book_id>/ — books in the same category"""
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
