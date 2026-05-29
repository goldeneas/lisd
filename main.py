import cv2
import sys
import numpy as np
import mediapipe as mp
import string
import time
import pickle
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.vision.hand_landmarker import HandLandmarkerResult

# Mediapipe Hand Task
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

last_pred = None
pred_counter = 0
confirm_counter = 30
curr_sentence = ""

flip_frame = True
vision_result: HandLandmarkerResult | None = None


# OpenCV
cap = cv2.VideoCapture(0)
alphabet_model = pickle.load(open("alphabet_knn.pkl", "rb"))


def result_callback(result: HandLandmarkerResult, image: mp.Image, timestamp_ms: int):
    global vision_result

    # invertiamo destra e sinistra, se il frame e' stato invertito
    if flip_frame:
        for idx in range(len(result.handedness)):
            original_handedness = result.handedness[idx][0].category_name
            result.handedness[idx][0].category_name = (
                "Right" if original_handedness == "Left" else "Left"
            )

    vision_result = result


options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path="hand_landmarker.task"),
    result_callback=result_callback,
    num_hands=1,
    running_mode=VisionRunningMode.LIVE_STREAM,
)
detector = vision.HandLandmarker.create_from_options(options)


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

def predict_right(frame, landmarks):
    global last_pred
    global pred_counter
    global curr_sentence

    window_width = frame.shape[1]
    window_height = frame.shape[0]
    vector = get_absolute_landmarks(landmarks, window_width, window_height)

    vector = normalize_array(np.array(vector))
    vector = np.array(vector).reshape(1, -1)

    curr_pred = alphabet_model.predict(vector)[0]

    if last_pred == curr_pred:
        pred_counter += 1
    else:
        pred_counter = 0

    if pred_counter >= confirm_counter:
        pred_counter = 0
        curr_sentence += pred_to_char(curr_pred)

    last_pred = curr_pred

    progress_width = int((pred_counter / confirm_counter) * 400) # 400 pixel max
    cv2.rectangle(frame, (50, 220), (450, 240), (100, 100, 100), -1)
    cv2.rectangle(frame, (50, 220), (50 + progress_width, 240), (0, 255, 0), -1)

    write_text(frame, "Predizione: " + pred_to_char(curr_pred).upper(), 50, 200)

while True:
    ret, frame = cap.read()
    if flip_frame:
        frame = cv2.flip(frame, 1)

    if not ret:
        sys.exit("could not take webcam capture")

    write_text(frame, "Premi Q per uscire", 50, 50)

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

    frame_timestamp_ms = int(time.time() * 1000)
    detector.detect_async(mp_image, frame_timestamp_ms)

    if vision_result and vision_result.hand_landmarks:
        for i in range(len(vision_result.handedness)):
            handedness = vision_result.handedness[i][0].category_name
            landmarks = vision_result.hand_landmarks[i]

            if handedness == "Right":
                predict_right(frame, landmarks)

    # diesgnamo DOPO aver usato il modello!
    # altrimenti i landmarks potrebbero interferire
    if vision_result:
        frame = draw_landmarks_on_image(frame, vision_result)

    if curr_sentence == "":
        write_text(frame, "Non hai ancora scritto nulla!", 50, 100)
    else:
        write_text(frame, "Hai scritto: '" + str(curr_sentence) + "'", 50, 100)

    cv2.imshow("webcam", frame)
    key = cv2.waitKey(25)

    if key == ord("q"):
        break

detector.close()
cap.release()
cv2.destroyAllWindows()
