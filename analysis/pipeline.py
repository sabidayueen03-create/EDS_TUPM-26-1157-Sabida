import pandas as pd


def _pick_column(df: pd.DataFrame, candidates: list[str]) -> str | None:
    lower_map = {col.lower().strip(): col for col in df.columns}
    for cand in candidates:
        if cand.lower() in lower_map:
            return lower_map[cand.lower()]
    for col in df.columns:
        col_low = col.lower()
        if any(cand.lower() in col_low for cand in candidates):
            return col
    return None


def get_dataset_preview_and_audit(
    csv_path: str = "data/tesla_autonomous_driving_dataset.csv",
    vehicle_filter: str = "TESLA-2824",
    limit: int = 12,
) -> dict:
    raw_df = pd.read_csv(csv_path)
    initial_rows = int(len(raw_df))

    vehicle_col = _pick_column(raw_df, ["vehicle_id", "vehicle", "vin", "car_id"])
    if vehicle_col is not None:
        filtered_df = raw_df[raw_df[vehicle_col].astype(str).str.strip() == vehicle_filter].copy()
    else:
        filtered_df = raw_df.copy()

    filtered_count = int(len(filtered_df))

    timestamp_col = _pick_column(filtered_df, ["timestamp", "time", "date", "datetime"])
    invalid_ts_dropped = 0
    if timestamp_col is not None:
        parsed_ts = pd.to_datetime(filtered_df[timestamp_col], errors="coerce")
        invalid_ts_dropped = int(parsed_ts.isna().sum())
        if invalid_ts_dropped > 0 and parsed_ts.notna().any():
            filtered_df = filtered_df[parsed_ts.notna()].copy()

    dup_removed = int(filtered_df.duplicated().sum())
    if dup_removed > 0:
        filtered_df = filtered_df.drop_duplicates().copy()

    angle_col = _pick_column(
        filtered_df,
        ["steering_angle", "signed_steering_angle", "steering", "steer_angle", "angle"],
    )
    abs_angle_col = _pick_column(
        filtered_df,
        ["abs_steering_angle", "absolute_steering_angle", "abs_angle"],
    )
    speed_col = _pick_column(
        filtered_df,
        ["vehicle_speed_mps", "vehicle_speed", "speed_mps", "speed", "velocity"],
    )
    mode_col = _pick_column(
        filtered_df,
        ["road_condition", "driving_mode", "autopilot_status", "mode", "condition"],
    )

    metric_cols = [c for c in [angle_col, speed_col] if c is not None]
    missing_removed = 0
    if metric_cols:
        missing_removed = int(filtered_df[metric_cols].isna().any(axis=1).sum())
        if missing_removed > 0:
            filtered_df = filtered_df.dropna(subset=metric_cols).copy()

    cleaned_df = filtered_df.reset_index(drop=True)
    if angle_col is not None and abs_angle_col is None:
        cleaned_df["abs_steering_angle"] = pd.to_numeric(cleaned_df[angle_col], errors="coerce").abs()
        abs_angle_col = "abs_steering_angle"

    selected_cols = []
    for c in [timestamp_col, vehicle_col, angle_col, abs_angle_col, speed_col, mode_col]:
        if c is not None and c not in selected_cols:
            selected_cols.append(c)
    if not selected_cols:
        selected_cols = list(cleaned_df.columns[:6])

    preview_df = cleaned_df[selected_cols].head(limit).copy()
    for c in preview_df.columns:
        if pd.api.types.is_numeric_dtype(preview_df[c]):
            preview_df[c] = preview_df[c].round(4)

    preview_rows = preview_df.fillna("-").to_dict(orient="records")
    final_count = int(len(cleaned_df))

    audit_summary = [
        {
            "stage": "1. Raw CSV Ingestion",
            "records": initial_rows,
            "action": "Loaded tesla_autonomous_driving_dataset.csv without modifying raw source file.",
        },
        {
            "stage": "2. Vehicle Subset Filter",
            "records": filtered_count,
            "action": f"Filtered rows where vehicle_id == '{vehicle_filter}'.",
        },
        {
            "stage": "3. Integrity & Missing Check",
            "records": final_count,
            "action": (
                f"Checked timestamps ({invalid_ts_dropped} dropped), duplicates ({dup_removed} removed), "
                f"and key telemetry metrics ({missing_removed} removed)."
            ),
        },
        {
            "stage": "4. Final Cleaned Subset",
            "records": final_count,
            "action": "Retained verified sample observations (ddof = 1) for statistics and visual inspection.",
        },
    ]

    return {
        "preview_columns": selected_cols,
        "preview_rows": preview_rows,
        "audit_summary": audit_summary,
    }