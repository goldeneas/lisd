# Training Module

Questo modulo permette di addestrare un classificatore **K-Nearest Neighbors (KNN)** usando i landmark estratti nella fase di acquisition.

## Struttura Dati

Prima di iniziare, sposta i file `.pkl` generati dal modulo di acquisition dentro la cartella `data/`. La struttura dovrebbe essere simile a:
```
data/
  label_a/
    vectors_XYZ.pkl
    classes_XYZ.pkl
  label_b/
    ...
```

## Come funziona

1. **Caricamento**: Legge tutti i file `.pkl` nella cartella `data/`.
2. **Normalizzazione**: Le coordinate vengono traslate rispetto al polso e scalate per rendere il modello invariante alla distanza della mano dalla telecamera o alla posizione nel frame.
3. **Training**: Allena un modello KNN (default k=5).
4. **Validazione**: Genera un report di accuratezza e una **matrice di confusione** (`confusion_matrix.png`) per vedere dove il modello sbaglia.

## Utilizzo

```bash
python main.py
```

## Output

- `trained_knn_model.pkl`: Il modello addestrato pronto per l'uso.
- `confusion_matrix.png`: Grafico per l'analisi delle performance.

**Nota:** Per usare il modello nel modulo di `inference`, dovrai rinominarlo o copiarlo con il nome atteso dal predictor (es. `alphabet_knn.pkl`).
