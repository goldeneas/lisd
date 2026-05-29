import os
import cv2
import datetime
import sys
import numpy as np
import mediapipe as mp
import time
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.vision.hand_landmarker import HandLandmarkerResult

# Mediapipe Hand Task
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

vision_result: HandLandmarkerResult | None = None


def result_callback(result: HandLandmarkerResult, image: mp.Image, timestamp_ms: int):
    global vision_result
    vision_result = result


options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path="hand_landmarker.task"),
    result_callback=result_callback,
    num_hands=2,
    min_hand_detection_confidence=0.3,
    min_hand_presence_confidence=0.3,
    running_mode=VisionRunningMode.LIVE_STREAM,
)
detector = vision.HandLandmarker.create_from_options(options)

# Image Collection Task
DATA_DIR = "./data"
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

dataset_size = 100
cap = cv2.VideoCapture(0)

def collect(class_name, size):
    counter = 0
    while counter < size:
        ret, frame = cap.read()

        if not ret:
            sys.exit("could not take webcam capture")

        cv2.imshow("webcam", frame)
        cv2.putText(
            frame,
            "Scrivo immagine " + str(counter) + " per dataset " + str(class_name),
            (100, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.3,
            (0, 255, 0),
            3,
            cv2.LINE_AA,
        )

        cv2.waitKey(25)
        dest_dir = os.path.join(DATA_DIR, str(class_name), f"{counter}.jpg")
        cv2.imwrite(dest_dir, frame)
        counter += 1


# Visualizzazione
# https://colab.research.google.com/github/googlesamples/mediapipe/blob/main/examples/hand_landmarker/python/hand_landmarker.ipynb#scrollTo=s3E6NFV-00Qt&uniqifier=1
mp_hands = mp.tasks.vision.HandLandmarksConnections
mp_drawing = mp.tasks.vision.drawing_utils
mp_drawing_styles = mp.tasks.vision.drawing_styles

MARGIN = 10  # pixels
FONT_SIZE = 1
FONT_THICKNESS = 1
HANDEDNESS_TEXT_COLOR = (88, 205, 54)  # vibrant green


def draw_landmarks_on_image(bgr_image, detection_result):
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

        original_handedness = handedness[0].category_name
        corrected_handedness = "Right" if original_handedness == "Left" else "Left"

        # Draw handedness (left or right hand) on the image.
        cv2.putText(
            annotated_image,
            f"{corrected_handedness}",
            (text_x, text_y),
            cv2.FONT_HERSHEY_DUPLEX,
            FONT_SIZE,
            HANDEDNESS_TEXT_COLOR,
            FONT_THICKNESS,
            cv2.LINE_AA,
        )

    return annotated_image


while True:
    class_name = datetime.datetime.now()
    if not os.path.exists(os.path.join(DATA_DIR, str(class_name))):
        os.makedirs(os.path.join(DATA_DIR, str(class_name)))

    while True:
        ret, frame = cap.read()
        frame = cv2.flip(frame, 1)

        if not ret:
            sys.exit("could not take webcam capture")

        cv2.putText(
            frame,
            "Pronto! Premi W per iniziare, Q per uscire",
            (100, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.3,
            (0, 255, 0),
            3,
            cv2.LINE_AA,
        )

        # runna in un thread separato
        frame_timestamp_ms = int(time.time() * 1000)

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        detector.detect_async(mp_image, frame_timestamp_ms)

        if vision_result is not None:
            frame = draw_landmarks_on_image(frame, vision_result)

        cv2.imshow("webcam", frame)
        key = cv2.waitKey(25)

        if key == ord("w"):
            collect(class_name, dataset_size)
            break
        elif key == ord("q"):
            sys.exit()
