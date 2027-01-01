import math
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ToFPlacement:
    name: str
    position_m: tuple
    direction_degrees: float
    offset_m: float = 0.0
    confirmed: bool = False

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("ToF sensor name is required")
        if not isinstance(self.position_m, tuple) or len(self.position_m) != 3:
            raise ValueError("ToF position_m must contain (x, y, z)")
        if any(isinstance(value, bool) or not isinstance(value, (int, float))
               or not math.isfinite(float(value)) for value in self.position_m):
            raise ValueError("ToF position values must be finite numbers")
        if isinstance(self.direction_degrees, bool) or not isinstance(self.direction_degrees, (int, float)):
            raise ValueError("ToF direction_degrees must be numeric")
        if not math.isfinite(float(self.direction_degrees)):
            raise ValueError("ToF direction_degrees must be finite")
        if isinstance(self.offset_m, bool) or not isinstance(self.offset_m, (int, float)):
            raise ValueError("ToF offset_m must be numeric")
        if not math.isfinite(float(self.offset_m)) or self.offset_m < 0:
            raise ValueError("ToF offset_m must be non-negative and finite")