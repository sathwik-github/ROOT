
import cv2
import numpy as np


class PlantDetector:

    def detect_green(self, image_path):

        image = cv2.imread(image_path)

        if image is None:
            print("ERROR: Could not load image.")
            return None

        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        # Keep the HSV thresholds that currently work
        lower_green = np.array([20, 20, 5])
        upper_green = np.array([100, 255, 255])

        mask = cv2.inRange(hsv, lower_green, upper_green)

        total_pixels = image.shape[0] * image.shape[1]
        green_pixels = cv2.countNonZero(mask)

        green_percentage = (
            green_pixels / total_pixels
        ) * 100

        results = {
            "total_pixels": total_pixels,
            "green_pixels": green_pixels,
            "green_coverage": round(green_percentage, 2)
        }

        print("\nROOT VISION RESULTS")
        print("-------------------")
        print(results)

        cv2.imshow("Original Image", image)
        cv2.imshow("Green Detection", mask)

        cv2.waitKey(0)
        cv2.destroyAllWindows()

        return results


if __name__ == "__main__":

    detector = PlantDetector()

    measurements = detector.detect_green(
        "root_camera_test.jpg"
    )

    if measurements is not None:
        print("\nVision data successfully returned.")
