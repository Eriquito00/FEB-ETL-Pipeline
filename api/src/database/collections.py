from src.database.connection import mongo

def silver_players():
    return mongo.get_collection(
        "feb_silver", "partits_nets"
    )


def gold_teams():
    return mongo.get_collection(
        "feb_gold", "equips_stats"
    )