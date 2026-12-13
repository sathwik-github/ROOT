
import config
from system_status import check_subsystems


def start_root():
    print("=" * 45)
    print(f"{config.PROJECT_NAME} SYSTEM")
    print(f"Version: {config.VERSION}")
    print("=" * 45)

    print("Mode:", "SIMULATION" if config.SIMULATION_MODE else "HARDWARE")

    check_subsystems()

    print("\nROOT initialization complete.")
    print("Waiting for commands...")


if __name__ == "__main__":
    start_root()
