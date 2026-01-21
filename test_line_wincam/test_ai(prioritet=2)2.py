import cv2
import urllib.request
import numpy as np
import time


def stream_ip_camera_to_window(ip_address="192.168.0.105", port=8080, width=1920, height=1080):
    """
    Streams video from an IP camera and displays it in a separate window only.
    """
    is_streaming = True
    stream = None

    # Создаем окно для отображения видео
    cv2.namedWindow("IP Camera Stream", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("IP Camera Stream", width, height)

    try:
        url = f'http://{ip_address}:{port}/video'
        print(f"Connecting to IP camera at {url}")

        # Установка таймаута для предотвращения зависаний
        stream = urllib.request.urlopen(url, timeout=10)
        print("Connected to IP camera")

        buffer = b''  # Буфер для накопления байтов

        while is_streaming:
            try:
                # Читаем порцию данных
                chunk = stream.read(1024)
                if not chunk:
                    print("No data received, reconnecting...")
                    time.sleep(1)
                    continue

                buffer += chunk

                # Ищем начало и конец JPEG
                a = buffer.find(b'\xff\xd8')  # Начало JPEG
                b = buffer.find(b'\xff\xd9')  # Конец JPEG

                if a != -1 and b != -1 and b > a:
                    # Извлекаем JPEG
                    jpg = buffer[a:b + 2]
                    buffer = buffer[b + 2:]  # Остаток буфера

                    try:
                        # Декодируем JPEG в изображение
                        img = cv2.imdecode(np.frombuffer(jpg, dtype=np.uint8), cv2.IMREAD_COLOR)
                        if img is None:
                            print("Failed to decode image")
                            continue

                        # Масштабируем изображение под размер окна
                        display_img = cv2.resize(img, (width, height))

                        # Отображаем в отдельном окне
                        cv2.imshow("IP Camera Stream", display_img)

                        # Проверяем нажатие клавиши 'q' для выхода
                        if cv2.waitKey(1) & 0xFF == ord('`'):
                            is_streaming = False
                            break

                    except cv2.error as e:
                        print(f"OpenCV error: {e}")
                        is_streaming = False
                        break

            except urllib.error.URLError as e:
                print(f"URL error: {e}")
                is_streaming = False
                break

            except Exception as e:
                print(f"Unexpected error: {e}")
                is_streaming = False
                break

    except urllib.error.URLError as e:
        print(f"Failed to connect to IP camera: {e}")

    except Exception as e:
        print(f"Unexpected exception: {e}")

    finally:
        if stream:
            stream.close()
        cv2.destroyAllWindows()  # Закрываем окно OpenCV
        print("Streaming stopped.")


if __name__ == '__main__':
    ip_address = "192.168.0.105"  # Замените на IP вашей камеры
    stream_ip_camera_to_window(ip_address, width=960, height=540)
