from src.utils.filters import build_filters

def unique_players_pipeline(name: str | None = None):
    return [
        {"$sort": {"data": -1, "match_feb_id": -1}},
        {
            "$group": {
                "_id": "$player_feb_id",
                "player_name": {"$first": "$player_name"}
            }
        },
        {"$match": build_filters(contains={"player_name": name})},
        {"$sort": {"player_name": 1, "_id": 1}},
        {
            "$project": {
                "_id": 0,
                "player_feb_id": "$_id",
                "player_name": 1
            }
        }
    ]

def player_detail_pipeline(player_id: str):
    fields = {
        "team_count": "team_feb_id",
        "competition_count": "competition_feb_id",
        "match_count": "match_feb_id"
    }

    return [
        {"$match": {"player_feb_id": player_id}},
        {"$sort": {"data": -1, "match_feb_id": -1}},
        {
            "$group": {
                "_id": "$player_feb_id",
                "player_name": {"$first": "$player_name"},
                "seasons": {"$addToSet": "$season_id"},
                **{
                    key: {"$addToSet": f"${field}"}
                    for key, field in fields.items()
                }
            }
        },
        {
            "$project": {
                "_id": 0,
                "player_feb_id": "$_id",
                "player_name": 1,
                "seasons": 1,
                **{
                    key: {"$size": f"${key}"}
                    for key in fields
                }
            }
        }
    ]

def player_summary_pipeline(filters: dict):
    average_fields = [
        "pts", "ast", "trb", "stl", "blk", "tov"
    ]

    sum_fields = [
        "pts", "fga", "fgm", "fta",
        "3pa", "3pm", "ast", "tov"
    ]

    return [
        {"$match": filters},
        {"$sort": {"data": -1, "match_feb_id": -1}},
        {
            "$group": {
                "_id": "$player_feb_id",
                "player_name": {"$first": "$player_name"},
                "matches": {"$addToSet": "$match_feb_id"},
                **{
                    f"avg_{field}": {"$avg": f"${field}"}
                    for field in average_fields
                },
                **{
                    field: {"$sum": f"${field}"}
                    for field in sum_fields
                }
            }
        },
        {
            "$set": {
                "match_count": {"$size": "$matches"}
            }
        }
    ]