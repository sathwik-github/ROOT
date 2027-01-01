from dataclasses import dataclass
from typing import Mapping


@dataclass(frozen=True)
class ArmConfiguration:
    joint_names: tuple = ()
    tendon_names: tuple = ()
    parked_position: Mapping[str, float] = None
    confirmed_hardware_layout: bool = False

    def __post_init__(self):
        if not isinstance(self.joint_names, tuple) or not isinstance(self.tendon_names, tuple):
            raise TypeError("joint_names and tendon_names must be tuples")
        object.__setattr__(self, "parked_position", dict(self.parked_position or {}))
