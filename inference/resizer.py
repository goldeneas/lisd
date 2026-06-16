import os
from PIL import Image

def ridimensiona_immagini(cartella_origine, cartella_destinazione, nuova_larghezza):
    # Crea la cartella di destinazione se non esiste ancora
    if not os.path.exists(cartella_destinazione):
        os.makedirs(cartella_destinazione)
        print(f"Cartella '{cartella_destinazione}' creata con successo.")

    # Estensioni di immagine supportate
    estensioni_valide = ('.jpg', '.jpeg', '.png', '.bmp', '.webp')

    # Ciclo attraverso tutti i file nella cartella di origine
    for nome_file in os.listdir(cartella_origine):
        # Controlla se il file è un'immagine supportata
        if nome_file.lower().endswith(estensioni_valide):
            percorso_completo_input = os.path.join(cartella_origine, nome_file)
            
            try:
                with Image.open(percorso_completo_input) as img:
                    # Calcola l'altezza proporzionale per mantenere l'aspect ratio (non schiacciare la foto)
                    rapporto = nuova_larghezza / float(img.size[0])
                    nuova_altezza = int((float(img.size[1]) * float(rapporto)))
                    
                    # Ridimensiona l'immagine usando il filtro LANCZOS per un'ottima qualità
                    img_ridimensionata = img.resize((nuova_larghezza, nuova_altezza), Image.Resampling.LANCZOS)
                    
                    # Costruisce il percorso di salvataggio
                    percorso_completo_output = os.path.join(cartella_destinazione, nome_file)
                    
                    # Salva l'immagine ridimensionata
                    img_ridimensionata.save(percorso_completo_output)
                    print(f"Ridimensionata: {nome_file} -> {nuova_larghezza}x{nuova_altezza}")
                    
            except Exception as e:
                print(f"Impossibile elaborare il file {nome_file}. Errore: {e}")

# --- CONFIGURAZIONE ---
# Modifica questi valori con i tuoi percorsi
cartella_input = "./solutions"          # La cartella che contiene le immagini originali
cartella_output = "./ridim" # La cartella dove verranno salvati i file modificati
larghezza_target = 200                    # La larghezza desiderata in pixel

# Avvia il processo
ridimensiona_immagini(cartella_input, cartella_output, larghezza_target)
