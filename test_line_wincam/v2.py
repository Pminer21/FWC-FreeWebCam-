import cv2
import pyvirtualcam
import urllib.request
import numpy as np
import time

def stream_ip_camera_to_virtualcam(ip_address="192.168.0.105"):
    """
    Streams video from an IP camera to a virtual camera.
    """
    is_streaming = True
    stream = None
    webcam = None

    try:
        stream = urllib.request.urlopen(f'http://{ip_address}:8080/video')
        print(f"Connected to IP camera at http://{ip_address}:8080/video")

        with pyvirtualcam.Camera(width=640, height=480, fps=20) as webcam:
            print(f"Virtual camera started: {webcam.device}")

            while is_streaming:
                try:
                    bytes = b''
                    for byte in stream.read(6440):
                        bytes += bytes([byte])
                        a = bytes.find(b'\xff\xd8')
                        b = bytes.find(b'\xff\xd9')
                        if a != -1 and b != -1:
                            jpg = bytes[a:b+2]
                            bytes = bytes[b+2:]
                            try:
                                img = cv2.imdecode(np.frombuffer(jpg, dtype=np.uint8), cv2.IMREAD_COLOR)
                                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                                webcam.send(img)
                                webcam.sleep_until_next_frame()
                                #cv2.imshow("IP Camera Stream", img) # Optional: Display the stream locally for debugging
                                #if cv2.waitKey(1) & 0xFF == ord('q'): #Optional: Break with press 'q'
                                #    is_streaming = False                #Optional: Break with press 'q'

                            except cv2.error as e:
                                print(f"OpenCV error: {e}")
                                is_streaming = False
                                break  # Exit inner loop on cv2 error
                            except Exception as e:
                                print(f"Error processing image: {e}")
                                is_streaming = False
                                break  # Exit inner loop on general error
                except urllib.error.URLError as e:
                        print(f"URL error: {e}")
                        is_streaming = False
                        break
                except Exception as e:
                  print(f"General error during streaming: {e}")
                  is_streaming = False
                  break
                time.sleep(0.001) # Very tiny delay to reduce CPU load.
                #if cv2.waitKey(1) & 0xFF == ord('q'): #Optional: Break Loop with press 'q'
                #    is_streaming = False                #Optional: Break Loop with press 'q'

    except urllib.error.URLError as e:
        print(f"Failed to connect to IP camera: {e}")

    except pyvirtualcam.VirtualCameraException as e:
        print(f"Failed to start virtual camera: {e}")
    finally:
        # Cleanup
        if stream:
            stream.close()
        print("Streaming stopped.")
        #cv2.destroyAllWindows() # Optional remove cv2 windows.

if __name__ == '__main__':
    ip_address = "192.168.0.105"  # Replace with your IP camera's address
    stream_ip_camera_to_virtualcam(ip_address)
