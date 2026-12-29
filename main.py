from huggingface_hub import hf_hub_download
import cv2
modelPath = hf_hub_download(
    repo_id='litert-community/MediaPipe-HandLandmarker-Full',
    filename='hand_landmarker.task',
)
capture = cv2.VideoCapture(1)

import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

baseOptions = python.BaseOptions(model_asset_path=modelPath)
options = vision.HandLandmarkerOptions(base_options=baseOptions, num_hands=2)

detector = vision.HandLandmarker.create_from_options(options)

points = [[]]
while True:
    ret, image = capture.read()
    rgbImg = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    h, w=image.shape[:2]
    detectionResult = detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgbImg))
    
    if detectionResult.hand_landmarks:
        indexTip = detectionResult.hand_landmarks[0][8]
        if len(points) - 1 < 0:
            x = 0
        else:
            x = len(points) - 1
        if detectionResult.hand_landmarks[0][3].y >= indexTip.y:
            print(x)
            points[x].append((int(indexTip.x * w), int(indexTip.y * h)))
        else:
            if len(points[-1]) > 0:
                points.append([])
    for stroke in points:
        for i in range(1, len(stroke)):
            cv2.line(image, stroke[i-1], stroke[i], (0, 255, 0), 2)

    cv2.imshow("DrawIt", image)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
detector.close()
capture.release()
cv2.destroyAllWindows()
