from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Avg
from .models import Review
from .serializers import ReviewSerializer, CreateReviewSerializer


class BookReviewListView(APIView):
    """GET /api/reviews/?book_id=<id>  — list reviews for a book"""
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
    """POST /api/reviews/ — add a review"""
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
    """GET/DELETE /api/reviews/<pk>/"""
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
    """GET /api/reviews/avg/?book_id=<id>"""
    def get(self, request):
        book_id = request.query_params.get('book_id')
        qs = Review.objects.filter(book_id=book_id) if book_id else Review.objects.all()
        return Response({
            'book_id': book_id,
            'count': qs.count(),
            'average_rating': round(qs.aggregate(avg=Avg('rating'))['avg'] or 0, 2),
        })
