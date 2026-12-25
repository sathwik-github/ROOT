import cv2
import numpy as np

# Standard 8x8 chessboard:
# 7x7 internal corner intersections
CHECKERBOARD = (7, 7)

# Estimated square size in metres
SQUARE_SIZE = 0.041875

CAMERA_ID = 0
REQUIRED_IMAGES = 20

# Prepare real-world chessboard coordinates
object_template = np.zeros(
    (CHECKERBOARD[0] * CHECKERBOARD[1], 3),
    np.float32
)

object_template[:, :2] = np.mgrid[
    0:CHECKERBOARD[0],
    0:CHECKERBOARD[1]
].T.reshape(-1, 2)

object_template *= SQUARE_SIZE

object_points = []
image_points = []

camera = cv2.VideoCapture(CAMERA_ID)

if not camera.isOpened():
    print("ERROR: Could not open ROOT camera.")
    raise SystemExit

print("ROOT CAMERA CALIBRATION - PHASE 2")
print("----------------------------------")
print("SPACE = Capture chessboard image")
print("Q = Finish and calibrate")
print(f"Target images: {REQUIRED_IMAGES}")

image_size = None

while True:

    success, frame = camera.read()

    if not success:
        print("ERROR: Camera frame unavailable.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    image_size = gray.shape[::-1]

    found, corners = cv2.findChessboardCornersSB(
        gray,
        CHECKERBOARD
    )

    display = frame.copy()

    if found:
        cv2.drawChessboardCorners(
            display,
            CHECKERBOARD,
            corners,
            found
        )

        cv2.putText(
            display,
            "CHESSBOARD DETECTED - PRESS SPACE",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )
    else:
        cv2.putText(
            display,
            "Show the complete chessboard",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 0, 255),
            2
        )

    cv2.putText(
        display,
        f"Captured: {len(object_points)}/{REQUIRED_IMAGES}",
        (10, 60),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 0),
        2
    )

    cv2.imshow("ROOT Camera Calibration", display)

    key = cv2.waitKey(1) & 0xFF

    if key == ord(" ") and found:

        object_points.append(object_template.copy())
        image_points.append(corners.copy())

        print(
            f"Captured image {len(object_points)}"
            f"/{REQUIRED_IMAGES}"
        )

    elif key == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()

if len(object_points) < 10:
    print("ERROR: At least 10 valid images are required.")
    raise SystemExit

print("\nCalculating camera calibration...")

success, camera_matrix, distortion, rvecs, tvecs = (
    cv2.calibrateCamera(
        object_points,
        image_points,
        image_size,
        None,
        None
    )
)

if not success:
    print("ERROR: Calibration failed.")
    raise SystemExit

np.savez(
    "root_camera_calibration.npz",
    camera_matrix=camera_matrix,
    distortion=distortion,
    image_size=image_size
)

print("\nROOT CAMERA CALIBRATION RESULTS")
print("--------------------------------")
print("Camera matrix:")
print(camera_matrix)

print("\nDistortion coefficients:")
print(distortion)

print("\nReprojection error:")
print(cv2.calibrateCamera(
    object_points,
    image_points,
    image_size,
    None,
    None
)[0])

print("\nCalibration saved:")
print("root_camera_calibration.npz")
