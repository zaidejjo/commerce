from django.contrib.auth.models import AbstractUser
from django.db import models
from django.contrib import admin


class User(AbstractUser):
    watchlist = models.ManyToManyField("Listing", blank=True, related_name="watched_by")

class Listing(models.Model):
    category_choices = (
        ("Home", "Home"),
        ("Fashion", "Fashion"),
        ("Electronics", "Electronics"),
        ("Toys", "Toys"),
        ("Other", "Other"),
    )
    title = models.CharField(max_length=64)
    description = models.TextField(max_length=1000)
    image = models.URLField(max_length=1000, null=True, blank=True)
    category = models.CharField(max_length=64, choices=category_choices, blank=True, null=True)
    starting_bid = models.DecimalField(max_digits=10, decimal_places=2)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name="listings")
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.title} (${self.starting_bid})"
    

class Bid(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="bids")
    bidder = models.ForeignKey(User, on_delete=models.CASCADE, related_name="bids")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.bidder.username} bid (${self.amount}) on {self.listing.title}"
    
class Comment(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="comments")
    commentor = models.ForeignKey(User, on_delete=models.CASCADE, related_name="comments")
    content = models.TextField(max_length=500, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.commentor.username} on {self.listing.title}"
class ListingAdmin(admin.ModelAdmin):
    list_display = ("title", "created_by", "category", "starting_bid", "active")
    list_filter = ("active", "category")
    search_fields = ("title", "description")