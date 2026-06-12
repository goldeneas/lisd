import cv2
import time
import platform
import numpy as np
from tm_hand_predictor import TMHandPredictor

print("========================================")
print(" 🛠️  AVVIO DEEP DEBUG WEBCAM OPENCORE   ")
print("========================================")

# ==========================================
# 1. INIZIALIZZAZIONE MODELLO
# ==========================================
print("\n[STEP 1] Caricamento Modello Teachable Machine...")
try:
    PATH_MODELLO = "tm_model/model.savedmodel"
    PATH_LABEL = "tm_model/labels.txt"
    tm_predictor = TMHandPredictor(PATH_MODELLO, PATH_LABEL, is_webcam_flipped=False)
    tm_predictor.start()
    print(" -> [OK] Modello caricato senza errori.")
except Exception as e:
    print(f" -> [ERRORE FATALE] Impossibile caricare il modello: {e}")
    exit()

# ==========================================
# 2. RICERCA E AVVIO WEBCAM
# ==========================================
print("\n[STEP 2] Connessione Hardware Webcam...")
INDICE_WEBCAM = 0 

sistema_operativo = platform.system()
print(f" -> Sistema operativo rilevato: {sistema_operativo}")

if sistema_operativo == "Windows":
    cap = cv2.VideoCapture(INDICE_WEBCAM, cv2.CAP_DSHOW)
else:
    cap = cv2.VideoCapture(INDICE_WEBCAM)

if not cap.isOpened():
    print(f" -> [ERRORE] La porta webcam {INDICE_WEBCAM} è inaccessibile.")
    exit()

# ==========================================
# 3. DIAGNOSTICA PROPRIETÀ
# ==========================================
print("\n[STEP 3] Lettura proprietà del sensore...")
w = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
h = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
fps = cap.get(cv2.CAP_PROP_FPS)
print(f" -> Risoluzione Hardware: {w}x{h} a {fps} FPS")

if w == 0 or h == 0:
    print(" -> [WARNING] Risoluzione invalida! Tento forzatura a 640x480...")
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# ==========================================
# 4. LOOP DI DEBUG PROFONDO
# ==========================================
print("\n[STEP 4] Inizio acquisizione. (Comandi: 'q' per uscire, 'd' per on/off debug PiP)")
print("----------------------------------------")

frame_count = 0
error_streak = 0

# ECCO LA MODIFICA: Ora la minimappa è ATTIVA di default
mostra_debug = True  

while True:
    start_time = time.time()
    ret, frame = cap.read()
    tempo_lettura = time.time() - start_time

    if not ret or frame is None:
        print(f"[ERRORE CRITICO] Il frame {frame_count} non è stato ricevuto.")
        error_streak += 1
        if error_streak > 5:
            break
        continue
    
    error_streak = 0
    frame_count += 1

    # EFFETTO SPECCHIO PER L'UTENTE
    frame = cv2.flip(frame, 1)

    is_black = np.all(frame <= 5) 
    
    if is_black:
        cv2.putText(frame, "ALLARME: WEBCAM OSCURATA", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)

    # Esecuzione modello AI
    if not is_black:
        try:
            result = tm_predictor.predict(frame)
            if result and result.prediction() not in ["Nessuna mano", "Non avviato"]:
                mossa = result.prediction()
                sicurezza = result.confidence()
                
                cv2.rectangle(frame, (10, 10), (400, 60), (0, 0, 0), -1)
                cv2.putText(frame, f"{mossa} ({sicurezza:.1f}%)", (20, 45), 
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (88, 205, 54), 2, cv2.LINE_AA)
        except Exception as e:
            pass

    # ==========================================
    # GESTIONE DEBUG IN MODALITÀ "PICTURE IN PICTURE" (PiP)
    # ==========================================
    if mostra_debug:
        debug_img = tm_predictor.last_processed_frame
        
        # Dimensioni del riquadro in alto a destra
        pip_size = 150 
        margin = 20
        h_main, w_main, _ = frame.shape
        
        # Coordinate per il riquadro in alto a destra
        y1, y2 = margin, margin + pip_size
        x1, x2 = w_main - margin - pip_size, w_main - margin

        if debug_img is not None:
            # Ridimensioniamo il crop per farlo entrare nel riquadro
            pip_frame = cv2.resize(debug_img, (pip_size, pip_size))
        else:
            # Se non c'è la mano, creiamo un quadrato nero con testo rosso
            pip_frame = np.zeros((pip_size, pip_size, 3), dtype=np.uint8)
            cv2.putText(pip_frame, "NO MANO", (35, pip_size//2), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        # Sovrapponiamo l'immagine di debug sul frame principale
        frame[y1:y2, x1:x2] = pip_frame
        
        # Disegniamo un bordo bianco sottile per far risaltare il riquadro
        cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 255), 2)
        cv2.putText(frame, "Debug HSV", (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

    # Mostriamo UN'UNICA finestra
    cv2.imshow("Deep Debug - OpenCV", frame)

    # GESTIONE TASTIERA
    tasto = cv2.waitKey(1) & 0xFF
    
    if tasto == ord('q'):
        print("\n[INFO] Chiusura richiesta dall'utente.")
        break
    elif tasto == ord('d'):
        mostra_debug = not mostra_debug
        print(f"\n[INFO] Modalità Debug PiP: {'ATTIVATA' if mostra_debug else 'DISATTIVATA'}")

# ==========================================
# 5. PULIZIA
# ==========================================
cap.release()
cv2.destroyAllWindows()
print("[INFO] Hardware rilasciato correttamente. Fine.")