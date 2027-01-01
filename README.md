# PROJECT ROOT
### Autonomous Plant Monitoring Rover

**Project status:** Active Development  
**Primary platform:** Raspberry Pi 4 planned; development on Windows
**Low-level control:** Arduino Uno planned
**Programming language:** Python  
**Computer vision:** OpenCV  
**Database:** SQLite

---

## 1. Overview

ROOT is an autonomous plant-monitoring rover designed to help people remotely monitor the condition of household plants.

The planned architecture uses a Raspberry Pi 4 for high-level Python navigation,
vision, database, API, and mission operations. An Arduino Uno is intended to
handle low-level hardware commands. The mechanical concept includes four
Mecanum wheels and a tendon-driven articulated arm. Multi-directional
time-of-flight (ToF) sensors are planned for distance sensing.

Hardware dimensions and motor specifications are not yet confirmed. All
physical values in configuration are explicitly provisional simulation values.

The system aims to navigate between registered plants, collect visual and environmental information, analyse changes in plant condition, and communicate inspection reports to the user through a mobile application.

The goal is to make plant monitoring more accessible and help users identify potential problems earlier.

## 2. Core Features

ROOT is being developed around the following features:

- **Autonomous Navigation:** Mecanum simulation travel between registered plant locations.
- **Computer Vision:** Capture and analyse plant images.
- **Plant Monitoring:** Measure green coverage and identify visual changes over time.
- **Environmental Monitoring:** Collect soil moisture, temperature, and humidity readings.
- **Inspection History:** Store previous inspections using an SQLite database.
- **Intelligence System:** Analyse inspection data and generate observations.
- **Mobile Communication:** FastAPI endpoints preserve compatibility for an Android application.
- **Mecanum drive:** Four-wheel kinematics and encoder odometry in software simulation.
- **Tendon arm:** Interface-only support for future joint and tendon configurations.
- **ToF sensing:** Configurable sensor placements and directions, with no unverified hardware readings.

## 3. System Architecture

ROOT is organised into independent software modules.

```text
ROOT/
│
├── Hardware/
│   ├── camera.py
│   ├── interfaces.py
│   ├── arm.py
│   ├── tof_sensors.py
│   ├── serial_framing.py
│   └── simulation.py
│
├── Navigation/
│   ├── navigator.py
│   ├── mecanum_drive.py
│   ├── mecanum_navigator.py
│   └── Serial_communication.py
│
├── Vision/
│   ├── plant_detection.py
│   ├── camera_mapping.py
│   └── test_calibration.py
│
├── Intelligence/
│   └── inspection_analyzer.py
│
├── Missions/
│   └── mission_manager.py
│
├── Communication/
│
├── Assistant/
│
├── Database/
│   └── database.py
│
├── Documentation/
│
├── main.py
├── config.py
└── system_status.py
```

### Module descriptions

| Module | Responsibility |
|---|---|
| Hardware | Camera and hardware interfaces |
| Navigation | Rover navigation logic |
| Vision | Image processing and plant analysis |
| Intelligence | Inspection analysis and observations |
| Missions | Inspection mission management |
| Communication | Data transfer and connectivity |
| Assistant | User-facing interaction |
| Database | Plant registration and inspection history |

## 4. Technologies Used

- **Python:** Main programming language.
- **OpenCV:** Image processing and computer vision.
- **NumPy:** Numerical operations on image data.
- **SQLite:** Local database management.
- **Raspberry Pi 4:** Intended onboard computing platform.
- **Arduino:** Intended hardware control interface.

## 5. Current Development Progress

The following software components have been implemented or tested:

| Component | Current status |
|---|---|
| Project folder architecture | Implemented |
| Python module imports | Tested |
| System status checker | Tested |
| Camera capture on Windows PC | Tested |
| Green-region detection | Tested |
| Contour detection | Implemented |
| Plant registration database | Implemented |
| Inspection history | Tested |
| Inspection analysis | Basic implementation |
| Navigation | Simulation only |
| Mission management | Simulation only |
| Android application | External application integration through existing REST endpoints; Android source not in this repository |
| Full hardware integration | Pending |

**Important:** Successful software imports and simulated navigation do not establish that the physical rover can navigate autonomously.

## 6. Computer Vision

ROOT currently uses OpenCV to process images captured by a USB camera.

The vision module:

1. Loads an image.
2. Converts the image from BGR to HSV colour space.
3. Applies a green-colour threshold.
4. Calculates the number and percentage of green pixels.
5. Detects contours in the resulting mask.
6. Filters out contours smaller than a minimum area.
7. Displays the original image, green mask, and detected regions.

The output is returned as a Python dictionary:

```python
{
    "total_pixels": 307200,
    "green_pixels": 3723,
    "green_coverage": 1.21,
    "detected_regions": 67
}
```

*These values are an example from an earlier test, not fixed expected results.*

Green coverage is currently an image measurement. It is not a direct measurement of plant health, and contour detection does not independently identify pests or diseases.

Future development will focus on comparing images from successive inspections under consistent camera and lighting conditions.

## 7. Database

ROOT uses SQLite to maintain plant information and inspection history.

The database currently supports:

- Registering plants.
- Retrieving registered plant information.
- Saving inspection results.
- Retrieving historical inspection records.

Each inspection can store:

- Plant ID.
- Inspection timestamp.
- Green coverage.
- Soil moisture.
- Temperature.
- Humidity.
- Visual observations.

Environmental readings are not yet integrated with the complete inspection system.

## 8. Running the Software

### Requirements

- Python 3
- OpenCV
- NumPy

Install the required libraries if they are not already installed:

```bash
py -m pip install opencv-python numpy
```

### Run the main program

From the main ROOT directory:

```bash
py main.py
```

### Check subsystem imports

```bash
py system_status.py
```

### Test the camera

```bash
py -m Hardware.camera
```

### Test computer vision

Make sure `root_camera_test.jpg` exists in the main ROOT directory, then run:

```bash
py -m Vision.plant_detection
```

### Test mission management

```bash
py -m Missions.mission_manager
```

Some modules currently use simulated behaviour and are not connected to the physical rover.

### Simulation mode on Windows

The default configuration is simulation mode and does not require Raspberry Pi or Arduino hardware:

```powershell
py -m pip install -r requirements.txt
py main.py
py system_status.py
py -m uvicorn Communication.api:app --reload
```

Open the API documentation at `http://127.0.0.1:8000/docs`.

Run the complete automated suite:

```powershell
py -m pytest -q
```

Run the standalone Mecanum navigation validation:

```powershell
py -m Navigation.test_mecanum_navigation
```

## 9. Development Roadmap

The next development stages are:

**Stage 1 — Software Foundation**
- Establish modular software architecture.
- Implement camera capture.
- Develop initial computer vision.
- Implement plant database.

**Stage 2 — Inspection Intelligence**
- Improve visual analysis.
- Compare successive plant images.
- Integrate environmental sensor readings.
- Improve inspection reports.

**Stage 3 — Hardware Integration**
- Connect the Raspberry Pi and Arduino.
- Integrate the physical camera and sensors.
- Connect navigation software to the rover.
- Test complete inspection missions.

**Stage 4 — Mobile Application**
- Develop an Android application.
- Add plant registration and history.
- Display inspection reports.
- Implement a simple chat-like interface.

**Stage 5 — Testing and Validation**
- Conduct repeatable plant inspections.
- Evaluate measurement consistency.
- Test navigation reliability.
- Document limitations and experimental results.

## 10. Current Limitations

ROOT is an ongoing prototype. Its current limitations include:

- Navigation has not yet been validated on the physical rover.
- Computer vision is sensitive to lighting, camera angle, and image quality.
- Green coverage alone cannot establish plant health.
- Pest and disease identification is not yet implemented reliably.
- Environmental sensor integration is incomplete.
- The mobile application has not yet been developed.
- Full autonomous operation has not yet been demonstrated.

## 11. Project Objective

The long-term objective is to develop a functional, low-cost autonomous system that can monitor multiple household plants, maintain inspection histories, identify potentially concerning changes, and provide useful updates to users remotely.

ROOT aims to combine robotics, computer vision, environmental sensing, software engineering, and mobile application development into one integrated system.

---

**Project ROOT — Development in Progress.**
