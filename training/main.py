import pickle
import glob
import sys
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import (classification_report, accuracy_score,
                             recall_score, precision_score, f1_score,
                             confusion_matrix, ConfusionMatrixDisplay)
import matplotlib.pyplot as plt
import os

final_vecs = []
final_classes = []
output_dir = "data"
expected_vec_len = 42
model_output_name = "trained_knn_model.pkl"

labels = "abcdefhiklmnopqrtuvwxy"
print("Label settati: " + labels)

vec_pattern = os.path.join(output_dir, "**", "vectors_*.pkl")
vec_files = glob.glob(vec_pattern, recursive=True)

if not vec_files:
    raise FileNotFoundError(
        f"Non ho trovato nessun file 'vectors_*.pkl' in '{output_dir}'."
    )

print("Caricamento files...")
for path_vettore in sorted(vec_files):
    path_classe = path_vettore.replace("vectors_", "classes_")

    if not os.path.exists(path_classe):
        raise RuntimeError(f"Manca il file classi '{path_classe}'!")

    with open(path_vettore, "rb") as f_v:
        dati_vettore = pickle.load(f_v)
    with open(path_classe, "rb") as f_c:
        dati_classe = pickle.load(f_c)

    for v, c in zip(dati_vettore, dati_classe):
        if len(v) == expected_vec_len:
            final_vecs.append(v)
            final_classes.append(c)
        else:
            raise RuntimeError(f"Un vettore non ha la grandezza corretta! len={len(v)}, classe={c}")
            

print(f"\nFile caricati : {len(vec_files)}")
print(f"Campioni totali: {len(final_vecs)}")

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

# normalizziamo tutti i vettori
vettori_normalizzati = [normalize_array(np.array(v)) for v in final_vecs]

letters_to_idx = {letter: idx for idx, letter in enumerate(labels)}

classi_int = []
for c in final_classes:
   classi_int.append(letters_to_idx[c.lower()])

X = np.array(vettori_normalizzati)
y = np.array(classi_int)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print("\nAddestramento...")
knn = KNeighborsClassifier(n_neighbors=5)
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

with open(model_output_name, "wb") as f:
    pickle.dump(knn, f, protocol=pickle.HIGHEST_PROTOCOL)
print(f"\nModello salvato come '{model_output_name}'")
