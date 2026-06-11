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
        # si potrebbe non voler flippare di nuovo la stessa per il modello TM, a seconda 
        # del modello.
        # Se TM fa fatica a riconoscere la mano sinistra/destra:
        if self._is_webcam_flipped:
             cv2.flip(frame, 1) # se serve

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
        # ... [Il codice del crop HSV e sfondo nero rimane IDENTICO a prima] ...
        # (Lo ometto qui per brevità, incolla quello del messaggio precedente)
        pass