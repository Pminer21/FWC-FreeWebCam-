import cv2
import pyvirtualcam
from PyQt5 import QtWidgets, QtCore, QtGui
import sys
import urllib.request
import numpy as np

class CameraApp(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("IP Camera Viewer")
        self.ip_address = "192.168.0.105"
        self.is_streaming = False
        self.stream = None
        self.webcam = None

        # UI элементы
        self.ip_label = QtWidgets.QLabel("IP Address:")
        self.ip_input = QtWidgets.QLineEdit()
        self.connect_button = QtWidgets.QPushButton("Connect")
        self.disconnect_button = QtWidgets.QPushButton("Disconnect")
        self.image_label = QtWidgets.QLabel()

        # Разметка
        central_widget = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(central_widget)
        ip_layout = QtWidgets.QHBoxLayout()
        ip_layout.addWidget(self.ip_label)
        ip_layout.addWidget(self.ip_input)
        layout.addLayout(ip_layout)
        button_layout = QtWidgets.QHBoxLayout()
        button_layout.addWidget(self.connect_button)
        button_layout.addWidget(self.disconnect_button)
        layout.addLayout(button_layout)
        layout.addWidget(self.image_label)
        self.setCentralWidget(central_widget)

        # Подключения
        self.connect_button.clicked.connect(self.connect_camera)
        self.disconnect_button.clicked.connect(self.disconnect_camera)

    def connect_camera(self):
        self.ip_address = self.ip_input.text()
        self.stream = urllib.request.urlopen(f'http://{self.ip_address}:8080/video')
        self.is_streaming = True
        self.start_streaming()

    def disconnect_camera(self):
        self.is_streaming = False
        if self.webcam:
            self.webcam.close()
        self.stream = None
        self.image_label.clear()

    def start_streaming(self):
        if self.webcam is None:
            self.webcam = pyvirtualcam.Camera(width=640, height=480, fps=20)
        while self.is_streaming:
            try:
                bytes = b''

                for byte in self.stream.read(6440):
                    bytes += bytes([byte])
                    a = bytes.find(b'\xff\xd8')
                    b = bytes.find(b'\xff\xd9')
                    if a != -1 and b != -1:
                        jpg = bytes[a:b+2]
                        bytes = bytes[b+2:]
                        img = cv2.imdecode(np.frombuffer(jpg, dtype=np.uint8), cv2.IMREAD_COLOR)
                        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                        self.webcam.send(img)
                        self.webcam.sleep_until_next_frame()
                        qt_img = QtGui.QImage(img.data, img.shape[1], img.shape[0], QtGui.QImage.Format_RGB888)
                        pixmap = QtGui.QPixmap.fromImage(qt_img)
                        self.image_label.setPixmap(pixmap)
                        QtWidgets.QApplication.processEvents()
            except Exception as e:
                print(e)
                break
        self.disconnect_camera()

if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    camera_app = CameraApp()
    camera_app.show()
    sys.exit(app.exec_())

