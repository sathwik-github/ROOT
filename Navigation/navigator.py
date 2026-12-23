
# ROOT Navigation Controller
# Version 2.0 - Coordinate-Based Simulation

import math


class Navigator:

    def __init__(self):

        # Initial robot position
        self.x = 0.0
        self.y = 0.0

        # Initial heading in degrees
        self.heading = 0.0

        # Temporary plant coordinates for simulation
        # These will later come from the ROOT database

        self.plant_locations = {
            1: (2.0, 3.0),
            2: (5.0, 2.0),
            3: (4.0, 6.0)
        }

    def calculate_distance(self, target_x, target_y):

        distance = math.sqrt(
            (target_x - self.x) ** 2 +
            (target_y - self.y) ** 2
        )

        return distance

    def calculate_bearing(self, target_x, target_y):

        dx = target_x - self.x
        dy = target_y - self.y

        bearing = math.degrees(
            math.atan2(dy, dx)
        )

        return bearing % 360

    def navigate_to_plant(self, plant_id):

        print("\nROOT NAVIGATION")
        print("--------------------")

        if plant_id not in self.plant_locations:
            print("ERROR: Plant location not registered.")
            return False

        target_x, target_y = self.plant_locations[plant_id]

        distance = self.calculate_distance(
            target_x, target_y
        )

        bearing = self.calculate_bearing(
            target_x, target_y
        )

        print(f"Destination: Plant {plant_id}")

        print(
            f"Current position: "
            f"({self.x:.2f}, {self.y:.2f})"
        )

        print(
            f"Target position: "
            f"({target_x:.2f}, {target_y:.2f})"
        )

        print(f"Distance: {distance:.2f} metres")
        print(f"Required heading: {bearing:.2f} degrees")

        print("\nCalculating route...")
        print("Route calculated.")

        # Simulation only:
        # Assume ROOT reaches the destination perfectly.

        self.heading = bearing
        self.x = target_x
        self.y = target_y

        print("Simulated movement completed.")

        print(
            f"New position: "
            f"({self.x:.2f}, {self.y:.2f})"
        )

        print("Destination reached.")

        return True


if __name__ == "__main__":

    navigator = Navigator()

    navigator.navigate_to_plant(3)
