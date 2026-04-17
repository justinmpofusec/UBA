import argparse
import pandas as pd
from joblib import dump
from sklearn.ensemble import IsolationForest

from uba.feature_extractor import get_model_feature_columns


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--training-csv", required=True, help="CSV with training windows")
    parser.add_argument("--model-out", required=True, help="Path to save trained model")
    args = parser.parse_args()

    df = pd.read_csv(args.training_csv)

    feature_cols = get_model_feature_columns()
    X = df[feature_cols]

    model = IsolationForest(
        n_estimators=200,
        contamination=0.05,
        random_state=42
    )

    model.fit(X)
    dump(model, args.model_out)

    print(f"Model trained and saved to: {args.model_out}")
    print(f"Training rows used: {len(df)}")
    print("Feature columns:", feature_cols)


if __name__ == "__main__":
    main()
