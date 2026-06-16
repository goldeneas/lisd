import cv2
import numpy as np
import tensorflow as tf
from keras.models import load_model
from tm_prediction_result import TMHandPredictionResult
import os

from tm_prediction_result import TMHandPredictionResult

class TMHandPredictor:
    # ==========================================
    # COSTANTI DI CLASSE (Percorsi Assoluti Dinamici)
    # ==========================================
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    
    # IMPORTANTE: Se il file si chiama diversamente, modificalo qui sotto
    # (es. "model.h5" invece di "keras_model.h5")
    MODEL_PATH = os.path.join(BASE_DIR, "tm_model", "keras_model.h5")
    LABELS_PATH = os.path.join(BASE_DIR, "tm_model", "labels.txt")

    def __init__(self, is_webcam_flipped=True):
        """
        Inizializza l'oggetto usando le costanti interne per i percorsi, 
        MA non carica ancora il modello pesante in memoria.
        """
        self._is_webcam_flipped = is_webcam_flipped
        
        self._model = None
        self._class_names = []
        self._is_started = False  # Flag di sicurezza
        
        # Memorizza l'ultimo frame ritagliato per eventuali debug
        self.last_processed_frame = None 

    def start(self):
        """
        Carica effettivamente il modello Keras/TensorFlow e le labels in memoria.
        """
        if self._is_started:
            return  

        print("Caricamento modello Teachable Machine in corso...")
        # Usa le costanti di classe (self.MODEL_PATH)
        self._model = load_model(self.MODEL_PATH, compile=False)
        
        with open(self.LABELS_PATH, "r") as f:
            self._class_names = f.readlines()
            
        self._is_started = True
        print("Modello TM caricato con successo!")

    def predict(self, frame):
        """
        Elabora il frame e restituisce la predizione.
        """
        if not self._is_started:
            print("ATTENZIONE: Devi chiamare start() prima di predict()!")
            return TMHandPredictionResult("Non avviato", 0.0)

        if self._is_webcam_flipped:
             frame = cv2.flip(frame, 1)

        # Passaggi 1 e 2: Crop ed eliminazione del background
        processed_frame = self._preprocess_hand(frame)
        
        # SALVIAMO IL FRAME RITAGLIATO
        self.last_processed_frame = processed_frame

        if processed_frame is None:
            return TMHandPredictionResult("Nessuna mano", 0.0)

        # Passaggio 3: Preparazione per TM
        resized_img = cv2.resize(processed_frame, (224, 224), interpolation=cv2.INTER_AREA)
        image_array = np.asarray(resized_img, dtype=np.float32).reshape(1, 224, 224, 3)
        image_array = (image_array / 127.5) - 1.0

        # Predizione
        predictions = self._model(image_array, training=False).numpy()
        index = np.argmax(predictions)
        
        # Estrazione nome dinamica per classi > 9
        class_name = self._class_names[index].strip().split(" ", 1)[1]
        confidence_score = float(predictions[0][index] * 100)

        return TMHandPredictionResult(class_name, confidence_score)

    def _preprocess_hand(self, frame):
        """
        Isola la mano usando i colori HSV, esegue il crop e applica lo sfondo nero.
        """
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # Range colore pelle
        lower_skin = np.array([0, 20, 70], dtype=np.uint8)
        upper_skin = np.array([20, 255, 255], dtype=np.uint8)

        # Maschera
        mask = cv2.inRange(hsv, lower_skin, upper_skin)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.GaussianBlur(mask, (5, 5), 0)

        # Contorni
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if not contours:
            return None

        # Contorno più grande
        max_contour = max(contours, key=cv2.contourArea)

        if cv2.contourArea(max_contour) < 2000:
            return None

        # Bounding Box e margini
        x, y, w, h = cv2.boundingRect(max_contour)
        margin = 20
        h_img, w_img, _ = frame.shape
        x_min = max(0, x - margin)
        y_min = max(0, y - margin)
        x_max = min(w_img, x + w + margin)
        y_max = min(h_img, y + h + margin)

        # Crop e sfondo nero
        cropped_frame = frame[y_min:y_max, x_min:x_max]
        cropped_mask = mask[y_min:y_max, x_min:x_max]
        final_processed_hand = cv2.bitwise_and(cropped_frame, cropped_frame, mask=cropped_mask)

        cv2.imshow("dadwa", final_processed_hand)

        return final_processed_hand
