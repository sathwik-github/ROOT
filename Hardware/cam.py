
# ROOT Camera Controller
# Version 1.0

import cv2


class CameraController:

    def __init__(self, camera_index=0):
        self.camera_index = camera_index
        self.camera = None

    def start_camera(self):

        self.camera = cv2.VideoCapture(self.camera_index)

        if not self.camera.isOpened():
            print("ERROR: Camera could not be opened.")
            return False

        print("ROOT camera initialized.")
        return True

    def capture_image(self):

        if self.camera is None or not self.camera.isOpened():
            print("ERROR: Camera is not initialized.")
            return False

        success, frame = self.camera.read()

        if not success:
            print("ERROR: Image capture failed.")
            return False

        cv2.imshow("ROOT - Camera Feed", frame)
        cv2.imwrite("root_camera_test.jpg", frame)

        print("Image captured successfully.")
        print("Saved as root_camera_test.jpg")

        cv2.waitKey(0)
        return True

    def stop_camera(self):

        if self.camera is not None:
            self.camera.release()

        cv2.destroyAllWindows()
        print("Camera stopped.")


if __name__ == "__main__":

    camera = CameraController()

    if camera.start_camera():
        camera.capture_image()

    camera.stop_camera()
