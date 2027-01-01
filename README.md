# TrustVANET

A real-time **Sybil attack detection and mitigation simulator** for Vehicular Ad-hoc Networks (VANETs), built with Python and Streamlit.

TrustVANET simulates SAE J2735-style Basic Safety Messages (BSMs) broadcast by honest and Sybil attacker vehicles, evaluates node trustworthiness using multi-factor correlation scoring, isolates malicious identities with an adaptive statistical threshold, and compares performance against a naive distance-only baseline.

## Features

- **Traffic & Attack Simulation (`simulator.py`, `bsm.py`)**: Generates periodic BSMs (position, speed, heading, timestamp, sequence number, payload) with configurable Gaussian GPS drift and Sybil clone transceivers.
- **Multi-Factor Trust Engine (`trust_engine.py`)**: Computes pairwise correlation across three weighted factors:
  - Position similarity (`0.4`) — inverse Euclidean distance
  - Trajectory similarity (`0.3`) — speed difference
  - Message & timestamp synchronization (`0.3`) — identical payload and tight timing delta
- **Adaptive Sybil Detection (`detector.py`)**: Flags identities falling below a dynamic threshold $\mu - 2\sigma$ (clamped between `10.0` and `80.0`) and includes a naive distance-only baseline (`run_naive_baseline`) for comparison.
- **Application-Layer Mitigation (`mitigation.py`)**: Drops incoming BSMs from flagged Sybil identities and tracks accepted vs. dropped message counts.
- **Evaluation Metrics (`metrics.py`)**: Calculates True Positive Rate (TPR), False Positive Rate (FPR), and confusion matrix counts (`TP`, `FP`, `TN`, `FN`).
- **Interactive Dashboard (`app.py`)**: Live Streamlit UI with scenario selection (`Normal Attack`, `Traffic Jam (Edge Case)`, `No Attack`), configurable fleet size, GPS noise, and step delay, plus visualizations for vehicle positions, trust trajectories, message feed, isolation status, and baseline benchmarking.

## Project Structure

```text
TrustVANET/
├── app.py            # Streamlit security dashboard
├── bsm.py            # BSM dataclass (SAE J2735-inspired)
├── detector.py       # Adaptive threshold & naive baseline Sybil detectors
├── metrics.py        # TPR/FPR and confusion matrix evaluator
├── mitigation.py     # BSM filtering for flagged Sybil nodes
├── requirements.txt  # Python dependencies
├── simulator.py      # Vehicle kinematics & Sybil attack simulator
└── trust_engine.py   # Pairwise correlation trust scoring engine
```

## Getting Started

### Prerequisites

- Python 3.10+

### Installation

```bash
git clone https://github.com/kpratheesh/TrustVANET.git
cd TrustVANET
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
pip install -r requirements.txt
```

### Run the Dashboard

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit in your browser (typically `http://localhost:8501`).

## Dashboard Controls

- **Scenario Selection**: Switch between `Normal Attack`, `Traffic Jam (Edge Case)`, and `No Attack`.
- **Honest Vehicles**: Adjust the number of legitimate vehicles (`5–20`).
- **Sybil Attackers**: Adjust the number of cloned Sybil identities (`2–8`).
- **GPS Noise Std Dev (m)**: Control simulated GPS drift (`0.0–5.0 m`).
- **Simulation Step Delay (s)**: Adjust playback speed (`0.01–0.5 s`).
