# Virtual Mouse & Gesture Controller using Python & MediaPipe

This project turns your hand gestures into mouse controls using OpenCV, MediaPipe, PyAutoGUI, and Pynput. It allows you to move the cursor, left-click, right-click, double-click, and even capture screenshots, all using simple, intuitive finger gestures captured by your webcam.

---

## 🚀 Features

*   **🖱️ Intuitive Gesture Mapping**:
    *   **Move Cursor**: Keep only the index finger up.
    *   **Left Click**: Index + Middle finger up (spread apart).
    *   **Right Click**: Middle + Ring finger up.
    *   **Double Click**: Index + Middle + Ring finger up.
    *   **Drag & Drop**: Pinch Index finger and Thumb together.
    *   **Scrolling**: Keep Index and Middle fingers up and close together, then move hand up/down to scroll.
    *   **Screenshot**: All four fingers up (saved as `screenshot.png`).
*   **⌨️ Interactive Keyboard Overlay (On-Screen Typing)**:
    *   Renders a semi-transparent, beautiful virtual QWERTY keyboard on the webcam window.
    *   Hover your right index finger over any key to highlight it.
    *   Type by pinching your left index finger and thumb (instant trigger) or performing the right hand left click gesture.
    *   Clear text, spacebar, backspace, and enter key are fully supported.
*   **👐 Dual-Hand Support**:
    *   **Left Hand**: Triggers typing inputs and toggles keyboard visibility.
    *   **Right Hand**: Controls the mouse cursor position, clicks, drag-and-drop, and scrolling.
    *   Single-hand fallback mode dynamically enables full navigation using only one hand.
*   **✨ Advanced Enhancements**:
    *   **Smooth Motion**: Real-time cursor smoothing to prevent shaky movements.
    *   **Dynamic Visuals**: Real-time fingertip tracking, visual keyboard hover cues, and status displays directly on the webcam feed.
    *   **Gesture Cooldown & Fail-safes**: Cooldowns prevent spam, and fail-safes release drag locks instantly if you switch gestures.

---

## 🛠️ Native Setup & Run (Standard)

### 1. Clone the repository
```bash
git clone https://github.com/saikiran7224/Virtual-Mouse-Using-Hand-Gestures.git
cd Virtual-Mouse-Using-Hand-Gestures
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the application
```bash
python VirtualMouse.py
```

---

## 🐳 Docker Containerization

We have containerized this application to ensure reproducible builds across different systems. Since the app interacts with graphical display and webcam hardware, running it under Docker requires forwarding X11 display sockets and webcam devices.

### Linux (Ubuntu/Debian-based)
On a native Linux host, graphical X11 and webcam access are supported out-of-the-box.

#### 1. Allow X11 connections to Docker
Before running, grant Docker permission to access the local X11 display:
```bash
xhost +local:docker
```

#### 2. Run with Docker Compose (Recommended)
Build and spin up the container:
```bash
docker compose up --build
```

#### 3. Run with Docker CLI
If you prefer standard Docker commands:
```bash
docker build -t virtual-mouse .
docker run -it --privileged \
  --net=host \
  -e DISPLAY=$DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix:ro \
  --device /dev/video0:/dev/video0 \
  virtual-mouse
```

---

### macOS (XQuartz & Native Fallback)

> [!WARNING]
> **Important macOS Hardware Limitations in Docker:**
> 1. **Webcam Support:** Docker Desktop on macOS runs inside a Linux virtual machine. Direct USB webcam forwarding (`--device /dev/video0`) is **not natively supported** by Docker Desktop for Mac without third-party USB-over-IP software.
> 2. **Display Server:** macOS uses Quartz rather than X11. Rendering GUI windows from Docker to macOS requires installing and running **XQuartz**.
>
> **For the absolute best experience on macOS, we highly recommend running the project natively** (`python VirtualMouse.py`). However, if you would like to run/test the Docker build on macOS, see the guide below.

#### Running on macOS with XQuartz:

1.  **Install XQuartz**:
    Install it via Homebrew:
    ```bash
    brew install --cask xquartz
    ```
2.  **Enable Network Connections**:
    *   Open XQuartz.
    *   Go to **Preferences** > **Security**.
    *   Check the box for **"Allow connections from network clients"**.
    *   Restart XQuartz.
3.  **Allow X11 host permissions**:
    Run this in your terminal:
    ```bash
    xhost + 127.0.0.1
    ```
4.  **Run the Container**:
    ```bash
    docker run -it \
      -e DISPLAY=host.docker.internal:0 \
      -v /tmp/.X11-unix:/tmp/.X11-unix:ro \
      virtual-mouse
    ```
    *(Note: To feed webcam data inside Docker on macOS, you must stream your camera over HTTP/TCP, or use a tool like `usbipd-win` or `macOS USB loopbacks` to map the device).*

---

## ⚙️ How It Works

1.  **Hand Tracking**: MediaPipe detects 21 hand landmarks in real-time.
2.  **Gesture Processing**: The `fingers_up` helper calculates which fingers are currently raised relative to the hand's PIP joints.
3.  **Action Execution**:
    *   Moving the cursor uses `pyautogui.moveTo` with a smoothing factor `SMOOTHING = 0.25`.
    *   Clicking relies on `pynput.mouse.Controller` to simulate hardware clicks natively.



TO RUN:(Important)

# 1. Navigate to the project directory
cd "/Users/saikiran/Downloads/github clone/Virtual-Mouse-Using-Hand-Gestures"

# 2. Activate the correct environment
conda activate virtual_mouse_env

# 3. Run the virtual mouse script
python main.py
