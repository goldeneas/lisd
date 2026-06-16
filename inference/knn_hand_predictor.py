import cv2
import sys
import numpy as np
import mediapipe as mp
import time
import pickle
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.vision.hand_landmarker import HandLandmarkerResult
from config_manager import config

from knn_prediction_result import KNNHandPredictionResult

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode


class KNNHandPredictor:
    def __init__(self, is_frame_flipped=None):
        self.is_started = False
        self.is_frame_flipped = is_frame_flipped if is_frame_flipped is not None else config.get('webcam.flipped', True)
        self.vision_result = None
        self.mp_detector = None

    def start(self):
        # retrain if needed
        # self.digits_model = pickle.load(open("digits_knn.pkl", "rb"))

        alphabet_path = config.get('models.alphabet_knn', 'alphabet_knn.pkl')
        self.alphabet_model = pickle.load(open(alphabet_path, "rb"))
        self.digits_model = None

        def result_callback(
            result: HandLandmarkerResult, image: mp.Image, timestamp_ms: int
        ):

            # invertiamo destra e sinistra, se il frame e' stato invertito
            if self.is_frame_flipped:
                for idx in range(len(result.handedness)):
                    original_handedness = result.handedness[idx][0].category_name
                    result.handedness[idx][0].category_name = (
                        "Right" if original_handedness == "Left" else "Left"
                    )

            self.vision_result = result

        landmarker_path = config.get('models.hand_landmarker', 'hand_landmarker.task')
        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=landmarker_path),
            result_callback=result_callback,
            num_hands=1,
            running_mode=VisionRunningMode.LIVE_STREAM,
        )

        self.mp_detector = vision.HandLandmarker.create_from_options(options)
        self.is_started = True

    def predict(self, frame):
        if not self.is_started:
            print("tried updating KNNHandPredictor without starting!")
            return

        if not self.mp_detector:
            sys.exit("could not get mediapipe detector!")

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        frame_timestamp_ms = int(time.time() * 1000)
        self.mp_detector.detect_async(mp_image, frame_timestamp_ms)

        results = []

        if self.vision_result and self.vision_result.hand_landmarks:
            for i in range(len(self.vision_result.handedness)):
                handedness = self.vision_result.handedness[i][0].category_name
                landmarks = self.vision_result.hand_landmarks[i]

                vector = get_flattened_landmarks(landmarks)

                vector = normalize_array(np.array(vector).reshape(-1, 1))
                vector = np.array(vector).reshape(1, -1)
                curr_pred = self.predict_alphabet(vector)

                result = KNNHandPredictionResult(curr_pred, handedness, landmarks)
                results.append(result)

        return results

    def close(self):
        if self.mp_detector:
            self.mp_detector.close()

    def predict_alphabet(self, vector):
        return self.alphabet_model.predict(vector)[0]

def normalize_array(vec: np.ndarray) -> list:
    vec = np.asarray(vec, dtype=float).flatten()

    wrist_x = vec[0]
    wrist_y = vec[1]

    # Trasla tutti i landmark rispetto al polso
    for i in range(0, len(vec), 2):
        vec[i]   -= wrist_x
        vec[i+1] -= wrist_y

    # Normalizza per la scala
    scale = np.max(np.abs(vec[2:]))
    if scale > 0:
        vec = vec / scale

    return vec.tolist()

def get_flattened_landmarks(landmark) -> list:
    vector = []

    for marker in landmark:
        vector.append(marker.x)
        vector.append(marker.y)

    return vector
