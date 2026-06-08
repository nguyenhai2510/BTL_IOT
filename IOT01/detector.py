import cv2
import numpy as np
import requests
import threading
import time

from config import (
    ESP32_CAM_STREAM,
    ESP32_IP,
    MIN_COLOR_PIXELS
)

latest_frame = None

frame_lock = threading.Lock()

camera_connected = False

session = requests.Session()

session.headers.update({
    "Connection": "keep-alive"
})

def camera_thread():

    global latest_frame
    global camera_connected

    while True:

        cap = None

        try:

            print("[CAMERA] Connecting...")

            cap = cv2.VideoCapture(
                ESP32_CAM_STREAM,
                cv2.CAP_FFMPEG
            )

            cap.set(
                cv2.CAP_PROP_BUFFERSIZE,
                1
            )

            if not cap.isOpened():

                print("[CAMERA] Cannot Open Stream")

                time.sleep(2)

                continue

            camera_connected = True

            print("[CAMERA] Connected")

            fps_timer = time.time()

            fps_counter = 0

            while True:

                cap.grab()

                ret, frame = cap.retrieve()

                if not ret or frame is None:

                    print("[CAMERA] Frame Lost")

                    camera_connected = False

                    break

                with frame_lock:

                    latest_frame = frame

                fps_counter += 1

                if time.time() - fps_timer >= 1:

                    print(
                        f"[CAM FPS] {fps_counter}"
                    )

                    fps_counter = 0

                    fps_timer = time.time()

        except Exception as e:

            print(
                "[CAMERA ERROR]",
                e
            )

            camera_connected = False

            time.sleep(2)

        finally:

            if cap is not None:

                cap.release()


def start_camera():

    threading.Thread(
        target=camera_thread,
        daemon=True
    ).start()

def send_color(color):

    try:

        response = session.get(
            f"http://{ESP32_IP}/color?value={color}",
            timeout=0.5
        )

        print(f"[SEND] {color}")

        print(
            "[ESP32]",
            response.text
        )

    except Exception as e:

        print(
            "[SEND ERROR]",
            e
        )

def clean_mask(mask):

    kernel = np.ones(
        (3, 3),
        np.uint8
    )

    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_OPEN,
        kernel
    )

    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_CLOSE,
        kernel
    )

    return mask


def detect_main_color(frame):

    h, w = frame.shape[:2]

    roi = frame[
        int(h * 0.30):int(h * 0.75),
        int(w * 0.30):int(w * 0.75)
    ]

    roi = cv2.resize(
        roi,
        (160, 120)
    )

    blur = cv2.GaussianBlur(
        roi,
        (3, 3),
        0
    )

    hsv = cv2.cvtColor(
        blur,
        cv2.COLOR_BGR2HSV
    )

    lower_red1 = np.array(
        [0, 100, 100]
    )

    upper_red1 = np.array(
        [10, 255, 255]
    )

    lower_red2 = np.array(
        [160, 100, 100]
    )

    upper_red2 = np.array(
        [179, 255, 255]
    )

    lower_green = np.array(
        [35, 50, 50]
    )

    upper_green = np.array(
        [85, 255, 255]
    )

    lower_blue = np.array(
        [90, 50, 50]
    )

    upper_blue = np.array(
        [130, 255, 255]
    )

    lower_yellow = np.array(
        [20, 100, 100]
    )

    upper_yellow = np.array(
        [35, 255, 255]
    )

    mask_red = cv2.inRange(
        hsv,
        lower_red1,
        upper_red1
    )

    mask_red += cv2.inRange(
        hsv,
        lower_red2,
        upper_red2
    )

    mask_green = cv2.inRange(
        hsv,
        lower_green,
        upper_green
    )

    mask_blue = cv2.inRange(
        hsv,
        lower_blue,
        upper_blue
    )

    mask_yellow = cv2.inRange(
        hsv,
        lower_yellow,
        upper_yellow
    )

    mask_red = clean_mask(mask_red)

    mask_green = clean_mask(mask_green)

    mask_blue = clean_mask(mask_blue)

    mask_yellow = clean_mask(mask_yellow)

    red_pixels = cv2.countNonZero(mask_red)

    green_pixels = cv2.countNonZero(mask_green)

    blue_pixels = cv2.countNonZero(mask_blue)

    yellow_pixels = cv2.countNonZero(mask_yellow)

    colors = {

        "red": red_pixels,

        "green": green_pixels,

        "blue": blue_pixels,

        "yellow": yellow_pixels
    }

    main_color = max(
        colors,
        key=colors.get
    )

    max_pixels = colors[
        main_color
    ]

    print("--------------------------------")

    for color, pixels in colors.items():

        print(
            f"{color}: {pixels}"
        )

    print(
        "[MAIN]",
        main_color
    )

    if max_pixels < MIN_COLOR_PIXELS:

        return "unknown", roi

    return main_color, roi

def process_detection():

    global latest_frame

    if not camera_connected:

        print(
            "[ERROR] Camera Offline"
        )

        return

    with frame_lock:

        if latest_frame is None:

            print(
                "[ERROR] No Frame"
            )

            return

        frame = latest_frame.copy()

    color, roi = detect_main_color(
        frame
    )

    print(
        "[COLOR]",
        color
    )

    if color == "unknown":

        return

    return color, roi
