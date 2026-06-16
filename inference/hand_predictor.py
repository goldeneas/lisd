from prediction_result import HandPredictionResult
import draw

class HandPredictor:
    def __init__(self, tm_hand_predictor, knn_hand_predictor):
        self.tm_hand_predictor = tm_hand_predictor
        self.knn_hand_predictor = knn_hand_predictor

    # ritorna un oggetto di tipo HandPredictionResult
    def predict(self, frame):
        knn_results = self.knn_hand_predictor.predict(frame)
        tm_result = self.tm_hand_predictor.predict(frame)
        
        if not knn_results or not tm_result:
            return None

        prediction = None
        knn_result = knn_results[0]

        # Rimuoviamo il disegno del debug dal predittore per pulire l'interfaccia
        # draw.write_text(frame, "Predizione TM: " + tm_result.prediction(), (0, 255, 0), 10, height - 50) 
        # draw.write_text(frame, "Predizione KNN: " + knn_result.prediction(), (0, 255, 0), 10, height - 10) 

        if tm_result.confidence() > 99:
            prediction = tm_result.prediction()
        else:
            prediction = knn_result.prediction()

        hand_result = HandPredictionResult(prediction,
                                           knn_result.handedness(),
                                           knn_result.landmarks())

        return hand_result
