import cv2
import sys
from config_manager import config

class WebcamStream:
    def __init__(self, flip_frame=None):
        self._flipped = flip_frame if flip_frame is not None else config.get('webcam.flipped', True)
        self._device_id = config.get('webcam.device_id', 0)
        self._started = True
        self._window_name = "Webcam"

    def start(self):
        self.cap = cv2.VideoCapture(self._device_id)

    def read_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            sys.exit("could not take webcam capture")

        if self.is_flipped():
            frame = cv2.flip(frame, 1)

        return frame

    def show(self, frame):
        cv2.imshow(self._window_name, frame)

        key = cv2.waitKey(25)
        if key == ord("q"):
            sys.exit()

    def shape(self):
        _, _, width, height = cv2.getWindowImageRect(self._window_name)
        return width, height

    def is_flipped(self):
        return self._flipped

    def is_started(self):
        return self._started

    def close(self):
        self.cap.release()
