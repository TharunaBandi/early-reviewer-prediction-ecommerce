"""Early reviewer logic.

1. mark_early_reviewers(): for every product/business, sort its reviews by date
   and flag the first N percent as early reviews.
2. build_prediction_report(): use the early reviews' sentiment to predict
   whether the item will be well rated by later reviewers, then check that
   prediction against the later reviews' real average star rating.
3. build_reviewer_prediction_report(): predict whether a reviewer's next review
   will be an early review, from how often their past reviews were early.
"""
import math

from django.db.models import Avg, Count

from admins.models import DatasetReview


def mark_early_reviewers(source=None, percent=10, min_reviews=10):
    """Flag the first `percent`% of each item's reviews (by date) as early.

    Items with fewer than `min_reviews` reviews are skipped.
    Returns (items_marked, reviews_flagged_as_early).
    """
    reviews = DatasetReview.objects.all()
    if source:
        reviews = reviews.filter(source=source)

    reviews.update(is_early=False)

    items = (reviews.values('source', 'item_id')
                    .annotate(total=Count('id'))
                    .filter(total__gte=min_reviews))

    items_marked, early_total = 0, 0
    for item in items:
        early_count = max(1, math.ceil(item['total'] * percent / 100))
        early_ids = list(
            DatasetReview.objects
            .filter(source=item['source'], item_id=item['item_id'])
            .order_by('review_date', 'id')
            .values_list('id', flat=True)[:early_count]
        )
        DatasetReview.objects.filter(id__in=early_ids).update(is_early=True)
        items_marked += 1
        early_total += len(early_ids)

    return items_marked, early_total


def build_prediction_report(source=None, min_reviews=10, good_rating=3.5):
    """Predict each item's later rating from its early reviewers' sentiment.

    Prediction: if at least 50% of early reviews are positive -> 'Well rated',
    otherwise 'Poorly rated'.
    Actual: average star rating of the later (non-early) reviews,
    'Well rated' if it is >= good_rating.
    """
    reviews = DatasetReview.objects.all()
    if source:
        reviews = reviews.filter(source=source)

    items = (reviews.values('source', 'item_id')
                    .annotate(total=Count('id'))
                    .filter(total__gte=min_reviews)
                    .order_by('-total'))

    rows = []
    for item in items:
        item_reviews = reviews.filter(source=item['source'], item_id=item['item_id'])
        early = item_reviews.filter(is_early=True)
        later = item_reviews.filter(is_early=False)

        early_count = early.count()
        later_count = later.count()
        if early_count == 0 or later_count == 0:
            continue    # run mark_early_reviewers first

        early_positive = early.filter(sentiment='positive').count()
        early_positive_pct = round(early_positive * 100.0 / early_count, 1)
        later_avg_rating = round(later.aggregate(avg=Avg('rating'))['avg'], 2)

        predicted = 'Well rated' if early_positive_pct >= 50 else 'Poorly rated'
        actual = 'Well rated' if later_avg_rating >= good_rating else 'Poorly rated'

        rows.append({
            'source': item['source'],
            'item_id': item['item_id'],
            'total': item['total'],
            'early_count': early_count,
            'early_positive_pct': early_positive_pct,
            'later_avg_rating': later_avg_rating,
            'predicted': predicted,
            'actual': actual,
            'correct': predicted == actual,
        })

    correct = sum(1 for r in rows if r['correct'])
    accuracy = round(correct * 100.0 / len(rows), 1) if rows else 0

    return {
        'rows': rows,
        'items': len(rows),
        'correct': correct,
        'accuracy': accuracy,
    }


def build_reviewer_prediction_report(source=None, min_reviews=3, threshold=50):
    """Predict whether a reviewer will be an EARLY reviewer on their next review.

    For every reviewer with at least `min_reviews` reviews (sorted by date):
      - history = all reviews except the latest one
      - early_pct = % of the history reviews that were early reviews
      - prediction: the latest review will be early if early_pct >= threshold
      - actual: whether the latest review really is an early review
    Accuracy = correct predictions / reviewers evaluated.
    Run mark_early_reviewers first so the is_early flags are set.
    """
    reviews = DatasetReview.objects.exclude(reviewer_id='')
    if source:
        reviews = reviews.filter(source=source)

    repeat_reviewers = (reviews.values('source', 'reviewer_id')
                               .annotate(total=Count('id'))
                               .filter(total__gte=min_reviews))
    keys = {(r['source'], r['reviewer_id']) for r in repeat_reviewers}

    # Load each repeat reviewer's reviews in date order, grouped by reviewer
    history = {}
    rows_qs = (reviews.order_by('source', 'reviewer_id', 'review_date', 'id')
                      .values_list('source', 'reviewer_id', 'is_early'))
    for src, reviewer, is_early in rows_qs:
        if (src, reviewer) in keys:
            history.setdefault((src, reviewer), []).append(is_early)

    rows = []
    for (src, reviewer), flags in history.items():
        past, latest = flags[:-1], flags[-1]
        past_early_pct = round(sum(past) * 100.0 / len(past), 1)
        predicted_early = past_early_pct >= threshold
        rows.append({
            'source': src,
            'reviewer_id': reviewer,
            'total': len(flags),
            'past_early_pct': past_early_pct,
            'predicted': 'Early' if predicted_early else 'Not early',
            'actual': 'Early' if latest else 'Not early',
            'correct': predicted_early == latest,
        })

    rows.sort(key=lambda r: (-r['past_early_pct'], -r['total']))
    correct = sum(1 for r in rows if r['correct'])
    accuracy = round(correct * 100.0 / len(rows), 1) if rows else 0

    return {
        'rows': rows,
        'reviewers': len(rows),
        'predicted_early': sum(1 for r in rows if r['predicted'] == 'Early'),
        'actual_early': sum(1 for r in rows if r['actual'] == 'Early'),
        'correct': correct,
        'accuracy': accuracy,
    }
