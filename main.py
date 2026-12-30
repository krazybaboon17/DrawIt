from huggingface_hub import hf_hub_download
import cv2
import numpy as np
import math
modelPath = hf_hub_download(
    repo_id='litert-community/MediaPipe-HandLandmarker-Full',
    filename='hand_landmarker.task',
)
capture = cv2.VideoCapture(2)
lassoColor = (128, 128, 128)
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

baseOptions = python.BaseOptions(model_asset_path=modelPath)
options = vision.HandLandmarkerOptions(base_options=baseOptions, num_hands=2, min_hand_detection_confidence=0.3,min_hand_presence_confidence=0.3, min_tracking_confidence=0.3)

detector = vision.HandLandmarker.create_from_options(options)
smoothx = None
smoothy = None
points = [[]]
eraser = False
thing = 0.4
color = (0, 255, 0)
strokeWidth = 2
lasso = False
def pointInLasso(x, y, lasso):
    newLasso = []
    for point in lasso:
        newLasso.append((point[0], point[1]))
    lineStart = (x, y)
    lineEnd = (10000, y)
    count = 0

    for i in range(len(newLasso) - 1):
        segStart = newLasso[i]
        segEnd = newLasso[i + 1]

        if segmentsCross(lineStart, lineEnd, segStart, segEnd):
            count += 1
    if len(newLasso) > 1 and segmentsCross(lineStart, lineEnd, newLasso[-1], newLasso[0]):
        count += 1
    return count % 2 == 1

    

   # ray casting

    
        
    
def  strokesInLasso(lasso, points):
    selectedStrokes = []
    for i, stroke in enumerate(points):
        for point in stroke:
            if pointInLasso(point[0], point[1], lasso):
                selectedStrokes.append(i)
                break
    return selectedStrokes
def sides(start, end, test):
    deltaX = end[0] - start[0]
    deltaY = end[1] - start[1]
    #Actually using concepts from school math!
    #check if on right or left by seeing x value of line segment at the height of test point
    rightLeft = None
    if deltaY != 0:
        
        dxdy = deltaX/deltaY
        xAtTestY = dxdy * (test[1] - start[1]) + start[0]
        if xAtTestY < test[0]:
            rightLeft = 1
        elif xAtTestY > test[0]:
            rightLeft = -1
        else:
            rightLeft = 0
    else:
        rightLeft = 0
    

    topBottom = None
    
    if deltaX != 0:
        dydx = deltaY/deltaX
        yAtTestX = dydx * (test[0] - start[0]) + start[1]
        if yAtTestX < test[1]:
            topBottom = 1
        elif yAtTestX > test[1]:
            topBottom = -1
        else:
            topBottom = 0
    else:
        topBottom = 0

    return (rightLeft, topBottom)
def oppositeSides(side1, side2):
    if (side1[0] == 1 and side2[0] == 1) or (side1[0] == -1 and side2[0] == -1):
        return False
    if side1[0] == 0 and side2[0] == 0:
        if (side1[1] == 1 and side2[1] == 1) or (side1[1] == -1 and side2[1] == -1):
            return False
    return True
def segmentsCross(startA, endA, startB, endB):
    sideStart = sides(startA, endA, startB)
    sideEnd = sides(startA, endA, endB)
    conditionA = oppositeSides(sideStart, sideEnd)
    
    sideStart = sides(startB, endB, startA)
    sideEnd = sides(startB, endB, endA)
    conditionB = oppositeSides(sideStart, sideEnd)

    return conditionA and conditionB
def isClosedLoop(stroke):
    newStroke = []
    for point in stroke:
        newStroke.append((point[0], point[1]))
    segments = []
    stroke = newStroke
    for i in range(len(stroke) - 1):
        segments.append([(stroke[i][0], stroke[i][1]), (stroke[i + 1][0], stroke[i + 1][1])])
    for i in range(len(segments)):
        for j in range(i + 2, len(segments)):
            if (segmentsCross(segments[i][0], segments[i][1], segments[j][0], segments[j][1])):
                return True
    return False
    


            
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
             
        else:
            
            smoothx = None
            smoothy = None
    else:
        smoothx = None
        smoothy = None
        
    if not eraser or lasso:
        
        if detectionResult.hand_landmarks and smoothx is not None and smoothy is not None:
            points[x].append((smoothx, smoothy, (lassoColor if lasso else color), strokeWidth))
        else:
            if len(points[-1]) > 0:
                if lasso:
                    if isClosedLoop(points[-1]):
                        selected = strokesInLasso(points[-1], points[:-1])
                        for i in selected:
                            points[i] = [(p[0], p[1], (43, 75, 238), p[3]) for p in points[i]]
                    points.pop()
                points.append([])
        
    elif eraser:
        if smoothx is not None and smoothy is not None:
            cv2.circle(image, (smoothx, smoothy), strokeWidth + 16, (0, 0, 0), 1)
        for i in range(len(points)):
            if len(points[i]) > 0 and smoothx is not None and smoothy is not None:
                for j in range(len(points[i])):
                    if math.sqrt((smoothx - points[i][j][0])**2 + (smoothy - points[i][j][1])**2) < strokeWidth + 15:
                        points[i][j] = [1, 1, 1, 1]
        newpoints = []
        stroke = []
        for i in range(len(points)):
            for j in range(len(points[i])):
                if points[i][j] != [1, 1, 1, 1]:
                    stroke.append(points[i][j])
                else:
                    if stroke:
                        newpoints.append(stroke)
                        stroke = []
            if stroke:
                newpoints.append(stroke)
                stroke = []
        points = newpoints
        if not points or points[-1]:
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
    elif key == ord('g') and not lasso:
        color = (0, 255, 0)
    elif key ==ord('b') and not lasso:
        color = (0, 0, 0)
    elif key ==ord('w') and not lasso:
        color = (255, 255, 255)
    elif key == ord('r') and not lasso:
        color = (43, 75, 238)
    elif key == ord('+') and not lasso:
        strokeWidth += 1
    elif key == ord('-') and not lasso:
        strokeWidth -= 1
    elif key == ord('s') and not lasso:
        cv2.putText(image, "GO TO TERMINAL TO GIVE INPUT", (250, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 1)
        cv2.imshow("DrawIt", image)
        cv2.waitKey(1)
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
                if stroke[1][2] != (128, 128, 128):
                    cv2.line(canvas, stroke[i - 1][:2], stroke[i][:2], stroke[i - 1][2], stroke[i - 1][3])
        fileName = input("Enter what you want the file to be named (Do not include file extension): ")
        cv2.imwrite(fileName + ".png", canvas)
    elif key == ord('e'):
        eraser = not eraser
    elif key == ord('l'):
        lasso = not lasso
        cv2.putText(image, "Draw A Closed Loop To Edit Properties.", (250, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 1)
        cv2.imshow("DrawIt", image)
        cv2.waitKey(1)
detector.close()
capture.release()
cv2.destroyAllWindows()
