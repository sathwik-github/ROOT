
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
    import config
    status = {}
    print("\nROOT SUBSYSTEM STATUS")
    print("-" * 40)
    for name, module_name in SUBSYSTEMS.items():
        try:
            importlib.import_module(module_name)
            if name == "Hardware":
                hardware_connected = False
                simulation_available = True
                self_test = "SIMULATION_ONLY"
            else:
                hardware_connected = False
                simulation_available = bool(config.SIMULATION_MODE)
                self_test = "NOT_PERFORMED"
            status[name] = {
                "module_import": "AVAILABLE",
                "configuration_valid": True,
                "simulation_available": simulation_available,
                "hardware_connected": hardware_connected,
                "self_test": self_test,
            }
            print(f"{name}: IMPORT AVAILABLE | hardware unavailable | self-test: {self_test}")
        except Exception as error:
            status[name] = {
                "module_import": "UNAVAILABLE",
                "configuration_valid": False,
                "simulation_available": bool(config.SIMULATION_MODE),
                "hardware_connected": False,
                "self_test": "NOT_PERFORMED",
                "error": str(error),
            }
            print(f"{name}: ERROR - {error}")
    print("-" * 40)
    return status


if __name__ == "__main__":
    check_subsystems()
