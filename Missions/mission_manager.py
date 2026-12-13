
# ROOT Mission Manager
# Version 2.0

from Navigation.navigator import Navigator


class MissionManager:

    def __init__(self):
        self.current_mission = None
        self.mission_counter = 0
        self.navigator = Navigator()

    def start_inspection(self, plant_id):

        if not isinstance(plant_id, int) or plant_id <= 0:
            print("ERROR: Invalid plant ID.")
            return False

        if self.current_mission is not None:
            print("ERROR: Another mission is running.")
            return False

        self.mission_counter += 1

        self.current_mission = {
            "mission_id": self.mission_counter,
            "plant_id": plant_id,
            "status": "STARTED"
        }

        print("\nROOT MISSION STARTED")
        print(f"Mission ID: {self.mission_counter}")
        print(f"Target: Plant {plant_id}")

        self.current_mission["status"] = "NAVIGATING"

        success = self.navigator.navigate_to_plant(plant_id)

        if success:
            self.current_mission["status"] = "ARRIVED"
            print("\nROOT ARRIVED AT PLANT.")
            return True

        self.current_mission["status"] = "FAILED"
        print("Navigation failed.")
        return False

    def complete_inspection(self):

        if self.current_mission is None:
            print("ERROR: No active mission.")
            return False

        if self.current_mission["status"] != "ARRIVED":
            print("ERROR: Plant has not been reached.")
            return False

        self.current_mission["status"] = "COMPLETED"

        print("\nMISSION COMPLETED")
        print(f"Plant: {self.current_mission['plant_id']}")

        self.current_mission = None
        return True


if __name__ == "__main__":

    manager = MissionManager()

    manager.start_inspection(3)
    manager.complete_inspection()
