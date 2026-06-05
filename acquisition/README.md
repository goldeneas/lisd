# Acquisition Module

Questo modulo serve a estrarre i **landmark** (punti chiave) delle mani da dataset di immagini. I dati estratti vengono salvati in file `.pkl` pronti per essere usati nella fase di training.

## Come funziona

Il tool analizza una cartella di immagini, identifica le mani tramite MediaPipe e trasforma le posizioni dei 21 landmark in un vettore flat di 42 valori (coordinate X e Y).

## Utilizzo

Assicurati di avere il virtual environment attivo, poi lancia:

```bash
python main.py -i "percorso/alla/cartella/dataset"
```

### Argomenti principali:
- `-i` o `--images`: Percorso di un'immagine singola o di una directory. Se passi una directory, il tool cercherà ricorsivamente tutte le immagini.
- `-l` o `--label`: (Opzionale) Forza una label specifica per tutte le immagini processate. Se omesso e passi una directory, il nome della sottocartella verrà usato come label.
- `-e` o `--len`: (Opzionale) Lunghezza attesa del vettore. Utile per debug se ci sono discrepanze nel modello.

## Output

I risultati vengono salvati nella cartella `output/`:
- `vectors_*.pkl`: Contiene i vettori delle coordinate.
- `classes_*.pkl`: Contiene le label associate ai vettori.

Questi file andranno spostati nella cartella `training/data` per addestrare il modello.
