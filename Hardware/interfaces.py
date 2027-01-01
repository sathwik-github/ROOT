from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, Mapping, Optional


@dataclass(frozen=True)
class HardwareStatus:
    simulated: bool
    connected: bool
    available: bool
    detail: str


class MecanumMotorController(ABC):
    @abstractmethod
    def set_wheel_speeds(self, speeds: Mapping[str, float]) -> HardwareStatus:
        raise NotImplementedError


class EncoderReader(ABC):
    @abstractmethod
    def read_delta_counts(self) -> Dict[str, int]:
        raise NotImplementedError


class ArduinoSerialInterface(ABC):
    @abstractmethod
    def send_packet(self, payload: bytes) -> HardwareStatus:
        raise NotImplementedError

    @abstractmethod
    def receive_packet(self) -> Optional[bytes]:
        raise NotImplementedError


class ToFSensorInterface(ABC):
    @abstractmethod
    def read_distance_mm(self) -> Optional[float]:
        raise NotImplementedError


class TendonArmController(ABC):
    @abstractmethod
    def set_joint_targets(self, targets: Mapping[str, float]) -> HardwareStatus:
        raise NotImplementedError

    @abstractmethod
    def read_feedback(self) -> Dict[str, float]:
        raise NotImplementedError

    @abstractmethod
    def park(self) -> HardwareStatus:
        raise NotImplementedError


class CameraInterface(ABC):
    @abstractmethod
    def capture(self):
        raise NotImplementedError


class SoilMoistureSensor(ABC):
    @abstractmethod
    def read_moisture(self) -> Optional[dict]:
        raise NotImplementedError
