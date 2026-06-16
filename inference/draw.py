import cv2
import numpy as np
from config_manager import config

solutions_dict = {}

# Palette di colori caricata dalla configurazione
COLOR_PRIMARY = tuple(config.get('ui.colors.primary', [30, 144, 255]))
COLOR_SUCCESS = tuple(config.get('ui.colors.success', [80, 175, 76]))
COLOR_ERROR   = tuple(config.get('ui.colors.error', [54, 54, 244]))
COLOR_WHITE   = tuple(config.get('ui.colors.white', [255, 255, 255]))
COLOR_BLACK   = tuple(config.get('ui.colors.black', [0, 0, 0]))
COLOR_TEXT    = tuple(config.get('ui.colors.text', [245, 245, 245]))

FONT_SCALE = config.get('ui.font_scale', 0.8)
THICKNESS  = config.get('ui.thickness', 2)

def draw_panel(image, pt1, pt2, color=(0, 0, 0), alpha=0.6):
    """Disegna un rettangolo semi-trasparente."""
    overlay = image.copy()
    cv2.rectangle(overlay, pt1, pt2, color, -1)
    cv2.addWeighted(overlay, alpha, image, 1 - alpha, 0, image)

def write_text(image, text, color=COLOR_TEXT, pos_x=20, pos_y=50, font_scale=FONT_SCALE, thickness=THICKNESS, shadow=True):
    """Scrive testo con ombreggiatura opzionale per leggibilità."""
    if shadow:
        cv2.putText(
            image,
            text,
            (pos_x + 1, pos_y + 1),
            cv2.FONT_HERSHEY_DUPLEX,
            font_scale,
            COLOR_BLACK,
            thickness,
            cv2.LINE_AA,
        )
    cv2.putText(
        image,
        text,
        (pos_x, pos_y),
        cv2.FONT_HERSHEY_DUPLEX,
        font_scale,
        color,
        thickness,
        cv2.LINE_AA,
    )

def draw_centered_text(image, text, y_pos, color=COLOR_TEXT, font_scale=FONT_SCALE, thickness=THICKNESS):
    """Scrive testo centrato orizzontalmente."""
    height, width = image.shape[:2]
    (text_width, text_height), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_DUPLEX, font_scale, thickness)
    x_pos = (width - text_width) // 2
    write_text(image, text, color, x_pos, y_pos, font_scale, thickness)

def load_solution_image(prediction):
    upper = prediction.upper()

    if upper in solutions_dict:
        return solutions_dict[upper]

    img = cv2.imread(f"solutions/{upper}.JPG")
    if img is None:
        print(f"Non ho trovato la soluzione per {prediction}")
        return None

    # Ridimensiona l'immagine se troppo grande per l'overlay
    max_height = 200
    h, w = img.shape[:2]
    if h > max_height:
        ratio = max_height / h
        img = cv2.resize(img, (int(w * ratio), max_height))

    solutions_dict[upper] = img
    return img

def get_char_width(char, font_scale=FONT_SCALE, thickness=THICKNESS):
    (text_width, _), _ = cv2.getTextSize(char, cv2.FONT_HERSHEY_DUPLEX, font_scale, thickness)
    return text_width

def draw_header(image, title):
    """Disegna una testata elegante."""
    height, width = image.shape[:2]
    draw_panel(image, (0, 0), (width, 70), color=COLOR_PRIMARY, alpha=0.8)
    draw_centered_text(image, title, 45, color=COLOR_WHITE, font_scale=1.2, thickness=2)
