
# ROOT Configuration
# Central configuration for the rover.

PROJECT_NAME = "ROOT"
VERSION = "1.0"

# Operating mode
SIMULATION_MODE = True

# Hardware communication
ARDUINO_PORT = "COM3"
ARDUINO_BAUDRATE = 9600

# Camera configuration
CAMERA_INDEX = 0
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

# Navigation configuration
MAX_LINEAR_SPEED = 0.2
MAX_ANGULAR_SPEED = 0.5

# Inspection configuration
MAX_INSPECTION_HEIGHT_CM = 100

# Database
DATABASE_PATH = "database/root.db"
