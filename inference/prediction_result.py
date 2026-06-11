class HandPredictionResult:
    def __init__(self, prediction, handedness, landmarks):
        self._prediction = prediction
        self._handedness = handedness
        self._landmarks = landmarks

    def set_prediction(self, prediction):
        self._prediction = prediction

    def prediction(self):
        return self._prediction

    def handedness(self):
        return self._handedness

    def landmarks(self):
        return self._landmarks

