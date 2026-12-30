from django.contrib import admin
from .models import Channel, Campaign, Post, PostMetric

@admin.register(Channel)
class ChannelAdmin(admin.ModelAdmin):
    list_display = ("platform", "account_name", "owner", "status")
    list_filter = ("platform", "status")

@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "status", "start_date", "end_date")
    list_filter = ("status",)

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "channel", "status", "scheduled_for")
    list_filter = ("status", "channel__platform")
    search_fields = ("title", "caption")

admin.site.register(PostMetric)
