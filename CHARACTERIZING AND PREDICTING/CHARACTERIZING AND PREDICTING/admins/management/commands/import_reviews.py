"""Import Amazon or Yelp reviews from a CSV file into the DatasetReview table.

Examples:
    python manage.py import_reviews --source amazon --file Reviews.csv --limit 20000
    python manage.py import_reviews --source yelp --file yelp.csv

Default column names match:
  - Amazon Fine Food Reviews (Kaggle): ProductId, UserId, Score, Time, Text
  - Yelp reviews CSV (Kaggle yelp.csv): business_id, user_id, stars, date, text
Use the --*-col options if your CSV uses different column names.
"""
import csv
from datetime import datetime

from django.core.management.base import BaseCommand, CommandError

from admins.models import DatasetReview
from user.sentiment import get_sentiment

PRESETS = {
    'amazon': {'item': 'ProductId', 'reviewer': 'UserId', 'rating': 'Score',
               'date': 'Time', 'text': 'Text'},
    'yelp':   {'item': 'business_id', 'reviewer': 'user_id', 'rating': 'stars',
               'date': 'date', 'text': 'text'},
}

DATE_FORMATS = ('%Y-%m-%d', '%Y-%m-%d %H:%M:%S', '%d-%m-%Y', '%m/%d/%Y', '%Y-%m-%dT%H:%M:%SZ')


def parse_date(value):
    value = (value or '').strip()
    if value.isdigit():                       # Unix timestamp (Amazon 'Time')
        return datetime.utcfromtimestamp(int(value)).date()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass
    raise ValueError('Unrecognised date: %r' % value)


class Command(BaseCommand):
    help = 'Import Amazon or Yelp reviews from a CSV file and tag their sentiment.'

    def add_arguments(self, parser):
        parser.add_argument('--source', required=True, choices=PRESETS.keys())
        parser.add_argument('--file', required=True, help='Path to the CSV file')
        parser.add_argument('--limit', type=int, default=0, help='Max rows to import (0 = all)')
        parser.add_argument('--clear', action='store_true', help='Delete existing rows for this source first')
        for col in ('item', 'reviewer', 'rating', 'date', 'text'):
            parser.add_argument('--%s-col' % col, dest='%s_col' % col, default=None)

    def handle(self, *args, **opts):
        source = opts['source']
        cols = dict(PRESETS[source])
        for col in cols:
            if opts.get('%s_col' % col):
                cols[col] = opts['%s_col' % col]

        if opts['clear']:
            deleted, _ = DatasetReview.objects.filter(source=source).delete()
            self.stdout.write('Deleted %d existing %s reviews' % (deleted, source))

        try:
            f = open(opts['file'], encoding='utf-8', errors='ignore', newline='')
        except OSError as e:
            raise CommandError(str(e))

        batch, imported, skipped = [], 0, 0
        with f:
            reader = csv.DictReader(f)
            missing = [c for c in cols.values() if c not in (reader.fieldnames or [])]
            if missing:
                raise CommandError('Columns not found in CSV: %s. Found: %s'
                                   % (missing, reader.fieldnames))

            for row in reader:
                try:
                    text = row[cols['text']].strip()
                    if not text:
                        raise ValueError('empty review')
                    batch.append(DatasetReview(
                        source=source,
                        item_id=row[cols['item']].strip()[:100],
                        reviewer_id=row[cols['reviewer']].strip()[:200],
                        rating=float(row[cols['rating']]),
                        review_text=text,
                        review_date=parse_date(row[cols['date']]),
                        sentiment=get_sentiment(text),
                    ))
                except (ValueError, KeyError):
                    skipped += 1
                    continue

                if len(batch) >= 1000:
                    DatasetReview.objects.bulk_create(batch)
                    imported += len(batch)
                    batch = []
                    self.stdout.write('  imported %d...' % imported)

                if opts['limit'] and imported + len(batch) >= opts['limit']:
                    break

        if batch:
            DatasetReview.objects.bulk_create(batch)
            imported += len(batch)

        self.stdout.write(self.style.SUCCESS(
            'Imported %d %s reviews (%d rows skipped)' % (imported, source, skipped)))
