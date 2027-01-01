from typing import Dict, Mapping, Optional

from Hardware.interfaces import (
    EncoderReader,
    HardwareStatus,
    MecanumMotorController,
    SoilMoistureSensor,
    TendonArmController,
    ToFSensorInterface,
)


class SimulatedMecanumMotorController(MecanumMotorController):
    def __init__(self):
        self.wheel_speeds = {}

    def set_wheel_speeds(self, speeds: Mapping[str, float]) -> HardwareStatus:
        self.wheel_speeds = dict(speeds)
        return HardwareStatus(True, False, True, "Simulated wheel commands")


class SimulatedEncoderReader(EncoderReader):
    def __init__(self):
        self.counts = {"front_left": 0, "front_right": 0, "rear_left": 0, "rear_right": 0}

    def read_delta_counts(self) -> Dict[str, int]:
        return dict(self.counts)


class SimulatedToFSensor(ToFSensorInterface):
    def __init__(self, configured_reading_mm=None, placement=None):
        self.configured_reading_mm = configured_reading_mm
        self.placement = placement
        if configured_reading_mm is not None:
            if isinstance(configured_reading_mm, bool):
                raise ValueError("ToF reading must be numeric or None")
            try:
                configured_reading_mm = float(configured_reading_mm)
            except (TypeError, ValueError) as error:
                raise ValueError("ToF reading must be numeric or None") from error
            if configured_reading_mm < 0:
                raise ValueError("ToF reading must be non-negative")
            if not __import__("math").isfinite(configured_reading_mm):
                raise ValueError("ToF reading must be finite")
            self.configured_reading_mm = configured_reading_mm

    def read_distance_mm(self) -> Optional[float]:
        return self.configured_reading_mm


class SimulatedArm(TendonArmController):
    def __init__(self, configuration=None):
        if configuration is not None:
            from Hardware.arm import ArmConfiguration
            if not isinstance(configuration, ArmConfiguration):
                raise TypeError("configuration must be an ArmConfiguration")
        self.configuration = configuration
        if configuration is None or not configuration.confirmed_hardware_layout:
            self.position = {}
        else:
            self.position = dict(configuration.parked_position)
        self.parked = True

    def set_joint_targets(self, targets: Mapping[str, float]) -> HardwareStatus:
        if self.configuration is None or not self.configuration.confirmed_hardware_layout:
            raise RuntimeError("Arm joint layout is not configured")
        if not isinstance(targets, Mapping):
            raise TypeError("targets must be a mapping")
        unknown = set(targets) - set(self.configuration.joint_names)
        if unknown:
            raise ValueError(f"Unknown arm joints: {sorted(unknown)}")
        for name, value in targets.items():
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"Invalid target for joint {name}")
            if not __import__("math").isfinite(float(value)):
                raise ValueError(f"Invalid target for joint {name}")
        self.position.update(targets)
        self.parked = False
        return HardwareStatus(True, False, True, "Simulated arm position")

    def read_feedback(self) -> Dict[str, float]:
        return dict(self.position)

    def park(self) -> HardwareStatus:
        self.parked = True
        return HardwareStatus(True, False, True, "Simulated arm parked")


class SimulatedSoilMoistureSensor(SoilMoistureSensor):
    def read_moisture(self) -> Optional[dict]:
        return {
            "value": None,
            "simulated": True,
            "detail": "No fabricated soil-moisture measurement",
        }
