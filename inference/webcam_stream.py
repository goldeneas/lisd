import cv2
import sys

class WebcamStream:
    def __init__(self, flip_frame):
        self._flipped = flip_frame
        self._started = True
        self._window_name = "Webcam"

    def start(self):
        self.cap = cv2.VideoCapture(0)
        target_width = 1920
        target_height = 1080
        
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, target_width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, target_height)

    def read_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            sys.exit("could not take webcam capture")

        if self.is_flipped():
            frame = cv2.flip(frame, 1)

        return frame

    def show(self, frame):
        cv2.imshow(self._window_name, frame)

    def shape(self):
        _, _, width, height = cv2.getWindowImageRect(self._window_name)
        return width, height

    def is_flipped(self):
        return self._flipped

    def is_started(self):
        return self._started

    def close(self):
        self.cap.release()
