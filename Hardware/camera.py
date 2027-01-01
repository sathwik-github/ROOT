
import cv2

from Hardware.interfaces import CameraInterface, HardwareStatus


class CameraController(CameraInterface):
    def __init__(self, camera_index=0, simulation=False):
        self.camera_index = camera_index
        self.simulation = simulation
        self.camera = None

    def start_camera(self):
        if self.simulation:
            return HardwareStatus(True, False, True, "Stored-image simulation mode")
        self.camera = cv2.VideoCapture(self.camera_index)
        if not self.camera.isOpened():
            self.camera.release()
            self.camera = None
            return HardwareStatus(False, False, False, "Camera unavailable")
        return HardwareStatus(False, True, True, "Camera opened")

    def capture(self):
        if self.simulation:
            raise RuntimeError("Simulation mode has no live camera frame")
        if self.camera is None or not self.camera.isOpened():
            raise RuntimeError("Camera is not initialized")
        success, frame = self.camera.read()
        if not success:
            raise RuntimeError("Camera frame read failed")
        return frame

    def capture_image(self):
        return self.capture()

    def stop_camera(self):
        if self.camera is not None:
            self.camera.release()
            self.camera = None
