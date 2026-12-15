def safe_ratio(numerator, denominator):
    return {
        "$cond": [
            {"$gt": [denominator, 0]},
            {"$divide": [numerator, denominator]},
            None
        ]
    }

AVERAGE_METRICS = {
    "pts", "ast", "trb", "stl", "blk", "poss"
}

RATIO_METRICS = {
    "efg": safe_ratio(
        {"$add": ["$fgm", {"$multiply": [0.5, "$3pm"]}]},
        "$fga"
    ),
    "ts": safe_ratio(
        "$pts",
        {
            "$multiply": [
                2,
                {"$add": ["$fga", {"$multiply": [0.44, "$fta"]}]}
            ]
        }
    ),
    "ortg": safe_ratio(
        {"$multiply": [100, "$pts"]},
        "$poss"
    ),
    "ast_tov": safe_ratio("$ast", "$tov"),
    "three_pct": safe_ratio("$3pm", "$3pa")
}

def ranking_pipeline(
    entity: str,
    metric: str,
    filters: dict,
    min_matches: int
):
    id_field = f"{entity}_feb_id"
    name_field = f"{entity}_name"

    fields = [
        "pts", "ast", "trb", "stl", "blk",
        "fga", "fgm", "fta", "3pa", "3pm", "tov"
    ]

    if entity == "team":
        fields.append("poss")

    if metric in AVERAGE_METRICS:
        expression = safe_ratio(f"${metric}", "$match_count")
    else:
        expression = RATIO_METRICS[metric]

    return [
        {"$match": filters},
        {"$sort": {"data": -1, "match_feb_id": -1}},
        {
            "$group": {
                "_id": f"${id_field}",
                "entity_name": {"$first": f"${name_field}"},
                "matches": {"$addToSet": "$match_feb_id"},
                **{
                    field: {"$sum": f"${field}"}
                    for field in fields
                }
            }
        },
        {
            "$set": {
                "match_count": {"$size": "$matches"}
            }
        },
        {
            "$match": {
                "match_count": {"$gte": min_matches}
            }
        },
        {
            "$set": {
                "value": expression
            }
        },
        {
            "$match": {
                "value": {"$ne": None}
            }
        },
        {"$sort": {"value": -1, "_id": 1}},
        {
            "$project": {
                "_id": 0,
                "entity_id": "$_id",
                "entity_name": 1,
                "match_count": 1,
                "value": 1,
                "metric": {"$literal": metric}
            }
        }
    ]