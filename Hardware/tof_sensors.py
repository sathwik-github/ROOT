from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ToFPlacement:
    name: str
    position_m: tuple
    direction_degrees: float
    offset_m: float = 0.0
    confirmed: bool = False