Virtual Mouse & Gesture Controller using Python & MediaPipe

This project turns your hand gestures into mouse controls using OpenCV, MediaPipe, PyAutoGUI, and Pynput.
It allows you to move the cursor, left-click, right-click, double-click, and even capture screenshots, all using simple finger gestures.

🚀 Features
🖱️ Mouse Control with Hand Gestures

Move Cursor → Keep only the index finger up

Left Click → Index + Middle finger up

Right Click → Middle + Ring finger up

Double Click → Index + Middle + Ring finger up

Screenshot → All four fingers up


Additional Features

Smooth cursor movement

Fingertip visualization on the screen

Cooldown mechanism to avoid repeated gestures

Real-time hand tracking using MediaPipe

🛠️ Installation
1. Clone the repository
git clone https://github.com/your-username/virtual-mouse-gesture-control.git
cd virtual-mouse-gesture-control

. Install required libraries
pip install opencv-python mediapipe pyautogui pynput

How to Run

python main.py


How It Works

MediaPipe detects 21 hand landmarks in real-time.

Finger states (up/down) are calculated based on fingertip positions.

Gestures are mapped to mouse actions.

PyAutoGUI performs the actual cursor movements & clicks.

A simple smoothing algorithm prevents shaky movement.
