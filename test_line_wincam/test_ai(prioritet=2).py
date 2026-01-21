import cv2
import pyvirtualcam
import urllib.request
import numpy as np
import time


def stream_ip_camera_to_virtualcam(ip_address="192.168.0.105", port=8080, width=640, height=480, fps=20):
    """
    Streams video from an IP camera to a virtual camera.
    """
    is_streaming = True
    stream = None
    webcam = None

    try:
        url = f'http://{ip_address}:{port}/video'
        print(f"Connecting to IP camera at {url}")

        # Установка таймаута для предотвращения зависаний
        stream = urllib.request.urlopen(url, timeout=10)
        print("Connected to IP camera")

        with pyvirtualcam.Camera(width=1920, height=1080, fps=15, device='OBS Virtual Camera') as webcam:
            print(f"Virtualcamerastarted: {webcam.device}")

            buffer = b''  # Буфер для накопления байтов

            while is_streaming:
                try:
                    # Читаем порцию данных (не слишком большую)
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

                            # Преобразуем BGR → RGB (требуется для virtualcam)
                            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

                            # Отправляем в виртуальную камеру
                            webcam.send(img)
                            webcam.sleep_until_next_frame()

                        except cv2.error as e:
                            print(f"OpenCVerror: {e}")
                            is_streaming = False
                            break

                except urllib.error.URLError as e:
                    print(f"URLerror: {e}")
                    is_streaming = False
                    break

                except Exception as e:
                    print(f"Unexpectederror: {e}")
                    is_streaming = False
                    break

    except urllib.error.URLError as e:
        print(f"FailedtoconnecttoIPcamera: {e}")

    except pyvirtualcam.VirtualCameraException as e:
        print(f"Failedtostartvirtualcamera: {e}")

    except Exception as e:
        print(f"Unexpectedexception: {e}")

    finally:
        if stream:
            stream.close()
        print("Streaming stopped.")


if __name__ == '__main__':
    ip_address = "192.168.0.105"  # Замените на IP вашей камеры
    stream_ip_camera_to_virtualcam(ip_address)

