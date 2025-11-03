from django.db import models

class UserProfile(models.Model):
    USER_TYPE_CHOICES = [
        ('driver', 'Driver'),
        ('passenger', 'Passenger'),
    ]

    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)  # Use hashed passwords in production
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES)
    current_lat = models.FloatField(null=True, blank=True)
    current_lng = models.FloatField(null=True, blank=True)
    otp = models.CharField(max_length=6, null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.user_type})"

class FrequentLocation(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='frequent_locations')
    name = models.CharField(max_length=100)  # e.g., Home, Office
    address = models.TextField()  # Full address
    lat = models.FloatField()
    lng = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.user.name}"

class RideRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('archived', 'Archived'),
    ]

    passenger = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='ride_requests')
    driver = models.ForeignKey(UserProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name='accepted_rides')
    pickup_lat = models.FloatField()
    pickup_lng = models.FloatField()
    drop_lat = models.FloatField()
    drop_lng = models.FloatField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Ride from {self.passenger.name} to ({self.drop_lat}, {self.drop_lng}) - {self.status}"
