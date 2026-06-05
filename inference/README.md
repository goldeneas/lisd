# Inference Module

Questo modulo gestisce il riconoscimento in tempo reale dei segni tramite webcam.

## Requisiti

Il modulo si aspetta di trovare i modelli addestrati nella root di questa cartella:
- `alphabet_knn.pkl`: Modello per i segni dell'alfabeto.
- `digits_knn.pkl`: Modello per i numeri.
- `hand_landmarker.task`: Il modello base di MediaPipe (viene scaricato automaticamente se manca).

## Come funziona

1. **Webcam Stream**: Apre il flusso video e lo mostra a video.
2. **Detection**: Usa MediaPipe per trovare la mano nel frame in tempo reale.
3. **Prediction**: Passa i landmark normalizzati al modello KNN caricato per ottenere la label predetta.
4. **Smoothing**: Il sistema accumula le predizioni per evitare "sfarfallii" nel risultato mostrato.

## Utilizzo

```bash
python main.py
```
