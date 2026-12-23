
# PROJECT ROOT
# Mecanum Navigation Controller
# Version 1.0 - Incremental Navigation Simulation

import math

from Navigation.mecanum_drive import MecanumDrive


class MecanumNavigator:

    def __init__(self):

        self.drive = MecanumDrive()

        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0

        self.max_speed = 0.30
        self.speed_gain = 1.0
        self.tolerance = 0.05
        self.time_step = 0.1

        # Temporary simulation coordinates

        self.plant_locations = {
            1: (2.0, 3.0),
            2: (5.0, 2.0),
            3: (4.0, 6.0)
        }

    def calculate_distance(self, target_x, target_y):

        dx = target_x - self.x
        dy = target_y - self.y

        return math.hypot(dx, dy)

    def navigate_to_plant(self, plant_id):

        print("\nROOT MECANUM NAVIGATION")
        print("-----------------------")

        if plant_id not in self.plant_locations:
            print("ERROR: Plant not registered.")
            return False

        target_x, target_y = self.plant_locations[plant_id]

        print(f"Destination: Plant {plant_id}")

        print(f"Starting position: ({self.x:.2f}, {self.y:.2f})")

        print(f"Target position: ({target_x:.2f}, {target_y:.2f})")

        steps = 0

        while True:

            dx = target_x - self.x
            dy = target_y - self.y

            distance = math.hypot(dx, dy)

            if distance <= self.tolerance:
                break

            # Calculate desired velocity in world coordinates

            world_vx = self.speed_gain * dx
            world_vy = self.speed_gain * dy

            # Limit total translational speed

            speed = math.hypot(world_vx, world_vy)

            if speed > self.max_speed:

                scale = self.max_speed / speed

                world_vx *= scale
                world_vy *= scale

            # Convert world velocity to robot coordinates

            cos_h = math.cos(self.heading)
            sin_h = math.sin(self.heading)

            body_vx = world_vx * cos_h + world_vy * sin_h
            body_vy = -world_vx * sin_h + world_vy * cos_h

            # Keep current heading in this first simulation

            omega = 0.0

            # Calculate four wheel commands

            wheel_speeds = self.drive.calculate_wheel_speeds(
                body_vx,
                body_vy,
                omega
            )

            # Simulate robot movement

            self.x += (
                world_vx * self.time_step
            )

            self.y += (
                world_vy * self.time_step
            )

            steps += 1

            if steps > 10000:
                print("ERROR: Navigation timeout.")
                return False

        print("\nNavigation completed.")

        print(f"Simulation steps: {steps}")

        print(f"Final position: ({self.x:.3f}, {self.y:.3f})")

        print(
            "Remaining distance:",
            f"{self.calculate_distance(target_x, target_y):.3f} m"
        )

        print("\nFinal wheel commands:")

        for wheel, speed in wheel_speeds.items():
            print(f"{wheel}: {speed:.2f} rad/s")

        return True


if __name__ == "__main__":

    navigator = MecanumNavigator()

    navigator.navigate_to_plant(3)
