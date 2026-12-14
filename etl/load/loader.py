import pandas as pd
from pymongo import UpdateOne

from connection.connection import MongoDBConnection
from transform.silver.schema import KEY_COLUMNS

class Loader:

    def __init__(self, connection: MongoDBConnection):
        self.connection = connection

    def load_silver(self, df: pd.DataFrame):

        if df.empty:
            return

        collection = self.connection.get_collection(
            "feb_silver", "partits_nets"
        )

        collection.create_index(
            [(column, 1) for column in KEY_COLUMNS],
            unique=True
        )

        # Convert Pandas null values to Python None
        records = (
            df.astype(object)
            .where(df.notna(), None)
            .to_dict("records")
        )

        operations = [
            UpdateOne(
                {column: record[column] for column in KEY_COLUMNS},
                {"$set": record},
                upsert=True
            )
            for record in records
        ]

        return collection.bulk_write(
            operations,
            ordered=False
        )