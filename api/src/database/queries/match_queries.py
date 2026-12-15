def matches_pipeline(filters: dict):
    metadata_fields = [
        "competition_feb_id",
        "competition_name",
        "season_id",
        "data"
    ]

    return [
        {"$match": filters},
        {"$sort": {"local": -1, "team_feb_id": 1}},
        {
            "$group": {
                "_id": "$match_feb_id",
                **{
                    field: {"$first": f"${field}"}
                    for field in metadata_fields
                },
                "teams": {
                    "$push": {
                        "team_feb_id": "$team_feb_id",
                        "team_name": "$team_name",
                        "pts": "$pts",
                        "local": "$local"
                    }
                }
            }
        },
        {
            "$set": {
                "match_feb_id": "$_id"
            }
        },
        {"$project": {"_id": 0}},
        {"$sort": {"data": -1, "match_feb_id": 1}}
    ]