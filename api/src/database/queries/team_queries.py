from src.utils.filters import build_filters

def unique_teams_pipeline(name: str | None = None):
    return [
        {"$sort": {"data": -1, "match_feb_id": -1}},
        {
            "$group": {
                "_id": "$team_feb_id",
                "team_name": {"$first": "$team_name"}
            }
        },
        {"$match": build_filters(contains={"team_name": name})},
        {"$sort": {"team_name": 1, "_id": 1}},
        {
            "$project": {
                "_id": 0,
                "team_feb_id": "$_id",
                "team_name": 1
            }
        }
    ]

def team_detail_pipeline(team_id: str):
    return [
        {"$match": {"team_feb_id": team_id}},
        {"$sort": {"data": -1, "match_feb_id": -1}},
        {
            "$group": {
                "_id": "$team_feb_id",
                "team_name": {"$first": "$team_name"},
                "seasons": {"$addToSet": "$season_id"},
                "competitions": {"$addToSet": "$competition_feb_id"},
                "matches": {"$addToSet": "$match_feb_id"}
            }
        },
        {
            "$project": {
                "_id": 0,
                "team_feb_id": "$_id",
                "team_name": 1,
                "seasons": 1,
                "competition_count": {"$size": "$competitions"},
                "match_count": {"$size": "$matches"}
            }
        }
    ]

def team_summary_pipeline(filters: dict):
    return [
        {"$match": filters},
        {"$sort": {"data": -1, "match_feb_id": -1}},
        {
            "$group": {
                "_id": "$team_feb_id",
                "team_name": {"$first": "$team_name"},
                "match_count": {"$sum": 1},
                "avg_pts": {"$avg": "$pts"},
                "avg_poss": {"$avg": "$poss"},
                **{
                    field: {"$sum": f"${field}"}
                    for field in [
                        "pts", "poss", "fga", "fgm",
                        "fta", "3pa", "3pm", "ast", "tov"
                    ]
                }
            }
        }
    ]