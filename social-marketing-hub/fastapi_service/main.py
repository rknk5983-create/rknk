import os
from contextlib import asynccontextmanager
from typing import Optional
from fastapi import FastAPI, Depends, Header, HTTPException, Query
from pydantic import BaseModel, Field
from django_setup import setup_django
setup_django()

from django.contrib.auth import get_user_model
from django.utils import timezone
from marketing.models import Channel, Campaign, Post, PostMetric

API_KEY = os.getenv("API_KEY", "change-this-api-key")

async def require_api_key(x_api_key: str = Header(default="")):
    if not API_KEY or x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")

app = FastAPI(title="Social Marketing Hub API", version="1.0.0",
              description="API for social channels, campaigns, posts and demo metrics.")

class ChannelIn(BaseModel):
    owner_id: int
    platform: str
    account_name: str
    status: str = "pending"

class CampaignIn(BaseModel):
    owner_id: int
    name: str
    objective: str = ""
    status: str = "planned"

class PostIn(BaseModel):
    owner_id: int
    channel_id: int
    campaign_id: Optional[int] = None
    title: str
    caption: str
    link_url: str = ""
    status: str = "draft"

class MetricIn(BaseModel):
    impressions: int = Field(default=0, ge=0)
    reach: int = Field(default=0, ge=0)
    likes: int = Field(default=0, ge=0)
    comments: int = Field(default=0, ge=0)
    shares: int = Field(default=0, ge=0)
    clicks: int = Field(default=0, ge=0)

def channel_data(c):
    return {"id": c.id, "platform": c.platform, "account_name": c.account_name, "status": c.status}

def campaign_data(c):
    return {"id": c.id, "name": c.name, "objective": c.objective, "status": c.status}

def post_data(p):
    return {"id": p.id, "title": p.title, "caption": p.caption, "channel_id": p.channel_id,
            "campaign_id": p.campaign_id, "status": p.status,
            "scheduled_for": p.scheduled_for.isoformat() if p.scheduled_for else None}

@app.get("/health")
def health():
    return {"status": "ok", "service": "social-marketing-hub-api"}

@app.get("/api/channels", dependencies=[Depends(require_api_key)])
def list_channels(owner_id: int = Query(...)):
    return [channel_data(c) for c in Channel.objects.filter(owner_id=owner_id)]

@app.post("/api/channels", dependencies=[Depends(require_api_key)], status_code=201)
def create_channel(data: ChannelIn):
    user = get_object_or_404_user(data.owner_id)
    c = Channel.objects.create(owner=user, platform=data.platform, account_name=data.account_name, status=data.status)
    return channel_data(c)

@app.get("/api/campaigns", dependencies=[Depends(require_api_key)])
def list_campaigns(owner_id: int = Query(...)):
    return [campaign_data(c) for c in Campaign.objects.filter(owner_id=owner_id)]

@app.post("/api/campaigns", dependencies=[Depends(require_api_key)], status_code=201)
def create_campaign(data: CampaignIn):
    user = get_object_or_404_user(data.owner_id)
    c = Campaign.objects.create(owner=user, name=data.name, objective=data.objective, status=data.status)
    return campaign_data(c)

@app.get("/api/posts", dependencies=[Depends(require_api_key)])
def list_posts(owner_id: int = Query(...), status: Optional[str] = None):
    qs = Post.objects.filter(owner_id=owner_id).select_related("channel")
    if status:
        qs = qs.filter(status=status)
    return [post_data(p) for p in qs]

@app.post("/api/posts", dependencies=[Depends(require_api_key)], status_code=201)
def create_post(data: PostIn):
    user = get_object_or_404_user(data.owner_id)
    channel = Channel.objects.filter(pk=data.channel_id, owner=user).first()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found for this owner")
    campaign = None
    if data.campaign_id:
        campaign = Campaign.objects.filter(pk=data.campaign_id, owner=user).first()
        if not campaign:
            raise HTTPException(status_code=404, detail="Campaign not found for this owner")
    p = Post.objects.create(owner=user, channel=channel, campaign=campaign, title=data.title,
                            caption=data.caption, link_url=data.link_url, status=data.status)
    PostMetric.objects.get_or_create(post=p)
    return post_data(p)

@app.put("/api/posts/{post_id}/metrics", dependencies=[Depends(require_api_key)])
def update_metrics(post_id: int, data: MetricIn, owner_id: int = Query(...)):
    post = Post.objects.filter(pk=post_id, owner_id=owner_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    metric, _ = PostMetric.objects.get_or_create(post=post)
    for field, value in data.model_dump().items():
        setattr(metric, field, value)
    metric.save()
    return {"post_id": post.id, **data.model_dump(), "engagements": metric.engagements}

def get_object_or_404_user(user_id):
    user = get_user_model().objects.filter(pk=user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
