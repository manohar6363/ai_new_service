from django.contrib import admin
from .models import UserProfile, RideRequest

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'user_type', 'current_lat', 'current_lng', 'created_at')
    list_filter = ('user_type', 'created_at')
    search_fields = ('name', 'email')

@admin.register(RideRequest)
class RideRequestAdmin(admin.ModelAdmin):
    list_display = ('passenger', 'driver', 'pickup_lat', 'pickup_lng', 'drop_lat', 'drop_lng', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('passenger__name', 'driver__name')
