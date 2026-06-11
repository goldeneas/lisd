import draw
from webcam_stream import WebcamStream
from knn_hand_prediction import KNNHandPredictor

is_webcam_flipped = True

TM_MODEL_PATH = "ts_model/model.savedmodel" 
TM_LABEL_PATH = "ts_model/labels.txt"

webcam = WebcamStream(is_webcam_flipped)

knn_predictor = KNNHandPredictor(is_webcam_flipped)
tm_predictor = TMHandPredictor(TM_MODEL_PATH, TM_LABEL_PATH, is_webcam_flipped)
hand_predictor = HandPredictor(tm_hand_predictor, knn_hand_predictor)

webcam.start()
knn_predictor.start()
tm_predictor.start()

game_screen = GameScreen(hand_predictor)
coco_screen = CocoScreen()

target_word = None
find_coco_object = False

while webcam.is_started():
    frame = webcam.read_frame()

    if find_coco_object:
        target_word = coco_screen.find_object(webcam)

    if target_word:
        game_screen.set_target_word(target_word)
        game_screen.start_game(webcam)

        target_word = None

    webcam.show(frame)

knn_predictor.close()
webcam.close()
