import numpy as np


class MouthDetector:
    """Computes Mouth Aspect Ratio (MAR) from MediaPipe inner lip landmarks."""

    # MediaPipe Face Mesh inner lip landmark indices:
    # [left_corner, upper_left, upper_center, upper_right,
    #  right_corner, lower_right, lower_center, lower_left]
    INNER_MOUTH = [78, 81, 13, 311, 308, 402, 14, 178]

    def calculate_mar(self, points):
        """Return MAR from 8 ordered inner mouth points."""
        p1, p2, p3, p4, p5, p6, p7, p8 = points

        vertical_1 = np.linalg.norm(p2 - p8)
        vertical_2 = np.linalg.norm(p3 - p7)
        vertical_3 = np.linalg.norm(p4 - p6)
        horizontal = np.linalg.norm(p1 - p5)

        if horizontal == 0:
            return 0.0

        mar = (vertical_1 + vertical_2 + vertical_3) / (3.0 * horizontal)
        return float(mar)

    def get_mouth_points(self, landmarks, width, height):
        """Extract pixel coordinates for inner mouth landmarks."""
        points = []

        for index in self.INNER_MOUTH:
            landmark = landmarks[index]
            x = int(landmark.x * width)
            y = int(landmark.y * height)
            points.append(np.array([x, y], dtype=np.float64))

        return points

    def calculate(self, landmarks, width, height):
        """Calculate MAR for the detected face landmarks."""
        mouth_points = self.get_mouth_points(landmarks, width, height)
        return self.calculate_mar(mouth_points)

    def draw_mouth_points(self, frame, landmarks, width, height):
        """Draw inner mouth landmark points on the frame."""
        import cv2

        points = self.get_mouth_points(landmarks, width, height)

        for point in points:
            x, y = point.astype(int)
            cv2.circle(frame, (x, y), 2, (255, 255, 0), -1)
