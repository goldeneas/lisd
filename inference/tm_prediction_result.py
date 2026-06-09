class TMHandPredictionResult:
    def __init__(self, prediction, confidence):
        self._prediction = prediction
        self._confidence = confidence

    def prediction(self):
        return self._prediction

    def confidence(self):
        return self._confidence
