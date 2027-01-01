import math
from pathlib import Path

import cv2
import pytest
from fastapi.testclient import TestClient

from config import MechanicalConfig, MECANUM_CONFIG
from Database.database import ROOTDatabase
from Hardware.serial_framing import frame_packet, parse_packet, SimulatedSerialTransport
from Hardware.simulation import SimulatedSoilMoistureSensor, SimulatedToFSensor, SimulatedArm
from Hardware.arm import ArmConfiguration
from Hardware.tof_sensors import ToFPlacement
from Navigation.Serial_communication import ROOTSerial
from Missions.mission_manager import MissionManager
from Navigation.mecanum_drive import MecanumDrive
from Navigation.mecanum_navigator import MecanumNavigator
from Vision.plant_detection import PlantDetector
from system_status import check_subsystems
from Communication.api import app


def test_inverse_forward_kinematics_consistency():
    drive = MecanumDrive(mechanical_config=MECANUM_CONFIG)
    for vx, vy, omega in [(0.5, 0, 0), (0, 0.3, 0), (0.4, 0.3, 0.5)]:
        wheel_speeds = drive.calculate_wheel_speeds(vx, vy, omega)
        recovered = drive.wheel_speeds_to_body_velocity(wheel_speeds)
        assert all(math.isclose(a, b, abs_tol=1e-9) for a, b in zip((vx, vy, omega), recovered))


def test_forward_kinematics_known_motion():
    drive = MecanumDrive(mechanical_config=MECANUM_CONFIG)
    wheels = {
        "front_left": 10.0,
        "front_right": 10.0,
        "rear_left": 10.0,
        "rear_right": 10.0,
    }
    vx, vy, omega = drive.wheel_speeds_to_body_velocity(wheels)
    assert math.isclose(vx, 10.0 * drive.wheel_radius)
    assert math.isclose(vy, 0.0)
    assert math.isclose(omega, 0.0)


@pytest.mark.parametrize("plant_id,start_heading", [(1, 0), (2, 90), (3, 170), (4, 170)])
def test_navigation_simulation_scenarios(plant_id, start_heading):
    navigator = MecanumNavigator(start_heading_deg=start_heading)
    assert navigator.navigate_to_plant(plant_id)
    target_x, target_y = navigator.plant_locations[plant_id]
    assert math.hypot(target_x - navigator.x, target_y - navigator.y) <= navigator.position_tolerance


def test_mission_manager_uses_mecanum_and_tracks_success():
    manager = MissionManager()
    assert isinstance(manager.navigator, MecanumNavigator)
    assert manager.start_inspection(1)
    assert manager.current_mission["status"] == manager.ARRIVED
    assert manager.complete_inspection()


def test_mission_manager_unregistered_failure():
    manager = MissionManager()
    assert not manager.start_inspection(999)
    assert manager.current_mission["status"] == manager.FAILED
    assert manager.current_mission["navigation_error"] == "PLANT_NOT_REGISTERED"


def test_mission_manager_timeout():
    class TimeoutNavigator:
        last_navigation_error = "TIMEOUT"
        def navigate_to_plant(self, plant_id):
            return False

    manager = MissionManager(navigator=TimeoutNavigator())
    assert not manager.start_inspection(1)
    assert manager.current_mission["status"] == manager.TIMEOUT


@pytest.mark.parametrize(
    "changes",
    [
        {"wheel_diameter_m": 0},
        {"wheel_radius_m": -1},
        {"half_wheelbase_m": 0},
        {"half_track_width_m": 0},
        {"encoder_resolution": 0},
        {"gear_ratio": 0},
        {"max_wheel_speed_rad_s": 0},
        {"max_acceleration_rad_s2": 0},
    ],
)
def test_mechanical_configuration_validation(changes):
    values = {
        "wheel_diameter_m": MECANUM_CONFIG.wheel_diameter_m,
        "wheel_radius_m": MECANUM_CONFIG.wheel_radius_m,
        "half_wheelbase_m": MECANUM_CONFIG.half_wheelbase_m,
        "half_track_width_m": MECANUM_CONFIG.half_track_width_m,
        "encoder_resolution": MECANUM_CONFIG.encoder_resolution,
        "gear_ratio": MECANUM_CONFIG.gear_ratio,
        "max_wheel_speed_rad_s": MECANUM_CONFIG.max_wheel_speed_rad_s,
        "max_acceleration_rad_s2": MECANUM_CONFIG.max_acceleration_rad_s2,
        "motor_directions": MECANUM_CONFIG.motor_directions,
    }
    values.update(changes)
    with pytest.raises(ValueError):
        MechanicalConfig(**values)


def test_database_temp_operations(tmp_path):
    path = tmp_path / "root.db"
    with ROOTDatabase(path) as database:
        plant_id = database.register_plant("Test Plant", "Test Location")
        assert plant_id is not None
        assert database.get_plant(plant_id)[1] == "Test Plant"
        report = {
            "plant_id": plant_id,
            "green_coverage": 12.5,
            "soil_moisture": None,
            "temperature": None,
            "humidity": None,
            "visual_observations": ["Raw green coverage observation"],
        }
        assert database.save_inspection(report)
        assert len(database.get_plant_history(plant_id)) == 1


def test_database_preserved_existing_database():
    with ROOTDatabase() as database:
        assert database.database_path == Path(__file__).resolve().parent.parent / "root.db"
        assert database.connection.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert len(database.show_plants()) >= 1


def test_visual_stored_image_analysis():
    image_path = Path(__file__).resolve().parent.parent / "root_camera_test.jpg"
    detector = PlantDetector()
    result = detector.detect_green(image_path, display=False)
    assert 0 <= result["green_coverage"] <= 100
    assert result["total_pixels"] > 0


def test_visual_missing_image_error():
    with pytest.raises(FileNotFoundError):
        PlantDetector().detect_green("missing-root-image.jpg")


def test_visual_invalid_image_array():
    with pytest.raises(ValueError):
        PlantDetector().analyze_image(cv2.imread("missing-root-image.jpg"))


def test_serial_framing_round_trip():
    payload = b"ROOT"
    packet = frame_packet(payload)
    assert parse_packet(packet) == payload
    with pytest.raises(ValueError):
        parse_packet(packet[:-1] + bytes([packet[-1] ^ 1]))


def test_serial_simulation_timeout():
    serial = SimulatedSerialTransport(timeout_seconds=0.01)
    assert serial.receive_packet() is None
    serial.close()


def test_hardware_unavailable_soil_sensor_is_identified_as_simulated():
    reading = SimulatedSoilMoistureSensor().read_moisture()
    assert reading["simulated"] is True
    assert reading["value"] is None


def test_api_existing_and_new_endpoints():
    client = TestClient(app)
    assert client.get("/").status_code == 200
    assert client.get("/health").status_code == 200
    plants = client.get("/plants")
    assert plants.status_code == 200
    assert isinstance(plants.json(), list)
    assert client.get("/inspections").status_code == 200
    assert client.get("/missions/status").status_code == 200


def test_api_consistent_error_format():
    client = TestClient(app)
    response = client.get("/plants/999999")
    assert response.status_code == 404
    assert "error" in response.json()


def test_system_status_reporting():
    status = check_subsystems()
    assert "Navigation" in status
    assert status["Navigation"]["module_import"] == "AVAILABLE"
    assert status["Hardware"]["hardware_connected"] is False


@pytest.mark.parametrize("field", [
    "wheel_diameter_m",
    "wheel_radius_m",
    "half_wheelbase_m",
    "half_track_width_m",
    "gear_ratio",
    "max_wheel_speed_rad_s",
    "max_acceleration_rad_s2",
])
def test_mechanical_configuration_rejects_nan_and_infinity(field):
    values = {
        "wheel_diameter_m": MECANUM_CONFIG.wheel_diameter_m,
        "wheel_radius_m": MECANUM_CONFIG.wheel_radius_m,
        "half_wheelbase_m": MECANUM_CONFIG.half_wheelbase_m,
        "half_track_width_m": MECANUM_CONFIG.half_track_width_m,
        "encoder_resolution": MECANUM_CONFIG.encoder_resolution,
        "gear_ratio": MECANUM_CONFIG.gear_ratio,
        "max_wheel_speed_rad_s": MECANUM_CONFIG.max_wheel_speed_rad_s,
        "max_acceleration_rad_s2": MECANUM_CONFIG.max_acceleration_rad_s2,
        "motor_directions": MECANUM_CONFIG.motor_directions,
    }
    values[field] = float("nan")
    with pytest.raises(ValueError):
        MechanicalConfig(**values)
    values[field] = float("inf")
    with pytest.raises(ValueError):
        MechanicalConfig(**values)


@pytest.mark.parametrize("encoder_resolution", [True, False, 0, -1, 1.5, "4680"])
def test_encoder_resolution_must_be_positive_integer(encoder_resolution):
    with pytest.raises(ValueError):
        MechanicalConfig(
            encoder_resolution=encoder_resolution,
            motor_directions=MECANUM_CONFIG.motor_directions,
        )


@pytest.mark.parametrize("direction", [True, False, 0.0, 2, "1"])
def test_motor_direction_rejects_invalid_boolean_or_value(direction):
    directions = dict(MECANUM_CONFIG.motor_directions)
    directions["front_left"] = direction
    with pytest.raises(ValueError):
        MechanicalConfig(
            encoder_resolution=MECANUM_CONFIG.encoder_resolution,
            motor_directions=directions,
        )


def test_motor_directions_and_acceleration_are_applied():
    config = MechanicalConfig(
        motor_directions={
            "front_left": -1,
            "front_right": 1,
            "rear_left": -1,
            "rear_right": 1,
        },
        max_acceleration_rad_s2=1.0,
        max_wheel_speed_rad_s=5.0,
    )
    drive = MecanumDrive(mechanical_config=config)
    forward = drive.calculate_wheel_speeds(1.0, 0.0, 0.0)
    assert forward["front_left"] < 0
    assert forward["front_right"] > 0
    limited = drive.calculate_wheel_speeds(
        5.0, 0.0, 0.0, time_step=0.1
    )
    assert max(abs(value) for value in limited.values()) <= 5.0


def test_mission_completion_is_retained():
    manager = MissionManager()
    assert manager.start_inspection(1)
    assert manager.complete_inspection()
    assert len(manager.get_history()) == 1
    assert manager.get_status()["status"] == manager.COMPLETED
    assert manager.start_inspection(1)


def test_mission_invalid_requests_and_repeated_mission():
    manager = MissionManager()
    assert not manager.start_inspection(True)
    assert not manager.start_inspection(0)
    assert not manager.start_inspection(999)
    assert manager.current_mission["status"] == manager.FAILED
    assert manager.current_mission["navigation_error"] == "PLANT_NOT_REGISTERED"


def test_mission_database_lookups_with_fake_database(tmp_path):
    class FakeDatabase:
        def get_plant(self, plant_id):
            return (plant_id, "Plant", "Location") if plant_id == 7 else None

    class SuccessNavigator:
        last_navigation_error = None
        def navigate_to_plant(self, plant_id):
            return True

    manager = MissionManager(navigator=SuccessNavigator(), database=FakeDatabase())
    assert manager.start_inspection(7)
    assert not manager.start_inspection(8)


def test_tof_placement_validation():
    valid = ToFPlacement("front", (0.1, 0.0, 0.2), 0.0)
    assert valid.confirmed is False
    with pytest.raises(ValueError):
        ToFPlacement("", (0.0, 0.0, 0.0), 0.0)
    with pytest.raises(ValueError):
        ToFPlacement("front", (0.0, 0.0), float("inf"))


@pytest.mark.parametrize("reading", [-1.0, float("nan"), float("inf"), "invalid", True])
def test_simulated_tof_rejects_invalid_readings(reading):
    with pytest.raises(ValueError):
        SimulatedToFSensor(configured_reading_mm=reading)


def test_simulated_tof_missing_reading_is_not_fabricated():
    sensor = SimulatedToFSensor()
    assert sensor.read_distance_mm() is None
    sensor = SimulatedToFSensor(configured_reading_mm=250.0)
    assert sensor.read_distance_mm() == 250.0


def test_arm_unconfigured_layout_rejects_targets():
    arm = SimulatedArm()
    with pytest.raises(RuntimeError):
        arm.set_joint_targets({"joint_1": 0.5})


def test_arm_invalid_targets_and_layout():
    with pytest.raises(ValueError):
        ArmConfiguration(joint_names=("joint_1", "joint_1"))
    config = ArmConfiguration(
        joint_names=("joint_1", "joint_2"),
        tendon_names=("tendon_1", "tendon_2"),
        parked_position={"joint_1": 0.0, "joint_2": 0.0},
        confirmed_hardware_layout=True,
    )
    arm = SimulatedArm(config)
    with pytest.raises(ValueError):
        arm.set_joint_targets({"unknown_joint": 0.5})
    with pytest.raises(ValueError):
        arm.set_joint_targets({"joint_1": float("nan")})
    assert arm.set_joint_targets({"joint_1": 0.25}).available is True


def test_serial_corruption_incomplete_and_invalid_length():
    valid = frame_packet(b"PING")
    with pytest.raises(ValueError):
        parse_packet(valid[:-1])
    corrupt = valid[:-1] + bytes([valid[-1] ^ 0xFF])
    with pytest.raises(ValueError):
        parse_packet(corrupt)
    with pytest.raises(ValueError):
        parse_packet(b"\xAA\x55\xFFX")
    with pytest.raises(ValueError):
        parse_packet(b"NO")


def test_serial_closed_connection_and_timeout():
    transport = SimulatedSerialTransport(timeout_seconds=0.001)
    serial = ROOTSerial(transport=transport)
    assert serial.send_command("PING") is True
    with pytest.raises(TimeoutError):
        serial.receive_response()
    serial.close()
    with pytest.raises(ConnectionError):
        serial.send_command("PING")
    with pytest.raises(ConnectionError):
        serial.receive_response()


def test_api_valid_routes_and_invalid_requests():
    client = TestClient(app)
    assert client.get("/").status_code == 200
    assert client.get("/health").status_code == 200
    plants_response = client.get("/plants")
    assert plants_response.status_code == 200
    assert isinstance(plants_response.json(), list)

    if plants_response.json():
        plant_id = plants_response.json()[0]["plant_id"]
        assert client.get(f"/plants/{plant_id}").status_code == 200
        assert client.get(f"/plants/{plant_id}/inspections").status_code == 200
        inspection = client.post("/missions/inspection", json={"plant_id": plant_id})
        assert inspection.status_code == 200
    else:
        assert client.get("/plants/1").status_code in (404, 422)

    assert client.get("/missions/status").status_code == 200
    assert client.get("/inspections").status_code == 200
    assert client.get("/plants/999999").status_code == 404
    assert client.get("/plants/999999/inspections").status_code == 404
    assert client.post("/missions/inspection", json={"plant_id": 999999}).status_code == 404
    assert client.post("/missions/inspection", json={"plant_id": 0}).status_code == 422
    assert client.post("/missions/inspection", json={"plant_id": True}).status_code == 422
