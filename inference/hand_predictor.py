class HandPredictor:
    def __init__(self, tm_hand_predictor, knn_hand_predictor):
        self.tm_hand_predictor = tm_hand_predictor
        self.knn_hand_predictor = knn_hand_predictor

    # ritorna un oggetto di tipo HandPredictionResult
    def predict(frame):
        knn_result = self.knn_hand_predictor.predict(frame)[0]
        tm_result = self.tm_hand_predictor.predict(frame)[0]

        prediction = None

        if tm_result.confidence() > 90:
            prediction = tm_result.prediction()
        else:
            prediction = knn_result.prediction()

        hand_result = HandPredictionResult(prediction,
                                           knn_result.handedness(),
                                           knn_result.landmarks())

        return hand_result
