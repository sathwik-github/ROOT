
from numbers import Real

from Database.database import ROOTDatabase
from Vision.plant_detection import PlantDetector


class InspectionAnalyzer:

    def analyze(
        self,
        plant_id,
        vision_data,
        moisture=None,
        temperature=None,
        humidity=None,
        previous_green_coverage=None
    ):

        if type(plant_id) is not int or plant_id <= 0:
            print("ERROR: Invalid plant ID.")
            return None

        if vision_data is None:
            print("ERROR: Vision data unavailable.")
            return None

        if not isinstance(vision_data, dict) or "green_coverage" not in vision_data:
            print("ERROR: Vision data is missing green coverage.")
            return None

        current_coverage = vision_data["green_coverage"]

        if (
            isinstance(current_coverage, bool)
            or not isinstance(current_coverage, Real)
            or not 0 <= current_coverage <= 100
        ):
            print("ERROR: Invalid green coverage.")
            return None

        if previous_green_coverage is not None:
            if (
                isinstance(previous_green_coverage, bool)
                or not isinstance(previous_green_coverage, Real)
                or not 0 <= previous_green_coverage <= 100
            ):
                print("ERROR: Invalid previous green coverage.")
                return None

        observations = []

        if previous_green_coverage is not None:
            difference = previous_green_coverage - current_coverage

            if difference >= 5:
                observations.append(
                    "Possible decrease in green coverage. Review recommended."
                )
            else:
                observations.append(
                    "No major decrease in green coverage detected."
                )
        else:
            observations.append(
                "Baseline inspection recorded. No previous image comparison available."
            )

        report = {
            "plant_id": plant_id,
            "visual_observations": observations,
            "green_coverage": current_coverage,
            "soil_moisture": moisture,
            "temperature": temperature,
            "humidity": humidity
        }

        return report


if __name__ == "__main__":

    database = ROOTDatabase()

    try:
        # Confirm that Plant ID 1 exists
        plant = database.get_plant(1)

        if plant is None:
            print("ERROR: Plant ID 1 is not registered.")
            raise SystemExit

        print("INSPECTING PLANT:", plant)

        # Capture and process camera image
        detector = PlantDetector()

        vision_data = detector.detect_green(
            "root_camera_test.jpg"
        )

        if vision_data is None:
            print("ERROR: Plant detection failed.")
            raise SystemExit

        # Retrieve previous inspection history
        history = database.get_plant_history(1)

        previous_coverage = None

        if history:
            previous_coverage = history[0][3]
        print("\nPREVIOUS INSPECTION")
        print("-------------------")
        print("Previous green coverage:", previous_coverage)

        # Analyze inspection
        analyzer = InspectionAnalyzer()

        report = analyzer.analyze(
            plant_id=1,
            vision_data=vision_data,
            previous_green_coverage=previous_coverage 
        )

        if report is not None:

            print("\nROOT INSPECTION REPORT")
            print("---------------------")

            for key, value in report.items():
                print(key, ":", value)

            # Save inspection to database
            database.save_inspection(report)

            print("\nInspection successfully saved.")

            # Display updated history
            print("\nUPDATED PLANT HISTORY")
            print("--------------------")

            updated_history = database.get_plant_history(1)

            for record in updated_history:
                print(record)

    finally:
        database.close()
