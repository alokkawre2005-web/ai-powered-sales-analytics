"""Feature preparation and prediction for the Phase 5 random forest."""

from pathlib import Path

import joblib
import pandas as pd

NUMERIC_FEATURES = ["Quantity", "Discount", "Year", "Month"]
CATEGORICAL_FEATURES = ["Segment", "Category", "Sub-Category", "Region"]


def prepare_features(orders: pd.DataFrame) -> pd.DataFrame:
    """Build checkout features for each order line."""
    required = ["Order Date", "Quantity", "Discount", *CATEGORICAL_FEATURES]
    missing = sorted(set(required) - set(orders.columns))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    dates = pd.to_datetime(orders["Order Date"], errors="raise")
    if dates.isna().any():
        raise ValueError("Order Date cannot be missing")
    features = orders[["Quantity", "Discount", *CATEGORICAL_FEATURES]].copy()
    features[["Quantity", "Discount"]] = features[["Quantity", "Discount"]].apply(pd.to_numeric, errors="raise")
    features["Year"] = dates.dt.year
    features["Month"] = dates.dt.month
    # Keep missing categories compatible with the pipeline's imputer.
    features[CATEGORICAL_FEATURES] = features[CATEGORICAL_FEATURES].astype(object).where(
        features[CATEGORICAL_FEATURES].notna(), float("nan")
    )
    return features[NUMERIC_FEATURES + CATEGORICAL_FEATURES]


def predict_sales(orders: pd.DataFrame, model_path: str | Path | None = None) -> pd.Series:
    """Predict sales per line using the locally saved, trusted pipeline."""
    path = Path(model_path) if model_path else Path(__file__).with_name("sales_forest.joblib")
    model = joblib.load(path)
    return pd.Series(model.predict(prepare_features(orders)), index=orders.index, name="predicted_sales")
