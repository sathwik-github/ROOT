
import cv2
import numpy as np


class PlantDetector:

    def detect_green(self, image_path):

        # Load image
        image = cv2.imread(image_path)

        if image is None:
            print("ERROR: Could not load image.")
            return None

        # Convert image to HSV
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        # Green colour range
        lower_green = np.array([20, 20, 5])
        upper_green = np.array([100, 255, 255])

        # Create green mask
        mask = cv2.inRange(
            hsv,
            lower_green,
            upper_green
        )

        # Calculate green coverage
        total_pixels = image.shape[0] * image.shape[1]
        green_pixels = cv2.countNonZero(mask)

        green_percentage = (
            green_pixels / total_pixels
        ) * 100

        # Detect contours
        contours, hierarchy = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        # Filter out tiny contours
        MIN_CONTOUR_AREA = 20

        filtered_contours = [
            contour for contour in contours
            if cv2.contourArea(contour) >= MIN_CONTOUR_AREA
        ]

        detected_regions = len(filtered_contours)

        # Store results
        results = {
            "total_pixels": total_pixels,
            "green_pixels": green_pixels,
            "green_coverage": round(green_percentage, 2),
            "detected_regions": detected_regions
        }

        # Print results
        print("\nROOT VISION RESULTS")
        print("-------------------")

        for key, value in results.items():
            print(f"{key}: {value}")

        # Draw detected contours
        contour_image = image.copy()

        cv2.drawContours(
            contour_image,
            filtered_contours,
            -1,
            (0, 0, 255),
            2
        )

        # Display results
        cv2.imshow("Original Image", image)
        cv2.imshow("Green Detection", mask)
        cv2.imshow("Detected Regions", contour_image)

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
