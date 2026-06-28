from flask import Flask, request, jsonify
from utility import print_category_tree
from inference.db.src.db_manager import DBManagerMySQL
from inference.db.src.word_dao import WordDAOMySQL
from inference.db.src.category_dao import CategoryDAOMySQL
import mysql.connector

# Crea il Database
DBManagerMySQL.initDatabase()

app = Flask(__name__)

# Istanzia i DAO
wordDao = WordDAOMySQL()
categoryDao = CategoryDAOMySQL()

@app.route('/webhook', methods=['POST'])
def webhook():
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

        # Funzione dao che esegue l'operazione nel db
        categoryDao.delete(name=name)


        fulfillment_text = f"Certo! La categoria '{str(name).lower}' è stata eliminata."
    

    # # # Mostra l'intero albero di categorie
    elif intent_name == 'category-showall':
        
        # Funzione dao che esegue l'operazione nel db
        res = categoryDao.select_all()

        if res:
            # Costruisce l'albero di categorie
            tree = print_category_tree(res)

            fulfillment_text = f"Certo! Eccoti tutte le categorie:\n{tree}" 
        else: # Se non ci sono categorie
            fulfillment_text = f"A quanto pare è stata inserita alcuna categoria\n"

    # # # Insert
    elif intent_name == 'category-insert':
        name = parameters.get('name')
        supercategory = parameters.get('supercategory', None)
        
        # Funzione dao che esegue l'operazione nel db
        categoryDao.insert(name=name, supercategory=supercategory)

        if supercategory:
            fulfillment_text = f"Ok! Ho aggiunto la categoria '{str(name).lower()}' al di sotto della supercategoria '{str(supercategory).lower()}"
        else: # Se la supercategory è nulla
            fulfillment_text = f"Va bene! Ho inserito la nuova radice '{str(name).lower()}'"


    # # # Mostra il numero di parole a partire da una certa radice
    elif intent_name == 'category-stats':
        name = parameters.get('name')

        # Funzione dao che esegue l'operazione nel db
        res = categoryDao.get_total_words_from_root(name=name)

        if res:
            fulfillment_text = f"Va bene! Il numero di parole che sono contenute nell'albero di '{str(name).lower()}' è = '{str(res).lower()}'"    
        else: # Se non sono state inserite parole in quella cateogia
            fulfillment_text = f"A quanto pare non ci sono parole in tutto l'albero di '{str(name).lower()}'"


    # # # Update
    elif intent_name == 'category-update':
        name = parameters.get('name')
        newSupercategory = parameters.get('new_supercategory', None)

        try:
            # Funzione dao che esegue l'operazione nel db
            categoryDao.update_supercategory(name=name, newSupercategory=newSupercategory)

            if supercategory:
                fulfillment_text = f"Aggiornamento riuscito! Ho sostituito la vecchia supercategoria di '{str(name).lower()}' con '{str(newSupercategory).lower()}'"
            else: # Se la categoria è diventata radice
                fulfillment_text = f"Update concluso! Ora la categoria '{str(name).lower()}' è una radice"
        except mysql.connector.IntegrityError:
            fulfillment_text = f"Ops! L'operazione non è pututa andare a termine in quanto '{str(supercategory).lower()}' non esiste"
    

    # # Intenti di gestione parole
    # # # Delete
    elif intent_name == 'word-delete':
        token = parameters.get('token')
        category = parameters.get('category')

        # Funzione dao che esegue l'operazione nel db
        wordDao.delete(token=token, category=category)

        fulfillment_text = f"Ecco fatto! Ho eliminato '{str(token).lower()}' da '{str(category).lower()}'"


    # # # Mostra tutte le parole contenute in una certa categoria
    elif intent_name == 'word-showall':
        category = parameters.get('category')

        # Funzione dao che esegue l'operazione nel db
        res = wordDao.select_all_of_category(category=category)

        if res:
            # Estrae una lista di stringhe con i token e le unisce usando il ritorno a capo
            words = "\n".join([f"-- {word.token}" for word in res])

            fulfillment_text = f"Perfetto! Il totale parole della categoria '{str(category).lower()}' sono:\n{words}"
        else: # 
            fulfillment_text = f"A quanto pare non sono state inserite parole nella categoria '{str(category).lower()}'"
        
    # # # Insert
    elif intent_name == 'word-insert':
        token = parameters.get('token')
        category = parameters.get('category')

        # Funzione dao che esegue l'operazione nel db
        wordDao.insert(token=token, category=category)

        fulfillment_text = f"Va bene. Ho inserito nella categoria '{str(category).lower()}' la parola '{str(token).lower()}'"
        

    # # # Update
    elif intent_name == 'word-update':
        token = parameters.get('token')
        oldCategory = parameters.get('old_category')
        newCategory = parameters.get('new_category')

        try:
            # Funzione dao che esegue l'operazione nel db
            wordDao.update_category(token=token, oldCategory=oldCategory, newCategory=newCategory)

            fulfillment_text = f"Ho fatto! La parola '{str(token).lower()}' della categoria '{str(oldCategory).lower()}' è stata spostata in '{str(newCategory).lower()}'"
        except mysql.connector.IntegrityError:
            fulfillment_text = f"Ops! A quanto pare la categoria '{newCategory}' non esiste"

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

    app.run(port=5000, debug=False)
    
