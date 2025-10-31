# TODO: Add Voice Input Feature to Passenger Dashboard

- [x] Add microphone button HTML element after "Drop Address" input
- [x] Add JavaScript function to initialize SpeechRecognition API on button click
- [x] Implement NLP parsing logic to extract pickup and drop locations from speech transcript
- [x] Add function to geocode locations using Nominatim API
- [x] Update hidden lat/lng fields and address inputs based on geocoded results
- [x] Update map markers and zoom to fit both if both locations are set
- [x] Add error handling for speech recognition and geocoding failures
- [x] Test voice feature and verify existing functionality remains intact
