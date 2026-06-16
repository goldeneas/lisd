import cv2

solutions_dict = {}

def write_text(image, text, color, pos_x, pos_y):
    cv2.putText(
        image,
        text,
        (pos_x, pos_y),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        color,
        3,
        cv2.LINE_AA,
    )

def load_solution_image(prediction):
    upper = prediction.upper()

    if upper in solutions_dict:
        return solutions_dict[upper]

    img = cv2.imread(f"solutions/{upper}.JPG")
    if img is None:
        print(f"Non ho trovato la soluzione per {prediction}")
        return None

    solutions_dict[upper] = img
    return img

def get_char_width(char):
    (text_width, _), _ = cv2.getTextSize(char, cv2.FONT_HERSHEY_SIMPLEX, 1, 3)
    return text_width
