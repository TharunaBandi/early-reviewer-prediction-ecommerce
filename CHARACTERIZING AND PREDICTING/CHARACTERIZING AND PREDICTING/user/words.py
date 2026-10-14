# Keyword lists used for rule-based (lexicon) sentiment tagging.
# Phrases are matched as whole words/phrases on the lower-cased review text.

positive_words = (
    'good', 'great', 'better', 'best', 'very good', 'nice', 'very nice', 'well',
    'cheap', 'very well', 'super', 'awesome', 'worth buying', 'worth',
    'excellent', 'amazing', 'love', 'loved', 'perfect', 'happy', 'recommend',
    'delicious', 'tasty', 'fresh', 'friendly', 'fantastic', 'satisfied',
)

negative_words = (
    'poor', 'bad', 'very bad', 'worst', 'very worst', 'waste', 'waste of money',
    'costly', 'cheat', 'terrible', 'awful', 'horrible', 'disappointed',
    'disappointing', 'broken', 'refund', 'rude', 'stale', 'never again',
)

# Negated positive phrases count as negative ("not good", "not worth it").
negated_phrases = (
    'not good', 'not great', 'not worth', 'not recommend', 'not happy',
    'not satisfied', 'not fresh',
)
