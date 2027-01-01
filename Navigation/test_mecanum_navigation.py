# ROOT Mecanum Navigation Validation
# Run from the ROOT project directory:
# python -m Navigation.test_mecanum_navigation

import math
from Navigation.mecanum_drive import MecanumDrive
from Navigation.mecanum_navigator import MecanumNavigator


def test_kinematics():
    drive = MecanumDrive()
    cases = [
        (0.5, 0.0, 0.0),
        (0.0, 0.3, 0.0),
        (0.4, 0.3, 0.0),
        (0.4, 0.0, 0.5),
        (0.4, 0.2, 0.5),
    ]
    for vx, vy, omega in cases:
        wheels = drive.calculate_wheel_speeds(vx, vy, omega)
        recovered = drive.wheel_speeds_to_body_velocity(wheels)
        assert all(math.isclose(a, b, abs_tol=1e-9)
                   for a, b in zip((vx, vy, omega), recovered))
    print("PASS: inverse/forward kinematics consistency")


def navigate_scenario(plant_id, start_heading_deg=0.0):
    nav = MecanumNavigator(start_heading_deg=start_heading_deg)
    target_x, target_y = nav.plant_locations[plant_id]
    success = nav.navigate_to_plant(plant_id)
    assert success, f"Plant {plant_id} did not complete"
    error = math.hypot(target_x - nav.x, target_y - nav.y)
    target_heading = math.atan2(target_y, target_x)
    heading_error = abs(MecanumDrive.wrap_angle(target_heading - nav.heading))
    assert error <= nav.position_tolerance
    assert heading_error <= nav.heading_tolerance
    print(f"PASS: Plant {plant_id}, start heading {start_heading_deg} degrees")


if __name__ == "__main__":
    test_kinematics()
    navigate_scenario(1)
    navigate_scenario(2)
    navigate_scenario(3)
    navigate_scenario(4, start_heading_deg=170.0)
    navigate_scenario(2, start_heading_deg=90.0)
    print("\nALL ROOT NAVIGATION VALIDATION TESTS PASSED")
