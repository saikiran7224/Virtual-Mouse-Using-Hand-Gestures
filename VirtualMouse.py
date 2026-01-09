import cv2
import mediapipe as mp
import pyautogui
from pynput.mouse import Button, Controller
import time

# Mouse setup
mouse = Controller()
screen_width, screen_height = pyautogui.size()

# MediaPipe Hands setup
mpHands = mp.solutions.hands
hands = mpHands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
draw = mp.solutions.drawing_utils

# Gesture cooldowns
last_left_click = last_right_click = last_double_click = last_screenshot = 0
COOLDOWN = 0.6

# Smooth mouse movement
prev_x, prev_y = 0, 0
SMOOTHING = 0.25

# Check which fingers are up
def fingers_up(landmarks):
    tips = [8, 12, 16, 20]  # Index, Middle, Ring, Pinky
    fingers = []
    for tip in tips:
        if landmarks[tip][1] + 0.03 < landmarks[tip - 2][1]:  # tip above PIP joint
            fingers.append(1)
        else:
            fingers.append(0)
    return fingers

# Move mouse smoothly
def move_mouse(index_tip):
    global prev_x, prev_y
    x = int(index_tip[0] * screen_width)
    y = int(index_tip[1] * screen_height)
    x = int(prev_x + (x - prev_x) * SMOOTHING)
    y = int(prev_y + (y - prev_y) * SMOOTHING)
    pyautogui.moveTo(x, y, duration=0.01)
    prev_x, prev_y = x, y

# Gesture detection with fingertip visualization and finger status
def detect_gesture(frame, landmarks):
    global last_left_click, last_right_click, last_double_click, last_screenshot
    current_time = time.time()

    fingers = fingers_up(landmarks)
    index_tip = landmarks[8]

    fingertip_ids = [8, 12, 16, 20]  # Index, Middle, Ring, Pinky
    colors = [(0,255,255), (255,0,0), (0,255,0), (0,0,255)]  # fingertip colors

    # Draw fingertip circles and finger-up status
    for i, tip_id in enumerate(fingertip_ids):
        x = int(landmarks[tip_id][0] * frame.shape[1])
        y = int(landmarks[tip_id][1] * frame.shape[0])
        cv2.circle(frame, (x, y), 12, colors[i], cv2.FILLED)
        cv2.putText(frame, str(fingers[i]), (x+15, y-15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)

    # Move Mouse → Only index finger up
    if fingers == [1,0,0,0]:
        move_mouse(index_tip)
        cv2.putText(frame, "Move Mouse", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,0), 2)

    # Left Click → Index + Middle up
    elif fingers == [1,1,0,0] and current_time - last_left_click > COOLDOWN:
        mouse.click(Button.left, 1)
        last_left_click = current_time
        cv2.putText(frame, "Left Click", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

    # Right Click → Middle + Ring up
    elif fingers == [0,1,1,0] and current_time - last_right_click > COOLDOWN:
        mouse.click(Button.right, 1)
        last_right_click = current_time
        cv2.putText(frame, "Right Click", (50, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)

    # Double Click → Index + Middle + Ring up
    elif fingers == [1,1,1,0] and current_time - last_double_click > COOLDOWN:
        mouse.click(Button.left, 2)
        last_double_click = current_time
        cv2.putText(frame, "Double Click", (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,0,0), 2)

    # Screenshot → All fingers up
    elif fingers == [1,1,1,1] and current_time - last_screenshot > COOLDOWN:
        screenshot = pyautogui.screenshot()
        screenshot.save("screenshot.png")
        last_screenshot = current_time
        cv2.putText(frame, "Screenshot", (50, 250), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,255), 2)

def main():
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FPS, 20)

    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            frameRGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            processed = hands.process(frameRGB)

            landmarks = []
            if processed.multi_hand_landmarks:
                hand_landmarks = processed.multi_hand_landmarks[0]
                draw.draw_landmarks(frame, hand_landmarks, mpHands.HAND_CONNECTIONS)
                for lm in hand_landmarks.landmark:
                    landmarks.append((lm.x, lm.y))

                detect_gesture(frame, landmarks)

            cv2.imshow("Virtual Mouse & Keyboard", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()