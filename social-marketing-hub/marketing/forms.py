from django import forms
from .models import Channel, Campaign, Post

class StyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

class ChannelForm(StyledModelForm):
    class Meta:
        model = Channel
        fields = ["platform", "account_name", "status"]

class CampaignForm(StyledModelForm):
    class Meta:
        model = Campaign
        fields = ["name", "objective", "start_date", "end_date", "budget", "status"]
        widgets = {"start_date": forms.DateInput(attrs={"type": "date"}), "end_date": forms.DateInput(attrs={"type": "date"})}

class PostForm(StyledModelForm):
    class Meta:
        model = Post
        fields = ["channel", "campaign", "title", "caption", "link_url", "scheduled_for", "status"]
        widgets = {"scheduled_for": forms.DateTimeInput(attrs={"type": "datetime-local"})}

    def __init__(self, *args, **kwargs):
        self.owner = kwargs.pop("owner")
        super().__init__(*args, **kwargs)
        self.fields["channel"].queryset = Channel.objects.filter(owner=self.owner)
        self.fields["campaign"].queryset = Campaign.objects.filter(owner=self.owner)
        self.fields["campaign"].required = False
