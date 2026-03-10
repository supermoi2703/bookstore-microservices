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
