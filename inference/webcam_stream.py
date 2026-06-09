import cv2
import sys
import draw
import mediapipe as mp
import numpy as np

class WebcamStream:
    def __init__(self, flip_frame):
        self._flipped = flip_frame
        self._started = True

    def start(self):
        self.cap = cv2.VideoCapture(0)

    def read_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            sys.exit("could not take webcam capture")

        if self.is_flipped():
            frame = cv2.flip(frame, 1)

        return frame

    def show(self, frame):
        cv2.imshow("Webcam", frame)

        key = cv2.waitKey(25)
        if key == ord("q"):
            sys.exit()

    def is_flipped(self):
        return self._flipped

    def is_started(self):
        return self._started

    def close(self):
        self.cap.release()
