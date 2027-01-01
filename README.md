# DrawIt

High Level Overview: DrawIt is an application that allows you to draw in thin air with your index finger onto your screen, finished with tools like Lasso to grab multiple strokes and saving your masterpieces!

## Caution

Sorry for the word vomit and such excessive explanations but I just thought the lasso feature and other stuff was really really cool and could not restrain myself.

## Demo Video

https://youtu.be/ys3D330ZlyQ

## How it Works

The list points (I know, terribly named) holds all the strokes in the whole drawing in the form of a list of lists of tuples, like so: [[(), (), ()], [(), (), ()]] where each inner list is a stroke and each tuple is a point's coordinates along with color and size.

Normally, all strokes are drawn onto the screen normally, with their attributes. 

#### Eraser
When Eraser is selected, the program tries to find points in this data structure that intersect with the little circle that will form on your fingertip. It will then pop those points from their respective strokes and split one stroke into 2 if necessary.

#### Lasso Prerequisite

A prerequisite for the following Lasso feature is that the Lasso is a closed loop, but since we do not have an infinite number of points and the curves cannot be represented by primitive functions, we must improvise. We first check if a segment's two points are on either side of another segment, and do the same for the corresponding segment to make sure they intersect by the IVT (Intermediate Value Theorem). If there is one intersection we can guarantee there is a closed loop.


#### Lasso
Lasso is arguably the coolest feature of this whole project, and it indeed was fun to program since it incorporated a lot of logic and algorithmic thinking and concepts from school rather than just calling libraries. Although there is a way with OpenCV to just see if a point is in a polygon, I saw a post about an algorithm called ray casting recently and really wanted to implement it. 

The premise is that if a ray is shot straight to the right from a point, it will hit the desired loop an odd number of times if the point is inside the loop but an even number of times if the point is outside of the loop. This concept stems and lays its foundation from the Jordan Curve Theorem, which seems intuitive but is really interesting. 

Once we have determined if a point is in the loop it is rather simple to manipulate it to move it and change its characteristics. 

## How To Use It

 - Make a fist (Or just put your index finger's point below the middle joint on your thumb) to stop drawing

 - Otherwise, use your index finger to point to draw, keep your whole hand in frame

 - Use the different buttons on keyboard to do the actions specified in the box in the top left corner

 - Press s to save, saved PNGs go to downloads.

 - For Lasso, draw a closed loop encompassing at least a little portion of all the strokes you want to select

   - To drag selected strokes, begin your finger inside the lasso then move it. To stop, put your hand in a fist
  
   - To change the color of selected strokes, after selecting, press one of the color change buttons in top left
  
   - To change size of selected strokes, press + and - repeatedly
  
   - Press d to duplicate, x to delete what is inside the Lasso
  
 - For Eraser, just drag your finger to where you want to delete

## Setup Video

https://youtu.be/eihyaI-B5V8

## Setup

### macOS Setup

 1. Download the zip from the release on GitHub.
 2. Drag DrawIt to Applications
 3. Open the file
 4. When it warns you that it is an application from the internet and it cannot be determined if it has malware, press Done
 5. Go to System Settings / Privacy and Security and scroll to the bottom
 6. It will say "DrawIt" was previously closed for potential malware, open anyway?
 7. Select open anyway, then if DrawIt does not automatically open, run the downloaded file once again.
 8. DrawIt will prompt you to turn on camera access for hand tracking, allow it.
 9. If DrawIt crashes after you allow it, run it once again.
 10. Be patient, it has to collect all the libraries so it takes a second to start
 11. Have fun drawing it! (get it?)

### Windows Setup

 1. Download the exe file from the release on GitHub.
 2. Open the file in the file explorer app.
 3. Open the app by either double clicking or right clicking and pressing open
 4. If it warns you about anything, accept it all and continue
 5. Fullscreen the tab and enjoy!


### Fallback

 1. Download the zip of the code from GitHub in the green button next to add files that says <Code>
 2. Open the folder in an IDE of your choice
 3. Initiate a virtual environment:
'''
bash
python3 -m venv venv
source venv/bin/activate
"""
 4. Download dependencies:
'''
bash
pip install -r requirements.txt
'''
 5. Run the project either with the run button or:
'''
python3 main.py
'''

## Contributions

I welcome contributions!

### Steps:

 1. Fork the repo
 2. Create a new branch for changes
 3. Make your changes
 4. Commit and push your branch
 5. Open a PR and describe what you changed!

### AI Disclosure:

I kept the AI minimal when actually developing this project since I was not wrestling with different libraries. I used AI mainly in 2 places, one to setup the PyInstaller package, and other, to debug the VideoCapture() function in OpenCV to make sure that if one camera does not work it switches to another, since for my setup, I have an external webcam as well as my Mac and my continuity camera to my phone so VideoCapture(0), 1, and 2 worked. 

### Note:

Developing this project was really fun and I think it turned out really amazing and it feels almost surreal to just draw in midair to put it on the screen! I hope you enjoy it as well.

A small tip, use it in a room where there is decent lighting and also there is no lighting pointing towards the webcam, also keep your webcam angled almost straight. Keep your whole hand in frame as well.

Also, it may act up when your head is behind your finger, so if that is a trouble, just move your head.

Also, please try to use a computer with a higher resolution webcam, 1080p recommended, for best results, but it will work even with less.

### Thanks for looking at my project!





