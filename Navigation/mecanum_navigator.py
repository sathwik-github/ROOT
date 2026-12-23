
# PROJECT ROOT
# Mecanum Navigation Controller
# Version 2.0 - Wheel-Command-Driven Simulation

import math

from Navigation.mecanum_drive import MecanumDrive


class MecanumNavigator:

    def __init__(self):

        self.drive = MecanumDrive()

        # Initial robot position
        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0

        # Navigation parameters
        self.max_speed = 0.30
        self.speed_gain = 1.0
        self.tolerance = 0.05
        self.time_step = 0.1

        # Temporary plant coordinates
        # These will eventually come from the ROOT database.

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

        print(
            f"Starting position: "
            f"({self.x:.2f}, {self.y:.2f})"
        )

        print(
            f"Target position: "
            f"({target_x:.2f}, {target_y:.2f})"
        )

        steps = 0
        wheel_speeds = None

        while True:

            # Calculate remaining distance

            dx = target_x - self.x
            dy = target_y - self.y

            distance = math.hypot(dx, dy)

            if distance <= self.tolerance:
                break

            # Calculate desired world-frame velocity

            world_vx = self.speed_gain * dx
            world_vy = self.speed_gain * dy

            # Limit translational speed

            speed = math.hypot(world_vx, world_vy)

            if speed > self.max_speed:

                scale = self.max_speed / speed

                world_vx *= scale
                world_vy *= scale

            # Convert world-frame velocity
            # into robot-frame velocity

            cos_h = math.cos(self.heading)
            sin_h = math.sin(self.heading)

            body_vx = (
                world_vx * cos_h +
                world_vy * sin_h
            )

            body_vy = (
                -world_vx * sin_h +
                world_vy * cos_h
            )

            # Maintain current heading for now

            omega = 0.0

            # Calculate four wheel angular velocities

            wheel_speeds = self.drive.calculate_wheel_speeds(
                body_vx,
                body_vy,
                omega
            )

            # Convert wheel angular velocities
            # into linear wheel velocities

            radius = self.drive.wheel_diameter / 2

            fl = wheel_speeds["front_left"] * radius
            fr = wheel_speeds["front_right"] * radius
            rl = wheel_speeds["rear_left"] * radius
            rr = wheel_speeds["rear_right"] * radius

            # Reconstruct body-frame velocity
            # from the four wheel velocities

            actual_body_vx = (
                fl + fr + rl + rr
            ) / 4

            actual_body_vy = (
                -fl + fr + rl - rr
            ) / 4

            actual_omega = (
                -fl + fr - rl + rr
            ) / (4 * self.drive.rotation_factor)

            # Convert body-frame velocity
            # into world-frame velocity

            cos_h = math.cos(self.heading)
            sin_h = math.sin(self.heading)

            actual_world_vx = (
                actual_body_vx * cos_h -
                actual_body_vy * sin_h
            )

            actual_world_vy = (
                actual_body_vx * sin_h +
                actual_body_vy * cos_h
            )

            # Update robot position

            self.x += actual_world_vx * self.time_step

            self.y += actual_world_vy * self.time_step

            self.heading += actual_omega * self.time_step

            # Keep heading between 0 and 2*pi

            self.heading %= (2 * math.pi)

            steps += 1

            # Prevent endless simulation

            if steps > 10000:

                print("ERROR: Navigation timeout.")
                return False

        # Navigation completed

        print("\nNavigation completed.")

        print(f"Simulation steps: {steps}")

        print(
            f"Final position: "
            f"({self.x:.3f}, {self.y:.3f})"
        )

        remaining_distance = self.calculate_distance(
            target_x,
            target_y
        )

        print(
            f"Remaining distance: "
            f"{remaining_distance:.3f} m"
        )

        print(
            f"Final heading: "
            f"{math.degrees(self.heading):.2f} degrees"
        )

        if wheel_speeds is not None:

            print("\nFinal wheel commands:")

            for wheel, speed in wheel_speeds.items():

                print(
                    f"{wheel}: {speed:.2f} rad/s"
                )

        return True


if __name__ == "__main__":

    navigator = MecanumNavigator()

    navigator.navigate_to_plant(3)
