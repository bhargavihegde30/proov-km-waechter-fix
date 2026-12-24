# log_util.py
# A small homemade logger.

import time

LOG_LINES: list[str] = []  # global state, shared by everyone who imports this


def log(message: str) -> None:
    """Print a timestamped line and keep it for the next flush."""
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {message}"
    LOG_LINES.append(line)
    print(line)


def flush_log(path: str) -> None:
    """Append the collected lines to the file at path and clear them."""
    with open(path, "a", encoding="utf-8") as f:
        f.writelines(line + "\n" for line in LOG_LINES)
    LOG_LINES.clear()
