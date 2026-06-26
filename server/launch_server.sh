#!/bin/bash

# Trova il percorso assoluto della cartella in cui si trova questo script (server/)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" &> /dev/null && pwd)"

# Calcola la cartella root del progetto (il livello superiore rispetto a server/)
PROJECT_ROOT="${SCRIPT_DIR%lisd*}lisd"

# Spostati fisicamente nella root del progetto
cd "$PROJECT_ROOT" || { echo "Errore: Impossibile trovare la root del progetto"; exit 1; }

echo "[INFO] Avvio del server dalla root: $PROJECT_ROOT"

# Esegui il comando Python che ora troverà tutto correttamente
sudo PYTHONPATH=. /home/vboxuser/anaconda3/envs/aia_env/bin/python server/server.py