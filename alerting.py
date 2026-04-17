from pathlib import Path


def format_alert(window: dict, score: float) -> str:
    return (
        f"[ALERT] Window {window['window_id']} | "
        f"{window['start_time']} -> {window['end_time']} | "
        f"Score={score:.4f} | "
        f"Failed={window['failed_logins']} | "
        f"Success={window['successful_logins']} | "
        f"Sudo={window['sudo_count']} | "
        f"InvalidUser={window['invalid_user_attempts']} | "
        f"ExternalIP={window['external_ip_count']} | "
        f"OffHours={window['off_hours_events']}"
    )


def save_alerts(alert_lines, output_path="results/alerts.txt"):
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w") as f:
        for line in alert_lines:
            f.write(line + "\n")
