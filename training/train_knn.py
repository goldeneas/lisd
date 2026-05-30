import pickle
import glob
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import (classification_report, accuracy_score,
                             recall_score, precision_score, f1_score,
                             confusion_matrix, ConfusionMatrixDisplay)
import matplotlib.pyplot as plt
import os

vettori_totali = []
classi_totali = []
cartella_dati = "data"
LUNGHEZZA_ATTESA = 42

labels = "abcdefhiklmnopqrtuvwxy"
print("Label settati: " + labels)

pattern_vettori = os.path.join(cartella_dati, "**", "vectors_*.pkl")
file_vettori = glob.glob(pattern_vettori, recursive=True)

if not file_vettori:
    raise FileNotFoundError(
        f"Non ho trovato nessun file 'vectors_*.pkl' in '{cartella_dati}'."
    )

for path_vettore in sorted(file_vettori):
    print(f"Carico {path_vettore}")
    path_classe = path_vettore.replace("vectors_", "classes_")

    if not os.path.exists(path_classe):
        print(f"  [SKIP] Manca il file classi '{path_classe}'")
        continue

    with open(path_vettore, "rb") as f_v:
        dati_vettore = pickle.load(f_v)
    with open(path_classe, "rb") as f_c:
        dati_classe = pickle.load(f_c)

    vettori_puliti = []
    classi_pulite = []
    for v, c in zip(dati_vettore, dati_classe):
        if len(v) != LUNGHEZZA_ATTESA:
            print(f"  [REMOVE] len={len(v)}, classe={c}")
        else:
            vettori_puliti.append(v)
            classi_pulite.append(c)

    vettori_totali.extend(vettori_puliti)
    classi_totali.extend(classi_pulite)

print(f"\nFile caricati : {len(file_vettori)}")
print(f"Campioni totali: {len(vettori_totali)}")

def normalize_array(vec: np.ndarray) -> list:
    vec = np.asarray(vec, dtype=float).flatten()

    wrist_x = vec[0]
    wrist_y = vec[1]

    # Trasla tutti i landmark rispetto al polso
    for i in range(0, len(vec), 2):
        vec[i]   -= wrist_x
        vec[i+1] -= wrist_y

    # Normalizza per la scala
    scale = np.max(np.abs(vec[2:]))
    if scale > 0:
        vec = vec / scale

    return vec.tolist()

vettori_normalizzati = [normalize_array(np.array(v)) for v in vettori_totali]

letters = {letter: idx for idx, letter in enumerate(labels)}

classi_int = []
for c in classi_totali:
    if isinstance(c, str):
        classi_int.append(letters[c.lower()])
    else:
        classi_int.append(c)  # già intero

X = np.array(vettori_normalizzati)
y = np.array(classi_int)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

knn = KNeighborsClassifier(n_neighbors=5)
print("\nAddestramento...")
knn.fit(X_train, y_train)

y_pred = knn.predict(X_test)

print(f"\nAccuracy : {accuracy_score(y_test, y_pred):.4f}")
print(f"Recall   : {recall_score(y_test, y_pred, average='macro'):.4f}")
print(f"Precision: {precision_score(y_test, y_pred, average='macro'):.4f}")
print(f"F1       : {f1_score(y_test, y_pred, average='macro'):.4f}")
print("\n", classification_report(y_test, y_pred, target_names=list(labels)))

cm = confusion_matrix(y_test, y_pred)
disp = ConfusionMatrixDisplay(confusion_matrix=cm,
                               display_labels=list(labels))
fig, ax = plt.subplots(figsize=(12, 12))
disp.plot(ax=ax)
plt.tight_layout()
plt.savefig("confusion_matrix.png", dpi=150)
plt.show()

with open("trained_knn_model.pkl", "wb") as f:
    pickle.dump(knn, f, protocol=pickle.HIGHEST_PROTOCOL)
print("\nModello salvato come 'trained_knn_model.pkl'")
