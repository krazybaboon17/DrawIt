from huggingface_hub import hf_hub_download
import cv2
import numpy as np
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
strokeWidth = 2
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
                
            if strokeWidth < 2:
                strokeWidth = 2
            points[x].append((smoothx, smoothy, color, strokeWidth)) 
        else:
            if len(points[-1]) > 0:
                points.append([])
            smoothx = None
            smoothy = None
    else:
        smoothx = None
        smoothy = None
        if len(points[-1]) > 0:
            points.append([])
    for stroke in points:
        for i in range(1, len(stroke)):
            cv2.line(image, stroke[i-1][:2], stroke[i][:2], stroke[i-1][2], stroke[i-1][3])
    cv2.circle(image, (30, 27), min(20, strokeWidth), color, -1)
    cv2.circle(image, (30, 27), min(20, strokeWidth), (0, 0, 0), 1)
    if color == (43, 75, 238):
        printer = "red"
    elif color == (255, 255, 255):
        printer = "white"
    elif color == (0, 0, 0):
        printer = "black"
    elif color == (0, 255, 0):
        printer = "green"
    cv2.putText(image, "Size: " + str(strokeWidth) + " Color: " + printer, (60, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    cv2.putText(image,"[G, R, B, W] Color", (60, 53), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    cv2.putText(image, "[+, -] Size", (60, 73), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    cv2.putText(image, "[z] Undo", (60, 93), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    cv2.putText(image, "[c] Clear", (60, 113), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    cv2.putText(image, "[s] Save" ,(60, 133), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    cv2.putText(image, "[q] Quit" ,(60, 153), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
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
    elif key == ord('+'):
        strokeWidth += 1
    elif key == ord('-'):
        strokeWidth -= 1
    elif key == ord('s'):
        bg = input("Do you want the background to be a blank canvas or your webcam input? (blank, webcam): ")
        while bg != "blank" and bg != "webcam":
            print("This is not valid.")
            bg = input("Do you want the background to be a blank canvas or your webcam input? (blank, webcam): ")
        if bg == "blank":
            canvas = np.full((h, w, 3), 255, dtype=np.uint8)
        elif bg == "webcam":
            canvas = image
        for stroke in points:
            for i in range(1, len(stroke)):
                cv2.line(canvas, stroke[i - 1][:2], stroke[i][:2], stroke[i - 1][2], stroke[i - 1][3])
        fileName = input("Enter what you want the file to be named (Do not include file extension): ")
        cv2.imwrite(fileName + ".png", canvas)
detector.close()
capture.release()
cv2.destroyAllWindows()
