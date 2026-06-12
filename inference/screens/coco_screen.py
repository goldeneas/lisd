import cv2, draw
from ultralytics import YOLO


class CocoScreen:
    def __init__(self):
        self.ver = "tiny"

    def find_object(self, webcam):

        # Carica il modello YOLO (Ultralytics)
        # Se i file .pt non sono presenti, verranno scaricati automaticamente.
        if self.ver == "tiny":
            model = YOLO("yolov8n.pt")
        else:
            model = YOLO("yolov8s.pt")

        while True:
            # Prende l'immagine dalla webcam
            img = webcam.read_frame()
            draw.write_text(img, "Mostra un oggetto alla webcam", (0, 255, 0), 100, 100)

            # Object detection
            results = model(img, verbose=False)
            
            # Liste per il filtraggio degli oggetti rilevati
            filtered_bbox = []
            filtered_label = []
            filtered_conf = []

            for result in results:
                for box in result.boxes:
                    l = model.names[int(box.cls)]
                    c = float(box.conf)
                    b = box.xyxy[0].tolist() # [x1, y1, x2, y2]

                    if l not in ("person", "chair", "laptop"):
                        filtered_bbox.append(b)
                        filtered_label.append(l)
                        filtered_conf.append(c)

            # Controllo tasti premuti da tastiera
            keyboard_input = cv2.waitKey(25)

            # Se rileva gli oggetti desiderati, ritorna la label dell'oggetto con probabilità più alta
            if filtered_label:
                indice_maxconf = filtered_conf.index(max(filtered_conf))
                ret = filtered_label[indice_maxconf]
                bbox = filtered_bbox[indice_maxconf]
                conf = filtered_conf[indice_maxconf]

                # Disegno riquadro intorno all'oggetto rilevato
                x1, y1, x2, y2 = map(int, bbox)
                cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(
                    img,
                    f"{ret} {conf:.2f}",
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 0),
                    2,
                )

                # Show dell'immagine per 3 secondi
                webcam.show(img)
                cv2.waitKey(3000)

                return ret

            # Se si preme il tasto 'esc' sulla tastiera, si interrompe la ObjectDetection
            if keyboard_input == 27:
                return None

            # Show dell'immagine
            webcam.show(img)
