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
    def __init__(self, default_distance_mm=1000.0):
        self.default_distance_mm = default_distance_mm

    def read_distance_mm(self) -> Optional[float]:
        return float(self.default_distance_mm)


class SimulatedArm(TendonArmController):
    def __init__(self, parked_position=None):
        self.position = dict(parked_position or {})
        self.parked = True

    def set_joint_targets(self, targets: Mapping[str, float]) -> HardwareStatus:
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
