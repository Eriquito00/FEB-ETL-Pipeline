def parse_audit_line(line: str) -> dict:
    parts = line.strip().split(" | ", 2)

    if len(parts) != 3:
        return {}

    timestamp, level, details = parts

    record = {
        "timestamp": timestamp,
        "level": level
    }

    for part in details.split(" | "):

        key, separator, value = part.partition(": ")

        if separator:
            record[key.lower()] = value

    return record