import time

from django.db import connections
from django.db.utils import OperationalError
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Waits for the database to become available before proceeding."

    def add_arguments(self, parser):
        parser.add_argument(
            "--timeout", type=int, default=30,
            help="Max seconds to wait before giving up.",
        )

    def handle(self, *args, **options):
        timeout = options["timeout"]
        start = time.monotonic()
        attempt = 0

        while True:
            attempt += 1
            try:
                connections["default"].cursor()
                self.stdout.write(self.style.SUCCESS(f"Database available (attempt {attempt})."))
                return
            except OperationalError:
                elapsed = time.monotonic() - start
                if elapsed >= timeout:
                    self.stderr.write(
                        self.style.ERROR(
                            f"Database not reachable after {timeout}s. "
                            f"Check DATABASE_URL and that the database host/port are correct."
                        )
                    )
                    raise
                self.stdout.write(f"Database unavailable, waiting... (attempt {attempt})")
                time.sleep(1)
