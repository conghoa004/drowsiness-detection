from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "models" / "face_landmarker.task"
VOICES_DIR = BASE_DIR / "voices"

CAMERA_INDEX = 0

VIDEO_SOURCE = "./video/test.mp4"

FRAME_WIDTH = 1280
FRAME_HEIGHT = 720

# Eye Aspect Ratio threshold
EAR_THRESHOLD = 0.15

# Continuous eye closure duration in seconds
DROWSINESS_SECONDS = 0.5

# Mouth Aspect Ratio threshold
MAR_THRESHOLD = 0.5

# Continuous mouth opening duration in seconds
YAWN_SECONDS = 1.0

# Webcam display
WINDOW_NAME = "Drowsiness Detection"