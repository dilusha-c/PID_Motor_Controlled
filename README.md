# PID-Controlled DC Motor Stabilization System

**Course:** IE 3034 – Control Systems Engineering  
**Semester:** 3rd Year, 1st Semester 2026  
**Group:** 01

## Project Overview

This project implements a real-time **Proportional-Integral-Derivative (PID) speed controller** for a 12V brushed DC motor driven by a Raspberry Pi 4. The system models a conveyor belt drive application where the motor must be stabilized at a target speed with minimal overshoot and steady-state error.

### Key Features

- **Hardware Platform:** Raspberry Pi 4 with L298N H-Bridge motor driver
- **Sensor:** Optical quadrature encoder (150 PPR) for real-time speed feedback
- **Control Algorithm:** Digital PID with anti-windup protection and safety cutoff
- **Custom PCB:** Designed in EasyEDA with overcurrent protection and signal conditioning
- **Performance:** Achieves ≤4.27% overshoot, ≤0.75% steady-state error, robust across 130–170 RPM

## System Specifications

| Parameter | Value |
|-----------|-------|
| **Motor** | 12V GA12-N20 brushed DC with integrated encoder |
| **Encoder Resolution** | 150 pulses per revolution |
| **Control Sampling Rate** | 5 Hz (dt = 0.2 s) |
| **PWM Switching Frequency** | 1000 Hz |
| **Optimal PID Gains** | Kp=0.18, Ki=0.06, Kd=0.10 |
| **Target Setpoint** | 150 RPM (configurable: 130–170 RPM) |
| **Performance Constraints** | Max Overshoot ≤15%, SS Error ≤2%, No sustained oscillations |

## Project Structure

```
PID_Motor_Controlled/
├── pid.py                          # Main PID controller implementation
├── Mode/                           # Project modules and testing
│   ├── main.py                     # Unified menu-driven application
│   ├── pid.py                      # Core PID algorithm
│   ├── mode1/                      # Module 1: Open-loop characterization
│   │   ├── mode1.py
│   │   ├── step_response.py
│   │   ├── pwm_vs_rpm.py
│   │   ├── plots.py
│   │   └── data_pwm_*.csv          # Experimental step response data
│   ├── mode2/                      # Module 2: PID implementation
│   │   ├── pid.py
│   │   ├── pid1.py
│   │   ├── gui.py
│   │   ├── gui_n.py
│   │   ├── plot.py
│   │   ├── pid_data.csv
│   │   └── myenv/                  # Virtual environment
│   ├── mode3/                      # Module 3: Gain tuning results
│   │   └── Test[1-3]/data.txt
│   ├── Mode4/                      # Module 4: Disturbance rejection testing
│   │   ├── 130_rpm/
│   │   ├── 170_rpm/
│   │   └── disturbance_manually/
│   ├── Mode5/                      # Module 5: Final performance evaluation
│   │   ├── pid.py
│   │   ├── plot_jitter.py
│   │   └── pid_data.csv
│   └── plots/                      # Generated plots and CSV logs
└── README.md                       # This file
```

## Installation & Setup

### Prerequisites

- **Raspberry Pi 4** with Raspberry Pi OS (or compatible Linux)
- **Python 3.7+**
- **Hardware:**
  - GA12-N20 12V DC motor with encoder
  - L298N H-Bridge motor driver
  - Custom PCB (or breadboard prototype)
  - 12V power supply
  - Connecting wires and breadboard/PCB

### Python Dependencies

```bash
pip install numpy matplotlib pandas
```

### GPIO Pin Configuration (BCM Numbering)

| Signal | GPIO Pin |
|--------|----------|
| PWM Enable (ENA) | 18 |
| Direction IN1 | 23 |
| Direction IN2 | 24 |
| Encoder Channel A | 17 |
| Encoder Channel B | 27 |

## Running the System

### Option 1: Unified Menu-Driven Interface

The integrated application provides a user-friendly menu to select test modes:

```bash
cd Mode
python3 main.py
```

**Available Modes:**
1. Open-loop characterization (Module 1)
2. Closed-loop PID control (Module 2)
3. Gain tuning visualization (Module 3)
4. Disturbance rejection testing (Module 4)
5. Performance evaluation (Module 5)

### Option 2: Individual Module Execution

```bash
# Module 1: Open-loop step response testing
python3 Mode/mode1/mode1.py

# Module 2: PID implementation and control
python3 Mode/mode2/pid.py

# Module 5: Final performance evaluation
python3 Mode/Mode5/pid.py
```

### Running with Sample Data

Pre-recorded experimental data is available in:
- `Mode/mode1/data_pwm_*.csv` — Open-loop step responses
- `Mode/mode2/pid_data.csv` — Closed-loop PID response
- `Mode/Mode5/pid_data.csv` — Final performance logs

Plot the results:

```bash
python3 Mode/mode2/plot.py
python3 Mode/Mode5/plot_jitter.py
```

## System Performance Results

### Final Tuned Configuration (Kp=0.18, Ki=0.06, Kd=0.10)

| Metric | Value | Constraint |
|--------|-------|-----------|
| Rise Time | 2.40 s | N/A |
| Maximum Overshoot | 4.27% | ≤15% ✓ |
| Settling Time (±2%) | 18.21 s | Minimize |
| Steady-State Error | 0.98 RPM (0.75%) | ≤2% ✓ |

### Multi-Setpoint Performance

The controller maintains robust performance across the operating range:

| Setpoint | Rise Time | Overshoot | SS Error |
|----------|-----------|-----------|----------|
| 130 RPM | 2.20 s | 4.31% | 0.91% |
| 150 RPM | 2.40 s | 4.27% | 0.75% |
| 170 RPM | 3.40 s | 1.92% | 0.32% |

### Disturbance Rejection

- **Manual load application:** Recovery time ~8–10 seconds
- **Supply voltage variation (±10%):** Stable operation maintained
- **Sustained oscillations:** None observed

## Key Implementation Details

### Control Algorithm

Discrete PID control law with anti-windup and filtering:

```
U(t) = U_base + Kp*e(t) + Ki*∑e(t)*dt + Kd*(-dRPM/dt)
```

- **Base PWM Offset (U_base):** 15% (overcomes motor deadband)
- **Anti-Windup:** Back-calculation method during output saturation
- **Safety Cutoff:** Emergency stop if RPM > 250
- **Sampling Interval (dt):** 0.2 seconds

### Encoder Speed Measurement

1. **Interrupt-driven pulse counting** (no polling)
2. **Two-stage filtering:**
   - Exponential moving average (β = 0.5)
   - 5-sample moving average
3. **RPM calculation:** `RPM = pulse_count * 60 / 150`

### PCB Design Features

- **Overcurrent Protection:** Four fused rails (12V motor, 12V logic, 5V logic, 3.3V)
- **Noise Filtering:** 
  - Decoupling capacitors (220µF + 100nF) at power nodes
  - RC low-pass filter on PWM signal (fc ≈ 4.82 kHz)
- **Signal Conditioning:** Passive voltage divider (5V→3.3V for encoder safety)
- **Layout Optimization:** Separated power and signal traces; wide traces for high-current paths

## Physical Non-Idealities & Mitigation

| Non-Ideality | Effect | Mitigation |
|--------------|--------|-----------|
| Motor Deadband | 15% PWM offset required | U_base = 15% |
| Encoder Quantization Noise | Step-like RPM measurements | Two-stage software filtering |
| Back-EMF Noise | Ripple in speed feedback | PCB low-pass filtering + decoupling caps |
| OS Loop Timing Jitter | Derivative kick (7% deviation) | Fixed dt sampling interval |

## Group Members

| Student ID | Name | Assigned Modules |
|-----------|------|------------------|
| IT 23 7395 98 | Gunarathne M. | Module 1, PCB Schematic |
| IT 23 6001 02 | Samaradiwakara K.D.M.M.S. | Module 2, PCB Layout |
| IT 23 6588 68 | Perera L.I.D. | Module 3, Performance Evaluation |
| IT 23 7825 18 | Dissanayake D.M.D.C. | Module 4, Integration & Testing |
| IT 23 6195 62 | Sampath L.A.S.S.S. | Report, PCB Appendix, Logging |

**Note:** All members participated equally in hardware testing and viva preparation.

## Quick Start Example

```python
from Mode.mode2.pid import PIDController
import RPi.GPIO as GPIO

# Initialize GPIO
GPIO.setmode(GPIO.BCM)

# Create PID controller
pid = PIDController(kp=0.18, ki=0.06, kd=0.10, setpoint=150)

# Run closed-loop control
pid.start()

# Motor will accelerate to 150 RPM and maintain speed
# Press Ctrl+C to stop
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Motor doesn't spin | Check 12V power supply; verify GPIO connections |
| Speed oscillates | Reduce Kp; increase Kd; check encoder wiring |
| Settling takes too long | Increase Kp carefully; check motor deadband |
| Raspberry Pi crashes | Reduce CPU load; check power supply voltage |
| Encoder reads wrong RPM | Verify 150 PPR resolution; check pulse counting |

## Documentation

For detailed technical information, refer to the full project report sections:

- **System Modelling** — Transfer function derivation and open-loop characterization
- **PID Implementation** — Control algorithm, sampling rate justification, anti-windup details
- **Gain Tuning** — Ziegler-Nichols method, performance trade-offs
- **Disturbance Rejection** — Multi-setpoint testing, robustness validation
- **Performance Evaluation** — Simulation vs. hardware comparison, timing analysis
- **PCB Design** — Schematic, layout, design justification

## License & Attribution

**Academic Project:** IE 3034 – Control Systems Engineering, 2026

This project is provided for educational purposes. All code, schematics, and documentation are the intellectual property of Group 01.

## Support & Questions

For technical issues or questions about the implementation:
- Refer to the detailed project report (not included in this repo)
- Check individual module comments in the source code
- Review the experimental data logs in CSV format

---

**Last Updated:** June 2026  
**Status:** Complete and tested ✓
