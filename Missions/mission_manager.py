
# ROOT Mission Manager
# Mission state management uses MecanumNavigator for simulation.

from Navigation.mecanum_navigator import MecanumNavigator
from Database.database import ROOTDatabase


class MissionManager:
    STARTED = "STARTED"
    NAVIGATING = "NAVIGATING"
    ARRIVED = "ARRIVED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    TIMEOUT = "TIMEOUT"

    def __init__(self, navigator=None, database=None, database_path=None):
        self.current_mission = None
        self.mission_counter = 0
        self.navigator = navigator or MecanumNavigator()
        self.database = database
        self.database_path = database_path
        self.completed_missions = []

    def start_inspection(self, plant_id):
        if isinstance(plant_id, bool) or not isinstance(plant_id, int) or plant_id <= 0:
            print("ERROR: Invalid plant ID.")
            return False

        if self.current_mission is not None and self.current_mission["status"] not in (
            self.COMPLETED,
            self.FAILED,
            self.TIMEOUT,
        ):
            print("ERROR: Another mission is running.")
            return False

        if self.database is not None:
            database = self.database
            should_close = False
        else:
            database = ROOTDatabase(self.database_path)
            should_close = True
        try:
            if database.get_plant(plant_id) is None:
                print("ERROR: Plant is not registered in the ROOT database.")
                self.mission_counter += 1
                self.current_mission = {
                    "mission_id": self.mission_counter,
                    "plant_id": plant_id,
                    "status": self.FAILED,
                    "navigation_status": "FAILED",
                    "navigation_error": "PLANT_NOT_REGISTERED",
                }
                return False
        finally:
            if should_close:
                database.close()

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
            self.current_mission["navigation_status"] = "COMPLETED"
            self.current_mission["navigation_error"] = None
            print("\nROOT ARRIVED AT PLANT.")
            return True

        error = getattr(self.navigator, "last_navigation_error", None)
        self.current_mission["status"] = (
            self.TIMEOUT if error == "TIMEOUT" else self.FAILED
        )
        self.current_mission["navigation_status"] = "FAILED"
        self.current_mission["navigation_error"] = error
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

        self.completed_missions.append(dict(self.current_mission))
        return True

    def get_status(self):
        return dict(self.current_mission) if self.current_mission is not None else None

    def get_history(self):
        return [dict(mission) for mission in self.completed_missions]


if __name__ == "__main__":

    manager = MissionManager()

    manager.start_inspection(3)
    manager.complete_inspection()
