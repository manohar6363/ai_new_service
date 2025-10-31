# TODO: Add Email OTP Verification to Django Ola Clone

## Tasks
- [x] Update UserProfile model in api/models.py: Add otp and is_verified fields
- [x] Run makemigrations and migrate for model changes
- [x] Configure email settings in uber_clone_project/settings.py
- [x] Update register_passenger_view in api/views.py: Generate OTP, send email, save OTP, redirect to verify_otp
- [x] Update register_driver_view in api/views.py: Same as passenger
- [x] Create verify_otp_view in api/views.py: Handle OTP verification
- [x] Create verify_otp.html template
- [x] Update login_view in api/views.py: Check is_verified before login
- [x] Add verify_otp URL in api/urls.py
- [ ] Test the full flow: Register -> OTP email -> Verify -> Login
