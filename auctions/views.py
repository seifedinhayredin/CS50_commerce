from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render,redirect,get_object_or_404
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils.http import url_has_allowed_host_and_scheme

from .models import User,Listing,Watchlist,Bids,Comments


def index(request):
    listings = Listing.objects.filter(status=True).order_by('-created_date')
    return render(request, "auctions/index.html",{
        "listings":listings
    })



def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)
        next_url = request.POST.get("next") or request.GET.get("next")  # POST first, then GET

        # Check if authentication successful
        if user is not None:
            login(request, user)
            
            # Validate next_url before redirecting (prevent open redirect)
            if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
                return redirect(next_url)

            else:
                 return redirect('index')
        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "auctions/login.html",{"next": request.GET.get("next", "")})


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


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


def create_list(request):
    if request.method == "POST":
        title = request.POST["title"]
        description = request.POST["description"]
        bids = request.POST["bids"]
        items_pic = request.FILES.get("items_pic")
        user = request.user
        catagory = request.POST["catagory"]

        # Create and save a new listing
        listing = Listing.objects.create(
            title=title,
            description=description,
            starting_bid=bids,
            items_pic = items_pic,
            listed_by=user,
            catagory = catagory
            
        )

        # Redirect to homepage (or listing page)
        messages.success(request,"Item is successfully added to the list")
        return redirect(reverse("index"))

    # If GET request, show the form
    return render(request, "auctions/create_listing.html")

def show_List(request):
    listings = Listing.objects.all().order_by('-created_date')
    user = request.user
    return render(request, "auctions/showListing.html",{
        "listings":listings,
        "user":user
    })

@login_required
def display_detail(request,id):
    listings = Listing.objects.get(pk=id)
    comment = Comments.objects.all().filter(item_id=id).order_by('-commented_at')   
    
    Winner_bid = Bids.objects.filter(item_id=id).order_by('-bid_amount').first()
    return render(request,"auctions/detailPage.html",{
        "listings":listings,
        "Winner_bid":Winner_bid,
        "comment":comment
    })
def watchlist(request):
    all_watched_listings = Listing.objects.filter(watchlist__user=request.user)
    no_lists =all_watched_listings.count()
    return render(request, "auctions/watchlist.html", {
        "all_watched_listings": all_watched_listings
    })
    




def add_watchlist(request, id):
    listing = get_object_or_404(Listing, pk=id)
    user = request.user

    # Avoid duplicates
    if Watchlist.objects.filter(title=listing, user=user).exists():
        messages.info(request, "This item is already in your watchlist.")
    else:
        Watchlist.objects.create(title=listing, user=user)
        messages.success(request, "Item added to your watchlist.")

    return redirect('watchlist')

def remove_watchlist(request, id):
    listing = get_object_or_404(Listing, pk=id)
    user = request.user

    watchlist_item = Watchlist.objects.filter(title=listing, user=user)
    if watchlist_item.exists():
        watchlist_item.delete()
        messages.success(request, "Item removed from your watchlist.")
    else:
        messages.info(request, "This item is not in your watchlist.")

    return redirect('watchlist')

def place_bid(request,id):
    item = get_object_or_404(Listing, pk=id)
    user = request.user
    if request.method == "POST":
        bid_amount = float(request.POST["bid_amount"])
        if bid_amount > item.starting_bid:
            # Logic to save the bid
            Bids.objects.create(item_id=item, bid_amount=bid_amount, bidder=user)
            messages.success(request, "Your bid was placed successfully.")
        else:
            messages.error(request, "Your bid must be higher than the current bid.")
    return redirect('displayDetail', id=id)

def close_bid(request,id):
    Listing.objects.filter(pk=id).update(status=False)
    Winner_bid = Bids.objects.filter(item_id=id).order_by('-bid_amount').first()
    if Winner_bid:
        messages.success(request, f"The bidding has been closed. The winner is {Winner_bid.bidder.username} with a bid of {Winner_bid.bid_amount}.")
    messages.success(request, "The bidding for this item has been closed.")
    return redirect('displayDetail', id=id) 

'''def display_catagory(request):
    listings = Listing.objects.all()
    return render(request,"auctions/catagories.html",{
        "listings":listings
    })'''
# views.py
def display_catagory(request):
    categories = Listing.objects.values_list('catagory', flat=True).distinct()
    return render(request, "auctions/catagories.html", {
        "categories": categories
    })

def display_by_catagory(request,catagory_name):

    listings = Listing.objects.filter(catagory=catagory_name,status=True).order_by('-created_date')
    return render(request,"auctions/display_all_by_catagory.html",{
        "listings":listings,
        "catagory_name":catagory_name
    })
def delete_Items(request,id):
    Item = Listing.objects.filter(pk=id)
    Item.delete()
    messages.success(request,"Item is deleted successfully")
    return redirect('index')

def add_comment(request,id):
    item = get_object_or_404(Listing, pk=id)
    user = request.user
    if request.method == "POST":
        
        comment = request.POST["comment_text"]

        new_comment = Comments.objects.create(item = item, comment_text = comment,commenter = user)
        new_comment.save()
        messages.success(request,"Comment Added")
    return redirect('displayDetail', id=id)
