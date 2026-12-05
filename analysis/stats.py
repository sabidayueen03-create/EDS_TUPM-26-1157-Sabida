import numpy as np
import pandas as pd


def compute_variable_stats(series: pd.Series, ddof: int = 1) -> dict:
    """Compute sample (ddof=1) statistics with NumPy; never fabricate zeros on invalid data."""
    clean = pd.to_numeric(series, errors="coerce").dropna().to_numpy(dtype=float)
    n = int(clean.size)
    if n < 2:
        raise ValueError(f"Insufficient observations (n={n}) to compute variance and standard deviation.")

    mean_val = float(np.mean(clean))
    median_val = float(np.median(clean))
    std_val = float(np.std(clean, ddof=ddof))
    var_val = float(np.var(clean, ddof=ddof))
    q25, q75 = [float(x) for x in np.percentile(clean, [25, 75])]
    iqr_val = float(q75 - q25)
    min_val = float(np.min(clean))
    max_val = float(np.max(clean))
    data_range = float(max_val - min_val)

    # Adjusted Fisher-Pearson sample skewness
    if std_val == 0.0:
        skew_val = 0.0
    else:
        centered = (clean - mean_val) / std_val
        skew_val = float((n / ((n - 1) * (n - 2))) * np.sum(centered ** 3)) if n > 2 else 0.0

    # Reproducible 1.5 * IQR outlier rule
    lower_fence = q25 - 1.5 * iqr_val
    upper_fence = q75 + 1.5 * iqr_val
    outlier_mask = (clean < lower_fence) | (clean > upper_fence)

    return {
        "n": n,
        "ddof": ddof,
        "mean": round(mean_val, 4),
        "median": round(median_val, 4),
        "std": round(std_val, 4),
        "variance": round(var_val, 4),
        "q25": round(q25, 4),
        "q75": round(q75, 4),
        "iqr": round(iqr_val, 4),
        "min": round(min_val, 4),
        "max": round(max_val, 4),
        "range": round(data_range, 4),
        "skewness": round(skew_val, 4),
        "lower_fence": round(lower_fence, 4),
        "upper_fence": round(upper_fence, 4),
        "outlier_count": int(np.sum(outlier_mask)),
    }


def compute_pearson_correlation(x_series: pd.Series, y_series: pd.Series) -> dict:
    """Compute Pearson correlation coefficient r with constant-variable protection."""
    df_pair = pd.DataFrame({
        "x": pd.to_numeric(x_series, errors="coerce"),
        "y": pd.to_numeric(y_series, errors="coerce"),
    }).dropna()

    if len(df_pair) < 2:
        raise ValueError("At least 2 valid paired observations are required for correlation.")

    x = df_pair["x"].to_numpy(dtype=float)
    y = df_pair["y"].to_numpy(dtype=float)

    if np.std(x, ddof=1) == 0.0 or np.std(y, ddof=1) == 0.0:
        raise ValueError("Cannot compute Pearson correlation when one of the variables is constant.")

    r_val = float(np.corrcoef(x, y)[0, 1])
    return {
        "n_pairs": int(len(df_pair)),
        "pearson_r": round(r_val, 4),
        "r_squared": round(r_val ** 2, 4),
    }


def compute_group_comparison(df: pd.DataFrame, group_col: str, metric_col: str) -> list[dict]:
    """Compare driving conditions (e.g., Urban_Curve vs Highway_Straight)."""
    results = []
    for grp_name, grp_df in df.groupby(group_col, dropna=True):
        vals = pd.to_numeric(grp_df[metric_col], errors="coerce").dropna().to_numpy(dtype=float)
        if vals.size == 0:
            continue
        results.append({
            "group": str(grp_name),
            "n": int(vals.size),
            "mean": round(float(np.mean(vals)), 4),
            "median": round(float(np.median(vals)), 4),
            "std": round(float(np.std(vals, ddof=1)), 4) if vals.size > 1 else None,
            "iqr": round(float(np.percentile(vals, 75) - np.percentile(vals, 25)), 4),
        })
    return results