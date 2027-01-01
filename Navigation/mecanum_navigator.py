# PROJECT ROOT
# Mecanum Navigation Controller
# Version 4.0 - Encoder-Odometry Simulation

import math
import config

from Navigation.mecanum_drive import MecanumDrive


class MecanumNavigator:
    def __init__(self, start_x=0.0, start_y=0.0, start_heading_deg=0.0):
        self.drive = MecanumDrive(mechanical_config=config.MECANUM_CONFIG)
        self.last_navigation_status = None
        self.last_navigation_error = None
        self.drive.reset_pose(start_x, start_y, math.radians(start_heading_deg))

        # Controller settings: simulation starting values, not hardware tuning.
        self.max_translation_speed = 0.30       # m/s
        self.speed_gain = 1.0                   # 1/s
        self.heading_gain = 2.5                 # 1/s
        self.max_angular_speed = 1.2             # rad/s
        self.max_wheel_speed = 20.0              # rad/s (simulation limit)

        self.position_tolerance = 0.05           # m
        self.heading_tolerance = math.radians(2)
        self.time_step = 0.05                    # s
        self.max_steps = 30000

        # Simulation model settings; replace with measured motor data later.
        self.motor_time_constant = 0.12           # s
        self.encoder_counts = self.drive.encoder_counts
        self.motor_response = {
            "front_left": 1.00,
            "front_right": 1.00,
            "rear_left": 1.00,
            "rear_right": 1.00,
        }

        # Carry fractional encoder counts between simulation steps.
        self.encoder_residual = {name: 0.0 for name in self.motor_response}
        self.actual_wheel_speeds = {name: 0.0 for name in self.motor_response}

        # Temporary simulation coordinates; replace with measured map coordinates.
        # Provisional coordinates for simulation only. They are not database plant locations.
        self.simulation_plant_locations = {
            1: (2.0, 3.0),
            2: (5.0, 2.0),
            3: (4.0, 6.0),
            4: (-4.0, -0.7053),
        }
        self.plant_locations = dict(self.simulation_plant_locations)

    @property
    def x(self):
        return self.drive.x

    @property
    def y(self):
        return self.drive.y

    @property
    def heading(self):
        return self.drive.heading

    def calculate_heading_error(self, target_heading):
        return MecanumDrive.wrap_angle(target_heading - self.heading)

    @staticmethod
    def limit_vector(x, y, maximum):
        magnitude = math.hypot(x, y)
        if magnitude > maximum:
            scale = maximum / magnitude
            return x * scale, y * scale
        return x, y

    def simulate_motors_and_encoders(self, commanded_wheel_speeds):
        """Simulate motor lag and quantized incremental encoder readings.

        This remains a software model, not measured hardware feedback.
        """
        alpha = self.time_step / (self.motor_time_constant + self.time_step)
        count_changes = {}

        for name, command in commanded_wheel_speeds.items():
            target_speed = command * self.motor_response[name]
            current = self.actual_wheel_speeds[name]
            current += alpha * (target_speed - current)
            self.actual_wheel_speeds[name] = current

            wheel_revolutions = current * self.time_step / (2.0 * math.pi)
            motor_shaft_revolutions = wheel_revolutions / self.drive.gear_ratio
            exact_counts = (
                motor_shaft_revolutions * self.encoder_counts + self.encoder_residual[name]
            )
            whole_counts = math.trunc(exact_counts)
            self.encoder_residual[name] = exact_counts - whole_counts
            count_changes[name] = whole_counts

        return count_changes

    def navigate_to_plant(self, plant_id):
        if plant_id not in self.plant_locations:
            print(f"ERROR: Plant {plant_id} is not registered.")
            self.last_navigation_status = "FAILED"
            self.last_navigation_error = "PLANT_NOT_REGISTERED"
            return False

        target_x, target_y = self.plant_locations[plant_id]
        target_heading = math.atan2(target_y - self.y, target_x - self.x)

        print("\nROOT MECANUM NAVIGATION - VERSION 4.0")
        print("------------------------------------")
        print(f"Destination: Plant {plant_id}")
        print(f"Starting position: ({self.x:.2f}, {self.y:.2f})")
        print(f"Starting heading: {math.degrees(self.heading):.2f} degrees")
        print(f"Target position: ({target_x:.2f}, {target_y:.2f})")

        final_commands = {name: 0.0 for name in self.actual_wheel_speeds}

        for step in range(1, self.max_steps + 1):
            dx = target_x - self.x
            dy = target_y - self.y
            distance = math.hypot(dx, dy)
            heading_error = self.calculate_heading_error(target_heading)

            if (distance <= self.position_tolerance
                    and abs(heading_error) <= self.heading_tolerance):
                print("\nNAVIGATION COMPLETED")
                print("--------------------")
                print(f"Simulation steps: {step - 1}")
                print(f"Final position: ({self.x:.3f}, {self.y:.3f})")
                print(f"Remaining distance: {distance:.3f} m")
                print(f"Final heading: {math.degrees(self.heading):.2f} degrees")
                print(f"Target heading: {math.degrees(target_heading):.2f} degrees")
                print("\nFinal wheel commands:")
                for name, value in final_commands.items():
                    print(f"{name}: {value:.2f} rad/s")
                self.last_navigation_status = "COMPLETED"
                self.last_navigation_error = None
                return True

            if distance > self.position_tolerance:
                world_vx, world_vy = self.limit_vector(
                    self.speed_gain * dx,
                    self.speed_gain * dy,
                    self.max_translation_speed,
                )
            else:
                world_vx, world_vy = 0.0, 0.0

            # Convert world-frame velocity into robot/body coordinates.
            cos_h = math.cos(self.heading)
            sin_h = math.sin(self.heading)
            body_vx = world_vx * cos_h + world_vy * sin_h
            body_vy = -world_vx * sin_h + world_vy * cos_h

            omega = self.heading_gain * heading_error
            omega = max(-self.max_angular_speed,
                        min(self.max_angular_speed, omega))

            final_commands = self.drive.calculate_wheel_speeds(
                body_vx, body_vy, omega,
                max_wheel_speed=self.max_wheel_speed,
                time_step=self.time_step,
            )

            # Odometry now consumes simulated incremental encoder counts.
            counts = self.simulate_motors_and_encoders(final_commands)
            self.drive.update_position(
                counts["front_left"],
                counts["front_right"],
                counts["rear_left"],
                counts["rear_right"],
            )

        print("\nERROR: Navigation timed out.")
        print(f"Current position: ({self.x:.3f}, {self.y:.3f})")
        print(f"Remaining distance: {math.hypot(target_x-self.x, target_y-self.y):.3f} m")
        self.last_navigation_status = "FAILED"
        self.last_navigation_error = "TIMEOUT"
        return False


if __name__ == "__main__":
    # Standard baseline: origin, facing +x, navigate to Plant 1.
    navigator = MecanumNavigator(start_heading_deg=0.0)
    navigator.navigate_to_plant(1)
