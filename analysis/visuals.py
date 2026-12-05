from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px


def generate_static_graphs(df: pd.DataFrame, static_dir: Path) -> dict[str, str]:
    """Generate 3 distinct static graphs for AUT-04 and save as PNGs."""
    static_dir.mkdir(parents=True, exist_ok=True)

    # 1. Angle-Speed Scatter Plot (Absolute Steering Angle vs Vehicle Speed)
    fig1, ax1 = plt.subplots(figsize=(7.5, 4.5), dpi=150)
    for cond, sub in df.groupby("road_condition"):
        ax1.scatter(sub["vehicle_speed_mps"], sub["abs_steering_deg"], label=str(cond), s=60, alpha=0.85)
    ax1.set_title("AUT-04: Steering Magnitude vs. Vehicle Speed (TRIP-01)")
    ax1.set_xlabel("Vehicle Speed (m/s)")
    ax1.set_ylabel("Absolute Steering Angle (deg)")
    ax1.legend(title="Road Condition")
    ax1.grid(True, linestyle="--", alpha=0.4)
    fig1.tight_layout()
    p1 = "aut04_angle_speed_scatter.png"
    fig1.savefig(static_dir / p1)
    plt.close(fig1)

    # 2. Condition Boxplot (Vehicle Speed across Road Conditions)
    fig2, ax2 = plt.subplots(figsize=(7.5, 4.5), dpi=150)
    groups = [g["vehicle_speed_mps"].to_numpy() for _, g in df.groupby("road_condition")]
    labels = [str(k) for k, _ in df.groupby("road_condition")]
    ax2.boxplot(groups, tick_labels=labels, patch_artist=True)
    ax2.set_title("AUT-04: Vehicle Speed Distribution by Road Condition")
    ax2.set_xlabel("Road Condition")
    ax2.set_ylabel("Vehicle Speed (m/s)")
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    fig2.tight_layout()
    p2 = "aut04_trip_speed_boxplot.png"
    fig2.savefig(static_dir / p2)
    plt.close(fig2)

    # 3. Histogram of Signed Steering Angle (deg)
    fig3, ax3 = plt.subplots(figsize=(7.5, 4.5), dpi=150)
    ax3.hist(df["steering_angle_deg"], bins=9, color="#38bdf8", edgecolor="#0f172a", alpha=0.88)
    ax3.set_title("AUT-04: Signed Steering Angle Distribution (TRIP-01)")
    ax3.set_xlabel("Steering Angle (deg) [- Left / + Right]")
    ax3.set_ylabel("Observation Count")
    ax3.grid(axis="y", linestyle="--", alpha=0.4)
    fig3.tight_layout()
    p3 = "aut04_steering_dist_hist.png"
    fig3.savefig(static_dir / p3)
    plt.close(fig3)

    return {
        "scatter": p1,
        "boxplot": p2,
        "histogram": p3,
    }


def generate_animations(df: pd.DataFrame, anim_dir: Path) -> dict[str, str]:
    """Generate 2 self-contained playable HTML animations with Play/Pause controls."""
    anim_dir.mkdir(parents=True, exist_ok=True)
    ordered = df.sort_values("timestamp").copy()
    ordered["frame_step"] = np.arange(1, len(ordered) + 1)

    # Animation 1: Chronological Driving Segment Reveal (Steering Angle & Speed over Time)
    frames_1 = []
    for k in range(1, len(ordered) + 1):
        sub = ordered.iloc[:k]
        frames_1.append(
            go.Frame(
                name=str(k),
                data=[
                    go.Scatter(
                        x=sub["timestamp_str"],
                        y=sub["steering_angle_deg"],
                        mode="lines+markers",
                        name="Steering Angle (deg)",
                    ),
                    go.Scatter(
                        x=sub["timestamp_str"],
                        y=sub["vehicle_speed_mps"],
                        mode="lines+markers",
                        name="Vehicle Speed (m/s)",
                    ),
                ],
                layout=go.Layout(title_text=f"AUT-04 Driving Segment Progression (Sample {k}/{len(ordered)})"),
            )
        )

    y_min = float(min(ordered["steering_angle_deg"].min(), ordered["vehicle_speed_mps"].min())) - 5.0
    y_max = float(max(ordered["steering_angle_deg"].max(), ordered["vehicle_speed_mps"].max())) + 5.0

    fig_anim1 = go.Figure(
        data=[
            go.Scatter(
                x=ordered["timestamp_str"].iloc[:1],
                y=ordered["steering_angle_deg"].iloc[:1],
                mode="lines+markers",
                name="Steering Angle (deg)",
            ),
            go.Scatter(
                x=ordered["timestamp_str"].iloc[:1],
                y=ordered["vehicle_speed_mps"].iloc[:1],
                mode="lines+markers",
                name="Vehicle Speed (m/s)",
            ),
        ],
        layout=go.Layout(
            title="AUT-04 Driving Segment Reveal: Steering Angle (deg) & Speed (m/s)",
            xaxis=dict(title="Timestamp", range=[ordered["timestamp_str"].iloc[0], ordered["timestamp_str"].iloc[-1]]),
            yaxis=dict(title="Magnitude (deg or m/s)", range=[y_min, y_max]),
            updatemenus=[
                dict(
                    type="buttons",
                    showactive=False,
                    y=1.16,
                    x=0.0,
                    buttons=[
                        dict(label="Play", method="animate", args=[None, {"frame": {"duration": 350, "redraw": True}, "fromcurrent": True}]),
                        dict(label="Pause", method="animate", args=[[None], {"frame": {"duration": 0, "redraw": False}, "mode": "immediate"}]),
                    ],
                )
            ],
        ),
        frames=frames_1,
    )
    anim1_file = "aut04_driving_segment_anim.html"
    fig_anim1.write_html(str(anim_dir / anim1_file), include_plotlyjs="cdn", auto_play=False)

    # Animation 2: Operating Condition Comparison Across Observation Frames
    fig_anim2 = px.scatter(
        ordered,
        x="vehicle_speed_mps",
        y="abs_steering_deg",
        animation_frame="frame_step",
        color="road_condition",
        range_x=[0, float(ordered["vehicle_speed_mps"].max()) * 1.15],
        range_y=[0, float(ordered["abs_steering_deg"].max()) * 1.15],
        title="AUT-04 Steering Magnitude vs. Speed Across Driving Frames",
        labels={
            "vehicle_speed_mps": "Vehicle Speed (m/s)",
            "abs_steering_deg": "Absolute Steering Angle (deg)",
            "road_condition": "Road Condition",
            "frame_step": "Observation Frame",
        },
    )
    fig_anim2.update_traces(marker=dict(size=13))
    fig_anim2.update_layout(
        updatemenus=[
            dict(
                type="buttons",
                showactive=False,
                buttons=[
                    dict(label="Play", method="animate", args=[None, {"frame": {"duration": 400, "redraw": True}, "fromcurrent": True}]),
                    dict(label="Pause", method="animate", args=[[None], {"frame": {"duration": 0, "redraw": False}, "mode": "immediate"}]),
                ],
            )
        ]
    )
    anim2_file = "aut04_condition_cumul_anim.html"
    fig_anim2.write_html(str(anim_dir / anim2_file), include_plotlyjs="cdn", auto_play=False)

    return {
        "segment_anim": anim1_file,
        "condition_anim": anim2_file,
    }