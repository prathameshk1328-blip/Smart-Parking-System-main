# Smart Parking System for Smart Cities

A complete IoT-based parking management solution using Python sensor simulation, MQTT communication, IBM Watson IoT Platform concepts, and Node-RED dashboard visualization.

## Project Structure

- `sensor_simulation.py` - Python script for sensor simulation, vehicle entry/exit, booking, and MQTT publishing.
- `requirements.txt` - Python dependencies.
- `node-red-flow.json` - Node-RED flow export for dashboard and data processing.
- `docs/project_documentation.md` - Project report content.
- `docs/test_cases.md` - List of 20 test cases.
- `docs/viva_questions.md` - 30 viva questions and answers.
- `docs/diagrams.txt` - Diagram descriptions for system design.

## Installation

1. Install Python 3.8+.
2. Create a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

3. Install dependencies:

```powershell
pip install -r requirements.txt
```

## Usage

1. Open `sensor_simulation.py` and update the IBM Watson IoT credentials placeholders if you want to connect to IBM Cloud.
2. Start the Python simulation:

```powershell
python sensor_simulation.py
```

3. Import `node-red-flow.json` into your Node-RED editor.
4. Configure a dashboard tab and connect the MQTT broker or IBM Watson IoT input node.

## Notes

- The Python script supports a local MQTT fallback if IBM Watson IoT credentials are not configured.
- The Node-RED flow is a template demonstrating slot data ingestion, booking logic, and dashboard output.
- This project is designed for simulation and demonstration, not for production deployment.
