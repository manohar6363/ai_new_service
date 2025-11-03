from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('register_driver/', views.register_driver_view, name='register_driver'),
    path('register_passenger/', views.register_passenger_view, name='register_passenger'),
    path('login/', views.login_view, name='login'),
    path('passenger_dashboard/', views.passenger_dashboard_view, name='passenger_dashboard'),
    path('add_frequent_location/', views.add_frequent_location_view, name='add_frequent_location'),
    path('driver_dashboard/', views.driver_dashboard_view, name='driver_dashboard'),
    path('logout/', views.logout_view, name='logout'),
    path('book_ride/', views.book_ride_view, name='book_ride'),
    path('api/update_driver_location/', views.update_driver_location, name='update_driver_location'),
    path('api/nearby_requests/', views.nearby_requests, name='nearby_requests'),
    path('api/accept_ride/<int:ride_id>/', views.accept_ride, name='accept_ride'),
    path('ride_tracking/<int:ride_id>/', views.ride_tracking_view, name='ride_tracking'),
    path('api/my_ride_status/', views.my_ride_status_view, name='my_ride_status'),
    path('api/ride_coordinates/<int:ride_id>/', views.ride_coordinates_view, name='ride_coordinates'),
    path('api/ride_status/<int:ride_id>/', views.ride_status, name='ride_status'),
    path('api/cancel_ride/<int:ride_id>/', views.cancel_ride, name='cancel_ride'),
    path('driver/summary/', views.driver_ride_summary_view, name='driver_ride_summary'),
    path('verify_otp/<str:email>/', views.verify_otp_view, name='verify_otp'),
    path('update_passenger_location/', views.update_passenger_location, name='update_passenger_location'),
    path('api/get_passenger_live_location/', views.get_passenger_live_location, name='get_passenger_live_location'),
    path('api/save_frequent_location/', views.save_frequent_location, name='save_frequent_location'),
    path('api/get_frequent_locations/', views.get_frequent_locations, name='get_frequent_locations'),
]
