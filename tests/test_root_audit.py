import math
from pathlib import Path

import cv2
import pytest
from fastapi.testclient import TestClient

from config import MechanicalConfig, MECANUM_CONFIG
from Database.database import ROOTDatabase
from Hardware.serial_framing import frame_packet, parse_packet, SimulatedSerialTransport
from Hardware.simulation import SimulatedSoilMoistureSensor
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
