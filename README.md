# AUT-04: Steering Angle versus Velocity (Pillar 7 — Autonomous Systems & Robotics)

* **Topic ID:** `AUT-04` — Steering Angle versus Velocity
* **Repository / Submission ID:** `EDS_26-1157_IEEE_SABIDA`
* **Focus:** Telemetry analysis pipeline and authenticated Flask research web application for IEEE technical documentation.

---

## 1. Dataset Provenance, License, Variables & Unique Filter

* **Source / Dataset:** Tesla Autonomous Driving Telemetry Dataset (`data/tesla_autonomous_driving_dataset.csv`, sourced from Kaggle; verify exact Kaggle dataset URL and license terms before final submission).
* **License & Redistribution Note:** Follow the dataset's original Kaggle license terms. Only approved dataset files and permitted cleaned subsets (`data/cleaned_aut04_subset.csv`) are included; do not redistribute restricted raw files if prohibited by the dataset license.
* **Key Variables & Units:**
  * `timestamp` — Observation timestamp
  * `vehicle_id` — Unique vehicle/trip identifier
  * `steering_angle` (and `abs_steering_angle`) — Steering wheel / steering angle in degrees (`deg`)
  * `vehicle_speed` / velocity — Vehicle speed converted/reported in meters per second (`m/s`)
  * Road / driving mode indicator — Comparison groups (`Autopilot_Engaged` vs. `Manual_Driving`)
* **Unique Filter & Cleaning Log:**
  * **Unique Filter:** `vehicle_id == 'TESLA-2824'`
  * **Initial Raw Rows:** `2,000`
  * **Invalid Timestamps Dropped:** `0`
  * **Duplicate Rows Removed:** `0`
  * **Missing Metric Rows Removed:** `0`
  * **Final Cleaned Observations (`N`):** `381`

---

## 2. Verified Statistical Summary (Sample `ddof = 1`, `N = 381`)

### Descriptive & Outlier Statistics

| Variable | N | Mean | Median | Std Dev | Variance | IQR | Skewness | IQR Outliers |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Signed Steering Angle (deg)** | 381 | 0.1412 | 0.3000 | 18.1516 | 329.4807 | 4.0000 | -0.1390 | 63 |
| **Absolute Steering Angle (deg)** | 381 | 7.2436 | 2.0000 | 16.6401 | 276.8933 | 1.7000 | 3.5518 | 72 |
| **Vehicle Speed (m/s)** | 381 | 14.8287 | 13.8889 | 8.2195 | 67.5596 | 13.3056 | 0.4262 | 0 |

### Road Condition Group Comparison (Vehicle Speed in `m/s`)

| Road Condition | N | Mean | Median | Std Dev | IQR |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Autopilot_Engaged** | 253 | 14.3278 | 13.5278 | 7.9761 | 13.0278 |
| **Manual_Driving** | 128 | 15.8186 | 14.8333 | 8.6270 | 14.0556 |

* **Pearson Correlation (`r`):** `-0.1787`

---

## 3. Activity 10 Foundation & New Enhancements

* **Retained from Activity 10:**
  * Core Flask application structure, user account models (`models.py`), validated authentication forms (`forms.py`), authentication/error templates (`templates/auth/`, `templates/errors/`), and route protection logic.
* **Added for the Research Application (`AUT-04`):**
  * Modular telemetry pipeline under `analysis/` (`pipeline.py`, `stats.py`, `visuals.py`) with optional standalone pipeline runner (`main.py`, if used).
  * Automated filtering (`TESLA-2824`), data cleaning checks, sample statistics (`ddof = 1`), IQR outlier detection, road-condition group comparison, and cleaned CSV export (`data/cleaned_aut04_subset.csv`).
  * Exported static plots (`outputs/static/`), playable data animations (`outputs/animations/`), and saved numerical/cleaning outputs (`outputs/tables/`).
  * Authenticated `/dashboard` and `/dataset` views with interface animations (`static/css/`, `static/js/`).

---

## 4. Repository Structure

```text
EDS_26-1157_IEEE_SABIDA/
├── analysis/
│   ├── __init__.py
│   ├── pipeline.py
│   ├── stats.py
│   └── visuals.py
├── data/
│   ├── tesla_autonomous_driving_dataset.csv
│   └── cleaned_aut04_subset.csv
├── outputs/
│   ├── static/
│   ├── animations/
│   └── tables/
├── templates/
│   ├── auth/
│   ├── errors/
│   ├── about.html
│   ├── dashboard.html
│   ├── dataset.html
│   └── home.html
├── static/
│   ├── css/
│   └── js/
├── .gitignore
├── app.py
├── forms.py
├── main.py
├── models.py
├── README.md
└── requirements.txt