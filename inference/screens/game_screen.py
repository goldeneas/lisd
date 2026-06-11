import cv2
import numpy as np
import mediapipe as mp
import draw

LETTER_SPACING = 5

class GameScreen:
    def __init__(self, hand_predictor):
        self._hand_predictor = hand_predictor
        self._curr_word = ""

    def start_game(self, webcam, target_word):
        self._curr_word = ""

        word_len = len(target_word)
        while True:
            curr_word_len = len(self._curr_word)
            if word_len == curr_word_len:
                self.on_win()
                break

            frame = webcam.read_frame()
            result = self._hand_predictor.predict(frame)

            frame = self.draw_landmarks(frame, [result])

            prediction = result.prediction()
            required_prediction = target_word[curr_word_len]

            if prediction == required_prediction:
                self._curr_word += prediction
                curr_word_len = len(self._curr_word)

            for i in range (0, curr_word_len):
                draw.write_text(frame, self._curr_word[i], (0, 255, 0), LETTER_SPACING * i, 0)
            for i in range (curr_word_len, word_len):
                draw.write_text(frame, target_word[i], (0, 0, 255), LETTER_SPACING * i, 0)

            webcam.show(frame)

    def draw_landmarks(self, frame, prediction_results):
        curr_frame = np.copy(frame)
        curr_frame = cv2.cvtColor(curr_frame, cv2.COLOR_RGB2BGR)

        for result in prediction_results:
            curr_frame = draw_hand_landmarks_on_image(curr_frame, result.handedness(),
                                                      result.landmarks())

        rgb_frame = cv2.cvtColor(curr_frame, cv2.COLOR_BGR2RGB)
        return rgb_frame

    def on_win(self):
        pass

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
