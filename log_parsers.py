import re
import ipaddress
from datetime import datetime
from pathlib import Path


AUTH_TIMESTAMP_RE = re.compile(r"^(?P<month>\w{3})\s+(?P<day>\d+)\s+(?P<time>\d{2}:\d{2}:\d{2})")
FAILED_RE = re.compile(r"Failed password for (invalid user )?(?P<user>\S+) from (?P<ip>\S+)")
ACCEPTED_RE = re.compile(r"Accepted password for (?P<user>\S+) from (?P<ip>\S+)")
SESSION_OPEN_RE = re.compile(r"session opened for user (?P<user>\S+)")
SUDO_RE = re.compile(r"sudo: .*USER=(?P<user>\S+)")
INVALID_USER_RE = re.compile(r"Invalid user (?P<user>\S+) from (?P<ip>\S+)")


def is_external_ip(ip: str) -> bool:
    try:
        ip_obj = ipaddress.ip_address(ip)
        return not (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_reserved
            or ip_obj.is_link_local
        )
    except ValueError:
        return False


def parse_timestamp(line: str) -> datetime | None:
    match = AUTH_TIMESTAMP_RE.match(line)
    if not match:
        return None

    month = match.group("month")
    day = int(match.group("day"))
    time_part = match.group("time")
    year = datetime.now().year

    try:
        return datetime.strptime(f"{year} {month} {day} {time_part}", "%Y %b %d %H:%M:%S")
    except ValueError:
        return None


def parse_auth_log(log_path: str):
    """
    Parse Ubuntu auth.log and return a list of structured event dictionaries.
    """
    events = []

    path = Path(log_path)
    if not path.exists():
        raise FileNotFoundError(f"Log file not found: {log_path}")

    with open(path, "r", errors="ignore") as f:
        for line in f:
            line = line.strip()
            ts = parse_timestamp(line)
            if ts is None:
                continue

            event = {
                "timestamp": ts,
                "event_type": None,
                "user": None,
                "ip": None,
                "external_ip": 0,
                "raw_line": line,
            }

            failed = FAILED_RE.search(line)
            accepted = ACCEPTED_RE.search(line)
            session_open = SESSION_OPEN_RE.search(line)
            sudo_evt = SUDO_RE.search(line)
            invalid_user = INVALID_USER_RE.search(line)

            if failed:
                event["event_type"] = "failed_login"
                event["user"] = failed.group("user")
                event["ip"] = failed.group("ip")

            elif accepted:
                event["event_type"] = "successful_login"
                event["user"] = accepted.group("user")
                event["ip"] = accepted.group("ip")

            elif session_open:
                event["event_type"] = "session_open"
                event["user"] = session_open.group("user")

            elif sudo_evt:
                event["event_type"] = "sudo_event"
                event["user"] = sudo_evt.group("user")

            elif invalid_user:
                event["event_type"] = "invalid_user_attempt"
                event["user"] = invalid_user.group("user")
                event["ip"] = invalid_user.group("ip")

            else:
                continue

            if event["ip"] and is_external_ip(event["ip"]):
                event["external_ip"] = 1

            events.append(event)

    events.sort(key=lambda x: x["timestamp"])
    return events
