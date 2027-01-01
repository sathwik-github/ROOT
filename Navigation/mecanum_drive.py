# PROJECT ROOT
# Mecanum Drive Controller
# Version 2.0 - Kinematics and Encoder Odometry

import math
from numbers import Real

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
            motor_directions = mechanical_config.motor_directions
            max_acceleration = mechanical_config.max_acceleration_rad_s2
            max_wheel_speed = mechanical_config.max_wheel_speed_rad_s
        else:
            motor_directions = MECANUM_CONFIG.motor_directions
            max_acceleration = 50.0
            max_wheel_speed = 20.0

        if isinstance(wheel_diameter, bool) or not isinstance(wheel_diameter, Real):
            raise ValueError("wheel_diameter must be numeric")
        if not math.isfinite(float(wheel_diameter)) or wheel_diameter <= 0:
            raise ValueError("wheel_diameter must be positive")
        if any(isinstance(value, bool) or not isinstance(value, Real)
               or not math.isfinite(float(value)) or value <= 0
               for value in (half_length, half_width)):
            raise ValueError("half_length and half_width must be positive")
        if isinstance(encoder_counts, bool) or not isinstance(encoder_counts, int) or encoder_counts <= 0:
            raise ValueError("encoder_counts must be a positive integer")
        if gear_ratio is not None:
            if isinstance(gear_ratio, bool) or not isinstance(gear_ratio, Real):
                raise ValueError("gear_ratio must be numeric")
            if not math.isfinite(float(gear_ratio)) or gear_ratio <= 0:
                raise ValueError("gear_ratio must be positive and finite")

        self.wheel_diameter = float(wheel_diameter)
        self.half_length = float(half_length)
        self.half_width = float(half_width)
        self.encoder_counts = int(encoder_counts)
        self.gear_ratio = float(gear_ratio or 1.0)
        if not math.isfinite(self.gear_ratio) or self.gear_ratio <= 0:
            raise ValueError("gear_ratio must be positive and finite")
        required_directions = ("front_left", "front_right", "rear_left", "rear_right")
        if set(motor_directions) != set(required_directions):
            raise ValueError("motor_directions must define all four mecanum wheels")
        if any(isinstance(value, bool) or not isinstance(value, int) or value not in (-1, 1)
               for value in motor_directions.values()):
            raise ValueError("motor directions must be 1 or -1")
        self.motor_directions = dict(motor_directions)
        self.max_acceleration = float(max_acceleration)
        self.max_wheel_speed = float(max_wheel_speed)
        if not math.isfinite(self.max_acceleration) or self.max_acceleration <= 0:
            raise ValueError("max_acceleration_rad_s2 must be positive and finite")
        if not math.isfinite(self.max_wheel_speed) or self.max_wheel_speed <= 0:
            raise ValueError("max_wheel_speed_rad_s must be positive and finite")
        self._previous_wheel_speeds = {name: 0.0 for name in self.motor_directions}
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
        motor_shaft_revolutions = counts / self.encoder_counts
        revolutions = motor_shaft_revolutions * self.gear_ratio
        return revolutions * math.pi * self.wheel_diameter

    def calculate_wheel_speeds(
        self,
        vx,
        vy,
        omega,
        max_wheel_speed=None,
        time_step=None,
    ):
        """Convert body-frame velocity to wheel angular velocity (rad/s)."""
        if any(isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(float(value))
               for value in (vx, vy, omega)):
            raise ValueError("velocity inputs must be finite numbers")
        if max_wheel_speed is None:
            max_wheel_speed = self.max_wheel_speed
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
        for name in speeds:
            speeds[name] *= self.motor_directions[name]

        if time_step is not None:
            if isinstance(time_step, bool) or not isinstance(time_step, Real):
                raise ValueError("time_step must be numeric")
            if not math.isfinite(float(time_step)) or time_step <= 0:
                raise ValueError("time_step must be positive and finite")
            maximum_delta = self.max_acceleration * float(time_step)
            speeds = {
                name: max(
                    self._previous_wheel_speeds[name] - maximum_delta,
                    min(
                        self._previous_wheel_speeds[name] + maximum_delta,
                        value,
                    ),
                )
                for name, value in speeds.items()
            }
            self._previous_wheel_speeds.update(speeds)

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
        required = ("front_left", "front_right", "rear_left", "rear_right")
        if not isinstance(wheel_speeds, dict) or set(wheel_speeds) != set(required):
            raise ValueError("wheel_speeds must define all four wheels")
        fl = wheel_speeds["front_left"] * self.motor_directions["front_left"] * self.wheel_radius
        fr = wheel_speeds["front_right"] * self.motor_directions["front_right"] * self.wheel_radius
        rl = wheel_speeds["rear_left"] * self.motor_directions["rear_left"] * self.wheel_radius
        rr = wheel_speeds["rear_right"] * self.motor_directions["rear_right"] * self.wheel_radius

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
