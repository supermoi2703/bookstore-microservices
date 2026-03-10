# Catalog service aggregates data from book-service and review-service.
# No local DB models are strictly needed; using Django's ORM only for
# any persisted catalogue metadata if required in the future.
from django.db import models


class FeaturedBook(models.Model):
    """Admin-curated featured books (book_id reference)."""
    book_id = models.IntegerField(unique=True)
    display_order = models.PositiveIntegerField(default=0)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'featured_books'
        ordering = ['display_order']

    def __str__(self):
        return f'Featured book #{self.book_id}'
