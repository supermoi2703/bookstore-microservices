# No persistent model needed - recommendations are computed at request time.
from django.db import models


class RecommendationLog(models.Model):
    """Audit log of recommendations served."""
    customer_id = models.IntegerField()
    recommended_book_ids = models.JSONField(default=list)
    strategy = models.CharField(max_length=50, default='top_rated')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'recommendation_logs'
        ordering = ['-created_at']
