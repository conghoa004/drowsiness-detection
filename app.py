import cv2
import time

from config import (
    MODEL_PATH,
    VOICES_DIR,
    CAMERA_INDEX,
    FRAME_WIDTH,
    FRAME_HEIGHT,
    EAR_THRESHOLD,
    DROWSINESS_SECONDS,
    MAR_THRESHOLD,
    YAWN_SECONDS,
    WINDOW_NAME,
    VIDEO_SOURCE
)

from src.face_detector import FaceDetector
from src.eye_detector import EyeDetector
from src.mouth_detector import MouthDetector
from src.drowsiness_detector import DrowsinessDetector
from src.alarm import Alarm


def draw_text(frame, text, position, color, scale=0.7):

    cv2.putText(
        frame,
        text,
        position,
        cv2.FONT_HERSHEY_SIMPLEX,
        scale,
        color,
        2,
        cv2.LINE_AA
    )


def main():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model not found: {MODEL_PATH}"
        )

    camera = cv2.VideoCapture(CAMERA_INDEX)

    if not camera.isOpened():
        raise RuntimeError("Cannot open webcam.")

    camera.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

    face_detector = None
    alarm = None

    try:

        face_detector = FaceDetector(MODEL_PATH)
        eye_detector = EyeDetector()
        mouth_detector = MouthDetector()

        drowsiness_detector = DrowsinessDetector(
            EAR_THRESHOLD,
            DROWSINESS_SECONDS,
            MAR_THRESHOLD,
            YAWN_SECONDS,
        )

        alarm = Alarm(VOICES_DIR)

        previous_time = time.monotonic()

        while True:

            success, frame = camera.read()

            if not success:
                break

            frame = cv2.flip(frame, 1)

            height, width = frame.shape[:2]

            rgb_frame = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            timestamp_ms = int(time.monotonic() * 1000)

            landmarks = face_detector.detect(
                rgb_frame,
                timestamp_ms
            )

            if landmarks is None:

                alarm.stop("sleeping")

                drowsiness_detector.reset()

                draw_text(
                    frame,
                    "NO FACE DETECTED",
                    (30, 50),
                    (0, 165, 255)
                )

            else:

                left_ear, right_ear, average_ear = (
                    eye_detector.calculate(
                        landmarks,
                        width,
                        height
                    )
                )

                mar = mouth_detector.calculate(
                    landmarks,
                    width,
                    height
                )

                result = drowsiness_detector.update(
                    average_ear,
                    mar
                )

                eye_detector.draw_eye_points(
                    frame,
                    landmarks,
                    width,
                    height
                )

                mouth_detector.draw_mouth_points(
                    frame,
                    landmarks,
                    width,
                    height
                )

                if result["is_sleeping"]:

                    alarm.play("sleeping", loop=True)

                    status = "SLEEPING - WAKE UP!"
                    color = (0, 0, 255)

                elif result["is_yawning"]:

                    alarm.play("drowsiness", loop=False)

                    status = "DROWSY - YAWNING!"
                    color = (0, 165, 255)

                else:

                    alarm.stop("sleeping")

                    status = "AWAKE"
                    color = (0, 255, 0)

                draw_text(
                    frame,
                    f"Status: {status}",
                    (30, 50),
                    color
                )

                draw_text(
                    frame,
                    f"EAR: {average_ear:.3f}",
                    (30, 90),
                    (255, 255, 255)
                )

                draw_text(
                    frame,
                    f"Left EAR: {left_ear:.3f}",
                    (30, 125),
                    (255, 255, 255)
                )

                draw_text(
                    frame,
                    f"Right EAR: {right_ear:.3f}",
                    (30, 160),
                    (255, 255, 255)
                )

                draw_text(
                    frame,
                    f"Closed: {result['closed_duration']:.2f}s",
                    (30, 195),
                    (255, 255, 255)
                )

                draw_text(
                    frame,
                    f"MAR: {mar:.3f}",
                    (30, 230),
                    (255, 255, 255)
                )

                draw_text(
                    frame,
                    f"Yawn: {result['yawn_duration']:.2f}s",
                    (30, 265),
                    (255, 255, 255)
                )

            current_time = time.monotonic()

            elapsed = current_time - previous_time

            fps = 1.0 / elapsed if elapsed > 0 else 0.0

            previous_time = current_time

            draw_text(
                frame,
                f"FPS: {fps:.1f}",
                (width - 160, 40),
                (255, 255, 0)
            )

            cv2.imshow(WINDOW_NAME, frame)

            key = cv2.waitKey(1) & 0xFF

            if (
                key == ord("q")
                or cv2.getWindowProperty(
                    WINDOW_NAME,
                    cv2.WND_PROP_VISIBLE
                ) < 1
            ):
                break

    finally:

        if alarm is not None:
            alarm.close()
        if face_detector is not None:
            face_detector.close()
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
