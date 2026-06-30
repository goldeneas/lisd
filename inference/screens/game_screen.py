import cv2, sys, os, signal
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

    def start_game(self, webcam, target_word, stato_sistema, lock_stato):
        self._curr_word = ""
        self._wrong_frames_counter = 0
        self._show_sign_image = False

        word_len = len(target_word)
        while True:

            # Controllo 'esc' da web
            with lock_stato:
                if not stato_sistema["target_word"]:
                    self._counter_map.clear()
                    break

            curr_word_len = len(self._curr_word)
            if word_len == curr_word_len:
                # Svuota la mappa
                self._counter_map.clear()
                
                with lock_stato:
                    stato_sistema["win"] = True
                    stato_sistema["status_message"] = "COMPLIMENTI! Hai completato la parola!"
                
                self.on_win(webcam, stato_sistema, lock_stato)
                break

            frame = webcam.read_frame()
            result = self._hand_predictor.predict(frame)

            if result:
                frame = self.draw_landmarks(frame, [result])

                prediction = result.prediction().lower()
                is_correct = self.handle_prediction(prediction, target_word)
                
                # Calcola progresso di conferma
                required_char = target_word[curr_word_len]
                current_count = self._counter_map.get(required_char, 0)
                progress = min(current_count / self._confirm_counter, 1.0)
                
                # Tracciamento globale dell'errore (quando si mimano lettere errate)
                if prediction == required_char:
                    self._wrong_frames_counter = 0
                else:
                    self._wrong_frames_counter += 1
                    if self._wrong_frames_counter >= self._error_counter:
                        self._show_sign_image = True
                
                is_currently_confirming = progress > 0
                
                with lock_stato:
                    stato_sistema["mode"] = "game"
                    stato_sistema["target_word"] = target_word
                    stato_sistema["curr_word"] = self._curr_word
                    stato_sistema["current_prediction"] = prediction.upper()
                    stato_sistema["confirm_progress"] = progress
                    stato_sistema["show_hint"] = self._show_sign_image
                    stato_sistema["hint_char"] = required_char.upper() if self._show_sign_image else ""
                    
                    if is_currently_confirming:
                        stato_sistema["prediction_correct"] = True
                        stato_sistema["status_message"] = "Ottimo! Mantieni la posizione per confermare la lettera!"
                    else:
                        stato_sistema["prediction_correct"] = False
                        stato_sistema["status_message"] = f"Mima la lettera '{required_char.upper()}' di fronte alla webcam."
            else:
                required_char = target_word[curr_word_len]
                
                # Tracciamento globale dell'errore (quando non viene rilevata la mano)
                self._wrong_frames_counter += 1
                if self._wrong_frames_counter >= self._error_counter:
                    self._show_sign_image = True

                # Decadimento del conteggio se la mano non viene rilevata
                if required_char in self._counter_map:
                    self._counter_map[required_char] = max(0, self._counter_map[required_char] - 1)
                
                current_count = self._counter_map.get(required_char, 0)
                progress = min(current_count / self._confirm_counter, 1.0)
                is_currently_confirming = progress > 0
                
                with lock_stato:
                    stato_sistema["mode"] = "game"
                    stato_sistema["target_word"] = target_word
                    stato_sistema["curr_word"] = self._curr_word
                    stato_sistema["confirm_progress"] = progress
                    stato_sistema["show_hint"] = self._show_sign_image
                    stato_sistema["hint_char"] = required_char.upper() if self._show_sign_image else ""
                    
                    if is_currently_confirming:
                        stato_sistema["prediction_correct"] = True
                        stato_sistema["status_message"] = "Ottimo! Mantieni la posizione per confermare la lettera!"
                    else:
                        stato_sistema["prediction_correct"] = False
                        stato_sistema["status_message"] = f"Mima la lettera '{required_char.upper()}' di fronte alla webcam."

            webcam.show(frame)

            key = cv2.waitKey(25)

            # Premere 'esc' sulla tastiera per interrompere il minigioco
            if key == 27:
                # Svuota la mappa
                self._counter_map.clear()
                break

            # Premere 'q' sulla tastiera per terminare il programma
            if key == ord('q'):
                os.kill(os.getpid(), signal.SIGINT)     # Termina il programma
                sys.exit()

    def draw_ui(self, frame, target_word):
        height, width = frame.shape[:2]
        
        # Header con parola target
        draw.draw_header(frame, f"Componi la parola: {target_word.upper()}")

        # Area per la parola corrente in basso
        word_len = len(target_word)
        curr_word_len = len(self._curr_word)
        
        # Sfondo per le lettere
        draw.draw_panel(frame, (0, height - 100), (width, height), color=draw.COLOR_BLACK, alpha=0.7)
        
        # Calcolo larghezza totale usando le versioni UPPERCASE per precisione
        spacing = 10
        total_width = sum([draw.get_char_width(c.upper(), 1.2, 3) for c in target_word]) + (spacing * (word_len - 1))
        x_offset = (width - total_width) // 2
        y_pos = height - 40

        for i in range(word_len):
            char_raw = target_word[i]
            char_to_print = char_raw.upper()
            
            if i < curr_word_len:
                color = draw.COLOR_SUCCESS
            elif i == curr_word_len:
                color = draw.COLOR_PRIMARY
                # Effetto lampeggiante semplice
                if int(cv2.getTickCount() / cv2.getTickFrequency() * 2) % 2 == 0:
                     draw.draw_panel(frame, (x_offset - 5, y_pos - 40), (x_offset + draw.get_char_width(char_to_print, 1.2, 3) + 5, y_pos + 10), color=draw.COLOR_WHITE, alpha=0.3)
            else:
                color = (150, 150, 150) # Grigio

            draw.write_text(frame, char_to_print, color, x_offset, y_pos, font_scale=1.2, thickness=3)
            x_offset += draw.get_char_width(char_to_print, 1.2, 3) + spacing

        if self._show_sign_image:
            required_prediction = target_word[curr_word_len]

            img = draw.load_solution_image(required_prediction)
            if img is not None:
                i_height, i_width, _ = img.shape
                
                # Pannello per l'aiuto
                x_pos = width - i_width - 30
                y_pos_img = 100
                
                draw.draw_panel(frame, (x_pos - 10, y_pos_img - 10), (width - 10, y_pos_img + i_height + 40), color=draw.COLOR_BLACK, alpha=0.8)
                draw.write_text(frame, "Suggerimento", draw.COLOR_PRIMARY, x_pos, y_pos_img + i_height + 25, font_scale=0.6)
                
                frame[y_pos_img:y_pos_img + i_height, x_pos:x_pos + i_width] = img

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

        # Decadimento per tutti gli altri caratteri non predetti in questo frame,
        # ma senza ridurre il progresso della lettera corretta della sfida.
        for char in list(self._counter_map.keys()):
            if char != prediction and char != required_prediction:
                self._counter_map[char] = max(0, self._counter_map[char] - 1)

        is_correct_prediction = prediction == required_prediction
        is_over_confirm_treshold = self._counter_map.get(required_prediction, 0) >= self._confirm_counter

        if is_correct_prediction and is_over_confirm_treshold:
            self._curr_word += prediction
            self._counter_map.clear()
            self._show_sign_image = False
            self._wrong_frames_counter = 0

        return is_correct_prediction

    def draw_landmarks(self, frame, prediction_results):
        curr_frame = frame.copy()

        for result in prediction_results:
            curr_frame = draw_hand_landmarks_on_image(curr_frame, result.handedness(),
                                                      result.landmarks())

        return curr_frame

    def on_win(self, webcam, stato_sistema, lock_stato):
        for i in range(40): # Circa 1 secondo a 25fps
            frame = webcam.read_frame()
            
            with lock_stato:
                stato_sistema["win"] = True
                stato_sistema["status_message"] = "COMPLIMENTI! Hai completato la parola!"

            webcam.show(frame)
            cv2.waitKey(25)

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
