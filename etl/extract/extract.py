import pandas as pd

from connection.connection import MongoDBConnection

class Extractor:

    def __init__(
        self,
        connection: MongoDBConnection,
        batch_size: int = 5000
    ):
        """Crear un extractor

        Args:
            connection (MongoDBConnection): Conexion de MongoDB
            batch_size (int, optional): Tamaño del lote aproximadamente. Defaults to 5000.
        """
        self.connection = connection
        self.batch_size = batch_size

    def extract(
        self,
        database: str = "feb_db",
        collection_name: str = "partits"
    ):

        collection = self.connection.get_collection(
            database,
            collection_name
        )

        cursor = (
            collection.find({}, {"_id": 0})
            .sort("match_feb_id", 1)
            .batch_size(self.batch_size)
        )

        batch = []
        current_match_id = None

        try:
            for document in cursor:

                match_id = document.get("match_feb_id")

                if (
                    len(batch) >= self.batch_size
                    and match_id != current_match_id
                ):
                    yield pd.DataFrame(batch)
                    batch = []

                batch.append(document)
                current_match_id = match_id

            if batch:
                yield pd.DataFrame(batch)

        finally:
            cursor.close()