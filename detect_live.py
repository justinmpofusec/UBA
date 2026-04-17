import argparse
import pandas as pd
from joblib import load

from uba.log_parsers import parse_auth_log
from uba.feature_extractor import build_feature_windows, get_model_feature_columns
from uba.alerting import format_alert, save_alerts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, help="Path to trained model")
    parser.add_argument("--auth-log", required=True, help="Path to auth.log file for scoring")
    parser.add_argument("--window-size", type=int, default=10, help="Events per window")
    parser.add_argument("--scored-csv", default="data/scored_windows.csv", help="Output scored CSV")
    parser.add_argument("--alerts-out", default="results/alerts.txt", help="Output alert text file")
    args = parser.parse_args()

    model = load(args.model)

    events = parse_auth_log(args.auth_log)
    windows = build_feature_windows(events, window_size=args.window_size)

    if not windows:
        print("No windows created from log file.")
        return

    df = pd.DataFrame(windows)
    feature_cols = get_model_feature_columns()
    X = df[feature_cols]

    preds = model.predict(X)              # -1 anomaly, 1 normal
    scores = model.decision_function(X)   # lower = more suspicious

    df["prediction"] = preds
    df["anomaly_score"] = scores
    df.to_csv(args.scored_csv, index=False)

    alert_lines = []
    for _, row in df.iterrows():
        if row["prediction"] == -1:
            alert_line = format_alert(row.to_dict(), row["anomaly_score"])
            alert_lines.append(alert_line)
            print(alert_line)

    save_alerts(alert_lines, args.alerts_out)

    print(f"\nScored windows saved to: {args.scored_csv}")
    print(f"Alerts saved to: {args.alerts_out}")
    print(f"Total windows scored: {len(df)}")
    print(f"Anomalies detected: {len(alert_lines)}")


if __name__ == "__main__":
    main()
