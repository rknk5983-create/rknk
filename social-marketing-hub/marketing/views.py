from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ChannelForm, CampaignForm, PostForm
from .models import Channel, Campaign, Post, PostMetric

@login_required
def dashboard(request):
    posts = Post.objects.filter(owner=request.user)
    metrics = PostMetric.objects.filter(post__owner=request.user).aggregate(
        reach=Sum("reach"), impressions=Sum("impressions"), likes=Sum("likes"),
        comments=Sum("comments"), shares=Sum("shares"), clicks=Sum("clicks"))
    context = {
        "channel_count": Channel.objects.filter(owner=request.user).count(),
        "campaign_count": Campaign.objects.filter(owner=request.user).count(),
        "post_count": posts.count(),
        "scheduled_count": posts.filter(status="scheduled").count(),
        "recent_posts": posts.select_related("channel")[:6],
        "metrics": metrics,
        "status_counts": posts.values("status").annotate(total=Count("id")),
    }
    return render(request, "marketing/dashboard.html", context)

@login_required
def channel_list(request):
    return render(request, "marketing/channel_list.html", {"channels": Channel.objects.filter(owner=request.user)})

@login_required
def channel_create(request):
    form = ChannelForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False); obj.owner = request.user; obj.save()
        messages.success(request, "Channel added."); return redirect("channel_list")
    return render(request, "marketing/form.html", {"form": form, "heading": "Add social channel"})

@login_required
def campaign_list(request):
    return render(request, "marketing/campaign_list.html", {"campaigns": Campaign.objects.filter(owner=request.user)})

@login_required
def campaign_create(request):
    form = CampaignForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False); obj.owner = request.user; obj.save()
        messages.success(request, "Campaign created."); return redirect("campaign_list")
    return render(request, "marketing/form.html", {"form": form, "heading": "Create campaign"})

@login_required
def post_list(request):
    posts = Post.objects.filter(owner=request.user).select_related("channel", "campaign")
    status = request.GET.get("status")
    if status in dict(Post.STATUS_CHOICES):
        posts = posts.filter(status=status)
    return render(request, "marketing/post_list.html", {"posts": posts, "selected_status": status})

@login_required
def post_create(request):
    form = PostForm(request.POST or None, owner=request.user)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False); obj.owner = request.user; obj.save()
        PostMetric.objects.get_or_create(post=obj)
        messages.success(request, "Post saved."); return redirect("post_list")
    return render(request, "marketing/form.html", {"form": form, "heading": "Create post"})

@login_required
def post_edit(request, pk):
    obj = get_object_or_404(Post, pk=pk, owner=request.user)
    form = PostForm(request.POST or None, instance=obj, owner=request.user)
    if request.method == "POST" and form.is_valid():
        form.save(); messages.success(request, "Post updated."); return redirect("post_list")
    return render(request, "marketing/form.html", {"form": form, "heading": "Edit post"})

@login_required
def post_delete(request, pk):
    obj = get_object_or_404(Post, pk=pk, owner=request.user)
    if request.method == "POST":
        obj.delete(); messages.success(request, "Post deleted.")
    return redirect("post_list")
