# file: config.py

# --- Paths ---
DB_VOICES_PATH = "database/voices/"
DB_FINGERPRINTS_PATH = "database/fingerprints/"
FACE_DATA_PATH = "data/"
CLASSIFIER_PATH = "classifier.xml"
HAARCASCADE_PATH = "haarcascade_frontalface_default.xml"

# --- Audio Settings ---
RECORD_SECONDS = 5
SAMPLE_RATE = 44100

# --- Thresholds ---
FINGERPRINT_SIMILARITY_THRESHOLD = 95.0
VOICE_DISTANCE_THRESHOLD = 30
FACE_CONFIDENCE_THRESHOLD = 77