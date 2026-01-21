from django.contrib.auth.models import AbstractUser
from django.db import models

def user_directory_path(instance, filename):

    # file will be uploaded to MEDIA_ROOT / user_<id>/<filename>
    return 'user_{0}/{1}'.format(instance.user.id, filename)

class User(AbstractUser):
    pass
class Listing(models.Model):
    title = models.CharField(max_length=20)
    listed_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    description = models.TextField(max_length=200)
    starting_bid = models.FloatField(default=0.0)
    items_pic = models.ImageField(upload_to='listing_images/', blank=True, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    status = models.BooleanField(default=True)  # True if open, False if closed
    catagory = models.CharField(max_length=64, blank=True, null=True)   
class Bids(models.Model):
    item_id = models.ForeignKey(Listing, on_delete=models.CASCADE,default=1)
    bid_amount = models.FloatField(default=0.0)
    bidder = models.ForeignKey(User, on_delete=models.CASCADE,default=1)  

class Comments(models.Model):
    item = models.ForeignKey(Listing, on_delete=models.CASCADE)
    comment_text = models.TextField(max_length=300,blank = True, null = True)
    commenter = models.ForeignKey(User, on_delete=models.CASCADE)
    commented_at = models.DateTimeField(auto_now_add=True)
class Watchlist(models.Model):
    title = models.ForeignKey(Listing, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)  
    