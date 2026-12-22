# Computer-Vision-Based Robotic Manipulator

> **Research Project:** *"Computer-Vision-Based Robotic Manipulator Replacing Human Vegetative Functions"*  
> **Authors:** Kirill Sapego, Sofia Uryvaeva  
> **Institution:** National Children's Technopark, Robotics Department (Minsk, 2025)  
> **Supervisors:** S. S. Prokhorovich, V. V. Dubatovka, Y. N. Matrunchik  
> **Period:** June 2025

An autonomous, modular 5-DOF anthropomorphic robotic manipulator powered by **Raspberry Pi 4B (8 GB)** and **ESP32**, combining real-time **YOLOv8 NCNN** object detection, **OpenCV**, **voice command recognition**, and **ultrasonic distance sensing** with statistical error filtering.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [System Architecture](#system-architecture)
3. [Hardware Specifications](#hardware-specifications)
4. [Electrical Schematic & Pinout](#electrical-schematic--pinout)
5. [Mathematical Modeling & Kinematics](#mathematical-modeling--kinematics)
6. [Software Architecture & State Machine](#software-architecture--state-machine)
7. [UART Communication Protocol](#uart-communication-protocol)
8. [Repository Structure](#repository-structure)
9. [Installation & Setup](#installation--setup)
10. [Target Selection & Error Filtering](#target-selection--error-filtering)
11. [Future Work](#future-work)

---

## Project Overview

Modern industrial and collaborative manipulators (e.g., UR5, ABB IRB 120, KUKA LBR iiwa) often suffer from high costs, lack of built-in computer vision, and complex programming requirements. Educational arms (e.g., Dobot Magician) lack the torque and software extensibility needed for real-world autonomous tasks.

This project addresses those limitations with a **low-cost, 3D-printed 5-DOF manipulator** featuring:
- **Built-in Real-Time Vision:** YOLOv8 NCNN running natively on ARM Cortex-A72 (Raspberry Pi 4).
- **Intuitive Control:** Russian-to-English voice command parsing mapped to YOLO object classes.
- **High Precision & Low Noise:** Bipolar stepper motors driven by **TMC2208** drivers in **StealthChop2™** mode (up to 1/256 microstepping).
- **Safety First:** Multi-threaded Python control loop with a dedicated hardware **emergency stop button**.
- **Sensor Reliability:** Ultrasonic distance measurements validated via Student's t-distribution random error analysis.

---

## System Architecture

The system follows a two-tier embedded architecture separating high-level AI/vision processing from real-time step-pulse generation.

```mermaid
flowchart TB
    subgraph User["User Interface"]
        VC[Voice Command / Russian]
        ACT[Activation Button - GPIO25]
        ESTOP[Emergency Stop Button - GPIO17]
    end

    subgraph RPi["Raspberry Pi 4 Model B (8 GB) — Python"]
        CV[OpenCV + YOLOv8 NCNN]
        SM[State Machine\nStateControl]
        PC[Position Control\nKinematics & Target Tracking]
        US[Ultrasonic Filter\nHC-SR04 + Error Analysis]
        SER[UART Serial Driver\n/dev/ttyS0 @ 115200 baud]
    end

    subgraph ESP["ESP32 DevKit — C++ (Arduino)"]
        PARSER[Command Parser\na / i / g commands]
        TICK[Non-blocking Microsecond Stepper Tick]
    end

    subgraph HW["Actuators & Sensors"]
        CAM[Logitech Brio 4K USB-C]
        HC[HC-SR04 Ultrasonic Sensor]
        DRV[4× TMC2208 Stepper Drivers\nStealthChop2™]
        MOT[Stepper Motors\nBase, Shoulder, Elbow, End-Effector]
    end

    VC --> SM
    ACT --> SM
    ESTOP --> SM
    CAM --> CV --> SM
    HC --> US --> SM
    SM --> PC --> SER
    SER <-->|UART TX/RX| PARSER
    PARSER --> TICK --> DRV --> MOT
```

---

## Hardware Specifications

| Parameter | Specification |
| :--- | :--- |
| **Degrees of Freedom (DOF)** | 5 axes (360° rotating base) |
| **Max Reach (Unfolded)** | 1100 mm |
| **Base Dimensions** | 140 × 140 mm (3D-printed composite polymer) |
| **Estimated Weight** | ~6 kg |
| **High-Level Controller** | Raspberry Pi 4 Model B (8 GB RAM, Cortex-A72 @ 1.8 GHz) |
| **Low-Level Controller** | ESP32 DevKit (Dual-core LX6 @ 240 MHz) |
| **Stepper Drivers** | 4× TMC2208 (up to 1.4 A continuous / 2 A peak, 1/256 microstepping) |
| **Vision Sensor** | Logitech Brio 4K (CMOS, HDR, 65°/75°/90° FOV, USB 3.0) |
| **Range Sensor** | HC-SR04 Ultrasonic (40 kHz, 2–400 cm, ±3 mm accuracy, 15° FOV) |
| **Power Supply** | 12 V DC (motors/drivers), 5 V DC (logic/RPi/HC-SR04), 3.3 V (ESP32 logic) |

---

## Electrical Schematic & Pinout

The schematic was designed and verified in **EasyEDA**. Below is the pin mapping between the controllers, drivers, and peripherals.

### Raspberry Pi 4 ↔ Peripherals
| Raspberry Pi Pin / GPIO | Connection | Notes |
| :--- | :--- | :--- |
| **TXD (GPIO14 / Pin 8)** | ESP32 RX2 (`GPIO16`) | UART Serial TX (115200 baud) |
| **RXD (GPIO15 / Pin 10)** | ESP32 TX2 (`GPIO17`) | UART Serial RX (115200 baud) |
| **GPIO23** | HC-SR04 `TRIG` | Ultrasonic trigger output |
| **GPIO24** | HC-SR04 `ECHO` | Via 470 Ω protective resistor |
| **GPIO25** | Start / Idle Button | Pull-down input (via 220 Ω to 5V) |
| **GPIO17** | Emergency Stop Button | Hardware stop interrupt thread |
| **5V / GND** | HC-SR04 `VCC` / `GND` | Shared ground with logic |

### ESP32 ↔ TMC2208 Stepper Drivers
| Driver | Motor Axis | ESP32 `STEP` Pin | ESP32 `DIR` Pin | Logic / Motor Power |
| :--- | :--- | :--- | :--- | :--- |
| **TMC2208-1** | Base / Motor 0 | `GPIO2` (`D2`) | `GPIO4` (`D4`) | VDD: 3.3V / VMOT: 12V |
| **TMC2208-2** | Shoulder / Motor 1 | `GPIO33` (`D33`) | `GPIO32` (`D32`) | VDD: 3.3V / VMOT: 12V |
| **TMC2208-3** | Elbow / Motor 2 | `GPIO18` (`D18`) | `GPIO19` (`D19`) | VDD: 3.3V / VMOT: 12V |
| **TMC2208-4** | Wrist / End-Effector | Assigned in firmware | Assigned in firmware | VDD: 3.3V / VMOT: 12V |

> **Note:** All `EN` pins on the TMC2208 drivers are tied to logic `GND` (always enabled when powered). Common ground is shared across the 12 V and 3.3 V/5 V rails.

---

## Mathematical Modeling & Kinematics

### 1. Ultrasonic Measurement Error Analysis
To filter noisy readings from the HC-SR04, the system performs $N$ repeated measurements (default $N = 30$) and computes the total absolute error:

$$\Delta l = \sqrt{\Delta l_{\text{rand}}^2 + \Delta l_{\text{instr}}^2}$$

where $\Delta l_{\text{instr}} = 0.3\text{ mm}$ is the instrumental error and the random error is computed using Student's $t$-coefficient:

$$\Delta l_{\text{rand}} = t \sqrt{\frac{\sum_{i=1}^{N} (\langle l \rangle - l_i)^2}{N(N-1)}}$$

If the relative error exceeds the threshold ($\varepsilon = \frac{\Delta l}{\langle l \rangle} > 15\%$), the target reading is discarded as invalid.

### 2. Forward Kinematics
For the planar two-link arm with lengths $l_{\text{shoulder}}$ and $l_{\text{elbow}}$ and joint angles $\gamma_1, \gamma_2$:

$$\rho_{\text{end}} = l_{\text{shoulder}} \cos(\gamma_1) + l_{\text{elbow}} \cos(\gamma_1 + \gamma_2)$$

$$H_{\text{end}, z} = l_{\text{base}} + l_{\text{shoulder}} \sin(\gamma_1) + l_{\text{elbow}} \sin(\gamma_1 + \gamma_2)$$

### 3. Inverse Kinematics (Constrained Unique Solution)
To avoid the dual "elbow-up / elbow-down" ambiguity, the end-effector maintains a constant angle $\alpha_2$ relative to the horizon during the approach phase:

$$\alpha_2 = \gamma_1 + \gamma_2 = \text{const}$$

Given the target height $h_z$, the motor angles are uniquely determined as:

$$\gamma_1 = \arcsin\left(\frac{h_z - l_{\text{base}} - l_{\text{elbow}} \sin(\alpha_2)}{l_{\text{shoulder}}}\right)$$

$$\gamma_2 = \alpha_2 - \gamma_1$$

### 4. Absolute Target Coordinates (Cylindrical)
Using the filtered ultrasonic distance $d$ and base rotation angle $\vartheta$:

$$\rho_{\text{target}} = \rho_{\text{end}} + d \cos(\gamma_1 + \gamma_2)$$

$$H_{\text{target}} = H_{\text{end}} + d \sin(\gamma_1 + \gamma_2)$$

Target coordinates: $(\rho_{\text{target}}, \vartheta, H_{\text{target}})$.

### 5. Camera Aiming Angle Calculation
Given camera field of view $\delta$ (FOV), image plane dimension $L$ (width or height in pixels), and target offset $x$ from the image center:

$$h = \frac{L}{2 \tan(\delta / 2)}$$

$$\omega = \arctan\left(\frac{x}{h}\right) = \arctan\left(\frac{x}{\frac{L}{2 \tan(\delta / 2)}}\right)$$

---

## Software Architecture & State Machine

The control software runs on a **finite state machine (FSM)** inside `StateControl`, executing in parallel with the emergency stop listener thread.

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> LISTENING : Activation Button Pressed
    LISTENING --> AIMING : Target Class Parsed (RU -> EN)
    IDLE --> AIMING : Direct Trigger (Debug/Test)
    
    state AIMING {
        [*] --> MoveToAimPose
        MoveToAimPose --> SweepSearch : Target Not Visible
        SweepSearch --> CenterTarget : Target Detected
        CenterTarget --> [*]
    }

    AIMING --> MOVING : on_cross == True
    MOVING --> AIMING : Target Lost / Out of Center
    MOVING --> AIMING : Object Unreachable (Added to Blacklist)
    MOVING --> GRIPPING : Position Reached (within tolerance)
    GRIPPING --> DELIVERING : Gripped == True
    DELIVERING --> IDLE : Returned to Zero Position

    IDLE --> ERROR : Critical Fault
    AIMING --> ERROR : Critical Fault
    MOVING --> ERROR : Critical Fault
    ERROR --> [*]
```

### Code Module Overview
- `StateControl` (`state_control.py`): Manages FSM transitions, YOLO frame annotation (FPS, bounding boxes, crosshairs), target tracking, and unreachable object filtering.
- `PositionControl` (`position_control.py`): Handles kinematic calculations and wraps the `ESP` serial interface.
- `ESP` (`esp.py`): Python UART driver communicating with the ESP32 microcontroller.
- `ultrasonic.py`: Collects raw HC-SR04 pulse timings over GPIO.
- `LSM_analyse.py`: Computes mean distance and filters out measurements exceeding the 15% error limit.
- **ESP32 Firmware** (`main.cpp`): Non-blocking `micros()`-based stepper pulse generator with configurable microstepping and gear reduction (`Stepper(stepPin, dirPin, sps, microStep=8, reducer=9.5)`).

---

## UART Communication Protocol

Communication between Raspberry Pi (`/dev/ttyS0`) and ESP32 (`Serial2`, pins 16/17) runs at **115200 baud, 8N1**. All commands are ASCII strings terminated by `'e'`.

| Command | Format | Example | Description |
| :--- | :--- | :--- | :--- |
| **Move to Angle** | `a<id>b<angle>a<aps>c<dir>e` | `a0b45a5c1e` | Rotate motor `<id>` by `<angle>` degrees at `<aps>` degrees/sec. `<dir>`: `1` = CW, `0` = CCW. |
| **Infinity Move** | `i<id>a<aps>c<dir>e` | `i0a10c0e` | Continuously rotate motor `<id>` at `<aps>` deg/s until stopped (used for sweeping/searching). |
| **Get Angle** | `g<id>e` | `g0e` | Requests current angle of motor `<id>`. ESP32 responds with **2 bytes** (high byte, low byte). |
| **Stop Motor** | `a<id>b0a100c1e` | `a0b0a100c1e` | Stops motor `<id>` immediately (implemented as 0° move). |

---

## Repository Structure

```text
├── esp32_firmware/
│   └── main.cpp                  # ESP32 C++ stepper control & UART parser
├── project/
│   ├── state_control.py          # Main FSM logic & OpenCV/YOLO integration
│   ├── position_control.py       # Kinematics & motor positioning helpers
│   ├── esp.py                    # Python UART driver for ESP32
│   ├── ultrasonic.py             # HC-SR04 GPIO driver
│   ├── LSM_analyse.py            # Student's t-test error filtering
│   ├── states.py                 # FSM States Enum
│   ├── target_object.py          # TargetObject & UnavaliableObject classes
│   ├── constants.py              # Pins, tolerances, YOLO model config
│   ├── utils.py                  # Geometry, FOV angle & blacklist helpers
│   └── stop_event.py             # Threading emergency stop event
├── schematics/                   # EasyEDA electrical schematics
├── models_3d/                    # 3D-printable STL/CAD parts for the 5-DOF arm
└── README.md
```

---

## Installation & Setup

### 1. Raspberry Pi 4 Setup
1. Enable UART serial port in `raspi-config` (`Interface Options` → `Serial Port` → disable login shell, enable hardware serial).
2. Clone the repository and install Python dependencies:
   ```bash
   git clone https://github.com/fcubsovv/vision-assist-arm.git
   cd vision-assist-arm
   pip install opencv-python ultralytics pyserial RPi.GPIO numpy
   ```
3. Export or download the **YOLOv8 NCNN** model optimized for ARM Cortex-A72 (tested against YOLOv8, YOLOv10, and YOLOv11 — YOLOv8 NCNN provides the best FPS/accuracy trade-off on Raspberry Pi 4).

### 2. ESP32 Firmware
1. Open `esp32_firmware/main.cpp` in **PlatformIO** or **Arduino IDE**.
2. Select your ESP32 DevKit board and flash via USB.
3. Verify UART wiring (`RPi TX → ESP32 GPIO16`, `RPi RX → ESP32 GPIO17`, common `GND`).

### 3. Running the Manipulator
```bash
python3 -m project.state_control
```
- Press the **Activation Button (GPIO25)** to wake the robot from `IDLE`.
- Press the **Emergency Stop Button (GPIO17)** at any time to halt all threads and motors safely.

---

## Target Selection & Error Filtering

When multiple instances of the requested class are detected by YOLO, `StateControl` selects the target using the following deterministic pipeline:

1. **Blacklist Filtering:** Exclude objects whose angular coordinates match entries in `unavaliable_objects_list`.
2. **Count Check:**
   - `0` objects → return `None` (continue sweeping in `AIMING`).
   - `1` object → select automatically.
   - `>1` objects → proceed to confidence ranking.
3. **Max Confidence:** Select the detection with the highest YOLO `confidence` score.
4. **Proximity to Center (Tie-Breaker):** If multiple objects share the maximum confidence, compute the Euclidean distance from each bounding box center to the frame center and select the closest one.

---

## Future Work

- Full physical assembly and stress-testing of the 3D-printed 5-DOF arm.
- Upgrading the vision pipeline to newer lightweight quantized neural architectures.
- Increasing payload capacity through improved actuator gearing and reinforced composite materials.
- Integrating additional sensors for closed-loop feedback and collision avoidance.
- Expanding voice command vocabulary and autonomous multi-step task planning.
