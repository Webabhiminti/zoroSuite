from django.core.management.base import BaseCommand
from django.utils import timezone
from scanner.models import QREvent
from faker import Faker
import random

fake = Faker()

class Command(BaseCommand):
    help = "Scanner Toolkit — seed, list, clear QREvent data"

    def add_arguments(self, parser):
        parser.add_argument("action", choices=["seed","list","clear"], help="seed | list | clear")
        parser.add_argument("--limit", type=int, default=10, help="items to list (default 10)")
        parser.add_argument("--yes", action="store_true", help="skip confirmation for clear")

    def handle(self, *args, **opts):
        action = opts["action"]
        if action == "seed":
            self.seed()
        elif action == "list":
            self.list(opts["limit"])
        elif action == "clear":
            self.clear(opts["yes"])

    def seed(self):
        kinds = ["GENERATE","SCAN"]
        ec_levels = list("LMQH")
        fg_colors = ["#000000","#22c55e","#2563eb","#f97316"]
        bg_colors = ["#ffffff","#0f172a","#fafafa"]

        objs = []
        for _ in range(15):
            kind = random.choice(kinds)
            success = random.choice([True, True, True, False])
            content = fake.url() if kind == "GENERATE" else fake.word()
            objs.append(QREvent(
                kind=kind, content=content, success=success, error="" if success else "Decoding error",
                fg_color=random.choice(fg_colors), bg_color=random.choice(bg_colors),
                scale=random.randint(4,12), border=random.randint(2,8),
                ec_level=random.choice(ec_levels), duration_ms=random.randint(40,400),
                created_at=fake.date_time_between(start_date="-5d", end_date="now", tzinfo=timezone.get_current_timezone()),
                source_ip=fake.ipv4(), user_agent=fake.user_agent(),
            ))
        QREvent.objects.bulk_create(objs)
        self.stdout.write(self.style.SUCCESS("Seeded 15 demo QR events."))

    def list(self, limit):
        qs = QREvent.objects.order_by("-created_at")[:limit]
        if not qs.exists():
            self.stdout.write(self.style.WARNING("No QR events found."))
            return
        self.stdout.write(self.style.SUCCESS(f"Latest {qs.count()} QR events:"))
        self.stdout.write("-"*80)
        for e in qs:
            when = timezone.localtime(e.created_at).strftime("%Y-%m-%d %H:%M")
            self.stdout.write(f"[{when}] {e.kind:<8} | {'✅' if e.success else '❌'} | {(e.content or '')[:50]:<50} | {e.duration_ms} ms")
        self.stdout.write("-"*80)

    def clear(self, yes):
        count = QREvent.objects.count()
        if count == 0:
            self.stdout.write(self.style.WARNING("No records to clear."))
            return
        if not yes:
            confirm = input(f"This will delete {count} rows. Type 'yes' to confirm: ")
            if confirm.lower() != "yes":
                self.stdout.write(self.style.WARNING("Cancelled."))
                return
        deleted, _ = QREvent.objects.all().delete()
        self.stdout.write(self.style.SUCCESS(f"Deleted {deleted} records."))
