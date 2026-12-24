import numpy as np


class EyeDetector:

    # MediaPipe Face Mesh landmark indices
    LEFT_EYE = [362, 385, 387, 263, 373, 380]
    RIGHT_EYE = [33, 160, 158, 133, 153, 144]

    def calculate_ear(self, points):

        p1, p2, p3, p4, p5, p6 = points

        vertical_1 = np.linalg.norm(p2 - p6)
        vertical_2 = np.linalg.norm(p3 - p5)

        horizontal = np.linalg.norm(p1 - p4)

        if horizontal == 0:
            return 0.0

        ear = (
            vertical_1 + vertical_2
        ) / (2.0 * horizontal)

        return float(ear)

    def get_eye_points(self, landmarks, indices, width, height):

        points = []

        for index in indices:

            landmark = landmarks[index]

            x = int(landmark.x * width)
            y = int(landmark.y * height)

            points.append(np.array([x, y], dtype=np.float64))

        return points

    def calculate(self, landmarks, width, height):

        left_points = self.get_eye_points(
            landmarks,
            self.LEFT_EYE,
            width,
            height
        )

        right_points = self.get_eye_points(
            landmarks,
            self.RIGHT_EYE,
            width,
            height
        )

        left_ear = self.calculate_ear(left_points)
        right_ear = self.calculate_ear(right_points)

        average_ear = (left_ear + right_ear) / 2.0

        return left_ear, right_ear, average_ear

    def draw_eye_points(self, frame, landmarks, width, height):

        import cv2

        for indices in [self.LEFT_EYE, self.RIGHT_EYE]:

            points = self.get_eye_points(
                landmarks,
                indices,
                width,
                height
            )

            for point in points:

                x, y = point.astype(int)

                cv2.circle(
                    frame,
                    (x, y),
                    2,
                    (0, 255, 255),
                    -1
                )