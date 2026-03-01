# Drone Tactical Simulator

Python-based tactical drone simulator with a professional Ground Control Station UI.

## Features
- Modular simulation engine with physics, sensors, AI alerts, and comms
- PyQt dashboard UI with live telemetry, controls, alerts, and logs
- Threaded simulation loop with configurable tick rate

## Setup

```bash
python -m pip install -r requirement.txt
```

## Run

```bash
python main.py
```

## Structure
- app/core: simulation and telemetry
- app/physics: flight model
- app/sensors: simulated sensors
- app/ai: detection stub
- app/network: link simulation
- app/logs: mission log
- app/ui: PyQt UI panels
