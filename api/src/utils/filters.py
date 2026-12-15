import re

def build_filters(
    exact: dict | None = None,
    contains: dict | None = None
) -> dict:
    filters = {
        key: value
        for key, value in (exact or {}).items()
        if value is not None
    }

    for key, value in (contains or {}).items():
        if value:
            filters[key] = {
                "$regex": re.escape(value),
                "$options": "i"
            }

    return filters