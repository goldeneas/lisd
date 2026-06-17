import cv2, draw
import sys
from webcam_stream import WebcamStream
from screens.coco_screen import CocoScreen
from screens.game_screen import GameScreen
from knn_hand_predictor import KNNHandPredictor
from tm_hand_predictor import TMHandPredictor
from hand_predictor import HandPredictor

is_webcam_flipped = True

webcam = WebcamStream(is_webcam_flipped)

knn_predictor = KNNHandPredictor(is_webcam_flipped)
tm_predictor = TMHandPredictor()
hand_predictor = HandPredictor(tm_predictor, knn_predictor)

webcam.start()
knn_predictor.start()
tm_predictor.start()

game_screen = GameScreen(hand_predictor)
coco_screen = CocoScreen()

target_word = None

while webcam.is_started():
    frame = webcam.read_frame()
    
    # UI Migliorata
    draw.draw_header(frame, "Sign Alphabet Training Tool")
    
    height, width = frame.shape[:2]
    draw.draw_panel(frame, (20, height - 80), (width - 20, height - 20), color=draw.COLOR_BLACK, alpha=0.5)
    draw.draw_centered_text(frame, "Premi INVIO per iniziare a giocare!", height - 40, color=draw.COLOR_SUCCESS, font_scale=0.8)

    # Controllo tasti premuti da tastiera
    keyboard_input = cv2.waitKey(25)

    # Se si preme il tasto 'invio' sulla tastiera, si avvia la ObjectDetection
    if keyboard_input == 13:
        target_word = coco_screen.find_object(webcam)
    elif keyboard_input == ord('q'):
        sys.exit()

    if target_word:
        game_screen.start_game(webcam, target_word)
        target_word = None

    webcam.show(frame)

knn_predictor.close()
webcam.close()
