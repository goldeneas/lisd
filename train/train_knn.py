import pickle
import glob
import numpy as np
from sklearn.model_selection import train_test_split
import os
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import classification_report, accuracy_score

vettori_totali = []
classi_totali = []

cartella_dati = "data"

pattern_vettori = os.path.join(cartella_dati, "**", "vectors_*.pkl")
file_vettori = glob.glob(pattern_vettori, recursive=True)

if not file_vettori:
    raise FileNotFoundError(f"Non ho trovato nessun file 'vectors_*.pkl' all'interno di '{cartella_dati}' o delle sue sottocartelle.")

lunghezza_riferimento = None

for path_vettore in sorted(file_vettori):
    print(f"carico {path_vettore}")
    path_classe = path_vettore.replace("vectors_", "classes_")
    
    if os.path.exists(path_classe):
        nome_cartella = os.path.basename(os.path.dirname(path_vettore))
        nome_file = os.path.basename(path_vettore)
        
        with open(path_vettore, "rb") as f_v:
            dati_vettore = pickle.load(f_v)
            
        with open(path_classe, "rb") as f_c:
            dati_classe = pickle.load(f_c)
            
        for i, v in enumerate(dati_vettore):
            lunghezza_corrente = len(v)
            
            if lunghezza_riferimento is None:
                lunghezza_riferimento = lunghezza_corrente
            
            if lunghezza_corrente != lunghezza_riferimento:
                print(f"\n[ERRORE] Il file '{path_vettore}' ha una lunghezza dei dati errata!")
                print(f"  - Lunghezza attesa: {lunghezza_riferimento}, Lunghezza trovata: {lunghezza_corrente}")

        vettori_totali.extend(dati_vettore)
        classi_totali.extend(dati_classe)
    else:
        print(f"al {path_vettore} manca il corrispettivo file delle classi '{path_classe}'!")

print(f"Numero file totali: {len(file_vettori)}")
print(f"Numero classi totali: {len(classi_totali)}")

X = np.array(vettori_totali)
y = np.array(classi_totali)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
knn = KNeighborsClassifier(
    n_neighbors=3,
    weights='uniform',
    algorithm='auto',
    metric='minkowski',
    p=2
) 

print("Addestramento")
knn.fit(X_train, y_train)

y_pred = knn.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print(f"\nAccuratezza: {accuracy * 100:.2f}%")
print(classification_report(y_test, y_pred))

with open("trained_knn_model.pkl", "wb") as f:
    pickle.dump(knn, f)
print("Modello salvato come 'trained_knn_model.pkl'")
