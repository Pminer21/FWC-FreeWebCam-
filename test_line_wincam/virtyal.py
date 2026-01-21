import cv2
import numpy as np
import pyvirtualcam
import time
import mss

def capture_window(window_title):
    """Захватывает окно по заголовку."""
    with mss.mss() as sct:
        for window in sct.windows:
            if window.title == window_title:
                monitor = {"top": window.top, "left": window.left, "width": window.width, "height": window.height}
                screenshot = sct.grab(monitor)
                img = np.array(screenshot)
                img = cv2.cvtColor(img, cv2.COLOR_RGBA2RGB)
                return img
    return None

def main():
    """ Main loop."""
    target_window_title = "IP Camera Stream" # Укажите название окна
    width, height = 640, 420 # Разрешение виртуальной камеры
    fps = 30

    with pyvirtualcam.Camera(width=width, height=height, fps=fps) as cam:
        print(f'Virtual cam started: {cam.device}')
        frame = np.zeros((height, width, 3), np.uint8)  # Инициализация кадра
        while True:
            captured_frame = capture_window(target_window_title)
            if captured_frame is not None:
                frame = cv2.resize(captured_frame, (width, height))
            cam.send(frame)
            time.sleep(1/fps) # Задержка для указанного FPS
            cam.sleep_until_next_frame()

if __name__ == '__main__':
    main()
