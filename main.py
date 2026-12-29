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
smoothx = None
smoothy = None
points = [[]]
thing = 0.4
color = (0, 255, 0)
while True:
    ret, image = capture.read()
    image = cv2.flip(image, 1)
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
            if smoothx is None or smoothy is None:
                smoothx = int(indexTip.x * w)
                smoothy = int(indexTip.y * h)
            else:
                smoothx = int(thing * int(indexTip.x * w) + (1 - thing) * smoothx)
                smoothy = int(thing * int(indexTip.y * h) + (1 - thing) * smoothy)
                
            points[x].append((smoothx, smoothy, color)) 
        else:
            if len(points[-1]) > 0:
                points.append([])
            smoothx = None
            smoothy = None
    for stroke in points:
        for i in range(1, len(stroke)):
            cv2.line(image, stroke[i-1][:2], stroke[i][:2], stroke[i-1][2], 2)
    cv2.imshow("DrawIt", image)
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('c'):
        points = [[]]
    elif key == ord('z'):
        if len(points) > 0 and not points[-1]:
            points.pop()
        if len(points) > 0:
            points.pop()
        points.append([])
        smoothx = None
        smoothy = None
    elif key == ord('g'):
        color = (0, 255, 0)
    elif key ==ord('b'):
        color = (0, 0, 0)
    elif key ==ord('w'):
        color = (255, 255, 255)
    elif key == ord('r'):
        color = (43, 75, 238)
detector.close()
capture.release()
cv2.destroyAllWindows()
