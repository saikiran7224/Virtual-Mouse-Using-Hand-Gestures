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
    max_num_hands=2,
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

# Drag and scroll state
is_dragging = False
prev_scroll_y = None

# Keyboard overlay state
keyboard_visible = True
last_keyboard_toggle = 0
typed_text = ""
left_pinch_active = False

class KeyboardKey:
    def __init__(self, label, x, y, w, h):
        self.label = label
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.is_hovered = False
        self.press_feedback_until = 0

def create_keyboard():
    keys = []
    # Row 1
    row1 = "QWERTYUIOP"
    start_x1 = 72
    y1 = 280
    for i, char in enumerate(row1):
        keys.append(KeyboardKey(char, start_x1 + i * 50, y1, 45, 35))

    # Row 2
    row2 = "ASDFGHJKL"
    start_x2 = 97
    y2 = 320
    for i, char in enumerate(row2):
        keys.append(KeyboardKey(char, start_x2 + i * 50, y2, 45, 35))

    # Row 3
    row3 = "ZXCVBNM"
    start_x3 = 147
    y3 = 360
    for i, char in enumerate(row3):
        keys.append(KeyboardKey(char, start_x3 + i * 50, y3, 45, 35))

    # Row 4 (Special keys)
    y4 = 400
    keys.append(KeyboardKey("Back", 150, y4, 70, 35))
    keys.append(KeyboardKey("Space", 225, y4, 180, 35))
    keys.append(KeyboardKey("Enter", 410, y4, 70, 35))
    
    return keys

keyboard_keys = create_keyboard()

def press_key(key, current_time):
    global typed_text
    key.press_feedback_until = current_time + 0.25
    if key.label == "Space":
        typed_text += " "
        pyautogui.press("space")
    elif key.label == "Back":
        typed_text = typed_text[:-1]
        pyautogui.press("backspace")
    elif key.label == "Enter":
        pyautogui.press("enter")
        typed_text = ""
    else:
        typed_text += key.label
        pyautogui.write(key.label.lower())

def draw_keyboard(frame):
    if not keyboard_visible:
        return

    # Draw semi-transparent container box
    overlay = frame.copy()
    cv2.rectangle(overlay, (60, 230), (580, 450), (30, 30, 30), cv2.FILLED)
    cv2.rectangle(overlay, (60, 235), (580, 270), (50, 50, 50), cv2.FILLED)
    
    alpha = 0.75
    cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

    # Display text buffer
    display_string = typed_text[-25:]
    cv2.putText(frame, display_string + "_", (75, 260),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

    current_time = time.time()
    for key in keyboard_keys:
        if current_time < key.press_feedback_until:
            color = (0, 255, 0)
            text_color = (0, 0, 0)
            thickness = cv2.FILLED
        elif key.is_hovered:
            color = (255, 255, 0)
            text_color = (0, 0, 0)
            thickness = cv2.FILLED
        else:
            color = (200, 200, 200)
            text_color = (255, 255, 255)
            thickness = 2
            
        if thickness == cv2.FILLED:
            cv2.rectangle(frame, (key.x, key.y), (key.x + key.w, key.y + key.h), color, cv2.FILLED)
        else:
            cv2.rectangle(frame, (key.x, key.y), (key.x + key.w, key.y + key.h), (80, 80, 80), cv2.FILLED)
            cv2.rectangle(frame, (key.x, key.y), (key.x + key.w, key.y + key.h), color, 2)

        font_scale = 0.5 if len(key.label) > 1 else 0.6
        text_size = cv2.getTextSize(key.label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 2)[0]
        tx = key.x + (key.w - text_size[0]) // 2
        ty = key.y + (key.h + text_size[1]) // 2
        cv2.putText(frame, key.label, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX, font_scale, text_color, 2)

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

def detect_gesture(frame, right_lms, left_lms):
    global last_left_click, last_right_click, last_double_click, last_screenshot
    global is_dragging, prev_scroll_y, keyboard_visible, last_keyboard_toggle
    global typed_text, left_pinch_active
    current_time = time.time()

    left_hand_trigger = False

    # Process Left Hand (if visible)
    if left_lms is not None:
        left_fingers = fingers_up(left_lms)
        left_tip_ids = [8, 12, 16, 20]
        # Light violet/pink fingertip colors for Left Hand
        left_colors = [(255, 100, 180), (255, 150, 180), (255, 200, 180), (255, 50, 180)]
        for i, tip_id in enumerate(left_tip_ids):
            x = int(left_lms[tip_id][0] * frame.shape[1])
            y = int(left_lms[tip_id][1] * frame.shape[0])
            cv2.circle(frame, (x, y), 10, left_colors[i], cv2.FILLED)
            cv2.putText(frame, str(left_fingers[i]), (x-25, y-15),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        # Toggle keyboard overlay: all fingers up [1, 1, 1, 1] on Left Hand
        if left_fingers == [1, 1, 1, 1]:
            if current_time - last_keyboard_toggle > 1.0:
                keyboard_visible = not keyboard_visible
                last_keyboard_toggle = current_time

        # Pinch detection for typing
        left_pinch_dist = ((left_lms[8][0] - left_lms[4][0])**2 + (left_lms[8][1] - left_lms[4][1])**2)**0.5
        if left_pinch_dist < 0.04:
            if not left_pinch_active:
                left_hand_trigger = True
                left_pinch_active = True
        else:
            left_pinch_active = False
    else:
        left_pinch_active = False

    # Process Right Hand (if visible)
    if right_lms is not None:
        fingers = fingers_up(right_lms)
        index_tip = right_lms[8]

        fingertip_ids = [8, 12, 16, 20]
        colors = [(0, 255, 255), (255, 0, 0), (0, 255, 0), (0, 0, 255)]

        # Draw Right Hand fingertips and status
        for i, tip_id in enumerate(fingertip_ids):
            x = int(right_lms[tip_id][0] * frame.shape[1])
            y = int(right_lms[tip_id][1] * frame.shape[0])
            cv2.circle(frame, (x, y), 12, colors[i], cv2.FILLED)
            cv2.putText(frame, str(fingers[i]), (x+15, y-15),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        # Calculate distances for drag and scroll
        pinch_dist = ((right_lms[8][0] - right_lms[4][0])**2 + (right_lms[8][1] - right_lms[4][1])**2)**0.5
        finger_dist = ((right_lms[8][0] - right_lms[12][0])**2 + (right_lms[8][1] - right_lms[12][1])**2)**0.5

        # Check key hover (in camera frame space)
        hovered_key = None
        if keyboard_visible:
            ix = int(index_tip[0] * frame.shape[1])
            iy = int(index_tip[1] * frame.shape[0])
            for key in keyboard_keys:
                if key.x <= ix <= key.x + key.w and key.y <= iy <= key.y + key.h:
                    key.is_hovered = True
                    hovered_key = key
                else:
                    key.is_hovered = False

        # Move Mouse or Drag & Drop → Only index finger up
        if fingers == [1, 0, 0, 0]:
            if pinch_dist < 0.04:
                if not is_dragging:
                    mouse.press(Button.left)
                    is_dragging = True
                cv2.putText(frame, "Dragging", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 165, 255), 2)
            else:
                if is_dragging:
                    mouse.release(Button.left)
                    is_dragging = False
                cv2.putText(frame, "Move Mouse", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
            move_mouse(index_tip)

        # Scroll or Left Click → Index + Middle up
        elif fingers == [1, 1, 0, 0]:
            if is_dragging:
                mouse.release(Button.left)
                is_dragging = False

            # If fingers are close, Scroll
            if finger_dist < 0.04:
                cv2.putText(frame, "Scrolling", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 255), 2)
                current_y = index_tip[1]
                if prev_scroll_y is not None:
                    dy = prev_scroll_y - current_y
                    if abs(dy) > 0.007:
                        scroll_dir = 1 if dy > 0 else -1
                        mouse.scroll(0, scroll_dir * 2)
                        prev_scroll_y = current_y
                else:
                    prev_scroll_y = current_y
            else:
                prev_scroll_y = None
                # Standard Left Click
                if current_time - last_left_click > COOLDOWN:
                    if keyboard_visible and hovered_key is not None:
                        press_key(hovered_key, current_time)
                    else:
                        mouse.click(Button.left, 1)
                        cv2.putText(frame, "Left Click", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    last_left_click = current_time

        # Other gestures (reset dragging & scrolling)
        else:
            if is_dragging:
                mouse.release(Button.left)
                is_dragging = False
            prev_scroll_y = None

            # Right Click → Middle + Ring up
            if fingers == [0, 1, 1, 0] and current_time - last_right_click > COOLDOWN:
                mouse.click(Button.right, 1)
                last_right_click = current_time
                cv2.putText(frame, "Right Click", (50, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            # Double Click → Index + Middle + Ring up
            elif fingers == [1, 1, 1, 0] and current_time - last_double_click > COOLDOWN:
                mouse.click(Button.left, 2)
                last_double_click = current_time
                cv2.putText(frame, "Double Click", (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

            # Screenshot → All fingers up
            elif fingers == [1, 1, 1, 1] and current_time - last_screenshot > COOLDOWN:
                screenshot = pyautogui.screenshot()
                screenshot.save("screenshot.png")
                last_screenshot = current_time
                cv2.putText(frame, "Screenshot", (50, 250), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

        # Trigger Left Click via left hand pinch trigger
        if left_hand_trigger:
            if keyboard_visible and hovered_key is not None:
                press_key(hovered_key, current_time)
            else:
                mouse.click(Button.left, 1)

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

            right_lms = None
            left_lms = None

            if processed.multi_hand_landmarks:
                # Draw landmarks for all visible hands
                for hand_landmarks in processed.multi_hand_landmarks:
                    draw.draw_landmarks(frame, hand_landmarks, mpHands.HAND_CONNECTIONS)

                if len(processed.multi_hand_landmarks) == 1:
                    # Single hand: defaults to right hand (mouse control)
                    hand_landmarks = processed.multi_hand_landmarks[0]
                    right_lms = [(lm.x, lm.y) for lm in hand_landmarks.landmark]
                else:
                    # Multi-hand: sort by wrist X-coordinate (landmark 0)
                    # The hand on the left (smaller X) is Left Hand, the hand on the right (larger X) is Right Hand
                    sorted_hands = sorted(processed.multi_hand_landmarks, key=lambda h: h.landmark[0].x)
                    left_lms = [(lm.x, lm.y) for lm in sorted_hands[0].landmark]
                    right_lms = [(lm.x, lm.y) for lm in sorted_hands[1].landmark]

            # Detect gestures using both hands
            detect_gesture(frame, right_lms, left_lms)

            # Draw virtual keyboard overlay
            draw_keyboard(frame)

            cv2.imshow("Virtual Mouse & Keyboard", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()