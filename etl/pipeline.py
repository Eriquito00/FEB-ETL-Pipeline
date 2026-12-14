from connection.connection import MongoDBConnection
from extract.extract import Extractor
from transform.transform import Transformer
from audit.audit import AuditLogger
from load.loader import Loader

from time import perf_counter


def main():

    start = perf_counter()
    mongo = MongoDBConnection()

    try:
        mongo.connect()

        audit = AuditLogger()
        extractor = Extractor(mongo, batch_size=500)
        transformer = Transformer(audit)
        loader = Loader(mongo)

        total_bronze = 0
        total_silver = 0
        total_inserted = 0
        total_matched = 0
        total_modified = 0

        batches = extractor.extract()

        try:
            for index, batch in enumerate(batches, start=1):

                df_silver = transformer.transform_silver(batch)
                result = loader.load_silver(df_silver)

                total_bronze += len(batch)
                total_silver += len(df_silver)

                if result is not None:
                    total_inserted += result.upserted_count
                    total_matched += result.matched_count
                    total_modified += result.modified_count

                print(
                    f"Batch {index} | "
                    f"Bronze: {len(batch)} | "
                    f"Silver: {len(df_silver)}"
                )

        finally:
            batches.close()

        print("\n--- SILVER ETL SUMMARY ---")
        print(f"Bronze documents: {total_bronze}")
        print(f"Silver records: {total_silver}")
        print(f"Inserted: {total_inserted}")
        print(f"Matched: {total_matched}")
        print(f"Modified: {total_modified}")
        print(f"Execution time: {perf_counter() - start:.2f}s")

    finally:
        mongo.close()


if __name__ == "__main__":
    main()