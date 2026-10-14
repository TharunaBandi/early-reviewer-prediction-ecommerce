"""Flag the first N% of each product's/business's reviews as early reviews.

Example:
    python manage.py mark_early_reviewers --percent 10 --min-reviews 10
"""
from django.core.management.base import BaseCommand

from admins.early_reviewers import mark_early_reviewers


class Command(BaseCommand):
    help = 'Mark early reviewers (first N percent of reviews per item, by date).'

    def add_arguments(self, parser):
        parser.add_argument('--source', choices=('amazon', 'yelp'), default=None)
        parser.add_argument('--percent', type=int, default=10)
        parser.add_argument('--min-reviews', dest='min_reviews', type=int, default=10)

    def handle(self, *args, **opts):
        items, early = mark_early_reviewers(opts['source'], opts['percent'], opts['min_reviews'])
        self.stdout.write(self.style.SUCCESS(
            'Marked %d early reviews across %d items' % (early, items)))
