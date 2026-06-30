import cv2, draw, sys, os, signal
from cvlib.object_detection import YOLO

class CocoScreen:
    def __init__(self):
        self._ver = "tiny"
        self._confirm_counter = 20
        self._counter_map = {}

        # Importa il modello YOLO e le label del dataset COCO da file
        if(self._ver == "tiny"):
            self._yolo = YOLO("yolo_models/tiny/yolov4-tiny.weights", 
                        "yolo_models/tiny/yolov4-tiny.cfg", 
                        "yolo_models/tiny/coco.names")
        else:
            self._yolo = YOLO("yolo_models/normal/yolov4.weights", 
                        "yolo_models/normal/yolov4.cfg", 
                        "yolo_models/normal/coco.names")

        print("[SUCCESS] YOLO initialized successfully.")

    def find_object(self, webcam, stato_sistema, lock_stato):
        while True:

            # Controllo 'esc' da web
            with lock_stato:
                if not stato_sistema["find_coco_object"] and not stato_sistema["target_word"]:
                    self._counter_map.clear()
                    return None
            
            # Prende l'immagine dalla webcam
            img = webcam.read_frame()
            height, width = img.shape[:2]

            with lock_stato:
                stato_sistema["mode"] = "object_detection"

            # Object detection
            bbox, label, conf = self._yolo.detect_objects(img)

            # Liste per il filtraggio degli oggetti rilevati
            filtered_bbox = []
            filtered_label = []
            filtered_conf = []

            for b, l, c in zip(bbox, label, conf):
                if l not in ('person', 'chair', 'laptop', 'donut'):  # Esclude il calcolo se l'oggetto è nelle categorie preselezionate nella tupla
                    filtered_bbox.append(b)
                    filtered_label.append(l)
                    filtered_conf.append(c)


            # Se rileva gli oggetti desiderati, ritorna la label dell'oggetto con probabilità più alta
            if filtered_label:
                indice_maxconf = filtered_conf.index(max(filtered_conf))
                label_maxconf = filtered_label[indice_maxconf]
                
                # Disegno riquadro intorno all'oggetto rilevato
                self._yolo.draw_bbox(img, [filtered_bbox[indice_maxconf]], 
                               [filtered_label[indice_maxconf]], 
                               [filtered_conf[indice_maxconf]], write_conf=True)
                
                # Verifica quante rilevazioni sono avvenute di un oggetto
                if label_maxconf not in self._counter_map:
                    self._counter_map[label_maxconf] = 0

                self._counter_map[label_maxconf] += 1

                rilevazione_ok = self._counter_map[label_maxconf] >= self._confirm_counter
                progress = min(self._counter_map[label_maxconf] / self._confirm_counter, 1.0)

                with lock_stato:
                    stato_sistema["status_message"] = f"Rilevato {label_maxconf.upper()}... Mantieni l'oggetto in vista!"
                    stato_sistema["confirm_progress"] = progress

                # Ritorna l'oggetto con più confidenza se questo è stato rilevato un certo numero di volte
                if(rilevazione_ok):
                    # Svuota la mappa
                    self._counter_map.clear()

                    with lock_stato:
                        stato_sistema["status_message"] = f"OGGETTO RILEVATO: {label_maxconf.upper()}"
                        stato_sistema["confirm_progress"] = 1.0

                    # Show dell'immagine per 3 secondi
                    webcam.show(img)
                    cv2.waitKey(3000)

                    return label_maxconf
            else:
                with lock_stato:
                    stato_sistema["status_message"] = "Mostra un oggetto alla webcam per iniziare la sfida!"
                    stato_sistema["confirm_progress"] = 0.0

            # Controllo tasti premuti da tastiera
            keyboard_input = cv2.waitKey(25)

            # Premere 'esc' sulla tastiera per interrompere la ObjectDetection
            if keyboard_input == 27:
                self._counter_map.clear()
                return None

            # Premere 'q' sulla tastiera per terminare il programma
            elif keyboard_input == ord('q'):
                os.kill(os.getpid(), signal.SIGINT)     # Termina il programma
                sys.exit()
            
            # Show dell'immagine
            webcam.show(img)
