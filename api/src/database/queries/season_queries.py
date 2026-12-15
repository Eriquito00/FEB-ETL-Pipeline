def season_detail_pipeline(season_id: str):
    fields = {
        "competition_count": "competition_feb_id",
        "team_count": "team_feb_id",
        "player_count": "player_feb_id",
        "match_count": "match_feb_id"
    }

    return [
        {"$match": {"season_id": season_id}},
        {
            "$group": {
                "_id": "$season_id",
                **{
                    key: {"$addToSet": f"${field}"}
                    for key, field in fields.items()
                }
            }
        },
        {
            "$project": {
                "_id": 0,
                "season_id": "$_id",
                **{
                    key: {"$size": f"${key}"}
                    for key in fields
                }
            }
        }
    ]