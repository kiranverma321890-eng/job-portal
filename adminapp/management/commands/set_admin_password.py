"""Set the password of an EXISTING auth user from an environment variable.

    ADMIN_PASSWORD=... python manage.py set_admin_password [username]

Never creates or deletes users, never prints the password. Does nothing if
ADMIN_PASSWORD is unset.
"""
import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Set an existing user's password from the ADMIN_PASSWORD environment variable."

    def add_arguments(self, parser):
        parser.add_argument("username", nargs="?", default="admin")

    def handle(self, *args, **opts):
        password = os.environ.get("ADMIN_PASSWORD")
        if not password:
            self.stdout.write("ADMIN_PASSWORD not set; nothing to do")
            return
        User = get_user_model()
        try:
            user = User.objects.get(username=opts["username"])
        except User.DoesNotExist:
            raise CommandError(f"user {opts['username']!r} does not exist")
        user.set_password(password)
        user.save(update_fields=["password"])
        self.stdout.write(
            f"{user.username}: password updated (superuser={user.is_superuser}, "
            f"staff={user.is_staff}, active={user.is_active})"
        )
