from django.contrib.auth import get_user_model
from django.test import TestCase
from marketing.models import Channel, Campaign, Post, PostMetric

class MarketingModelTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="demo", password="test-pass-12345")
        self.channel = Channel.objects.create(owner=self.user, platform="instagram", account_name="@demo")
    def test_post_and_metrics(self):
        post = Post.objects.create(owner=self.user, channel=self.channel, title="Launch", caption="Hello")
        metric = PostMetric.objects.create(post=post, likes=5, comments=2, shares=1)
        self.assertEqual(metric.engagements, 8)
    def test_campaign_owner(self):
        campaign = Campaign.objects.create(owner=self.user, name="Spring launch")
        self.assertEqual(campaign.owner, self.user)
