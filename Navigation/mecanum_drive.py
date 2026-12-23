
# PROJECT ROOT
# Mecanum Drive Controller
# Version 1.0 - Kinematics and Odometry Simulation

import math


class MecanumDrive:

    def __init__(
        self,
        wheel_diameter=0.065,
        half_length=0.075,
        half_width=0.085,
        encoder_counts=4680
    ):

        # PROVISIONAL VALUES:
        # Replace these after chassis dimensions are finalized.

        self.wheel_diameter = wheel_diameter
        self.half_length = half_length
        self.half_width = half_width
        self.encoder_counts = encoder_counts

        self.rotation_factor = half_length + half_width

        # Robot position in world coordinates
        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0

    def encoder_to_distance(self, counts):

        circumference = math.pi * self.wheel_diameter

        revolutions = counts / self.encoder_counts

        return revolutions * circumference

    def calculate_wheel_speeds(self, vx, vy, omega):

        """
        Convert robot velocity into four wheel angular velocities.

        vx: forward velocity (m/s)
        vy: leftward velocity (m/s)
        omega: counterclockwise angular velocity (rad/s)

        Returns wheel angular velocities in rad/s.
        """

        k = self.rotation_factor

        fl = vx - vy - k * omega
        fr = vx + vy + k * omega
        rl = vx + vy - k * omega
        rr = vx - vy + k * omega

        radius = self.wheel_diameter / 2

        wheel_speeds = {
            "front_left": fl / radius,
            "front_right": fr / radius,
            "rear_left": rl / radius,
            "rear_right": rr / radius
        }

        return wheel_speeds

    def update_position(
        self,
        front_left_counts,
        front_right_counts,
        rear_left_counts,
        rear_right_counts
    ):

        # Convert encoder counts to wheel travel distances

        fl = self.encoder_to_distance(front_left_counts)
        fr = self.encoder_to_distance(front_right_counts)
        rl = self.encoder_to_distance(rear_left_counts)
        rr = self.encoder_to_distance(rear_right_counts)

        # Calculate robot movement in its local coordinate system

        dx_body = (fl + fr + rl + rr) / 4

        dy_body = (-fl + fr + rl - rr) / 4

        dtheta = (
            -fl + fr - rl + rr
        ) / (4 * self.rotation_factor)

        # Integrate movement using the midpoint heading

        mid_heading = self.heading + dtheta / 2

        self.x += (
            dx_body * math.cos(mid_heading)
            - dy_body * math.sin(mid_heading)
        )

        self.y += (
            dx_body * math.sin(mid_heading)
            + dy_body * math.cos(mid_heading)
        )

        self.heading += dtheta

        self.heading %= (2 * math.pi)

        return {
            "x": round(self.x, 3),
            "y": round(self.y, 3),
            "heading": round(
                math.degrees(self.heading), 2
            )
        }



if __name__ == "__main__":

    robot = MecanumDrive()

    print("\nROOT MECANUM KINEMATICS VALIDATION")
    print("----------------------------------")

    test_movements = [
        ("Forward", 0.5, 0.0, 0.0),
        ("Left strafe", 0.0, 0.3, 0.0),
        ("Diagonal", 0.4, 0.3, 0.0),
        ("Forward + rotation", 0.4, 0.0, 0.5),
        ("Combined movement", 0.4, 0.2, 0.5)
    ]

    radius = robot.wheel_diameter / 2
    k = robot.rotation_factor

    for name, vx, vy, omega in test_movements:

        wheels = robot.calculate_wheel_speeds(
            vx, vy, omega
        )

        # Convert angular wheel speeds back to linear speeds

        fl = wheels["front_left"] * radius
        fr = wheels["front_right"] * radius
        rl = wheels["rear_left"] * radius
        rr = wheels["rear_right"] * radius

        # Reconstruct robot velocities

        calculated_vx = (fl + fr + rl + rr) / 4

        calculated_vy = (-fl + fr + rl - rr) / 4

        calculated_omega = (
            -fl + fr - rl + rr
        ) / (4 * k)

        print(f"\nMovement: {name}")

        print("Wheel speeds:", {
            key: round(value, 2)
            for key, value in wheels.items()
        })

        print(
            "Recovered velocity:",
            round(calculated_vx, 3),
            round(calculated_vy, 3),
            round(calculated_omega, 3)
        )

        assert math.isclose(
            vx, calculated_vx, abs_tol=1e-9
        )

        assert math.isclose(
            vy, calculated_vy, abs_tol=1e-9
        )

        assert math.isclose(
            omega, calculated_omega, abs_tol=1e-9
        )

    print("\nALL KINEMATICS TESTS PASSED")
