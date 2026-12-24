import urllib.request
from pathlib import Path

model_dir = Path("models")
model_dir.mkdir(exist_ok=True)

model_path = model_dir / "face_landmarker.task"

url = (
    "https://storage.googleapis.com/"
    "mediapipe-models/face_landmarker/"
    "face_landmarker/float16/1/"
    "face_landmarker.task"
)

if not model_path.exists():
    urllib.request.urlretrieve(url, model_path)
    print("Model downloaded successfully.")