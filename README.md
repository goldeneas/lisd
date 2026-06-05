# LIS Recognition System (LISD)

Benvenuto in **LISD**! Questo progetto permette di riconoscere la Lingua dei Segni Italiana (o altri set di gesti) usando la computer vision (MediaPipe) e un classificatore KNN semplice ma efficace.

La repo è divisa in tre moduli principali che seguono il flusso di lavoro: **Acquisition** -> **Training** -> **Inference**.

## Struttura del Progetto

- **`acquisition/`**: Strumenti per estrarre landmark da dataset di immagini statiche.
- **`training/`**: Script per addestrare il modello KNN sui dati raccolti.
- **`inference/`**: Applicazione real-time che usa la webcam per predire i segni.

## Quick Start (Onboarding)

### 1. Setup Ambiente

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Flusso di Lavoro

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
3. **Avvia l'interfaccia**: Sposta il modello prodotto in `inference` (rinominandolo in `alphabet_knn.pkl` o `digits_knn.pkl`) e lancia:
   ```bash
   cd ../inference
   python main.py
   ```
