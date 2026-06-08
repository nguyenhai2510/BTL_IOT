import socket
import threading

from config import (
    UDP_IP,
    UDP_PORT
)

from detector import process_detection
from detector import send_color
from models import insert_product
CURRENT_SHIFT_ID = None


def udp_listener():

    sock = socket.socket(
        socket.AF_INET,
        socket.SOCK_DGRAM
    )

    sock.bind(
        (UDP_IP, UDP_PORT)
    )

    print(
        f"[UDP] Listening on {UDP_PORT}"
    )

    while True:

        try:

            data, addr = sock.recvfrom(1024)

            message = data.decode().strip()

            print(
                f"[UDP] {message}"
            )

            if message == "DETECT":

                print(
                    "[SYSTEM] Object Detected"
                )

                result = process_detection()

                if result:

                    color, roi = result

                    insert_product(
                        color,
                        CURRENT_SHIFT_ID
                    )

                    send_color(color)

        except Exception as e:

            print(
                "[UDP ERROR]",
                e
            )


def start_udp_listener():

    threading.Thread(
        target=udp_listener,
        daemon=True
    ).start()