from django.contrib import admin
from .models import Listing, Bid, Comment, ListingAdmin 
# Register your models here.
admin.site.register(Listing, ListingAdmin)
admin.site.register(Bid)
admin.site.register(Comment)
