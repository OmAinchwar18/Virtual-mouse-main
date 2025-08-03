import streamlit as st
import cv2
import mediapipe as mp
import pyautogui
import random
import util
from pynput.mouse import Button, Controller
import sys

# Setup
mouse = Controller()
screen_width, screen_height = pyautogui.size()

mpHands = mp.solutions.hands
hands = mpHands.Hands(
    static_image_mode=False,
    model_complexity=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7,
    max_num_hands=1
)

draw = mp.solutions.drawing_utils
screenshot_count = 0
screenshot_limit = random.randint(5, 10)


def find_finger_tip(processed):
    if processed.multi_hand_landmarks:
        hand_landmarks = processed.multi_hand_landmarks[0]
        return hand_landmarks.landmark[mpHands.HandLandmark.INDEX_FINGER_TIP]
    return None


def move_mouse(index_finger_tip):
    if index_finger_tip:
        x = int(index_finger_tip.x * screen_width)
        y = int(index_finger_tip.y / 2 * screen_height)
        pyautogui.moveTo(x, y)


def detect_gesture(frame, landmark_list, processed):
    global screenshot_count, screenshot_limit

    if len(landmark_list) >= 21:
        index_finger_tip = find_finger_tip(processed)
        thumb_index_dist = util.get_distance([landmark_list[4], landmark_list[5]])

        if util.get_distance([landmark_list[4], landmark_list[5]]) < 50 and util.get_angle(landmark_list[5], landmark_list[6], landmark_list[8]) > 90:
            move_mouse(index_finger_tip)

        elif util.get_angle(landmark_list[5], landmark_list[6], landmark_list[8]) < 50 and \
             util.get_angle(landmark_list[9], landmark_list[10], landmark_list[12]) > 90 and \
             thumb_index_dist > 50:
            mouse.press(Button.left)
            mouse.release(Button.left)
            cv2.putText(frame, "Left Click", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        elif util.get_angle(landmark_list[9], landmark_list[10], landmark_list[12]) < 50 and \
             util.get_angle(landmark_list[5], landmark_list[6], landmark_list[8]) > 90 and \
             thumb_index_dist > 50:
            mouse.press(Button.right)
            mouse.release(Button.right)
            cv2.putText(frame, "Right Click", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        elif util.get_angle(landmark_list[5], landmark_list[6], landmark_list[8]) < 50 and \
             util.get_angle(landmark_list[9], landmark_list[10], landmark_list[12]) < 50 and \
             thumb_index_dist > 50:
            pyautogui.doubleClick()
            cv2.putText(frame, "Double Click", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

        elif util.get_angle(landmark_list[5], landmark_list[6], landmark_list[8]) < 50 and \
             util.get_angle(landmark_list[9], landmark_list[10], landmark_list[12]) < 50 and \
             thumb_index_dist < 50:

            if screenshot_count < screenshot_limit:
                im = pyautogui.screenshot()
                filename = f"my_screenshot_{random.randint(1, 1000)}.png"
                im.save(filename)
                screenshot_count += 1
                st.info(f"📸 Screenshot {screenshot_count}/{screenshot_limit} saved as `{filename}`")

                if screenshot_count >= screenshot_limit:
                    st.warning("🛑 Screenshot limit reached. Program ended.")
                    sys.exit()

        elif util.get_angle(landmark_list[13], landmark_list[14], landmark_list[16]) < 50 and \
             util.get_angle(landmark_list[5], landmark_list[6], landmark_list[8]) > 90 and \
             util.get_angle(landmark_list[9], landmark_list[10], landmark_list[12]) > 90 and \
             thumb_index_dist > 50:
            pyautogui.scroll(50)

        elif util.get_angle(landmark_list[17], landmark_list[18], landmark_list[20]) < 50 and \
             util.get_angle(landmark_list[5], landmark_list[6], landmark_list[8]) > 90 and \
             util.get_angle(landmark_list[9], landmark_list[10], landmark_list[12]) > 90 and \
             thumb_index_dist > 50:
            pyautogui.scroll(-50)


def run_virtual_mouse():
    cap = cv2.VideoCapture(0)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.flip(frame, 1)
        frameRGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        processed = hands.process(frameRGB)

        landmark_list = []
        if processed.multi_hand_landmarks:
            hand_landmarks = processed.multi_hand_landmarks[0]
            draw.draw_landmarks(frame, hand_landmarks, mpHands.HAND_CONNECTIONS)
            for lm in hand_landmarks.landmark:
                landmark_list.append((lm.x, lm.y))

        detect_gesture(frame, landmark_list, processed)

        stframe.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), channels="RGB")

        if screenshot_count >= screenshot_limit:
            break

    cap.release()


# Streamlit UI
st.title("🖱️ Virtual Mouse with Hand Gestures")
st.markdown("Use your hand to control the mouse, take screenshots, and more!")

start_button = st.button("Start Virtual Mouse")

stframe = st.empty()

if start_button:
    run_virtual_mouse()
