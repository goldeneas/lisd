# Sign Alphabet Recognition System
Questo progetto permette di riconoscere l'alfabeto dei segni usando la computer vision (MediaPipe) con un classificatore KNN ed un modello Keras addestrato con TeachableMachine. La parola che l'utente deve poi riprodurre con l'alfabeto dei segni viene ottenuta attraverso un modello di riconoscimento oggetti (YOLO) o attraverso estrazione da un database contentente un albero di categorie e parole. L'utente si interfaccia con il sistema attraverso un chat bot costruito attraverso Dialogflow.

La repo è divisa in tre moduli principali che seguono il flusso di lavoro: **Acquisition** -> **Training** -> **Inference**.

## Struttura del Progetto

- **`acquisition/`**: Strumenti per estrarre landmark da dataset di immagini statiche.
- **`training/`**: Script per addestrare il modello KNN sui dati raccolti.
- **`inference/`**: Applicazione real-time che usa la webcam per predire i segni.

## Quick Start

### 1. Setup Ambiente

Installare tutti i requisiti:
```bash
conda activate aia_env
pip install -r requirements.txt
```

In seguito, popolare il database eseguendo il codice contenuto in **`kickstart_db.sql/`** dopo aver installato il Database Management System MySQL.

### 2. Demo 18/06/2026
Per ripetere la demo del 18/06, segui questi passi:
ATTENZIONE! E' necessario utilizzare python 3.11

   ```bash
   conda activate aia_env
   cd inference
   python main.py
   ```

### 3. Avvio software
Per avviare il software completo, segui questi passi:

Aprire un primo terminale nella cartella di progetto e avviare ngrok:
   ```bash
   ngrok http 5000
   ```

Aprire un secondo terminale nella cartella di progetto e avviare il main:
   ```bash
   conda activate aia_env
   cd inference
   python main.py
   ```

### 4. Flusso di Lavoro Completo
Per ri-addestrare il KNN, segui questi passi:

1. **Raccogli i dati**: Usa `acquisition` per processare le tue immagini.
   ```bash
   cd acquisition
   python main.py -i percorso/immagini
   ```
2. **Allena il modello**: Copia i file `.pkl` in `training/data` e avvia il training.
   ```bash
   cd ../training
   python main.py
   ```
3. **Avvia l'interfaccia**: Sposta il modello prodotto in `inference` (rinominandolo in `alphabet_knn.pkl`) e lancia:
   ```bash
   cd ../inference
   python main.py
   ```
