import cv2
import numpy as np
import tensorflow as tf
from keras.models import load_model

class TMHandPredictor:
    def __init__(self, model_path, labels_path, is_webcam_flipped=True):
        """
        Inizializza l'oggetto salvando i percorsi e le configurazioni, 
        MA non carica ancora il modello pesante in memoria.
        """
        self._model_path = model_path
        self._labels_path = labels_path
        self._is_webcam_flipped = is_webcam_flipped
        
        self._model = None
        self._class_names = []
        self._is_started = False  # Flag di sicurezza

    def start(self):
        """
        Carica effettivamente il modello Keras/TensorFlow e le labels in memoria.
        Da chiamare prima di usare predict().
        """
        if self._is_started:
            return  # Evita di caricare il modello due volte se chiami start() per sbaglio

        print("Caricamento modello Teachable Machine in corso...")
        self._model = load_model(self._model_path, compile=False)
        
        with open(self._labels_path, "r") as f:
            self._class_names = f.readlines()
            
        self._is_started = True
        print("Modello TM caricato con successo!")

    def predict(self, frame):
        """
        Elabora il frame e restituisce la predizione.
        """
        # Controllo di sicurezza: se non hai chiamato start(), restituisce un risultato nullo
        if not self._is_started:
            print("ATTENZIONE: Devi chiamare start() prima di predict()!")
            return TMHandPredictionResult("Non avviato", 0.0)

        # Se la webcam è flippata orizzontalmente (effetto specchio), 
        # si potrebbe non voler flippare di nuovo la stessa per il modello TM.
        # NOTA CORRETTA: Bisogna riassegnare il frame alla variabile!
        if self._is_webcam_flipped:
             frame = cv2.flip(frame, 1)

        # Passaggi 1 e 2: Crop ed eliminazione del background
        processed_frame = self._preprocess_hand(frame)

        if processed_frame is None:
            return TMHandPredictionResult("Nessuna mano", 0.0)

        # Passaggio 3: Preparazione per TM
        resized_img = cv2.resize(processed_frame, (224, 224), interpolation=cv2.INTER_AREA)
        image_array = np.asarray(resized_img, dtype=np.float32).reshape(1, 224, 224, 3)
        image_array = (image_array / 127.5) - 1.0

        # Predizione
        predictions = self._model.predict(image_array, verbose=0)
        index = np.argmax(predictions)
        
        # Estrazione nome dinamica per classi > 9
        class_name = self._class_names[index].strip().split(" ", 1)[1]
        confidence_score = float(predictions[0][index] * 100)

        return TMHandPredictionResult(class_name, confidence_score)

    def _preprocess_hand(self, frame):
        """
        Isola la mano usando i colori HSV, esegue il crop e applica lo sfondo nero.
        """
        # 1. Converti il frame in spazio colore HSV
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # 2. Definisci il range del colore della pelle
        lower_skin = np.array([0, 20, 70], dtype=np.uint8)
        upper_skin = np.array([20, 255, 255], dtype=np.uint8)

        # 3. Crea e pulisci la maschera
        mask = cv2.inRange(hsv, lower_skin, upper_skin)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.GaussianBlur(mask, (5, 5), 0)

        # 4. Trova i contorni
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if not contours:
            return None

        # 5. Assumiamo che il contorno più grande sia la mano
        max_contour = max(contours, key=cv2.contourArea)

        # 6. Ignora i falsi positivi troppo piccoli
        if cv2.contourArea(max_contour) < 2000:
            return None

        # 7. Calcola il Bounding Box e i margini
        x, y, w, h = cv2.boundingRect(max_contour)
        margin = 20
        h_img, w_img, _ = frame.shape
        x_min = max(0, x - margin)
        y_min = max(0, y - margin)
        x_max = min(w_img, x + w + margin)
        y_max = min(h_img, y + h + margin)

        # 8. Esegui il crop
        cropped_frame = frame[y_min:y_max, x_min:x_max]
        cropped_mask = mask[y_min:y_max, x_min:x_max]

        # 9. Applica lo sfondo nero
        black_background = np.zeros_like(cropped_frame)
        final_processed_hand = np.where(cropped_mask[:, :, None] == 255, cropped_frame, black_background)

        return final_processed_hand