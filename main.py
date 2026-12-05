from pathlib import Path
from analysis import run_aut04_pipeline

if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    out = run_aut04_pipeline(base)
    print("AUT-04 Pipeline Complete.")
    print("Retained rows:", out["summary"]["final_row_count"])
    print("Vehicle Speed Stats (m/s):", out["summary"]["vehicle_speed_mps"])
    print("Abs Steering Angle Stats (deg):", out["summary"]["abs_steering_deg"])
    print("Correlation (Speed vs Abs Steering Angle):", out["summary"]["speed_vs_abs_angle_correlation"])