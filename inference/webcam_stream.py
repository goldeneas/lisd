import cv2
import sys
import draw
import mediapipe as mp
import numpy as np

class WebcamStream:
    def __init__(self, flip_frame, ):
        self._flipped = flip_frame
        self._started = True
        self._last_pred = None
        self._pred_counter = 0
        self._confirm_counter = 20
        self._curr_sentence = ""

    def start(self):
        self.cap = cv2.VideoCapture(0)

    def read_frame(self):
        ret, frame = self.cap.read()
        if self.is_flipped():
            frame = cv2.flip(frame, 1)

        if not ret:
            sys.exit("could not take webcam capture")

        return frame

    def draw_landmarks(self, frame, knn_results):
        curr_frame = np.copy(frame)
        curr_frame = cv2.cvtColor(curr_frame, cv2.COLOR_RGB2BGR)

        for result in knn_results:
            curr_frame = draw_hand_landmarks_on_image(curr_frame, result.handedness(),
                                                      result.landmarks())

        rgb_frame = cv2.cvtColor(curr_frame, cv2.COLOR_BGR2RGB)
        return rgb_frame

    def register_prediction(self, prediction):
        if self._last_pred == prediction:
            self._pred_counter += 1
        else:
            self._pred_counter = 0

        if self._pred_counter >= self._confirm_counter:
            self._pred_counter = 0

            if prediction == "space":
                self._curr_sentence += " "
            elif prediction == "del":
                self._curr_sentence = self._curr_sentence[:-1]
            else:
                self._curr_sentence += prediction

        self._last_pred = prediction

    def show_prediction_progress(self, frame):
        progress_width = int(
            (self._pred_counter / self._confirm_counter) * 400
        )  # 400 pixel max

        cv2.rectangle(frame, (50, 320), (450, 340), (100, 100, 100), -1)
        cv2.rectangle(frame, (50, 320), (50 + progress_width, 340), (0, 255, 0), -1)

        if not self._last_pred:
            return

        draw.write_text(frame, "Predizione: " + self._last_pred.upper(), 50, 300)

    def show(self, frame):
        cv2.imshow("Webcam", frame)

        key = cv2.waitKey(25)
        if key == ord("q"):
            sys.exit()

    def is_flipped(self):
        return self._flipped

    def is_started(self):
        return self._started

    def close(self):
        self.cap.release()


# Visualizzazione
# https://colab.research.google.com/github/googlesamples/mediapipe/blob/main/examples/hand_landmarker/python/hand_landmarker.ipynb#scrollTo=s3E6NFV-00Qt&uniqifier=1
def draw_hand_landmarks_on_image(bgr_image, handedness, landmarks):
    mp_hands = mp.tasks.vision.HandLandmarksConnections
    mp_drawing = mp.tasks.vision.drawing_utils
    mp_drawing_styles = mp.tasks.vision.drawing_styles

    MARGIN = 10  # pixels
    FONT_SIZE = 1
    FONT_THICKNESS = 1
    HANDEDNESS_TEXT_COLOR = (88, 205, 54)  # vibrant green
    annotated_frame = np.copy(bgr_image)

    # Draw the hand landmarks.
    mp_drawing.draw_landmarks(
        annotated_frame,
        landmarks,
        mp_hands.HAND_CONNECTIONS,
        mp_drawing_styles.get_default_hand_landmarks_style(),
        mp_drawing_styles.get_default_hand_connections_style(),
    )

    # Get the top left corner of the detected hand's bounding box.
    height, width, _ = annotated_frame.shape
    x_coordinates = [landmark.x for landmark in landmarks]
    y_coordinates = [landmark.y for landmark in landmarks]
    text_x = int(min(x_coordinates) * width)
    text_y = int(min(y_coordinates) * height) - MARGIN

    # Draw handedness (left or right hand) on the image.
    cv2.putText(
        annotated_frame,
        f"{handedness}",
        (text_x, text_y),
        cv2.FONT_HERSHEY_DUPLEX,
        FONT_SIZE,
        HANDEDNESS_TEXT_COLOR,
        FONT_THICKNESS,
        cv2.LINE_AA,
    )

    return annotated_frame
