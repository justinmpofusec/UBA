from statistics import mean, pstdev


def build_feature_windows(events, window_size=10):
    """
    Convert a list of parsed events into fixed-size behavioural windows.
    Each window becomes one ML row.
    """
    windows = []

    if not events:
        return windows

    for i in range(0, len(events), window_size):
        chunk = events[i:i + window_size]
        if len(chunk) < window_size:
            continue

        hours = [evt["timestamp"].hour for evt in chunk]
        users = [evt["user"] for evt in chunk if evt["user"]]
        ips = [evt["ip"] for evt in chunk if evt["ip"]]

        failed_logins = sum(1 for evt in chunk if evt["event_type"] == "failed_login")
        successful_logins = sum(1 for evt in chunk if evt["event_type"] == "successful_login")
        sudo_count = sum(1 for evt in chunk if evt["event_type"] == "sudo_event")
        session_open_count = sum(1 for evt in chunk if evt["event_type"] == "session_open")
        invalid_user_attempts = sum(1 for evt in chunk if evt["event_type"] == "invalid_user_attempt")
        external_ip_count = sum(evt["external_ip"] for evt in chunk)

        avg_hour = mean(hours) if hours else 0
        std_hour = pstdev(hours) if len(hours) > 1 else 0

        distinct_users = len(set(users)) if users else 0
        distinct_ips = len(set(ips)) if ips else 0

        off_hours_events = sum(1 for h in hours if h < 6 or h > 20)

        start_time = chunk[0]["timestamp"]
        end_time = chunk[-1]["timestamp"]
        duration_seconds = max((end_time - start_time).total_seconds(), 0)

        window = {
            "window_id": len(windows),
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "failed_logins": failed_logins,
            "successful_logins": successful_logins,
            "sudo_count": sudo_count,
            "session_open_count": session_open_count,
            "invalid_user_attempts": invalid_user_attempts,
            "external_ip_count": external_ip_count,
            "avg_hour": round(avg_hour, 2),
            "std_hour": round(std_hour, 2),
            "distinct_users": distinct_users,
            "distinct_ips": distinct_ips,
            "off_hours_events": off_hours_events,
            "duration_seconds": duration_seconds,
        }

        windows.append(window)

    return windows


def get_model_feature_columns():
    """
    Return the columns actually used by the ML model.
    """
    return [
        "failed_logins",
        "successful_logins",
        "sudo_count",
        "session_open_count",
        "invalid_user_attempts",
        "external_ip_count",
        "avg_hour",
        "std_hour",
        "distinct_users",
        "distinct_ips",
        "off_hours_events",
        "duration_seconds",
    ]
