
# ROOT Differential Drive Controller
# Version 2.0 - Four-Wheel Kinematic Simulation

import math


class DifferentialDrive:

    def __init__(
        self,
        wheel_diameter=0.065,
        wheel_base=0.20,
        encoder_counts=4680
    ):

        self.wheel_diameter = wheel_diameter
        self.wheel_base = wheel_base
        self.encoder_counts = encoder_counts

        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0

    def encoder_to_distance(self, counts):

        circumference = math.pi * self.wheel_diameter

        revolutions = counts / self.encoder_counts

        return revolutions * circumference

    def update_position(
        self,
        front_left_counts,
        front_right_counts,
        rear_left_counts,
        rear_right_counts
    ):

        # Convert all four encoder readings into distances

        fl = self.encoder_to_distance(front_left_counts)
        fr = self.encoder_to_distance(front_right_counts)
        rl = self.encoder_to_distance(rear_left_counts)
        rr = self.encoder_to_distance(rear_right_counts)

        # Calculate average movement on each side

        left_distance = (fl + rl) / 2
        right_distance = (fr + rr) / 2

        # Calculate total movement and rotation

        distance = (left_distance + right_distance) / 2

        rotation = (
            right_distance - left_distance
        ) / self.wheel_base

        # Update position

        if abs(rotation) < 1e-9:

            self.x += distance * math.cos(self.heading)
            self.y += distance * math.sin(self.heading)

        else:

            radius = distance / rotation

            self.x += radius * (
                math.sin(self.heading + rotation)
                - math.sin(self.heading)
            )

            self.y -= radius * (
                math.cos(self.heading + rotation)
                - math.cos(self.heading)
            )

        self.heading += rotation
        self.heading %= (2 * math.pi)

        return {
            "x": round(self.x, 3),
            "y": round(self.y, 3),
            "heading": round(
                math.degrees(self.heading), 2
            )
        }


if __name__ == "__main__":

    robot = DifferentialDrive()

    print("\nROOT FOUR-WHEEL DRIVE TEST")
    print("--------------------------")

    result = robot.update_position(
        front_left_counts=4680,
        front_right_counts=4680,
        rear_left_counts=4680,
        rear_right_counts=4680
    )

    print("Movement: All four wheels forward")
    print("Position:", result)
