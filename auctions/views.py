from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from .models import User, Listing, Bid, Comment
from .forms import ListingForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages




def index(request):
    Listings = Listing.objects.filter(active=True)
    return render(request, "auctions/index.html", {
        "listings": Listings
    })


def login_view(request):
    if request.method == "POST":

        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}")
            return redirect("index")
        else:
            messages.error(request, "Invalid username and/or password")
            return redirect('login')
    else:
        return render(request, "auctions/login.html")


def logout_view(request):
    logout(request)
    messages.success(request, "You have logged out successfully")
    return redirect("index")


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "auctions/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/register.html")


from django.shortcuts import redirect, render

def create_listing(request):
    if request.method == "POST":
        form = ListingForm(request.POST)
        
        if form.is_valid():
            listing = form.save(commit=False)
            listing.created_by = request.user
            listing.save()
            return redirect('index')
    else:
        form = ListingForm()
    return render(request, "auctions/create_listing.html", {
        "form": form,
    })

    
def listing_page(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)
    
    comments = Comment.objects.filter(listing=listing).order_by('-timestamp')
    highest_bid = listing.starting_bid
    bids = Bid.objects.filter(listing=listing)
    
    if bids.exists():
        highest_bid_obj = bids.order_by('-amount').first()
        highest_bid = highest_bid_obj.amount
        highest_bidder = highest_bid_obj.bidder.username
    else:
        highest_bid = listing.starting_bid
        highest_bidder = "No bids yet"

    is_winner = False
    if not listing.active and request.user.is_authenticated:
        winner_bid = bids.order_by('-amount').first()
        if winner_bid and winner_bid.bidder == request.user:
            is_winner = True
    
    if request.method == "POST":
        if "place_bid" in request.POST:
            if not request.user.is_authenticated:
                messages.error(request, "You must be logged in to place a bid.")
                return redirect("login")
            bid_amount = float(request.POST.get("bid_amount"))
            if bid_amount <= highest_bid:
                messages.error(request, "Bid must be higher than the current bid.")
            else:
                Bid.objects.create(listing=listing, bidder=request.user, amount=bid_amount)
                messages.success(request, "Bid placed successfully.")
                return redirect("listing_page", listing_id=listing_id)
        
        elif "add_comment" in request.POST:
            if not request.user.is_authenticated:
                messages.error(request, "You must be logged in to add a comment.")
                return redirect("login")
            content = request.POST.get("comment_content").strip()

            if content:
                Comment.objects.create(listing=listing, commentor=request.user, content=content)
                messages.success(request, "Comment added successfully.")
                return redirect("listing_page", listing_id=listing_id)
            
            else:
                messages.error(request, "the Comment cannot be empty.")
        
        elif "close_auction" in request.POST:
            if request.user == listing.created_by:
                listing.active = False
                listing.save()
                messages.success(request, "The Auction closed successfully.")
                return redirect("listing_page", listing_id=listing_id)
            else:
                messages.error(request, "You are not the owner of this listing and you can't close it.")
    context = {
    "listing": listing,
    "comments": comments,
    "highest_bid": highest_bid,
    "highest_bidder":highest_bidder,
    "is_winner": is_winner,
    "user_watchlist": request.user.watchlist.all() if request.user.is_authenticated else []
}
    return render(request, "auctions/listing.html", context)

@login_required
def toggle_watchlist(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)
    user = request.user

    if listing in user.watchlist.all():
        user.watchlist.remove(listing)
        messages.success(request, "Removed from watchlist successfully")
    else:
        user.watchlist.add(listing)
        messages.success(request, "Added to watchlist successfully")
    return redirect("listing_page", listing_id=listing_id)


@login_required(login_url='login')
def watchlist(request):
    user = request.user
    listings = user.watchlist.all()
    return render(request, "auctions/watchlist.html", {
        "listings": listings
    })

def categories(request):
    category = Listing.category_choices
    return render(request, "auctions/categories.html", {
        "categories": categories
    })
def category_listing(request, category_name):
    listings = Listing.objects.filter(category=category_name, active=True)
    return render(request, "auctions/category_listing.html")