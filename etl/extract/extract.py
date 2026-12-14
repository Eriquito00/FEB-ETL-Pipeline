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

    def extract(self):

        collection = self.connection.get_collection(
            "feb_db", "partits"
        )

        # Creamos un cursor para ir obteniendo documentos por lotes
        cursor = collection.find(
            {},
            {"_id": 0}
        ).sort("match_feb_id", 1).batch_size(self.batch_size)

        batch = []

        try:
            for document in cursor:

                if (
                    len(batch) >= self.batch_size
                    and document["match_feb_id"] != batch[-1]["match_feb_id"]
                ):
                    yield pd.DataFrame(batch)
                    batch = []

                batch.append(document)

            if batch:
                yield pd.DataFrame(batch)

        finally:
            cursor.close()