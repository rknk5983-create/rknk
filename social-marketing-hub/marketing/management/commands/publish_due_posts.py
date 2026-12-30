from django.core.management.base import BaseCommand
from django.utils import timezone
from marketing.models import Post

class Command(BaseCommand):
    help = "Demo scheduler: mark due scheduled posts as published (no external platform publishing)."

    def handle(self, *args, **options):
        due = Post.objects.filter(status="scheduled", scheduled_for__lte=timezone.now())
        count = due.update(status="published")
        self.stdout.write(self.style.SUCCESS(f"Marked {count} due post(s) as published in the database."))
