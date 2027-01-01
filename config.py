
# ROOT Configuration
# Central configuration for the rover.

from dataclasses import dataclass, field
import math
from pathlib import Path
from typing import Mapping


PROJECT_NAME = "ROOT"
VERSION = "1.0"

# Operating mode
SIMULATION_MODE = True

# Hardware communication
ARDUINO_PORT = "COM3"
ARDUINO_BAUDRATE = 9600
ARDUINO_SERIAL_TIMEOUT = 1.0

# Camera configuration
CAMERA_INDEX = 0
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

# Navigation configuration
MAX_LINEAR_SPEED = 0.2
MAX_ANGULAR_SPEED = 0.5

# Inspection configuration
MAX_INSPECTION_HEIGHT_CM = 100

# Database: always resolve from the project root, never the process working directory.
PROJECT_ROOT = Path(__file__).resolve().parent
DATABASE_PATH = PROJECT_ROOT / "root.db"


@dataclass(frozen=True)
class MechanicalConfig:
    """Provisional mechanical values for simulation only.

    Values marked unconfirmed are not physical specifications.

    encoder_resolution is counts per motor-shaft revolution.
    gear_ratio is wheel revolutions per motor-shaft revolution. For a 20:1
    reduction, the value would be 1/20 (0.05); 1.0 means direct drive.
    The current 4680/1.0 values are unchanged provisional simulation values.
    """

    wheel_diameter_m: float = 0.080
    wheel_radius_m: float = 0.040
    half_wheelbase_m: float = 0.075
    half_track_width_m: float = 0.085
    encoder_resolution: int = 4680
    encoder_shaft_reference: str = "motor_shaft"
    gear_ratio: float = 1.0
    max_wheel_speed_rad_s: float = 20.0
    max_acceleration_rad_s2: float = 50.0
    motor_directions: Mapping[str, int] = field(default_factory=lambda: {
        "front_left": 1,
        "front_right": 1,
        "rear_left": 1,
        "rear_right": 1,
    })
    confirmed_physical_values: bool = False

    def __post_init__(self):
        positive_floats = {
            "wheel_diameter_m": self.wheel_diameter_m,
            "wheel_radius_m": self.wheel_radius_m,
            "half_wheelbase_m": self.half_wheelbase_m,
            "half_track_width_m": self.half_track_width_m,
            "gear_ratio": self.gear_ratio,
            "max_wheel_speed_rad_s": self.max_wheel_speed_rad_s,
            "max_acceleration_rad_s2": self.max_acceleration_rad_s2,
        }
        for name, value in positive_floats.items():
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{name} must be numeric")
            if not math.isfinite(float(value)) or value <= 0:
                raise ValueError(f"{name} must be positive")
        if abs(self.wheel_diameter_m / 2.0 - self.wheel_radius_m) > 1e-9:
            raise ValueError("wheel_radius_m must equal wheel_diameter_m / 2")
        if (
            isinstance(self.encoder_resolution, bool)
            or not isinstance(self.encoder_resolution, int)
            or self.encoder_resolution <= 0
        ):
            raise ValueError("encoder_resolution must be a positive integer")
        if self.encoder_shaft_reference != "motor_shaft":
            raise ValueError("encoder_resolution must be specified per motor-shaft revolution")

        directions = dict(self.motor_directions or {})
        required = ("front_left", "front_right", "rear_left", "rear_right")
        if set(directions) != set(required):
            raise ValueError("motor_directions must define all four mecanum wheels")
        if any(
            isinstance(direction, bool) or not isinstance(direction, int) or direction not in (-1, 1)
            for direction in directions.values()
        ):
            raise ValueError("motor directions must be 1 or -1")
        object.__setattr__(self, "motor_directions", directions)


MECANUM_CONFIG = MechanicalConfig(
    motor_directions={
        "front_left": 1,
        "front_right": 1,
        "rear_left": 1,
        "rear_right": 1,
    }
)
