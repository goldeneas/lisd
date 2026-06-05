import cv2

def write_text(image, text, pos_x, pos_y):
    cv2.putText(
        image,
        text,
        (pos_x, pos_y),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        3,
        cv2.LINE_AA,
    )
