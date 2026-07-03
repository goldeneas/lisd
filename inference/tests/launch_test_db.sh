#!/bin/bash

# Trova il percorso assoluto della cartella in cui si trova questo script (inference/db/test/)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" &> /dev/null && pwd)"

# Calcola la cartella root del progetto 
PROJECT_ROOT="${SCRIPT_DIR%lisd*}lisd"

# Spostati fisicamente nella root del progetto
cd "$PROJECT_ROOT" || { echo "Errore: Impossibile trovare la root del progetto"; exit 1; }

echo "[INFO] Avvio del server dalla root: $PROJECT_ROOT"

sudo PYTHONPATH=. /home/vboxuser/anaconda3/envs/aia_env/bin/python -m unittest discover -s inference/db/test -v
