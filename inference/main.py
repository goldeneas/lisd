import cv2, draw, threading, sys, mysql.connector, random, os, signal, time, logging
from webcam_stream import WebcamStream
from screens.coco_screen import CocoScreen
from screens.game_screen import GameScreen
from knn_hand_predictor import KNNHandPredictor
from tm_hand_predictor import TMHandPredictor
from hand_predictor import HandPredictor
from flask import Flask, request, jsonify, Response, render_template, send_from_directory 
from utility import print_category_tree
from db.src.db_manager import DBManagerMySQL
from db.src.word_dao import WordDAOMySQL
from db.src.category_dao import CategoryDAOMySQL

# Crea il Database
DBManagerMySQL.initDatabase()

app = Flask(__name__)

# Filtro personalizzato
class IgnoreGameStateFilter(logging.Filter):
    def filter(self, record):
        # Se il messaggio contiene la richiesta al game_state, ritorniamo False per non loggarlo
        return "GET /game_state" not in record.getMessage()

# Si applica il filtro al logger di Werkzeug
log = logging.getLogger('werkzeug')
log.addFilter(IgnoreGameStateFilter())

# Istanzia i DAO
wordDao = WordDAOMySQL()
categoryDao = CategoryDAOMySQL()

# Riferimento globale alla webcam per permettere a Flask di accedere ai frame ciclici
webcam_global = None

# VARIABILI DI STATO GLOBALI E MECCANISMO DI THREAD LOCK
# Thread Lock
lock_stato = threading.Lock()

# Dizionario per condividere lo stato tra la Webhook e la Webcam
stato_sistema = {
    "find_coco_object": False,
    "target_word": "",
    "running": True,
    "mode": "idle",
    "status_message": "Scegli se iniziare a Giocare o Gestire il database!",
    "curr_word": "",
    "current_prediction": "",
    "prediction_correct": False,
    "confirm_progress": 0.0,
    "show_hint": False,
    "hint_char": "",
    "win": False
}

# ROTTE PER IL SITO WEB

@app.route('/')
def index():
    """Serve la pagina web caricando il file dalla cartella templates."""
    return render_template('index.html')

def gen_frames():
    """Generatore che estrae i frame catturati e li invia come stream MJPEG."""
    global webcam_global
    while True:
        if webcam_global is not None and webcam_global.current_frame is not None:
            frame_corrente = webcam_global.current_frame.copy()
            ret, buffer = cv2.imencode('.jpg', frame_corrente)
            if ret:
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        time.sleep(0.03)  # Limita lo streaming a circa 30 FPS

@app.route('/video_feed')
def video_feed():
    """Endpoint che distribuisce lo stream video all'HTML."""
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/reset_game', methods=['POST'])
def reset_game():
    """Endpoint chiamato dal browser quando l'utente preme ESC."""
    global stato_sistema
    with lock_stato:
        # Reset degli stati
        stato_sistema["find_coco_object"] = False
        stato_sistema["target_word"] = ""
        stato_sistema["mode"] = "idle"
        stato_sistema["status_message"] = "Scegli se iniziare a Giocare o Gestire il database!"
        stato_sistema["curr_word"] = ""
        stato_sistema["current_prediction"] = ""
        stato_sistema["prediction_correct"] = False
        stato_sistema["confirm_progress"] = 0.0
        stato_sistema["show_hint"] = False
        stato_sistema["hint_char"] = ""
        stato_sistema["win"] = False
    return jsonify({"status": "success", "message": "Gioco interrotto e resettato."})

@app.route('/game_state')
def game_state():
    """Ritorna lo stato corrente del gioco in formato JSON."""
    with lock_stato:
        return jsonify(stato_sistema)

@app.route('/solutions/<path:filename>')
def serve_solutions(filename):
    """Serve le immagini dei suggerimenti LIS direttamente dalla cartella solutions."""
    return send_from_directory(os.path.join(os.path.dirname(__file__), 'solutions'), filename)

@app.route('/webhook', methods=['POST'])


# WEBHOOK DIALOGFLOW
def webhook():
    global stato_sistema
    
    req = request.get_json(silent=True, force=True)  

    # Estrae il nome dell'intento
    intent_name = req.get('queryResult').get('intent').get('displayName')

    # Estrae i parametri
    parameters = req.get('queryResult').get('parameters', {})

    # Richiesta non riconosciuta dal server
    fulfillment_text = "Operazione non riconosciuta dal server."

    # Intenti di gestione
    # # Intenti di gestione categorie
    # # # Delete
    if intent_name == 'category-delete':
        name = parameters.get('name')

        resCheck = categoryDao.select_by_id(name=name)
        if resCheck:
            # Funzione dao che esegue l'operazione nel db
            categoryDao.delete(name=name)

            fulfillment_text = f"Certo! La categoria '{str(name).lower()}' è stata eliminata."
        else:
            fulfillment_text = f"Ops! A quanto pare non esiste alcuna categoria '{str(name).lower()}'"

    # # # Mostra l'intero albero di categorie
    elif intent_name == 'category-showall':
        
        # Funzione dao che esegue l'operazione nel db
        res = categoryDao.select_all()

        if res:
            # Costruisce l'albero di categorie
            tree = print_category_tree(res)
            print("\nSTAMPA ALBERO CATEGORIE:")
            print(tree)
            
            categories = []
            for category in res:
                categories.append(f"{category.name} ({category.totalWords} parole) ({category.totalSubcategories} sottocategorie)")

            fulfillment_text = f"Certo! Eccoti tutte le categorie:\n{categories}"
        else: # Se non ci sono categorie
            fulfillment_text = f"A quanto pare non è stata inserita alcuna categoria\n"

    # # # Insert
    elif intent_name == 'category-insert':
        name = parameters.get('name')
        supercategory = parameters.get('supercategory', None)
        
        resCheck = categoryDao.select_by_id(name=name)
        if not resCheck: 
            # Funzione dao che esegue l'operazione nel db
            categoryDao.insert(name=name, supercategory=supercategory)

            if supercategory:
                fulfillment_text = f"Ok! Ho aggiunto la categoria '{str(name).lower()}' al di sotto della supercategoria '{str(supercategory).lower()}'"
            else: # Se la supercategory è nulla
                fulfillment_text = f"Va bene! Ho inserito la nuova radice '{str(name).lower()}'"
        else:
            fulfillment_text = f"Ops! A quanto pare ho già memorizzato la categoria '{resCheck.name}'"

    # # # Mostra il numero di parole a partire da una certa radice
    elif intent_name == 'category-stats':
        name = parameters.get('name')

        resCheck = categoryDao.select_by_id(name=name)
        if resCheck:
            # Funzione dao che esegue l'operazione nel db
            res = categoryDao.get_total_words_from_root(name=name)

            if res:
                fulfillment_text = f"Va bene! Il numero di parole che sono contenute nell'albero di '{str(name).lower()}' è = '{str(res).lower()}'"    
            else: # Se non sono state inserite parole in quella cateogia
                fulfillment_text = f"A quanto pare non ci sono parole in tutto l'albero di '{str(name).lower()}'"
        else:
            fulfillment_text = f"Ops! A quanto pare la categoria '{str(name).lower()}' non esiste"

    # # # Update
    elif intent_name == 'category-update':
        name = parameters.get('name')
        newSupercategory = parameters.get('new_supercategory')
        
        if str(newSupercategory).lower() == "radice":
            newSupercategory = None

        resCheck = categoryDao.select_by_id(name=name)
        if resCheck:
            try:
                # Funzione dao che esegue l'operazione nel db
                categoryDao.update_supercategory(name=name, newSupercategory=newSupercategory)

                if newSupercategory:
                    fulfillment_text = f"Aggiornamento riuscito! Ho sostituito la vecchia supercategoria di '{str(name).lower()}' con '{str(newSupercategory).lower()}'"
                else: # Se la categoria è diventata radice
                    fulfillment_text = f"Update concluso! Ora la categoria '{str(name).lower()}' è una radice"
            except mysql.connector.IntegrityError:
                fulfillment_text = f"Ops! L'operazione non è potuta andare a termine in quanto '{str(newSupercategory).lower()}' non esiste"
        else:
            fulfillment_text = f"Ops! A quanto pare non esiste una categoria di nome '{str(name).lower()}'"

    # # Intenti di gestione parole
    # # # Delete
    elif intent_name == 'word-delete':
        token = parameters.get('token')
        category = parameters.get('category')

        resCheck = wordDao.select_by_id(token=token, category=category)
        if resCheck:
            # Funzione dao che esegue l'operazione nel db
            wordDao.delete(token=token, category=category)

            fulfillment_text = f"Ecco fatto! Ho eliminato '{str(token).lower()}' da '{str(category).lower()}'"
        else:
            fulfillment_text = f"Ops! La parola '{str(token).lower()}' non esiste nella categoria '{str(category).lower()}'. Prova a cercarla altrove!"

    # # # Mostra tutte le parole contenute in una certa categoria
    elif intent_name == 'word-showall':
        category = parameters.get('category')

        resCheck = categoryDao.select_by_id(name=category)
        if resCheck:
            # Funzione dao che esegue l'operazione nel db
            res = wordDao.select_all_of_category(category=category)

            if res:
                # Estrae una lista di stringhe con i token e le unisce usando il ritorno a capo
                words = "\n".join([f"-- {word.token}" for word in res])

                fulfillment_text = f"Perfetto! Il totale parole della categoria '{str(category).lower()}' sono:\n{words}"
            else:
                fulfillment_text = f"A quanto pare non sono state inserite parole nella categoria '{str(category).lower()}'"
        else:
            fulfillment_text = f"Ops! A quanto pare la categoria '{str(category).lower()}' non è presente nel database!"

    # # # Insert
    elif intent_name == 'word-insert':
        token = parameters.get('token')
        category = parameters.get('category')

        resCheck = wordDao.select_by_id(token=token, category=category)
        if not resCheck:
            try:
                # Funzione dao che esegue l'operazione nel db
                wordDao.insert(token=token, category=category)

                fulfillment_text = f"Va bene. Ho inserito nella categoria '{str(category).lower()}' la parola '{str(token).lower()}'"
            except mysql.connector.IntegrityError:
                fulfillment_text = f"Ops! A quanto pare la categoria '{category}' non esiste"
        else:
            fulfillment_text = f"Ops! A quanto pare la parola '{resCheck.token}' nella categoria '{resCheck.category}' già esiste"
        
    # # # Update
    elif intent_name == 'word-update':
        token = parameters.get('token')
        oldCategory = parameters.get('old_category')
        newCategory = parameters.get('new_category')

        resCheck = wordDao.select_by_id(token=token, category=oldCategory)
        if resCheck:
            try:
                # Funzione dao che esegue l'operazione nel db
                wordDao.update_category(token=token, oldCategory=oldCategory, newCategory=newCategory)

                fulfillment_text = f"Ho fatto! La parola '{str(token).lower()}' della categoria '{str(oldCategory).lower()}' è stata spostata in '{str(newCategory).lower()}'"
            except mysql.connector.IntegrityError:
                fulfillment_text = f"Ops! A quanto pare la categoria '{newCategory}' non esiste"
        else:
            fulfillment_text = f"Ops! A quanto pare la parola '{str(token).lower()}' non esiste nella categoria '{str(oldCategory).lower()}. Provala a cercare altrove!"


    # # # Modalità Gioco Principale
    elif intent_name == 'Giocare':
        with lock_stato:
            # Controllo se il gioco è già in esecuzione
            if stato_sistema["find_coco_object"] or stato_sistema["target_word"]:
                fulfillment_text = f"Il gioco è già attualmente in esecuzione, completalo o tieni premuto 'esc' per interromperlo"
            else:
                # Recupera il percorso della sessione corrente
                session_path = req.get('session')

                # Struttura dei contesti di output
                output_contexts = [
                    {
                        # Path assoluto richiesto da Google
                        "name": f"{session_path}/contexts/Giocare",
                        # lifespanCount indica per quanti scambi di battute il contesto rimarrà attivo
                        "lifespanCount": 2
                    },
                    {
                        "name": f"{session_path}/contexts/Giocare-followup",
                        "lifespanCount": 2
                    }
                ]

                return jsonify({
                    "outputContexts": output_contexts
                })



    # # # Modalità Object Recognition
    elif intent_name == 'play-org':
        with lock_stato:
            # Controllo se il gioco è già in esecuzione
            if stato_sistema["find_coco_object"] or stato_sistema["target_word"]:
                fulfillment_text = f"Il gioco è già attualmente in esecuzione, completalo o tieni premuto 'esc' per interromperlo"
            else:
                stato_sistema["find_coco_object"] = True
                stato_sistema["mode"] = "object_detection"
                stato_sistema["status_message"] = "Mostra un oggetto alla webcam per iniziare la sfida!"
                stato_sistema["win"] = False
                fulfillment_text = f"Eseguo il gioco in modalità Object Recognition Game"



    # # # Modalità Random Word - BY ALL (Modalità rwg 1)
    elif intent_name == 'rwg-by-all':
        words = wordDao.select_all()

        with lock_stato:
            # Controllo se il gioco è già in esecuzione
            if stato_sistema["find_coco_object"] or stato_sistema["target_word"]:
                fulfillment_text = f"Il gioco è già attualmente in esecuzione, completalo o tieni premuto 'esc' per interromperlo"
            elif not words:
                fulfillment_text = f"Il database è vuoto, inserisci qualche parola prima di giocare in questa modalità"
            else:
                random_word = random.choice(words).token
                stato_sistema["target_word"] = random_word
                stato_sistema["mode"] = "game"
                stato_sistema["curr_word"] = ""
                stato_sistema["win"] = False
                stato_sistema["status_message"] = f"Eseguo il gioco in modalità Random Word Game"
                fulfillment_text = f"Eseguo il gioco in modalità Random Word Game"

    
    # # # Modalità Rnadom Word - BY CATEGORY (Modalità rwg 2)
    elif intent_name == 'rwg-by-category':
        category = str(parameters.get('category'))
        words = wordDao.select_all_of_category(category=category)
        
        with lock_stato:
            # Controllo se il gioco è già in esecuzione
            if stato_sistema["find_coco_object"] or stato_sistema["target_word"]:
                fulfillment_text = f"Il gioco è già attualmente in esecuzione, completalo o tieni premuto 'esc' per interromperlo"
            elif not words:
                fulfillment_text = f"La categoria {category.lower()} non esiste o non contiene parole, inserisci qualche parola prima di giocare in questa modalità"
            else:
                random_word = random.choice(words).token
                stato_sistema["target_word"] = random_word
                stato_sistema["mode"] = "game"
                stato_sistema["curr_word"] = ""
                stato_sistema["win"] = False
                stato_sistema["status_message"] = f"Eseguo il gioco in modalità Random Word Game"
                fulfillment_text = f"Eseguo il gioco in modalità Random Word Game"

    
    # # # Modalità Rnadom Word - BY ID (Modalità rwg 3)
    elif intent_name == 'rwg-by-id':
        token = str(parameters.get('token'))
        words = wordDao.select_all_of_token(token=token)
        
        with lock_stato:
            # Controllo se il gioco è già in esecuzione
            if stato_sistema["find_coco_object"] or stato_sistema["target_word"]:
                fulfillment_text = f"Il gioco è già attualmente in esecuzione, completalo o tieni premuto 'esc' per interromperlo"
            elif not words:
                fulfillment_text = f"La parola {token.lower()} non esiste, inseriscila prima di giocare in questa modalità"
            else:
                stato_sistema["target_word"] = words[0].token
                stato_sistema["mode"] = "game"
                stato_sistema["curr_word"] = ""
                stato_sistema["win"] = False
                stato_sistema["status_message"] = f"Eseguo il gioco in modalità Random Word Game"
                fulfillment_text = f"Eseguo il gioco in modalità Word Game"
        

    # JSON di risposta finale
    return jsonify({
        "fulfillmentText": fulfillment_text
    })



def ciclo_webcam():
    global stato_sistema, webcam_global

    is_webcam_flipped = True
    webcam = WebcamStream(is_webcam_flipped)
    webcam_global = webcam 

    knn_predictor = KNNHandPredictor(is_webcam_flipped)
    tm_predictor = TMHandPredictor()
    hand_predictor = HandPredictor(tm_predictor, knn_predictor)

    webcam.start()
    knn_predictor.start()
    tm_predictor.start()

    game_screen = GameScreen(hand_predictor)
    coco_screen = CocoScreen()

    print("\n[SUCCESS] Sistema S.A.R. (Sign Alphabet Recognition) online!\n")

    while webcam.is_started():
        frame = webcam.read_frame()
        
        with lock_stato:
            if not stato_sistema["find_coco_object"] and not stato_sistema["target_word"]:
                stato_sistema["mode"] = "idle"
                stato_sistema["status_message"] = "Scegli se iniziare a Giocare o Gestire il database!"
                stato_sistema["curr_word"] = ""
                stato_sistema["current_prediction"] = ""
                stato_sistema["prediction_correct"] = False
                stato_sistema["confirm_progress"] = 0.0
                stato_sistema["show_hint"] = False
                stato_sistema["hint_char"] = ""
                stato_sistema["win"] = False

        webcam.show(frame)

        # Controllo tasti premuti da tastiera
        keyboard_input = cv2.waitKey(25)

        # Premere 'q' sulla tastiera per terminare il programma
        if keyboard_input == ord('q'):
            os.kill(os.getpid(), signal.SIGINT)     # Termina il programma
            sys.exit()

        # Operazioni sulla risorsa condivisa
        with lock_stato:
            # Se lo stato sistema non è in running, esci
            if not stato_sistema["running"]:
                break

            local_Find_coco_object = stato_sistema["find_coco_object"]
            local_Target_word = stato_sistema["target_word"]

        # Se viene settata la variabile find_coco_object attraverso la webhook, si avvia la ObjectDetection
        if local_Find_coco_object:
            local_Target_word = coco_screen.find_object(webcam, stato_sistema, lock_stato)
            local_Find_coco_object = False
            
            with lock_stato:
                stato_sistema["target_word"] = local_Target_word
                stato_sistema["find_coco_object"] = False


        if local_Target_word:
            game_screen.start_game(webcam, local_Target_word, stato_sistema, lock_stato)
            
            local_Target_word = ""
            with lock_stato:
                stato_sistema["target_word"] = ""

    
    knn_predictor.close()
    webcam.close()


### MAIN PRINCIPALE ###
if __name__ == '__main__':

    # Il server Flask viene avviato su un thread separato
    # Nota: use_reloader=False è fondamentale quando si usa il multithreading in Flask.
    # Usiamo debug=False per evitare problemi di segnali sul thread secondario.
    thread_flask = threading.Thread(target=lambda: app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False))
    thread_flask.daemon = True
    thread_flask.start()
    
    try:
        # Eseguiamo il ciclo webcam sul thread principale per evitare errori GUI su macOS
        ciclo_webcam()
    finally:
        with lock_stato:
            # Quando il ciclo webcam termina, ferma anche gli altri componenti
            stato_sistema["running"] = False