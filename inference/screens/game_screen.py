import re

import cv2
import numpy as np
import mediapipe as mp
import draw

class GameScreen:
    def __init__(self, hand_predictor):
        self._hand_predictor = hand_predictor
        self._curr_word = ""
        self._confirm_counter = 20
        self._error_counter = 30
        self._counter_map = {}
        self._show_sign_image = False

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

            self.draw_ui(frame, target_word, webcam)

            if result:
                frame = self.draw_landmarks(frame, [result])

                prediction = result.prediction().lower()
                if self.handle_prediction(prediction, target_word):
                    draw.write_text(frame, "Non muovere la mano per confermare il segno!", (0, 127, 128), 200, 200)

            webcam.show(frame)

    def draw_ui(self, frame, target_word, webcam):
        word_len = len(target_word)
        curr_word_len = len(self._curr_word)

        x_offset = 20

        for i in range(word_len):
            if i < curr_word_len:
                char_to_print = self._curr_word[i]
                color = (0, 255, 0)
            else:
                char_to_print = target_word[i]
                color = (0, 0, 255)

            draw.write_text(frame, char_to_print, color, x_offset, 50)
            char_width = draw.get_char_width(char_to_print)
            x_offset += char_width

        if self._show_sign_image:
            required_prediction = target_word[curr_word_len]

            img = draw.load_solution_image(required_prediction)
            if img is None:
                return

            w_width, _ = webcam.shape()
            i_height, i_width, _ = img.shape

            x_pos = w_width - i_width - 20
            y_pos = 20

            frame[y_pos:y_pos + i_height, x_pos:x_pos + i_width] = img

    def handle_prediction(self, prediction, target_word):
        """
           Ritorna True se la predizione è la lettera corretta della parola della sfida 
           False se la predizione è di un'altra lettera
        """
        curr_word_len = len(self._curr_word)
        required_prediction = target_word[curr_word_len]

        if required_prediction == " ":
            self._curr_word += " "
            return True

        if prediction not in self._counter_map:
            self._counter_map[prediction] = 0

        self._counter_map[prediction] += 1

        is_correct_prediction = prediction == required_prediction
        is_over_error_treshold = self._counter_map[prediction] > self._error_counter
        is_over_confirm_treshold = self._counter_map[prediction] >= self._confirm_counter

        if not is_correct_prediction and is_over_error_treshold:
            self._show_sign_image = True
        elif is_correct_prediction and is_over_confirm_treshold:
            self._curr_word += prediction
            self._counter_map.clear()
            self._show_sign_image = False

        return is_correct_prediction

    def draw_landmarks(self, frame, prediction_results):
        curr_frame = frame.copy()

        for result in prediction_results:
            curr_frame = draw_hand_landmarks_on_image(curr_frame, result.handedness(),
                                                      result.landmarks())

        return curr_frame

    def on_win(self):
        pass

# Visualizzazione
# https://colab.research.google.com/github/googlesamples/mediapipe/blob/main/examples/hand_landmarker/python/hand_landmarker.ipynb#scrollTo=s3E6NFV-00Qt&uniqifier=1
def draw_hand_landmarks_on_image(bgr_image, handedness, landmarks):
    mp_hands = mp.tasks.vision.HandLandmarksConnections
    mp_drawing = mp.tasks.vision.drawing_utils
    mp_drawing_styles = mp.tasks.vision.drawing_styles

    MARGIN = 30  # pixels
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
