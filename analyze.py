# analyze.py
# SUMMARY: Breakdowns are predicted by km_since_service (strongest, r=0.40), then avg_daily_km
# (r=0.25) and load_factor (r=0.22): cars that are overdue, driven hard and heavily loaded fail.
# Total odometer_km (r=0.00) and age_years (r=-0.00) do NOT separate the groups: both groups
# average ~53,000 km and ~5.9 years, so "old, high-mileage cars break down" is not in this data.
#
# fleet_history.csv has one row per car (120 of them) and a "broke_down" column (1 = it later
# broke down). Run `python analyze.py` to see the comparison and the cars ranked by risk.

import pandas as pd

FEATURES = ["odometer_km", "km_since_service", "avg_daily_km", "load_factor", "age_years"]
MIN_CORRELATION = 0.15  # below this a column is treated as not separating the groups


def load_history(path: str = "fleet_history.csv") -> pd.DataFrame:
    """Load the labelled fleet history."""
    return pd.read_csv(path)


def compare_groups(df: pd.DataFrame) -> pd.DataFrame:
    """Return the mean of each factor per group, plus its correlation with broke_down."""
    table = df.groupby("broke_down")[FEATURES].mean().T
    table.columns = ["mean_ok", "mean_broke_down"]
    table["correlation"] = df[FEATURES].corrwith(df["broke_down"])
    return table.round(3)


def risk_scores(df: pd.DataFrame, weights: pd.Series) -> pd.Series:
    """Score each car 0-100: a correlation-weighted blend of the percentile ranks of its factors."""
    ranks = df[list(weights.index)].rank(pct=True)
    blended = (ranks * weights).sum(axis=1) / weights.sum()
    return ((blended - blended.min()) / (blended.max() - blended.min()) * 100).round(1)


def main() -> None:
    df = load_history()
    comparison = compare_groups(df)
    print("Group comparison (broke_down = 0 vs 1):")
    print(comparison.to_string())

    useful = comparison["correlation"][comparison["correlation"] >= MIN_CORRELATION]
    print(f"\nFactors used for the score: {', '.join(useful.index)}")
    ignored = [f for f in FEATURES if f not in useful.index]
    print(f"Factors that do not separate the groups: {', '.join(ignored)}")

    df["risk"] = risk_scores(df, useful)
    print(f"\nMean risk: broke down {df.loc[df.broke_down == 1, 'risk'].mean():.1f}, "
          f"did not {df.loc[df.broke_down == 0, 'risk'].mean():.1f}")

    ranked = df.sort_values("risk", ascending=False)
    print("\nCars ranked by breakdown risk (highest first):")
    print(ranked[["car_id", "risk", "km_since_service", "avg_daily_km", "load_factor"]]
          .to_string(index=False))


if __name__ == "__main__":
    main()
