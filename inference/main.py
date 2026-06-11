import cv2, draw
from webcam_stream import WebcamStream
from screens.coco_screen import CocoScreen
from screens.game_screen import GameScreen
from knn_hand_predictor import KNNHandPredictor
from tm_hand_predictor import TMHandPredictor
from hand_predictor import HandPredictor


is_webcam_flipped = True

TM_MODEL_PATH = "ts_model/model.savedmodel" 
TM_LABEL_PATH = "ts_model/labels.txt"

webcam = WebcamStream(is_webcam_flipped)

knn_predictor = KNNHandPredictor(is_webcam_flipped)
tm_predictor = TMHandPredictor(TM_MODEL_PATH, TM_LABEL_PATH, is_webcam_flipped)
hand_predictor = HandPredictor(tm_predictor, knn_predictor)

webcam.start()
knn_predictor.start()
tm_predictor.start()

game_screen = GameScreen(hand_predictor)
coco_screen = CocoScreen()

target_word = None

while webcam.is_started():
    frame = webcam.read_frame()
    draw.write_text(frame, "Premi Invio per iniziare a giocare!", 100, 100)

    # Controllo tasti premuti da tastiera
    keyboard_input = cv2.waitKey(25)

    # Se si preme il tasto 'invio' sulla tastiera, si interrompe la ObjectDetection
    if keyboard_input == 13:
        target_word = coco_screen.find_object(webcam)

    if target_word:
        game_screen.set_target_word(target_word)
        game_screen.start_game(webcam)

        target_word = None

    webcam.show(frame)

knn_predictor.close()
webcam.close()