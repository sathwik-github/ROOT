
import cv2
import numpy as np


class PlantDetector:

    def load_image(self, image_path):
        """Load an image file for stored-image or camera-frame analysis."""
        if not image_path:
            raise ValueError("image_path is required")
        image = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
        if image is None:
            raise FileNotFoundError(f"Image could not be loaded: {image_path}")
        return image

    def analyze_image(self, image):
        """Return raw green-region observations; no health diagnosis is inferred."""
        if image is None or getattr(image, "size", 0) == 0:
            raise ValueError("A valid image array is required")
        if len(image.shape) != 3 or image.shape[2] != 3:
            raise ValueError("Image must be a three-channel BGR array")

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
        return results

    def detect_green(self, image_path, display=False):
        """Analyze a stored image. Display is opt-in for interactive use."""
        image = self.load_image(image_path)
        results = self.analyze_image(image)
        print("\nROOT VISION RESULTS")
        print("-------------------")
        for key, value in results.items():
            print(f"{key}: {value}")
        if display:
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            mask = cv2.inRange(hsv, np.array([20, 20, 5]), np.array([100, 255, 255]))
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            filtered_contours = [c for c in contours if cv2.contourArea(c) >= 20]
            contour_image = image.copy()
            cv2.drawContours(contour_image, filtered_contours, -1, (0, 0, 255), 2)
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
