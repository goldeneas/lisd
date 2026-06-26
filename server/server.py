import os
import sys

# 1. Trova la cartella principale 'lisd'
main_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# 2. Trova la cartella dei database 'inference/db'
db_dir = os.path.join(main_dir, "inference", "db")

# 3. Inietta entrambi i percorsi in cima alla lista di ricerca di Python
for path in [main_dir, db_dir]:
    if path not in sys.path:
        sys.path.insert(0, path)

from flask import Flask, request, jsonify
from utility import print_category_tree
from inference.db.db_manager import DBManagerMySQL
from inference.db.word_dao import WordDAOMySQL
from inference.db.category_dao import CategoryDAOMySQL


app = Flask(__name__)

@app.route('/webhook', methods=['POST'])
def webhook():
    req = request.get_json(silent=True, force=True)  

    # Estrae il nome dell'intento
    intent_name = req.get('queryResult').get('intent').get('displayName')

    # Estrae i parametri
    parameters = req.get('queryResult').get('parameters', {})

    # Richiesta non riconosciuta dal server
    fulfillment_text = "Operazione non riconosciuta dal server."
    
    # Istanzia i DAO
    wordDao = WordDAOMySQL()
    categoryDao = CategoryDAOMySQL()

    # Intenti di gestione
    # # Intenti di gestione categorie
    # # # Delete
    if intent_name == 'category-delete':
        name = parameters.get('name')

        # Funzione dao che esegue l'operazione nel db
        # categoryDao.delete(name=name)

        fulfillment_text = f"Certo! La categoria '{name}' è stata eliminata."
    

    # # # Mostra l'intero albero di categorie
    elif intent_name == 'category-showall':
        
        # Funzione dao che esegue l'operazione nel db
        # res = categoryDao.select_all()

        # Costruisce l'albero di categorie
        # tree = print_category_tree(res)

        # fulfillment_text = f"Certo! Eccoti tutte le categorie:\n{tree}" 
        fulfillment_text = f"Certo! Eccoti tutte le categorie:\n"

    # # # Insert
    elif intent_name == 'category-insert':
        name = parameters.get('name')
        supercategory = parameters.get('supercategory', None)

        # Funzione dao che esegue l'operazione nel db
        # categoryDao.insert(name=name, supercategory=supercategory)

        fulfillment_text = f"Ok! Ho aggiunto la categoria '{name}' al di sotto della supercategoria '{supercategory}"
        

    # # # Mostra il numero di parole a partire da una certa radice
    elif intent_name == 'category-stats':
        name = parameters.get('name')

        # Funzione dao che esegue l'operazione nel db
        # res = categoryDao.get_total_words_from_root(name=name)

        fulfillment_text = f"Va bene! Il numero di parole che sono contenute nell'albero di '{name}' è = res"
        

    # # # Update
    elif intent_name == 'category-update':
        name = parameters.get('name')
        newSupercategory = parameters.get('new_supercategory')

        # Funzione dao che esegue l'operazione nel db
        # categoryDao.update_supercategory(name=name, newSupercategory=newSupercategory)

        fulfillment_text = f"Aggiornamento riuscito! Ho sostituito la vecchia supercategoria di '{name}' con '{newSupercategory}'"

    
    # # Intenti di gestione parole
    # # # Delete
    elif intent_name == 'word-delete':
        token = parameters.get('token')
        category = parameters.get('category')

        # Funzione dao che esegue l'operazione nel db
        # wordDao.delete(token=token, category=category)

        fulfillment_text = f"Ecco fatto! Ho eliminato '{token}' da '{category}'"


    # # # Mostra tutte le parole contenute in una certa categoria
    elif intent_name == 'word-showall':
        category = parameters.get('category')

        # Funzione dao che esegue l'operazione nel db
        # res = wordDao.select_all()

        # Estrae una lista di stringhe con i token e le unisce usando il ritorno a capo
        # words = "\n".join([f"-- {word.token}" for word in res])

        # fulfillment_text = f"Perfetto! Il totale parole della categoria '{category}' sono:\n{words}"
        fulfillment_text = f"Perfetto! Il totale parole della categoria '{category}' sono:\n"

    # # # Insert
    elif intent_name == 'word-insert':
        token = parameters.get('token')
        category = parameters.get('category')

        # Funzione dao che esegue l'operazione nel db
        # wordDao.insert(token=token, category=category)

        fulfillment_text = f"Va bene. Ho inserito nella categoria '{category}' la parola '{token}'"
        

    # # # Update
    elif intent_name == 'word-update':
        token = parameters.get('token')
        oldCategory = parameters.get('old_category')
        newCategory = parameters.get('new_category')

        # Funzione dao che esegue l'operazione nel db
        # wordDao.update_category(token=token, oldCategory=oldCategory, newCategory=newCategory)

        fulfillment_text = f"Ho fatto! La parola '{token}' della categoria '{oldCategory}' è stata spostata in '{newCategory}'"
        

    # # # Modalità Object Recognition
    elif intent_name == 'play-org':
        
        # Esegui il gioco
        # TODO
        
        # Debug
        fulfillment_text = f"Eseguo il gioco in modalità org"

    # # # Modalità Random Word
    elif intent_name == 'play-rwg':

        # Esegui il gioco
        # TODO
        
        # Debug
        fulfillment_text = f"Eseguo il gioco in modalità rwg"
        

    # Nota: DialogFlow segue la regola "Fulfillment vince sempre" 
    # Per questo motivo anche se vi sono impostate delle text response direttamente
    # da DialogFlow, ciò che verrà mostrato sarà il Fulfillment text
    return jsonify({
        "fulfillmentText": fulfillment_text
    })


if __name__ == '__main__':    
    app.run(port=5000, debug=True)
    
