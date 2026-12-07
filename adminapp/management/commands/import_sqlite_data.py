"""Copy application data from the legacy SQLite file into the active database.

Additive only: rows that already exist are skipped, nothing is updated or
deleted. Runs in one transaction.

    python manage.py import_sqlite_data [--source db.sqlite3] [--dry-run]
"""
import sqlite3

from django.conf import settings
from django.core.management.base import BaseCommand
from django.core.management.color import no_style
from django.db import connection, transaction

from adminapp.models import JobInfo
from mainapp.models import Enquiry, JobSeeker, LoginInfo
from userapp.models import AppliedJob, Response

# (model, natural key field to match on, keep source primary key?)
PLAN = [
    (JobInfo, "id", True),
    (JobSeeker, "emailaddress", True),
    (LoginInfo, "username", False),
    (Enquiry, "id", True),
    (Response, "id", True),
    (AppliedJob, "id", True),
]


class Command(BaseCommand):
    help = "Insert missing rows from the legacy db.sqlite3 (never updates or deletes)."

    def add_arguments(self, parser):
        parser.add_argument("--source", default=str(settings.BASE_DIR / "db.sqlite3"))
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **opts):
        src = sqlite3.connect(f"file:{opts['source']}?mode=ro", uri=True)
        src.row_factory = sqlite3.Row
        created_models = []
        with transaction.atomic():
            for model, key, keep_pk in PLAN:
                table = model._meta.db_table
                fields = [f.attname for f in model._meta.concrete_fields]
                if not keep_pk:
                    fields = [f for f in fields if f != model._meta.pk.attname]
                added = skipped = 0
                for row in src.execute(f"select * from {table}"):
                    data = {f: row[f] for f in fields}
                    if model.objects.filter(**{key: data[key]}).exists():
                        skipped += 1
                        continue
                    if keep_pk and model._meta.pk.attname != key and \
                            model.objects.filter(pk=row[model._meta.pk.attname]).exists():
                        skipped += 1
                        continue
                    model.objects.create(**data)
                    added += 1
                created_models.append(model)
                self.stdout.write(f"{table}: added {added}, skipped {skipped}")
            if connection.vendor == "postgresql":
                with connection.cursor() as cur:
                    for sql in connection.ops.sequence_reset_sql(no_style(), created_models):
                        cur.execute(sql)
            if opts["dry_run"]:
                transaction.set_rollback(True)
                self.stdout.write("dry run: rolled back")
