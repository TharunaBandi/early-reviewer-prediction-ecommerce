from django.db import models

from admins.choises import CHOICES


class Prodcuts(models.Model):
    product_name = models.CharField(max_length=200,choices=CHOICES)
    version_name = models.CharField(max_length=200)
    vendor_name = models.CharField(max_length=200)
    color = models.CharField(max_length=200)
    price = models.FloatField(max_length=200)
    featuers = models.CharField(max_length=200)
    images = models.FileField()

class DatasetReview(models.Model):
    """A review imported from a public dataset (Amazon or Yelp)."""
    SOURCE_CHOICES = (
        ('amazon', 'Amazon'),
        ('yelp', 'Yelp'),
    )
    SENTIMENT_CHOICES = (
        ('positive', 'positive'),
        ('negative', 'negative'),
        ('neutral', 'neutral'),
    )

    source = models.CharField(max_length=10, choices=SOURCE_CHOICES)
    item_id = models.CharField(max_length=100)          # Amazon ProductId / Yelp business_id
    reviewer_id = models.CharField(max_length=200, blank=True)
    rating = models.FloatField()                        # star rating 1-5
    review_text = models.TextField()
    review_date = models.DateField()
    sentiment = models.CharField(max_length=10, choices=SENTIMENT_CHOICES)
    is_early = models.BooleanField(default=False)       # set by mark_early_reviewers

    class Meta:
        indexes = [
            models.Index(fields=['source', 'item_id']),
            models.Index(fields=['review_date']),
        ]

    def __str__(self):
        return '%s | %s | %s' % (self.source, self.item_id, self.review_date)
