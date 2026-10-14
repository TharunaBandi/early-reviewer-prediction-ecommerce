# Early Reviewer Prediction — E-Commerce Sentiment Platform

A Django e-commerce web application, built as our final-year **team project**, that characterizes and **predicts early reviewers** of products and uses early reviewers' sentiment to predict how a product will be rated later. It works on reviews written inside the app and on public **Amazon** and **Yelp** review datasets.

## What it does

- **Customer side:** registration and login, product browsing, cart and purchase flow, and rating + review submission.
- **Sentiment tagging:** every review is tagged `positive`, `negative` or `neutral` using a **rule-based keyword (lexicon) approach** (`user/words.py`, `user/sentiment.py`). Phrases like "not good" are treated as negative.
- **Dataset import:** a management command loads Amazon and Yelp review CSVs into MySQL and tags their sentiment.
- **Identifying early reviewers:** for every product/business, the first 10% of its reviews (by date) are marked as **early reviews**.
- **Predicting early reviewers:** for reviewers with 3 or more reviews, if at least 50% of their past reviews were early reviews, the app predicts that their next (latest) review will also be an early review, then checks the prediction against what actually happened and shows the accuracy.
- **Predicting product ratings from early reviewers:** if at least 50% of a product's early reviews are positive, it is predicted to be **well rated** by later reviewers; this is checked against the later reviews' real average star rating, with accuracy.
- **Admin dashboard:** product upload, charts of reviews by product/vendor, by customer profession, by location, and by sentiment, plus an **Early Reviewers results page** (both predictions with tables, chart and accuracy).

## Tech Stack

- **Backend:** Python, Django 2.1
- **Database:** MySQL (`opinionmining`); SQLite option for local testing
- **Frontend:** HTML, CSS (Bootstrap), JavaScript, CanvasJS charts
- **Sentiment:** rule-based keyword matching (not a trained ML model)

## Database Design (MySQL)

| Table | Purpose | Key relationships |
|---|---|---|
| `user_users` | Customers (name, profession, location, …) | — |
| `admins_prodcuts` | Products uploaded by admin | — |
| `user_purchase` | Cart / purchases | `customer_id → user_users`, `purhased_id → admins_prodcuts` |
| `user_feedback` | In-app ratings, reviews and sentiment | `user_id → user_users`, `product_id → admins_prodcuts` |
| `admins_datasetreview` | Imported Amazon/Yelp reviews with sentiment and `is_early` flag | indexed on `(source, item_id)` and `review_date` |

## Project Structure

```
CHARACTERIZING AND PREDICTING/
├── admins/
│   ├── early_reviewers.py              # mark early reviewers, predict early reviewers, predict ratings
│   ├── management/commands/
│   │   ├── import_reviews.py           # import Amazon / Yelp CSVs
│   │   ├── load_sample_data.py         # load the sample products/reviews from opinionmining.sql
│   │   └── mark_early_reviewers.py     # flag the first 10% of reviews per item
│   ├── models.py                       # Prodcuts, DatasetReview
│   └── views.py                        # admin pages, charts, early reviewer results
├── user/                               # customer views, cart, reviews, sentiment
├── vendor/
├── assets/templates/                   # page templates (user, admins, general)
├── CHARACTERIZING_AND_PREDICTING/      # settings and URLs
├── opinionmining.sql                   # MySQL database dump
└── manage.py
```

## Team & My Contribution

This was a team project. **My part was the MySQL database and the frontend:**
- **Database:** the relational schema linking users, products, purchases and feedback, and the queries behind the admin charts (by product/vendor, profession, location and sentiment); later the `DatasetReview` table for imported Amazon/Yelp reviews.
- **Frontend:** the page templates (login, registration, product listing, cart, review pages, admin dashboard and charts) and the **Early Reviewers results page**.

## Setup

```bash
cd "CHARACTERIZING AND PREDICTING/CHARACTERIZING AND PREDICTING"
pip install -r requirements.txt          # use Python 3.8
# create the MySQL database "opinionmining" and import opinionmining.sql
# set MySQL credentials as environment variables (never commit passwords):
#   MYSQL_USER (default root), MYSQL_PASSWORD, MYSQL_HOST, MYSQL_PORT, MYSQL_DATABASE
python manage.py migrate
python manage.py runserver
```

**Quick local run without MySQL:** set `USE_SQLITE=1` and Django uses a local SQLite file (`db.sqlite3`) instead — handy for testing.

```bash
# Windows PowerShell
$env:USE_SQLITE="1"
python manage.py migrate
python manage.py load_sample_data      # sample products, customers and reviews from opinionmining.sql
python manage.py runserver
```

`load_sample_data` reads the MySQL dump and saves its rows through the Django models, so the SQLite database gets the same products and reviews. Running it a second time does nothing.

### Load the Amazon and Yelp datasets

Download the CSVs from Kaggle:
- **Amazon Fine Food Reviews** → `Reviews.csv`
- **Yelp reviews** → `yelp.csv`

```bash
python manage.py import_reviews --source amazon --file Reviews.csv --limit 20000
python manage.py import_reviews --source yelp --file yelp.csv
python manage.py mark_early_reviewers --percent 10 --min-reviews 10
```

Then log in as admin (`/admins/`) and open **early reviewers**.

## Limitations

- Sentiment is keyword-based, so it can miss sarcasm or words that are not in the lists.
- Customer passwords are stored as plain text and the admin login is fixed (`admin` / `admin`) — fine for a college demo, but a real app should use Django's authentication and password hashing.

## Possible Improvements

- Replace keyword sentiment with a trained classifier (e.g. Naive Bayes) on labelled reviews.
- Use Django's built-in authentication and password hashing.
- Add automated tests for the cart, purchase and review flow.
