import draw
from webcam_stream import WebcamStream
from knn_hand_prediction import KNNHandPredictor

is_webcam_flipped = True

webcam = WebcamStream(is_webcam_flipped)
knn_predictor = KNNHandPredictor(is_webcam_flipped)

webcam.start()
knn_predictor.start()

while webcam.is_started():
    frame = webcam.read_frame()
    results = knn_predictor.predict(frame)
    frame = webcam.draw_landmarks(frame, results)

    if results:
        result = results[0]

        # qui dovremmo integrare teachable machine
        # prendere la sua predizione e controllarne la confidenza
        prediction = result.prediction()
        webcam.register_prediction(prediction)

    webcam.show_prediction_progress(frame)
    draw.write_text(frame, "Premi Q per uscire", 100, 100)
    webcam.show(frame)

knn_predictor.close()
webcam.close()
