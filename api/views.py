from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from .models import UserProfile, RideRequest, FrequentLocation
import math
import logging
from django.utils import timezone
from datetime import timedelta
import random
from django.core.mail import send_mail
from django.views.decorators.csrf import csrf_exempt
import json

def home_view(request):
    return render(request, 'home.html')

def register_driver_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        if not name or not email or not password:
            messages.error(request, 'All fields are required.')
            return render(request, 'register_driver.html')
        if UserProfile.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return render(request, 'register_driver.html')
        otp = str(random.randint(100000, 999999))
        user = UserProfile.objects.create(name=name, email=email, password=password, user_type='driver', otp=otp)
        send_mail(
            'Your Verification Code',
            f'Your OTP for AI Powered Car Services is {otp}',
            'yourapp@gmail.com',
            [email],
        )
        messages.success(request, 'We sent a verification code to your email.')
        return redirect('verify_otp', email=email)
    return render(request, 'register_driver.html')

def register_passenger_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        if not name or not email or not password:
            messages.error(request, 'All fields are required.')
            return render(request, 'register_passenger.html')
        if UserProfile.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return render(request, 'register_passenger.html')
        otp = str(random.randint(100000, 999999))
        user = UserProfile.objects.create(name=name, email=email, password=password, user_type='passenger', otp=otp)
        send_mail(
            'Your Verification Code',
            f'Your OTP for AI Powered Car Services is {otp}',
            'yourapp@gmail.com',
            [email],
        )
        messages.success(request, 'We sent a verification code to your email.')
        return redirect('verify_otp', email=email)
    return render(request, 'register_passenger.html')

def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        if not email or not password:
            messages.error(request, 'All fields are required.')
            return render(request, 'login.html')
        try:
            user = UserProfile.objects.get(email=email, password=password)
            if not user.is_verified:
                messages.warning(request, 'Please verify your email before logging in.')
                return redirect('verify_otp', email=email)
            request.session['user_id'] = user.id
            if user.user_type == 'driver':
                return redirect('driver_dashboard')
            else:
                return redirect('passenger_dashboard')
        except UserProfile.DoesNotExist:
            messages.error(request, 'Invalid credentials.')
    return render(request, 'login.html')

def passenger_dashboard_view(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    try:
        user = UserProfile.objects.get(id=user_id, user_type='passenger')
        return render(request, 'passenger_dashboard.html', {'user': user})
    except UserProfile.DoesNotExist:
        return redirect('login')

def add_frequent_location_view(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    try:
        user = UserProfile.objects.get(id=user_id, user_type='passenger')
        return render(request, 'add_frequent_location.html', {'user': user})
    except UserProfile.DoesNotExist:
        return redirect('login')

def driver_dashboard_view(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    try:
        user = UserProfile.objects.get(id=user_id, user_type='driver')
        return render(request, 'driver_dashboard.html', {'user': user})
    except UserProfile.DoesNotExist:
        return redirect('login')

def verify_otp_view(request, email):
    user = UserProfile.objects.get(email=email)
    if request.method == 'POST':
        entered_otp = request.POST.get('otp')
        if user.otp == entered_otp:
            user.is_verified = True
            user.otp = None
            user.save()
            messages.success(request, 'Email verified successfully! You can now log in.')
            return redirect('login')
        else:
            messages.error(request, 'Invalid OTP. Try again.')
    return render(request, 'verify_otp.html', {'email': email})

def logout_view(request):
    request.session.flush()
    return redirect('home')

def book_ride_view(request):
    if request.method == 'POST':
        user_id = request.session.get('user_id')
        if not user_id:
            return redirect('login')
        try:
            user = UserProfile.objects.get(id=user_id, user_type='passenger')
            pickup_lat = request.POST.get('pickup_lat')
            pickup_lng = request.POST.get('pickup_lng')
            drop_lat = request.POST.get('drop_lat')
            drop_lng = request.POST.get('drop_lng')
            if not all([pickup_lat, pickup_lng, drop_lat, drop_lng]):
                messages.error(request, 'All coordinates are required.')
                return redirect('passenger_dashboard')
            RideRequest.objects.create(
                passenger=user,
                pickup_lat=float(pickup_lat),
                pickup_lng=float(pickup_lng),
                drop_lat=float(drop_lat),
                drop_lng=float(drop_lng),
                status='pending'
            )
            messages.success(request, 'Ride requested successfully. Waiting for driver...')
        except UserProfile.DoesNotExist:
            return redirect('login')
    return redirect('passenger_dashboard')

def update_driver_location(request):
    if request.method == 'POST':
        user_id = request.session.get('user_id')
        if not user_id:
            return JsonResponse({'error': 'Not logged in'}, status=401)
        try:
            user = UserProfile.objects.get(id=user_id, user_type='driver')
            lat = request.POST.get('lat')
            lng = request.POST.get('lng')
            if lat and lng:
                user.current_lat = float(lat)
                user.current_lng = float(lng)
                user.save()
                return JsonResponse({'success': True})
            else:
                return JsonResponse({'error': 'Invalid coordinates'}, status=400)
        except UserProfile.DoesNotExist:
            return JsonResponse({'error': 'Driver not found'}, status=404)
    return JsonResponse({'error': 'Invalid method'}, status=405)

def nearby_requests(request):
    if request.method == 'GET':
        user_id = request.session.get('user_id')
        if not user_id:
            return JsonResponse({'error': 'Not logged in'}, status=401)
        try:
            driver = UserProfile.objects.get(id=user_id, user_type='driver')
            driver_lat = request.GET.get('lat')
            driver_lng = request.GET.get('lng')
            if not driver_lat or not driver_lng:
                return JsonResponse({'error': 'Driver coordinates required'}, status=400)
            driver_lat = float(driver_lat)
            driver_lng = float(driver_lng)

            # Haversine formula to calculate distance
            def haversine(lat1, lon1, lat2, lon2):
                R = 6371  # Earth radius in km
                dlat = math.radians(lat2 - lat1)
                dlon = math.radians(lon2 - lon1)
                a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
                c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
                return R * c

            nearby_requests = []
            pending_requests = RideRequest.objects.filter(status='pending')
            for req in pending_requests:
                distance = haversine(driver_lat, driver_lng, req.pickup_lat, req.pickup_lng)
                if distance <= 5:  # Within 5 km
                    nearby_requests.append({
                        'id': req.id,
                        'passenger_name': req.passenger.name,
                        'pickup_lat': req.pickup_lat,
                        'pickup_lng': req.pickup_lng,
                        'drop_lat': req.drop_lat,
                        'drop_lng': req.drop_lng,
                        'distance': round(distance, 2)
                    })
            return JsonResponse({'requests': nearby_requests})
        except UserProfile.DoesNotExist:
            return JsonResponse({'error': 'Driver not found'}, status=404)
    return JsonResponse({'error': 'Invalid method'}, status=405)

def accept_ride(request, ride_id):
    logger = logging.getLogger(__name__)
    if request.method == 'POST':
        user_id = request.session.get('user_id')
        if not user_id:
            return JsonResponse({'error': 'Not logged in'}, status=401)
        try:
            driver = UserProfile.objects.get(id=user_id, user_type='driver')
            # Use get_object_or_404 to safely fetch ride
            ride = get_object_or_404(RideRequest, id=ride_id)
            if ride.status != 'pending':
                logger.warning(f"Driver {driver.id} tried to accept ride {ride_id} with status {ride.status}")
                return JsonResponse({'success': False, 'error': 'Ride already taken'}, status=409)
            ride.status = 'accepted'
            ride.driver = driver
            ride.save()
            logger.info(f"Driver {driver.id} accepted ride {ride_id}")
            return JsonResponse({'success': True, 'ride_id': ride.id, 'pickup_lat': ride.pickup_lat, 'pickup_lng': ride.pickup_lng})
        except UserProfile.DoesNotExist:
            return JsonResponse({'error': 'Driver not found'}, status=404)
    return JsonResponse({'error': 'Invalid method'}, status=405)

def ride_tracking_view(request, ride_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    try:
        user = UserProfile.objects.get(id=user_id)
        ride = RideRequest.objects.get(id=ride_id)
        if ride.passenger != user and ride.driver != user:
            return redirect('home')
        return render(request, 'ride_tracking.html', {'ride': ride, 'user': user})
    except (UserProfile.DoesNotExist, RideRequest.DoesNotExist):
        return redirect('home')

def my_ride_status_view(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return JsonResponse({'error': 'Not logged in'}, status=401)
    try:
        user = UserProfile.objects.get(id=user_id)
        if user.user_type == 'passenger':
            # Archive old cancelled or completed rides older than 5 minutes
            five_minutes_ago = timezone.now() - timedelta(minutes=5)
            RideRequest.objects.filter(
                passenger=user,
                status__in=['cancelled', 'completed'],
                created_at__lt=five_minutes_ago
            ).update(status='archived')

            # Get the most recent ride
            ride = RideRequest.objects.filter(passenger=user).exclude(status='archived').order_by('-id').first()
            if ride and ride.status in ['pending', 'accepted']:
                return JsonResponse({'ride': {'id': ride.id, 'status': ride.status}})
            else:
                return JsonResponse({'ride': None})
        else:
            ride = RideRequest.objects.filter(driver=user, status__in=['accepted']).first()
            if ride:
                return JsonResponse({'ride': {'id': ride.id, 'status': ride.status}})
            else:
                return JsonResponse({'ride': None})
    except UserProfile.DoesNotExist:
        return JsonResponse({'error': 'User not found'}, status=404)

def ride_coordinates_view(request, ride_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return JsonResponse({'error': 'Not logged in'}, status=401)
    try:
        user = UserProfile.objects.get(id=user_id)
        ride = RideRequest.objects.get(id=ride_id)
        if ride.passenger != user and ride.driver != user:
            return JsonResponse({'error': 'Access denied'}, status=403)
        data = {
            'passenger_lat': ride.passenger.current_lat,
            'passenger_lng': ride.passenger.current_lng,
        }
        if ride.driver:
            data['driver_lat'] = ride.driver.current_lat
            data['driver_lng'] = ride.driver.current_lng
        return JsonResponse(data)
    except (UserProfile.DoesNotExist, RideRequest.DoesNotExist):
        return JsonResponse({'error': 'Not found'}, status=404)

def ride_status(request, ride_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return JsonResponse({'error': 'Not logged in'}, status=401)
    try:
        user = UserProfile.objects.get(id=user_id)
        ride = RideRequest.objects.get(id=ride_id)
        if ride.passenger != user and ride.driver != user:
            return JsonResponse({'error': 'Access denied'}, status=403)
        data = {
            'status': ride.status,
            'passenger_lat': ride.passenger.current_lat,
            'passenger_lng': ride.passenger.current_lng,
        }
        if ride.driver:
            data['driver_lat'] = ride.driver.current_lat
            data['driver_lng'] = ride.driver.current_lng
        return JsonResponse(data)
    except (UserProfile.DoesNotExist, RideRequest.DoesNotExist):
        return JsonResponse({'error': 'Not found'}, status=404)

def cancel_ride(request, ride_id):
    if request.method == 'POST':
        user_id = request.session.get('user_id')
        if not user_id:
            return JsonResponse({'error': 'Not logged in'}, status=401)
        try:
            driver = UserProfile.objects.get(id=user_id, user_type='driver')
            ride = get_object_or_404(RideRequest, id=ride_id)
            if ride.driver != driver:
                return JsonResponse({'error': 'You are not assigned to this ride'}, status=403)
            if ride.status != 'accepted':
                return JsonResponse({'error': 'Ride cannot be cancelled'}, status=400)
            ride.status = 'cancelled'
            ride.driver = None
            ride.save()
            return JsonResponse({'success': True})
        except UserProfile.DoesNotExist:
            return JsonResponse({'error': 'Driver not found'}, status=404)
    return JsonResponse({'error': 'Invalid method'}, status=405)

@csrf_exempt
def update_passenger_location(request):
    if request.method == 'POST':
        user_id = request.session.get('user_id')
        if not user_id:
            return JsonResponse({'error': 'Not logged in'}, status=401)
        try:
            user = UserProfile.objects.get(id=user_id, user_type='passenger')
            data = json.loads(request.body)
            lat = data.get('lat')
            lng = data.get('lng')
            if lat is None or lng is None:
                return JsonResponse({'error': 'Latitude and longitude are required'}, status=400)
            user.current_lat = float(lat)
            user.current_lng = float(lng)
            user.save()
            return JsonResponse({'success': True, 'message': 'Location updated successfully'})
        except UserProfile.DoesNotExist:
            return JsonResponse({'error': 'Passenger not found'}, status=404)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
    return JsonResponse({'error': 'Invalid method'}, status=405)

def get_passenger_live_location(request):
    if request.method == 'GET':
        user_id = request.session.get('user_id')
        if not user_id:
            return JsonResponse({'error': 'Not logged in'}, status=401)
        try:
            user = UserProfile.objects.get(id=user_id, user_type='passenger')
            lat = user.current_lat
            lng = user.current_lng
            if lat is not None and lng is not None:
                return JsonResponse({'lat': lat, 'lng': lng})
            else:
                return JsonResponse({'error': 'Live location not found'}, status=404)
        except UserProfile.DoesNotExist:
            return JsonResponse({'error': 'Passenger not found'}, status=404)
    return JsonResponse({'error': 'Invalid method'}, status=405)

def driver_ride_summary_view(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return JsonResponse({'error': 'Not logged in'}, status=401)
    try:
        driver = UserProfile.objects.get(id=user_id, user_type='driver')
        rides = RideRequest.objects.filter(driver=driver).order_by('-created_at')

        def haversine(lat1, lon1, lat2, lon2):
            R = 6371
            dlat = math.radians(lat2 - lat1)
            dlon = math.radians(lon2 - lon1)
            a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
            c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
            return R * c

        completed, accepted, cancelled = [], [], []
        total_earnings = 0

        for ride in rides:
            distance_km = round(haversine(ride.pickup_lat, ride.pickup_lng, ride.drop_lat, ride.drop_lng), 2)
            fare = round(distance_km * 15, 2)
            ride_data = {
                'pickup_lat': ride.pickup_lat,
                'pickup_lng': ride.pickup_lng,
                'drop_lat': ride.drop_lat,
                'drop_lng': ride.drop_lng,
                'distance_km': distance_km,
                'fare': fare,
                'status': ride.status,
                'created_at': ride.created_at.strftime('%Y-%m-%d %H:%M:%S')
            }
            if ride.status == 'completed':
                completed.append(ride_data)
                total_earnings += fare
            elif ride.status == 'accepted':
                accepted.append(ride_data)
            elif ride.status == 'cancelled':
                cancelled.append(ride_data)

        return JsonResponse({
            'completed_rides': completed,
            'accepted_rides': accepted,
            'cancelled_rides': cancelled,
            'total_earnings': round(total_earnings, 2)
        })
    except UserProfile.DoesNotExist:
        return JsonResponse({'error': 'Driver not found'}, status=404)

@csrf_exempt
def save_frequent_location(request):
    if request.method == 'POST':
        user_id = request.session.get('user_id')
        if not user_id:
            return JsonResponse({'error': 'Not logged in'}, status=401)
        try:
            user = UserProfile.objects.get(id=user_id, user_type='passenger')
            data = json.loads(request.body)
            name = data.get('name')
            address = data.get('address')
            lat = data.get('lat')
            lng = data.get('lng')
            if not all([name, address, lat, lng]):
                return JsonResponse({'error': 'All fields are required'}, status=400)
            FrequentLocation.objects.create(
                user=user,
                name=name,
                address=address,
                lat=float(lat),
                lng=float(lng)
            )
            return JsonResponse({'success': True, 'message': 'Frequent location saved successfully'})
        except UserProfile.DoesNotExist:
            return JsonResponse({'error': 'Passenger not found'}, status=404)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
    return JsonResponse({'error': 'Invalid method'}, status=405)

def get_frequent_locations(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return JsonResponse({'error': 'Not logged in'}, status=401)
    try:
        user = UserProfile.objects.get(id=user_id, user_type='passenger')
        locations = FrequentLocation.objects.filter(user=user).values('id', 'name', 'address', 'lat', 'lng')
        return JsonResponse({'locations': list(locations)})
    except UserProfile.DoesNotExist:
        return JsonResponse({'error': 'Passenger not found'}, status=404)
