
# ROOT System Status Manager

import importlib

SUBSYSTEMS = {
    "Hardware": "Hardware",
    "Navigation": "Navigation",
    "Vision": "Vision",
    "Intelligence": "Intelligence",
    "Missions": "Missions",
    "Communication": "Communication",
    "Assistant": "Assistant",
    "Database": "Database"
}


def check_subsystems():

    print("\nROOT SUBSYSTEM STATUS")
    print("-" * 40)

    for name, module_name in SUBSYSTEMS.items():

        try:
            importlib.import_module(module_name)
            print(f"{name}: SOFTWARE READY")

        except Exception as error:
            print(f"{name}: ERROR - {error}")

    print("-" * 40)


if __name__ == "__main__":
    check_subsystems()
