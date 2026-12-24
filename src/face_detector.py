import mediapipe as mp

from mediapipe.tasks import python
from mediapipe.tasks.python import vision


class FaceDetector:

    def __init__(self, model_path):

        base_options = python.BaseOptions(
            model_asset_path=str(model_path)
        )

        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_faces=1,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )

        self.detector = (
            vision.FaceLandmarker.create_from_options(options)
        )

        self.last_timestamp = -1

    def detect(self, frame, timestamp_ms):

        timestamp_ms = max(
            timestamp_ms,
            self.last_timestamp + 1
        )

        self.last_timestamp = timestamp_ms

        rgb_frame = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=frame
        )

        result = self.detector.detect_for_video(
            rgb_frame,
            timestamp_ms
        )

        if not result.face_landmarks:
            return None

        return result.face_landmarks[0]

    def close(self):
        self.detector.close()
