# 🔍 Machine Learning Server Log Anomaly Detector

[![Python CI](https://github.com/TamNguyenmeomeo/12_log_anomaly_detector/actions/workflows/ci.yml/badge.svg)](https://github.com/TamNguyenmeomeo/12_log_anomaly_detector/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://tam-rag-support.streamlit.app)

A diagnostic, web-based log analyzer built with **Streamlit**, **Pandas**, and **Scikit-Learn**. It uses an unsupervised machine learning algorithm (**Isolation Forest**) to automatically detect system anomalies, cyber attacks (brute force entries), and latency spikes from server logs based on numeric features (`response_time_ms` and `failure_rate`).

---

## 🌟 Key Features

*   **Mock Log Generator:** Includes a synthetic log generator (`generate_mock_logs.py`) that exports normal operations along with latency spikes (DB lockups), failure spikes (service crashes), and brute force security incidents.
*   **Unsupervised Outlier Detection:** Employs an Isolation Forest classifier which isolates abnormal records by building trees and evaluating path lengths without labeled training classes.
*   **Contamination Rate Slider:** Allows operators to dynamically adjust expected anomaly rates (contamination) in the user interface to balance detection rates.
*   **Interactive Visualizations:** Renders feature space scatter plots separating Normal (Green) and Anomaly (Red) clusters to visually outline security and network anomalies.

---

## 🏗️ Architecture Design

```mermaid
graph LR
    Logs[Server Log CSV] --> Loader[Streamlit Data Loader]
    Loader --> Preprocess[Feature Isolation: Latency, Failure Rate]
    Preprocess --> Model[Isolation Forest Model]
    Model --> Predictions[Normal vs Anomaly Flags]
    Predictions --> Dashboard[Visual Scatter Plot & Flagged Log Table]
```

---

## 💻 Local Setup & Execution Guide

### Step 1: Install Dependencies
Open your command terminal inside this directory and install the required packages:
```bash
pip install -r requirements.txt
```

### Step 2: Generate Mock Log File
Generate the test dataset `system_logs.csv` by executing:
```bash
python generate_mock_logs.py
```
*(Alternatively, you can click the **Generate system_logs.csv** button in the Streamlit sidebar).*

### Step 3: Run the Web Dashboard
Launch the web interface by running:
```bash
streamlit run app.py
```
The application will open in your default browser at `http://localhost:8501`.
