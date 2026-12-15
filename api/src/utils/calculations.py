def safe_divide(
    numerator: float | None,
    denominator: float | None
) -> float | None:
    if numerator is None or denominator is None or denominator <= 0:
        return None

    return numerator / denominator

def calculate_shooting_metrics(stats: dict) -> dict:
    return {
        "efg": safe_divide(
            stats["fgm"] + 0.5 * stats["3pm"],
            stats["fga"]
        ),
        "ts": safe_divide(
            stats["pts"],
            2 * (stats["fga"] + 0.44 * stats["fta"])
        ),
        "three_pct": safe_divide(
            stats["3pm"],
            stats["3pa"]
        )
    }

def calculate_player_metrics(stats: dict) -> dict:
    return {
        **calculate_shooting_metrics(stats),
        "ast_tov": safe_divide(
            stats["ast"],
            stats["tov"]
        )
    }

def calculate_team_metrics(stats: dict) -> dict:
    return {
        **calculate_player_metrics(stats),
        "ortg": safe_divide(
            100 * stats["pts"],
            stats["poss"]
        )
    }