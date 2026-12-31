from huggingface_hub import hf_hub_download
import cv2
import numpy as np
import math
import os
import sys
import time
saveDir = os.path.join(os.path.expanduser("~"), "Downloads")
os.makedirs(saveDir, exist_ok=True)

modelPath = hf_hub_download(
    repo_id='litert-community/MediaPipe-HandLandmarker-Full',
    filename='hand_landmarker.task',
)
saving = False
fileName = ""
cameras = []
for attempt in range(15):
    for i in range(5):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ret, useless = cap.read()
            if ret:
                cameras.append(i)
        cap.release()
    if cameras:
        break
if not cameras:
    print("No camera found")
    sys.exit()
camIndex = 0
capture = cv2.VideoCapture(cameras[camIndex])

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
strokeWidth = 5
lasso = False
selected = []
lassoLoop = []
changex = 0
changey = 0
prevY = None
prevX = None
def pointInLasso(x, y, lasso):
    inside = False
    a = len(lasso)
    b = len(lasso) - 1
    for i in range(a):
        xSubI, ySubI = lasso[i][0], lasso[i][1]
        xSubJ, ySubJ = lasso[b][0], lasso[b][1]

        if ((ySubI > y) != (ySubJ > y)) and (x < (xSubJ - xSubI) * (y - ySubI) / (ySubJ - ySubI) + xSubI):
            inside = not inside
        b = i
    return inside

    
        
    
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
first = True

def applyColor(color):
    global selected
    global lassoLoop
    for i in selected:
        if i < len(points):
            newThing = []
            for p in points[i]:
                newThing.append((p[0], p[1], color, p[3]))
            points[i] = newThing
    selected = []
    lassoLoop = []
def applySize(increased):
    global selected
    global lassoLoop
    for i in selected:
        if i < len(points):
            newThing = []
            for p in points[i]:
                newThing.append((p[0], p[1], p[2], max(2, p[3] + increased)))
            points[i] = newThing
            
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
        
        if detectionResult.hand_landmarks and smoothx is not None and smoothy is not None and not (lasso and selected != []):
            points[x].append((smoothx, smoothy, (lassoColor if lasso else color), strokeWidth))
        else:
            if len(points[-1]) > 0:
                if lasso:
                    if isClosedLoop(points[-1]):
                        lassoLoop = points[-1]
                        selected = strokesInLasso(points[-1], points[:-1])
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
        selected = []        
    for stroke in points:
        for i in range(1, len(stroke)):
            cv2.line(image, stroke[i-1][:2], stroke[i][:2], stroke[i-1][2], stroke[i-1][3])
    for i in range(1, len(lassoLoop)):
        cv2.line(image, lassoLoop[i-1][:2], lassoLoop[i][:2], lassoColor, 2)
    if smoothx is not None and smoothy is not None and selected != [] and pointInLasso(smoothx, smoothy, lassoLoop):
        if first:
            prevX = smoothx
            prevY = smoothy
            first = False
        else:
            xDiff = smoothx - prevX
            yDiff = smoothy - prevY
            for i in selected:
                if i < len(points):
                    points[i] = [(p[0] + xDiff, p[1] + yDiff, p[2], p[3]) for p in points[i]]
            lassoLoop = [(p[0] + xDiff, p[1] + yDiff) for p in lassoLoop]
            prevX = smoothx
            prevY = smoothy
    else:
        first = True

                    
                
    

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
    if lasso:
        mode = "Lasso"
        modecolor = (255,0,0)
    elif eraser:
        mode = "Eraser"
        modecolor = (0,165,255)
    else:
        mode = "Draw"
        modecolor = (0,255,0)
    cv2.rectangle(image, (0, 0), (400, 290), (50, 50, 50), 5)
    cv2.putText(image, "Mode: " + mode, (60, 213), cv2.FONT_HERSHEY_SIMPLEX, 0.55, modecolor, 1)
    cv2.putText(image, "[e] Eraser", (60, 193), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    cv2.putText(image, "[l] Lasso", (60, 173), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    cv2.putText(image, "Size: " + str(strokeWidth) + " Color: " + printer, (60, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    cv2.putText(image,"[G, R, B, W] Color", (60, 53), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    cv2.putText(image, "[+, -] Size", (60, 73), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    cv2.putText(image, "[z] Undo", (60, 93), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    cv2.putText(image, "[c] Clear", (60, 113), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    cv2.putText(image, "[s] Save" ,(60, 133), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    cv2.putText(image, "[q] Quit" ,(60, 153), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    if selected != []:
        cv2.putText(image, "[x] Delete", (60, 233), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
        cv2.putText(image, "[d] Duplicate", (60, 253), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    if len(cameras) > 1:
        cv2.putText(image, "[m] Switch Cam (" + str(camIndex + 1) + "/" + str(len(cameras)) + ")", (60, 273), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)
    if lasso and selected == []:
        cv2.putText(image, "Draw a Closed Loop", (250, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1)
    cv2.imshow("DrawIt", image)
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('c'):
        points = [[]]
        selected = []
        lassoLoop = []
    elif key == ord('z'):
        if len(points) > 0 and not points[-1]:
            points.pop()
        if len(points) > 0:
            points.pop()
        points.append([])
        selected = []
        smoothx = None
        smoothy = None
        lassoLoop = []
    elif key == ord('g'):
        if selected != []:
            applyColor((0, 255, 0))
        else:
            color = (0, 255, 0)
    elif key ==ord('b'):
        if selected != []:
            applyColor((0, 0, 0))
        else:
            color = (0, 0, 0)
    elif key ==ord('w'):
        if selected != []:
            applyColor((255, 255, 255))
        else:
            color = (255, 255, 255)
    elif key == ord('r'):
        if selected != []:
            applyColor((43, 75, 238))
        else:
            color = (43, 75, 238)
    elif key == ord('+'):
        if selected != []:
            applySize(1)
        else:
            strokeWidth += 1
    elif key == ord('-'):
        if selected != []:
            applySize(-1)
        else:
            strokeWidth -= 1
    elif key == ord('s'):
        fileName = ""
        saving = True
        useWebcam = False
        while saving:
            ret, temp = capture.read()
            temp = cv2.flip(temp, 1)
            bgText = "Webcam" if useWebcam else "Canvas"
            cv2.rectangle(temp, (200, 180), (640, 290), (30, 30, 30), -1)
            cv2.putText(temp, "Save as: " + fileName, (220, 205), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
            cv2.putText(temp, "[Enter] Save [Esc] Cancel [Tab] Toggle BG", (220, 270), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
            cv2.putText(temp, "Background: " + bgText, (220, 240), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
            cv2.imshow("DrawIt", temp)
            #jupiter 2011 reference
            keis = cv2.waitKey(1) & 0xFF
            if keis == 9:
                useWebcam = not useWebcam
            elif keis == 13 or keis == 10:
                if fileName != "":
                    if not useWebcam:
                        canvas = np.full((h, w, 3), 255, dtype=np.uint8)
                    else:
                        canvas = image.copy()
                    for stroke in points:
                        for i in range(1, len(stroke)):
                            if stroke[i][2] != (128, 128, 128):
                                cv2.line(canvas, (stroke[i-1][0], stroke[i-1][1]), (stroke[i][0], stroke[i][1]), stroke[i][2], stroke[i][3])
                    fullPath = os.path.join(saveDir, fileName + ".png")
                    cv2.imwrite(fullPath, canvas)
                saving = False
            elif keis == 27:
                saving = False
            elif keis == 8 or keis == 127:
                fileName = fileName[:-1]
            elif keis == ord('a'):
                fileName += 'a'
            elif keis == ord('b'):
                fileName += 'b'
            elif keis == ord('c'):
                fileName += 'c'
            elif keis == ord('d'):
                fileName += 'd'
            elif keis == ord('e'):
                fileName += 'e'
            elif keis == ord('f'):
                fileName += 'f'
            elif keis == ord('g'):
                fileName += 'g'
            elif keis == ord('h'):
                fileName += 'h'
            elif keis == ord('i'):
                fileName += 'i'
            elif keis == ord('j'):
                fileName += 'j'
            elif keis == ord('k'):
                fileName += 'k'
            elif keis == ord('l'):
                fileName += 'l'
            elif keis == ord('m'):
                fileName += 'm'
            elif keis == ord('n'):
                fileName += 'n'
            elif keis == ord('o'):
                fileName += 'o'
            elif keis == ord('p'):
                fileName += 'p'
            elif keis == ord('q'):
                fileName += 'q'
            elif keis == ord('r'):
                fileName += 'r'
            elif keis == ord('s'):
                fileName += 's'
            elif keis == ord('t'):
                fileName += 't'
            elif keis == ord('u'):
                fileName += 'u'
            elif keis == ord('v'):
                fileName += 'v'
            elif keis == ord('w'):
                fileName += 'w'
            elif keis == ord('x'):
                fileName += 'x'
            elif keis == ord('y'):
                fileName += 'y'
            elif keis == ord('z'):
                fileName += 'z'
            elif keis == ord('0'):
                fileName += '0'
            elif keis == ord('1'):
                fileName += '1'
            elif keis == ord('2'):
                fileName += '2'
            elif keis == ord('3'):
                fileName += '3'
            elif keis == ord('4'):
                fileName += '4'
            elif keis == ord('5'):
                fileName += '5'
            elif keis == ord('6'):
                fileName += '6'
            elif keis == ord('7'):
                fileName += '7'
            elif keis == ord('8'):
                fileName += '8'
            elif keis == ord('9'):
                fileName += '9'
            elif keis == ord('_'):
                fileName += '_'
            elif keis == ord('-'):
                fileName += '-'
            elif keis == ord('.'):
                fileName += '.'
            elif keis == ord(' '):
                fileName += ' '
            elif keis == ord('A'):
                fileName += 'A'
            elif keis == ord('B'):
                fileName += 'B'
            elif keis == ord('C'):
                fileName += 'C'
            elif keis == ord('D'):
                fileName += 'D'
            elif keis == ord('E'):
                fileName += 'E'
            elif keis == ord('F'):
                fileName += 'F'
            elif keis == ord('G'):
                fileName += 'G'
            elif keis == ord('H'):
                fileName += 'H'
            elif keis == ord('I'):
                fileName += 'I'
            elif keis == ord('J'):
                fileName += 'J'
            elif keis == ord('K'):
                fileName += 'K'
            elif keis == ord('L'):
                fileName += 'L'
            elif keis == ord('M'):
                fileName += 'M'
            elif keis == ord('N'):
                fileName += 'N'
            elif keis == ord('O'):
                fileName += 'O'
            elif keis == ord('P'):
                fileName += 'P'
            elif keis == ord('Q'):
                fileName += 'Q'
            elif keis == ord('R'):
                fileName += 'R'
            elif keis == ord('S'):
                fileName += 'S'
            elif keis == ord('T'):
                fileName += 'T'
            elif keis == ord('U'):
                fileName += 'U'
            elif keis == ord('V'):
                fileName += 'V'
            elif keis == ord('W'):
                fileName += 'W'
            elif keis == ord('X'):
                fileName += 'X'
            elif keis == ord('Y'):
                fileName += 'Y'
            elif keis == ord('Z'):
                fileName += 'Z'
    elif key == ord('e'):
        eraser = not eraser
        lassoLoop = []
    elif key == ord('l'):
        lasso = not lasso
        if not lasso:
            selected = []
            lassoLoop = []
    elif key == ord('x'):
        if selected != []:
            for i in selected:
                if i < len(points):
                    points[i] = []
            selected = []
            lassoLoop = []
    elif key == ord('d'):
        if selected != []:
            if not points[-1]:
                points.pop()
            newSelected = []
            for i in selected:
                if i < len(points):
                    duplicated = [(p[0] + 50, p[1] + 50, p[2], p[3]) for p in points[i]]
                    newSelected.append(len(points))
                    points.append(duplicated)
            points.append([])
            selected = newSelected
            lassoLoop = [(p[0] + 50, p[1] + 50) for p in lassoLoop]
    elif key == ord('m') and len(cameras) > 1:
        capture.release()
        camIndex = (camIndex + 1) % len(cameras)
        capture = cv2.VideoCapture(cameras[camIndex])
        smoothx = None
        smoothy = None
detector.close()
capture.release()
cv2.destroyAllWindows()
