
from pathlib import Path

import cv2
import numpy as np


def undistort_frame(frame, camera_matrix, distortion):
    """Apply the preserved calibration to one frame."""
    height, width = frame.shape[:2]
    new_matrix, _ = cv2.getOptimalNewCameraMatrix(
        camera_matrix,
        distortion,
        (width, height),
        alpha=0,
        newImgSize=(width, height),
    )
    return cv2.undistort(frame, camera_matrix, distortion, None, new_matrix)


def main():
    calibration_path = Path(__file__).resolve().parent.parent / "root_camera_calibration.npz"
    if not calibration_path.exists():
        print("ERROR: Camera calibration file is missing.")
        return 2

    with np.load(calibration_path) as data:
        required = {"camera_matrix", "distortion"}
        if not required.issubset(data.files):
            print("ERROR: Camera calibration file is invalid.")
            return 2
        camera_matrix = data["camera_matrix"]
        distortion = data["distortion"]

    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        print("Could not open camera.")
        return 2

    try:
        print("ROOT CAMERA CALIBRATION VALIDATION")
        print("----------------------------------")
        print("Press Q to exit.")
        while True:
            success, frame = camera.read()
            if not success:
                print("ERROR: Camera frame unavailable.")
                return 2
            undistorted = undistort_frame(frame, camera_matrix, distortion)
            cv2.imshow("Original Camera", frame)
            cv2.imshow("Undistorted Camera", undistorted)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                return 0
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    raise SystemExit(main())
