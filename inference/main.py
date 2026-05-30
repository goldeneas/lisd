from prediction import HandPredictor


predictor = HandPredictor()
predictor.start()

while predictor.is_started:
    predictor.update()

predictor.close()
