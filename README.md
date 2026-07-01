# Early Reviewer Prediction — E-Commerce Sentiment Platform

A Django-based e-commerce application built as an academic team project, exploring how early product reviews can be characterized and flagged by sentiment to support marketing decisions.

> **Note:** This was a group academic project. My contributions were focused on the **database (SQL schema and queries)** and the **frontend** (page templates, styling, and integrating the UI with the Django views) rather than the sentiment-tagging logic or backend views.

## What it does

- **User side:** registration/login, product browsing, cart & purchase flow, and the ability to leave a rating + written review on purchased products.
- **Sentiment tagging:** each review is scanned against curated positive/negative keyword lists at submission time and tagged as `positive`, `negative`, or `neutral`. This is a **rule-based (lexicon-matching) approach**, not a trained ML/NLP model — worth knowing going in if this comes up in an interview.
- **Admin side:** product upload/management and dashboards (via Chart.js-style views) breaking down review sentiment by product category, customer profession, and location — the "characterizing early reviewers" part of the project.
- **Vendor module:** basic vendor-facing views for managing listings.

## Tech Stack

- **Backend:** Python, Django
- **Database:** MySQL / SQLite
- **Frontend:** HTML, CSS (Bootstrap-based template), JavaScript
- **Sentiment logic:** keyword/lexicon matching (see `user/words.py`)

## Project Structure

```
CHARACTERIZING AND PREDICTING/
├── admins/      # admin dashboard, product management, sentiment charts
├── user/        # customer-facing views, cart, reviews, sentiment tagging
├── vendor/      # vendor-facing views
├── CHARACTERIZING_AND_PREDICTING/   # Django project settings/urls
├── css/, js/, fonts/, vendor1/      # frontend template assets
└── manage.py
```

## My Contribution

- **Database (SQL):** Designed/worked on the relational schema linking users, products, purchases, and feedback (see `opinionmining.sql`), including foreign key relationships between `Users`, `Prodcuts`, `Purchase`, and `Feedback`, and wrote queries used for the admin-side sentiment breakdown charts (by product, profession, and location).
- **Frontend:** Built out the customer- and admin-facing page templates (registration, login, product listing, cart, review submission, admin dashboards), styled using the Bootstrap-based template assets, and wired the templates up to their corresponding Django views/URLs.

## Setup

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Known Limitations

This was built for coursework, not production, so a few things are intentionally called out here rather than hidden:

- Passwords are stored in plain text (no hashing) — would need Django's built-in auth/password hashing for real use.
- Admin login is currently hardcoded (`admin`/`admin`) rather than using Django's auth system.
- Sentiment analysis is keyword-based rather than a trained classifier, so it won't generalize well to reviews using words outside the predefined lists.

## Possible Improvements

- Replace lexicon-based sentiment with a trained classifier (e.g. Naive Bayes or a fine-tuned transformer) trained on labeled review data.
- Move to Django's built-in authentication and password hashing.
- Add automated tests for the cart/purchase/review flow.

## About

Academic project exploring early reviewer identification and product review sentiment analysis for e-commerce marketing use cases.
