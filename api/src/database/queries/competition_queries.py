COMPETITIONS_PIPELINE = [
    {
        "$group": {
            "_id": "$competition_feb_id",
            "competition_name": {
                "$first": "$competition_name"
            }
        }
    },
    {
        "$sort": {
            "competition_name": 1,
            "_id": 1
        }
    },
    {
        "$project": {
            "_id": 0,
            "competition_feb_id": "$_id",
            "competition_name": 1
        }
    }
]

def competition_detail_pipeline(competition_id: str):
    return [
        {"$match": {"competition_feb_id": competition_id}},
        {
            "$group": {
                "_id": "$competition_feb_id",
                "competition_name": {"$first": "$competition_name"},
                "seasons": {"$addToSet": "$season_id"},
                "teams": {"$addToSet": "$team_feb_id"},
                "players": {"$addToSet": "$player_feb_id"},
                "matches": {"$addToSet": "$match_feb_id"}
            }
        },
        {
            "$project": {
                "_id": 0,
                "competition_feb_id": "$_id",
                "competition_name": 1,
                "seasons": 1,
                "team_count": {"$size": "$teams"},
                "player_count": {"$size": "$players"},
                "match_count": {"$size": "$matches"}
            }
        }
    ]