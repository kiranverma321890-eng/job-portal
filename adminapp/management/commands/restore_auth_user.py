"""Copy a Django auth user (with its existing password hash) from the legacy
SQLite file into the active database. Additive only: a user that already
exists is never modified, and nothing is deleted.

    python manage.py restore_auth_user admin
"""
import sqlite3

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Insert missing auth users from the legacy db.sqlite3 (keeps password hashes)."

    def add_arguments(self, parser):
        parser.add_argument("usernames", nargs="+")
        parser.add_argument("--source", default=str(settings.BASE_DIR / "db.sqlite3"))

    def handle(self, *args, **opts):
        User = get_user_model()
        try:
            src = sqlite3.connect(f"file:{opts['source']}?mode=ro", uri=True)
        except sqlite3.Error as exc:
            raise CommandError(f"cannot open source: {exc}")
        src.row_factory = sqlite3.Row
        for name in opts["usernames"]:
            row = src.execute(
                "select * from auth_user where username = ?", (name,)
            ).fetchone()
            if row is None:
                self.stdout.write(f"{name}: not in source, skipped")
                continue
            if User.objects.filter(username=name).exists():
                self.stdout.write(f"{name}: already exists, left unchanged")
                continue
            User.objects.create(
                username=row["username"],
                password=row["password"],
                first_name=row["first_name"],
                last_name=row["last_name"],
                email=row["email"],
                is_superuser=bool(row["is_superuser"]),
                is_staff=bool(row["is_staff"]),
                is_active=bool(row["is_active"]),
                date_joined=row["date_joined"],
            )
            self.stdout.write(f"{name}: created (superuser={bool(row['is_superuser'])})")
