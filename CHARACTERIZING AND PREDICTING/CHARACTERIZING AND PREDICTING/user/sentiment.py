import re

from user.words import positive_words, negative_words, negated_phrases


def _count(phrases, text):
    """Count how many times any of the phrases appears as a whole word/phrase."""
    total = 0
    for phrase in phrases:
        total += len(re.findall(r'\b' + re.escape(phrase) + r'\b', text))
    return total


def get_sentiment(review_text):
    """Return 'positive', 'negative' or 'neutral' for a review.

    Rule-based: count positive and negative keywords and compare.
    Negated phrases such as 'not good' are counted as negative and removed
    first, so 'good' inside 'not good' is not counted as positive.
    """
    text = (review_text or '').lower()

    neg = _count(negated_phrases, text)
    for phrase in negated_phrases:
        text = re.sub(r'\b' + re.escape(phrase) + r'\b', ' ', text)

    pos = _count(positive_words, text)
    neg += _count(negative_words, text)

    if pos > neg:
        return 'positive'
    if neg > pos:
        return 'negative'
    return 'neutral'
