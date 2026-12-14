import pandas as pd

from pymongo import UpdateOne
from connection.connection import MongoDBConnection

from transform.silver.schema import KEY_COLUMNS as SILVER_KEYS
from transform.gold.schema import KEY_COLUMNS as GOLD_KEYS

class Loader:

    def __init__(self, connection: MongoDBConnection):
        self.connection = connection

    def _load(
        self,
        df: pd.DataFrame,
        database: str,
        collection_name: str,
        key_columns: list
    ):

        if df.empty:
            return

        collection = self.connection.get_collection(
            database,
            collection_name
        )

        collection.create_index(
            [(column, 1) for column in key_columns],
            unique=True
        )

        records = (
            df.astype(object)
            .where(df.notna(), None)
            .to_dict("records")
        )

        operations = [
            UpdateOne(
                {
                    column: record[column]
                    for column in key_columns
                },
                {"$set": record},
                upsert=True
            )
            for record in records
        ]

        return collection.bulk_write(
            operations,
            ordered=False
        )

    def load_silver(self, df: pd.DataFrame):

        return self._load(
            df,
            "feb_silver",
            "partits_nets",
            SILVER_KEYS
        )

    def load_gold(self, df: pd.DataFrame):

        return self._load(
            df,
            "feb_gold",
            "equips_stats",
            GOLD_KEYS
        )