import argparse
import pandas as pd

from uba.log_parsers import parse_auth_log
from uba.feature_extractor import build_feature_windows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--auth-log", required=True, help="Path to auth.log file")
    parser.add_argument("--output-csv", required=True, help="Output CSV file")
    parser.add_argument("--window-size", type=int, default=10, help="Events per window")
    args = parser.parse_args()

    events = parse_auth_log(args.auth_log)
    windows = build_feature_windows(events, window_size=args.window_size)

    df = pd.DataFrame(windows)
    df.to_csv(args.output_csv, index=False)

    print(f"Training data written to: {args.output_csv}")
    print(f"Events parsed: {len(events)}")
    print(f"Windows created: {len(df)}")


if __name__ == "__main__":
    main()
