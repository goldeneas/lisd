import cv2, draw
from cvlib.object_detection import YOLO
from config_manager import config

class CocoScreen:
    def __init__(self):
        self.ver = "tiny"

    def find_object(self, webcam):

        # Importa il modello YOLO e le label del dataset COCO da file
        if(self.ver == "tiny"):
            yolo = YOLO(config.get('models.yolo_tiny_weights', 'yolo_models/tiny/yolov4-tiny.weights'), 
                        config.get('models.yolo_tiny_cfg', 'yolo_models/tiny/yolov4-tiny.cfg'), 
                        config.get('models.yolo_tiny_names', 'yolo_models/tiny/coco.names'))
        else:
            yolo = YOLO("yolo_models/normal/yolov4.weights", 
                        "yolo_models/normal/yolov4.cfg", 
                        "yolo_models/normal/coco.names")
        

        while True:
            # Prende l'immagine dalla webcam
            img = webcam.read_frame()
            height, width = img.shape[:2]

            draw.draw_header(img, "Scansione Oggetto")
            draw.draw_panel(img, (20, height - 70), (width - 20, height - 20), color=draw.COLOR_BLACK, alpha=0.5)
            draw.draw_centered_text(img, "Mostra un oggetto per iniziare la sfida!", height - 40, color=draw.COLOR_WHITE, font_scale=0.7)

            # Object detection
            bbox, label, conf = yolo.detect_objects(img)

            # Liste per il filtraggio degli oggetti rilevati
            filtered_bbox = []
            filtered_label = []
            filtered_conf = []

            for b, l, c in zip(bbox, label, conf):
                if l not in ('person', 'chair', 'laptop'):  # Esclude il calcolo se l'oggetto è nelle categorie preselezionate nella tupla
                    filtered_bbox.append(b)
                    filtered_label.append(l)
                    filtered_conf.append(c)


            # Controllo tasti premuti da tastiera
            keyboard_input = cv2.waitKey(25)

            # Se rileva gli oggetti desiderati, ritorna la label dell'oggetto con probabilità più alta
            if filtered_label:
                indice_maxconf = filtered_conf.index(max(filtered_conf))
                ret = filtered_label[indice_maxconf]
                
                # Disegno riquadro intorno all'oggetto rilevato
                yolo.draw_bbox(img, [filtered_bbox[indice_maxconf]], 
                               [filtered_label[indice_maxconf]], 
                               [filtered_conf[indice_maxconf]], write_conf=True)
                
                # Feedback visivo rilevamento
                draw.draw_panel(img, (0, height // 2 - 50), (width, height // 2 + 50), color=draw.COLOR_SUCCESS, alpha=0.7)
                draw.draw_centered_text(img, f"OGGETTO RILEVATO: {ret.upper()}", height // 2 + 15, color=draw.COLOR_WHITE, font_scale=1.2, thickness=3)

                # Show dell'immagine per 3 secondi
                webcam.show(img)
                cv2.waitKey(3000)

                return ret

            # Se si preme il tasto 'esc' sulla tastiera, si interrompe la ObjectDetection
            if keyboard_input == 27:
                return None
            
            # Show dell'immagine
            webcam.show(img)
