# DrawIt

High Level Overview: DrawIt is an application that allows you to draw in thin air with your index finger onto your screen, finished with tools like Lasso to grab multiple strokes and saving your masterpieces!

## Caution

Sorry for the word vomit and such excessive explanations but I just thought the lasso feature and other stuff was really really cool and could not restrain myself.

## Demo Video


## How it Works

The list points (I know, terribly named) holds all the strokes in the whole drawing in the form of a list of lists of tuples, like so: [[(), (), ()], [(), (), ()]] where each inner list is a stroke and each tuple is a point's coordinates along with color and size.

Normally, all strokes are drawn onto the screen normally, with their attributes. 

#### Eraser
When Eraser is selected, the program tries to find points in this data structure that intersect with the little circle that will form on your fingertip. It will then pop those points from their respective strokes and split one stroke into 2 if necessary.

#### Lasso Prerequisite

A prerequisite for the following Lasso feature is that the Lasso is a closed loop, but since we do not have an infinite number of points and the curves cannot be represented by primitive functions, we must improvise. We first check if a segment's two points are on either side of another segment, and do the same for the corresponding segment to make sure they intersect. If there is one intersection we can guarantee there is a closed loop.


#### Lasso
Lasso is arguably the coolest feature of this whole project, and it indeed was fun to program since it incorporated a lot of logic and algorithmic thinking and concepts from school rather than just calling libraries. Although there is a way with OpenCV to just see if a point is in a polygon, I saw a post about an algorithm called ray casting recently and really wanted to implement it. 

The premise is that if a ray is shot straight to the right from a point, it will hit the desired loop an odd number of times if the point is inside the loop but an even number of times if the point is outside of the loop. This concept stems and lays its foundation from the Jordan Curve Theorem, which seems intuitive but is really interesting. 

Once we have determined if a point is in the loop it is rather simple to manipulate it to move it and change its characteristics. 

## How To Use It

Make a palm (Or just put your index finger's point below the middle joint on your thumb) to stop drawing






