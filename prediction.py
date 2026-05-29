import cv2
import sys
import numpy as np
import mediapipe as mp
import string
import time
import pickle
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.vision.hand_landmarker import HandLandmarkerResult

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode


class HandPredictor:
    def __init__(self):
        self.is_started = False
        self.last_pred = None
        self.pred_counter = 0
        self.confirm_counter = 30
        self.curr_sentence = ""
        self.flip_frame = True
        self.vision_result = None
        self.mp_detector = None

    def start(self):
        self.cap = cv2.VideoCapture(0)
        self.alphabet_model = pickle.load(open("alphabet_knn.pkl", "rb"))

        def result_callback(
            result: HandLandmarkerResult, image: mp.Image, timestamp_ms: int
        ):

            # invertiamo destra e sinistra, se il frame e' stato invertito
            if self.flip_frame:
                for idx in range(len(result.handedness)):
                    original_handedness = result.handedness[idx][0].category_name
                    result.handedness[idx][0].category_name = (
                        "Right" if original_handedness == "Left" else "Left"
                    )

            self.vision_result = result

        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path="hand_landmarker.task"),
            result_callback=result_callback,
            num_hands=1,
            running_mode=VisionRunningMode.LIVE_STREAM,
        )

        self.mp_detector = vision.HandLandmarker.create_from_options(options)
        self.is_started = True

    def update(self):
        if not self.is_started:
            print("Tried updating HandPrediction without starting!")
            return

        if not self.mp_detector:
            sys.exit("could not get mediapipe detector!")

        ret, frame = self.cap.read()
        if self.flip_frame:
            frame = cv2.flip(frame, 1)

        if not ret:
            sys.exit("could not take webcam capture")

        write_text(frame, "Premi Q per uscire", 50, 50)
        write_text(frame, "Premi C per eliminare l'ultima lettera", 50, 90)

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        frame_timestamp_ms = int(time.time() * 1000)
        self.mp_detector.detect_async(mp_image, frame_timestamp_ms)

        if self.vision_result and self.vision_result.hand_landmarks:
            for i in range(len(self.vision_result.handedness)):
                handedness = self.vision_result.handedness[i][0].category_name
                landmarks = self.vision_result.hand_landmarks[i]

                if handedness == "Right":
                    self.predict_right(frame, landmarks)

        # diesgnamo DOPO aver usato il modello!
        # altrimenti i landmarks potrebbero interferire
        if self.vision_result:
            frame = draw_landmarks_on_image(frame, self.vision_result)

        if self.curr_sentence == "":
            write_text(frame, "Non hai ancora scritto nulla!", 50, 200)
        else:
            write_text(frame, "Hai scritto: '" + str(self.curr_sentence) + "'", 50, 200)

        cv2.imshow("webcam", frame)
        key = cv2.waitKey(25)

        if key == ord("q"):
            self.is_started = False
        elif key == ord("c"):
            self.curr_sentence = self.curr_sentence[:-1]

    def close(self):
        if self.mp_detector:
            self.mp_detector.close()

        self.cap.release()
        cv2.destroyAllWindows()

    def predict_right(self, frame, landmarks):
        window_width = frame.shape[1]
        window_height = frame.shape[0]
        vector = get_absolute_landmarks(landmarks, window_width, window_height)

        vector = normalize_array(np.array(vector))
        vector = np.array(vector).reshape(1, -1)

        curr_pred = self.alphabet_model.predict(vector)[0]

        if self.last_pred == curr_pred:
            self.pred_counter += 1
        else:
            self.pred_counter = 0

        if self.pred_counter >= self.confirm_counter:
            self.pred_counter = 0
            self.curr_sentence += pred_to_char(curr_pred)

        self.last_pred = curr_pred

        progress_width = int(
            (self.pred_counter / self.confirm_counter) * 400
        )  # 400 pixel max

        cv2.rectangle(frame, (50, 320), (450, 340), (100, 100, 100), -1)
        cv2.rectangle(frame, (50, 320), (50 + progress_width, 340), (0, 255, 0), -1)

        write_text(frame, "Predizione: " + pred_to_char(curr_pred).upper(), 50, 300)


# normalizza il vettore con valori da 0 ad 1
def normalize_array(vec: np.ndarray) -> list:
    vec = np.asarray(vec, dtype=float).flatten()

    v_min = vec.min()
    v_max = vec.max()

    norm = (vec - v_min) / (v_max - v_min)
    return norm.tolist()


# il modello che usiamo richiede coordinate NON normalizzate
def get_absolute_landmarks(landmark, window_w: int, window_h: int) -> list:
    vector = []

    for marker in landmark:
        # Get X and Y keypoint not normalized
        vector.append(marker.x * window_w)
        vector.append(marker.y * window_h)

    return vector


def write_text(image, text, pos_x, pos_y):
    cv2.putText(
        image,
        text,
        (pos_x, pos_y),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.3,
        (0, 255, 0),
        3,
        cv2.LINE_AA,
    )


def pred_to_char(pred):
    alphabet = list(string.ascii_lowercase)
    return alphabet[pred]


# Visualizzazione
# https://colab.research.google.com/github/googlesamples/mediapipe/blob/main/examples/hand_landmarker/python/hand_landmarker.ipynb#scrollTo=s3E6NFV-00Qt&uniqifier=1
def draw_landmarks_on_image(bgr_image, detection_result):
    mp_hands = mp.tasks.vision.HandLandmarksConnections
    mp_drawing = mp.tasks.vision.drawing_utils
    mp_drawing_styles = mp.tasks.vision.drawing_styles

    MARGIN = 10  # pixels
    FONT_SIZE = 1
    FONT_THICKNESS = 1
    HANDEDNESS_TEXT_COLOR = (88, 205, 54)  # vibrant green

    hand_landmarks_list = detection_result.hand_landmarks
    handedness_list = detection_result.handedness
    annotated_image = np.copy(bgr_image)

    # Loop through the detected hands to visualize.
    for idx in range(len(hand_landmarks_list)):
        hand_landmarks = hand_landmarks_list[idx]
        handedness = handedness_list[idx]

        # Draw the hand landmarks.
        mp_drawing.draw_landmarks(
            annotated_image,
            hand_landmarks,
            mp_hands.HAND_CONNECTIONS,
            mp_drawing_styles.get_default_hand_landmarks_style(),
            mp_drawing_styles.get_default_hand_connections_style(),
        )

        # Get the top left corner of the detected hand's bounding box.
        height, width, _ = annotated_image.shape
        x_coordinates = [landmark.x for landmark in hand_landmarks]
        y_coordinates = [landmark.y for landmark in hand_landmarks]
        text_x = int(min(x_coordinates) * width)
        text_y = int(min(y_coordinates) * height) - MARGIN

        # Draw handedness (left or right hand) on the image.
        cv2.putText(
            annotated_image,
            f"{handedness[0].category_name}",
            (text_x, text_y),
            cv2.FONT_HERSHEY_DUPLEX,
            FONT_SIZE,
            HANDEDNESS_TEXT_COLOR,
            FONT_THICKNESS,
            cv2.LINE_AA,
        )

    return annotated_image
