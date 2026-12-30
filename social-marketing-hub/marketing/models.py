from django.conf import settings
from django.db import models
from django.utils import timezone

class Channel(models.Model):
    PLATFORM_CHOICES = [
        ("instagram", "Instagram"), ("facebook", "Facebook"),
        ("linkedin", "LinkedIn"), ("x", "X"), ("tiktok", "TikTok"),
        ("youtube", "YouTube"), ("other", "Other"),
    ]
    STATUS_CHOICES = [("connected", "Connected"), ("pending", "Pending"), ("paused", "Paused")]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="channels")
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    account_name = models.CharField(max_length=120)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["platform", "account_name"]
        constraints = [models.UniqueConstraint(fields=["owner", "platform", "account_name"], name="unique_owner_channel")]

    def __str__(self):
        return f"{self.get_platform_display()} — {self.account_name}"

class Campaign(models.Model):
    STATUS_CHOICES = [("planned", "Planned"), ("active", "Active"), ("paused", "Paused"), ("completed", "Completed")]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="campaigns")
    name = models.CharField(max_length=160)
    objective = models.CharField(max_length=240, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    budget = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="planned")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

class Post(models.Model):
    STATUS_CHOICES = [("draft", "Draft"), ("scheduled", "Scheduled"), ("published", "Published"), ("failed", "Failed")]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="posts")
    channel = models.ForeignKey(Channel, on_delete=models.CASCADE, related_name="posts")
    campaign = models.ForeignKey(Campaign, on_delete=models.SET_NULL, null=True, blank=True, related_name="posts")
    title = models.CharField(max_length=180)
    caption = models.TextField()
    link_url = models.URLField(blank=True)
    scheduled_for = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def is_due(self):
        return self.status == "scheduled" and self.scheduled_for and self.scheduled_for <= timezone.now()

class PostMetric(models.Model):
    post = models.OneToOneField(Post, on_delete=models.CASCADE, related_name="metrics")
    impressions = models.PositiveIntegerField(default=0)
    reach = models.PositiveIntegerField(default=0)
    likes = models.PositiveIntegerField(default=0)
    comments = models.PositiveIntegerField(default=0)
    shares = models.PositiveIntegerField(default=0)
    clicks = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def engagements(self):
        return self.likes + self.comments + self.shares

    def __str__(self):
        return f"Metrics for {self.post.title}"
