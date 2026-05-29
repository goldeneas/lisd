import cv2
import sys
import numpy as np
import mediapipe as mp
import time
import pickle
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.vision.hand_landmarker import HandLandmarkerResult

# Mediapipe Hand Task
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

flip_frame = True
vision_result: HandLandmarkerResult | None = None


# OpenCV
cap = cv2.VideoCapture(0)
model = pickle.load(open("knn_model.pkl", "rb"))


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
    min_hand_detection_confidence=0.3,
    min_hand_presence_confidence=0.3,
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
def norm_min_max(vec: np.ndarray) -> list:
    v_min = vec.min()
    v_max = vec.max()

    norm = (vec - v_min) / (v_max - v_min)
    return norm.tolist()


def get_mediapipe_keypoints(landmark, window_w: int, window_h: int) -> list:
    """
    get_mediapipe_keypoints()

    This method is used to extract keypoints.
    Mediapipe keypoits are normalized, window_w and window_h are used to remove normalization.

    input:
        - landmark      : Mediapipe landmarks
        - window_w (int): GUI width
        - window_h (int): GUI height
    output:
        - vector (list): vector of keypoints -> ex: [X1, Y1, ... , Xn, Yn]
    """
    # Init output vector
    vector = []

    # For each landmark
    for markers in landmark:
        # For each marker
        for mark in range(len(markers.landmark)):
            # Get X and Y keypoint not normalized
            vector.append(markers.landmark[mark].x * window_w)
            vector.append(markers.landmark[mark].y * window_h)

    return vector


while True:
    ret, frame = cap.read()
    if flip_frame:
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

    if vision_result and vision_result.hand_landmarks:
        frame = draw_landmarks_on_image(frame, vision_result)
        vector = get_mediapipe_keypoints(
            vision_result.hand_landmarks[0], frame.shape[1], frame.shape[0]
        )

        vector = norm_min_max(np.array(vector).reshape(-1, 1))
        pred = model.predict([vector])[0]

        print(pred)

    cv2.imshow("webcam", frame)
    key = cv2.waitKey(25)

    if key == ord("q"):
        sys.exit()
