import argparse

from time import perf_counter

from connection.connection import MongoDBConnection
from extract.extract import Extractor
from transform.transform import Transformer
from audit.audit import AuditLogger
from load.loader import Loader


def run_pipeline(mongo, transformer, loader, layer):

    start = perf_counter()

    if layer == "silver":
        database = "feb_db"
        collection = "partits"
        batch_size = 500
        transform = transformer.transform_silver
        load = loader.load_silver

    else:
        database = "feb_silver"
        collection = "partits_nets"
        batch_size = 10000
        transform = transformer.transform_gold
        load = loader.load_gold

    extractor = Extractor(mongo, batch_size=batch_size)

    total_extracted = 0
    total_transformed = 0
    total_inserted = 0
    total_matched = 0
    total_modified = 0

    batches = extractor.extract(database, collection)

    try:
        for index, batch in enumerate(batches, start=1):

            df = transform(batch)
            result = load(df)

            total_extracted += len(batch)
            total_transformed += len(df)

            if result is not None:
                total_inserted += result.upserted_count
                total_matched += result.matched_count
                total_modified += result.modified_count

            print(
                f"Batch {index} | "
                f"Extracted: {len(batch)} | "
                f"Transformed: {len(df)}"
            )

    finally:
        batches.close()

    print(f"\n--- {layer.upper()} ETL SUMMARY ---")
    print(f"Extracted records: {total_extracted}")
    print(f"Transformed records: {total_transformed}")
    print(f"Inserted: {total_inserted}")
    print(f"Matched: {total_matched}")
    print(f"Modified: {total_modified}")
    print(f"Execution time: {perf_counter() - start:.2f}s")


def main():

    parser = argparse.ArgumentParser(
        description="FEB ETL Pipeline"
    )

    parser.add_argument(
        "--layer",
        choices=["silver", "gold", "all"],
        default="all"
    )

    args = parser.parse_args()

    mongo = MongoDBConnection()

    try:
        mongo.connect()

        audit = AuditLogger()
        transformer = Transformer(audit)
        loader = Loader(mongo)

        if args.layer in ["silver", "all"]:
            run_pipeline(mongo, transformer, loader, "silver")

        if args.layer in ["gold", "all"]:
            run_pipeline(mongo, transformer, loader, "gold")

    finally:
        mongo.close()


if __name__ == "__main__":
    main()