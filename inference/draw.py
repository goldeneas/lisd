import cv2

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

def get_char_width(char):
    (text_width, _), _ = cv2.getTextSize(char, cv2.FONT_HERSHEY_SIMPLEX, 1, 3)
    return text_width
