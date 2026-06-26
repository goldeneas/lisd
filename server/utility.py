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

from inference.db.category_dao import Category

def print_category_tree(categories: list[Category]) -> str: 
    if not categories:
        return ""

    figli = {}                  # Mappa: padre -> lista di figli
    radici = []                 # Lista delle categorie principali (senza padre)
    map_name_category = {}      # Mappa: category.nane -> category

    for category in categories: 
        map_name_category[category.name] = category

        if category.name not in figli:
            figli[category.name] = []

        if not category.supercategory: 
            radici.append(category)
        else:
            if category.supercategory not in figli:
                figli[category.supercategory] = []
            figli[category.supercategory].append(category.name)
        
    def create_print_node(category: Category, livello: int) -> str:
        indentazione = "  " * livello
        
        # Prefisso grafico per renderlo ad albero
        prefisso = "└── " if livello > 0 else ""
        
        # Stringa del nodo corrente
        res = f"{indentazione}{prefisso}{category.name} ({category.totalWords} parole) ({category.totalSubcategories} sottocategorie)\n"
        
        # Ricorsione sui figli
        for nome_figlio in figli.get(category.name, []):
            figlio = map_name_category.get(nome_figlio)
            if figlio: 
                res += create_print_node(figlio, livello + 1)
            
        return res
    
    # Costruisoo l'output partendo dalle radici
    output_finale = ""
    for radice in radici:
        output_finale += create_print_node(radice, 0)
        
    return output_finale.strip()


# Testing
if __name__ == '__main__':
    # Creiamo una lista di categorie
    categorie_test = [
        Category(name="Animali", supercategory=None, totalWords=0, totalSubcategories=2),
        Category(name="Mammiferi", supercategory="Animali", totalWords=5, totalSubcategories=2),
        Category(name="Cani", supercategory="Mammiferi", totalWords=12, totalSubcategories=0),
        Category(name="Gatti", supercategory="Mammiferi", totalWords=8, totalSubcategories=0),
        Category(name="Rettili", supercategory="Animali", totalWords=3, totalSubcategories=0),
        Category(name="Veicoli", supercategory=None, totalWords=10, totalSubcategories=0),
    ]

    # Eseguiamo la funzione e stampiamo il risultato nel terminale
    print("\n--- TEST RIVELAZIONE ALBERO CATEGORIE ---")
    albero_testuale = print_category_tree(categorie_test)
    print(albero_testuale)
    print("------------------------------------------\n")