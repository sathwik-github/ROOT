# PROJECT ROOT
# Mecanum Drive Controller
# Version 2.0 - Kinematics and Encoder Odometry

import math

from config import MechanicalConfig, MECANUM_CONFIG


class MecanumDrive:
    """Mecanum wheel kinematics and encoder-based odometry.

    Coordinate convention:
      +x = forward
      +y = left
      +heading = counterclockwise

    Wheel order/sign convention must be checked against the physical
    roller orientation and motor wiring before hardware operation.
    """

    def __init__(
        self,
        wheel_diameter=0.080,
        half_length=0.075,
        half_width=0.085,
        encoder_counts=4680,
        mechanical_config=None,
        gear_ratio=None,
    ):
        if mechanical_config is not None:
            if not isinstance(mechanical_config, MechanicalConfig):
                raise TypeError("mechanical_config must be a MechanicalConfig")
            wheel_diameter = mechanical_config.wheel_diameter_m
            half_length = mechanical_config.half_wheelbase_m
            half_width = mechanical_config.half_track_width_m
            encoder_counts = mechanical_config.encoder_resolution
            gear_ratio = mechanical_config.gear_ratio

        if wheel_diameter <= 0:
            raise ValueError("wheel_diameter must be positive")
        if half_length <= 0 or half_width <= 0:
            raise ValueError("half_length and half_width must be positive")
        if encoder_counts <= 0:
            raise ValueError("encoder_counts must be positive")
        if gear_ratio is not None and gear_ratio <= 0:
            raise ValueError("gear_ratio must be positive")

        self.wheel_diameter = float(wheel_diameter)
        self.half_length = float(half_length)
        self.half_width = float(half_width)
        self.encoder_counts = int(encoder_counts)
        self.gear_ratio = float(gear_ratio or 1.0)
        self.rotation_factor = self.half_length + self.half_width

        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0

    @property
    def wheel_radius(self):
        return self.wheel_diameter / 2.0

    def reset_pose(self, x=0.0, y=0.0, heading=0.0):
        self.x = float(x)
        self.y = float(y)
        self.heading = float(heading)

    @staticmethod
    def wrap_angle(angle):
        """Return angle in radians in [-pi, pi)."""
        return (angle + math.pi) % (2.0 * math.pi) - math.pi

    def encoder_to_distance(self, counts):
        revolutions = counts / self.encoder_counts
        return revolutions * math.pi * self.wheel_diameter

    def calculate_wheel_speeds(self, vx, vy, omega, max_wheel_speed=None):
        """Convert body-frame velocity to wheel angular velocity (rad/s)."""
        k = self.rotation_factor
        linear = {
            "front_left":  vx - vy - k * omega,
            "front_right": vx + vy + k * omega,
            "rear_left":   vx + vy - k * omega,
            "rear_right":  vx - vy + k * omega,
        }
        speeds = {
            name: value / self.wheel_radius
            for name, value in linear.items()
        }

        # Preserve the requested motion direction if a wheel exceeds its limit.
        if max_wheel_speed is not None:
            if max_wheel_speed <= 0:
                raise ValueError("max_wheel_speed must be positive")
            peak = max(abs(value) for value in speeds.values())
            if peak > max_wheel_speed:
                scale = max_wheel_speed / peak
                speeds = {name: value * scale for name, value in speeds.items()}
        return speeds

    def wheel_speeds_to_body_velocity(self, wheel_speeds):
        """Forward kinematics from wheel angular speeds to body velocity."""
        fl = wheel_speeds["front_left"] * self.wheel_radius
        fr = wheel_speeds["front_right"] * self.wheel_radius
        rl = wheel_speeds["rear_left"] * self.wheel_radius
        rr = wheel_speeds["rear_right"] * self.wheel_radius

        vx = (fl + fr + rl + rr) / 4.0
        vy = (-fl + fr + rl - rr) / 4.0
        omega = (-fl + fr - rl + rr) / (4.0 * self.rotation_factor)
        return vx, vy, omega

    def update_position(
        self,
        front_left_counts,
        front_right_counts,
        rear_left_counts,
        rear_right_counts,
    ):
        """Update pose from signed encoder-count changes since last update."""
        fl = self.encoder_to_distance(front_left_counts)
        fr = self.encoder_to_distance(front_right_counts)
        rl = self.encoder_to_distance(rear_left_counts)
        rr = self.encoder_to_distance(rear_right_counts)

        dx_body = (fl + fr + rl + rr) / 4.0
        dy_body = (-fl + fr + rl - rr) / 4.0
        dtheta = (-fl + fr - rl + rr) / (4.0 * self.rotation_factor)

        mid_heading = self.heading + dtheta / 2.0
        self.x += dx_body * math.cos(mid_heading) - dy_body * math.sin(mid_heading)
        self.y += dx_body * math.sin(mid_heading) + dy_body * math.cos(mid_heading)
        self.heading = self.wrap_angle(self.heading + dtheta)

        return {"x": self.x, "y": self.y, "heading": self.heading}


if __name__ == "__main__":
    robot = MecanumDrive()
    tests = [
        ("Forward", 0.5, 0.0, 0.0),
        ("Left strafe", 0.0, 0.3, 0.0),
        ("Diagonal", 0.4, 0.3, 0.0),
        ("Forward + rotation", 0.4, 0.0, 0.5),
        ("Combined movement", 0.4, 0.2, 0.5),
    ]

    print("\nROOT MECANUM KINEMATICS VALIDATION")
    print("----------------------------------")
    for name, vx, vy, omega in tests:
        wheel_speeds = robot.calculate_wheel_speeds(vx, vy, omega)
        recovered = robot.wheel_speeds_to_body_velocity(wheel_speeds)
        print(f"\n{name}")
        print("Wheel speeds:", {k: round(v, 3) for k, v in wheel_speeds.items()})
        print("Recovered vx, vy, omega:", tuple(round(v, 4) for v in recovered))
        assert all(math.isclose(a, b, abs_tol=1e-9)
                   for a, b in zip((vx, vy, omega), recovered))

    print("\nALL KINEMATICS TESTS PASSED")
