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
    running_mode=VisionRunningMode.LIVE_STREAM,
)
detector = vision.HandLandmarker.create_from_options(options)

# Image Collection Task
DATA_DIR = "./data"
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

dataset_size = 100
cap = cv2.VideoCapture(0)

while True:
    class_name = datetime.datetime.now()
    if not os.path.exists(os.path.join(DATA_DIR, str(class_name))):
        os.makedirs(os.path.join(DATA_DIR, str(class_name)))

    while True:
        ret, frame = cap.read()
        if not ret:
            sys.exit("could not take webcam capture")

        cv2.putText(
            frame,
            "Pronto! Premi Q per iniziare",
            (100, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.3,
            (0, 255, 0),
            3,
            cv2.LINE_AA,
        )

        # runna in un thread separato
        frame_timestamp_ms = int(time.time() * 1000)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.array(frame))
        detector.detect_async(mp_image, frame_timestamp_ms)

        print("Found: " + str(vision_result))

        cv2.imshow("webcam", frame)
        if cv2.waitKey(25) == ord("q"):
            break

    counter = 0
    while counter < dataset_size:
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
        dest_dir = os.path.join(DATA_DIR, str(class_name), str(counter), ".jpg")
        cv2.imwrite(dest_dir, frame)
        counter += 1
