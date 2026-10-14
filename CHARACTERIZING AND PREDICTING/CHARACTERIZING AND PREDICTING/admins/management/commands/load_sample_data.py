"""
Load the project's original sample data (products, customers, ratings and
purchases) from opinionmining.sql into the current database.

The .sql file is a MySQL dump, so it cannot be imported into SQLite directly.
This command reads its INSERT statements and saves the rows through the
Django models, so it works for both SQLite and MySQL.

Usage:
    python manage.py load_sample_data
    python manage.py load_sample_data --file opinionmining.sql
"""
import os

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from admins.models import Prodcuts
from user.models import Users, Feedback, Purchase


def parse_insert_rows(sql_text, table):
    """Return (columns, rows) for the INSERT INTO `table` statement in a MySQL dump."""
    marker = "INSERT INTO `%s` (" % table
    start = sql_text.find(marker)
    if start == -1:
        return [], []
    cols_end = sql_text.index(")", start)
    columns = [c.strip().strip("`") for c in sql_text[start + len(marker):cols_end].split(",")]
    pos = sql_text.index("VALUES", cols_end) + len("VALUES")

    rows, row, value, in_str, in_row, quoted = [], [], "", False, False, False
    i, n = pos, len(sql_text)
    while i < n:
        ch = sql_text[i]
        if in_str:
            if ch == "\\" and i + 1 < n:
                nxt = sql_text[i + 1]
                value += {"n": "\n", "r": "\r", "t": "\t", "0": ""}.get(nxt, nxt)
                i += 2
                continue
            if ch == "'":
                if i + 1 < n and sql_text[i + 1] == "'":
                    value += "'"
                    i += 2
                    continue
                in_str = False
            else:
                value += ch
        elif ch == "'":
            in_str, quoted, value = True, True, ""
        elif ch == "(" and not in_row:
            in_row, row, value, quoted = True, [], "", False
        elif in_row and ch in ",)":
            row.append(value if quoted else value.strip())
            value, quoted = "", False
            if ch == ")":
                rows.append(row)
                in_row = False
        elif in_row:
            value += ch
        elif ch == ";":
            break
        i += 1
    return columns, [dict(zip(columns, r)) for r in rows]


class Command(BaseCommand):
    help = "Load the sample products, customers, ratings and purchases from opinionmining.sql"

    def add_arguments(self, parser):
        parser.add_argument("--file", default=os.path.join(settings.BASE_DIR, "opinionmining.sql"),
                            help="Path to the MySQL dump (default: opinionmining.sql next to manage.py)")
        parser.add_argument("--force", action="store_true",
                            help="Load even if products already exist (may create duplicates)")

    @transaction.atomic
    def handle(self, *args, **options):
        path = options["file"]
        if not os.path.exists(path):
            raise CommandError("File not found: %s" % path)
        if Prodcuts.objects.exists() and not options["force"]:
            self.stdout.write(self.style.WARNING(
                "Products already exist, nothing loaded. Use --force to load anyway."))
            return

        with open(path, encoding="latin-1") as f:
            sql = f.read()

        # products
        product_map = {}
        _, rows = parse_insert_rows(sql, "admins_prodcuts")
        for r in rows:
            p = Prodcuts.objects.create(
                product_name=r["product_name"].strip(),
                version_name=r["version_name"].strip(),
                vendor_name=r["vendor_name"].strip(),
                color=r["color"].strip(),
                price=float(r["price"]),
                featuers=r["featuers"].strip(),
                images=r["images"].strip(),
            )
            product_map[r["id"]] = p

        # customers (an existing username is reused, never duplicated)
        user_map, new_users = {}, 0
        _, rows = parse_insert_rows(sql, "user_users")
        for r in rows:
            existing = Users.objects.filter(username=r["username"].strip()).order_by("id").first()
            if existing:
                user_map[r["id"]] = existing
                continue
            u = Users.objects.create(
                firstname=r["firstname"], lastname=r["lastname"], username=r["username"].strip(),
                password=r["password"], email=r["email"], mobile=r["mobile"],
                location=r["location"], profession=r["profession"],
            )
            user_map[r["id"]] = u
            new_users += 1

        # ratings / reviews
        feedback = 0
        _, rows = parse_insert_rows(sql, "user_feedback")
        for r in rows:
            user, product = user_map.get(r["user_id"]), product_map.get(r["product_id"])
            if not user or not product:
                continue
            Feedback.objects.create(user=user, product=product, isPurchased=r["isPurchased"].strip(),
                                    rating=r["rating"].strip(), review=r["review"].strip(),
                                    sentiment=r["sentiment"].strip())
            feedback += 1

        # purchases
        purchases = 0
        _, rows = parse_insert_rows(sql, "user_purchase")
        for r in rows:
            user, product = user_map.get(r["customer_id"]), product_map.get(r["purhased_id"])
            if not user or not product:
                continue
            Purchase.objects.create(customer=user, purhased=product, quantity=int(r["quantity"]),
                                    totalprice=float(r["totalprice"]), status=r["status"].strip())
            purchases += 1

        self.stdout.write(self.style.SUCCESS(
            "Loaded %d products, %d customers, %d ratings, %d purchases."
            % (len(product_map), new_users, feedback, purchases)))
