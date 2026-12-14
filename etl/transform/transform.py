import pandas as pd

from audit.audit import AuditLogger
from transform.silver.normalizer import Normalizer
from transform.silver.validator import Validator
from transform.gold.aggregator import Aggregator
from transform.gold.metrics import Metrics

from transform.silver.shot_zones import ShotZoneProcessor
from transform.silver.schema import KEY_COLUMNS, ZONE_COLUMNS

class Transformer:

    def __init__(self, audit: AuditLogger):
        self.normalizer = Normalizer(audit)
        self.validator = Validator(audit)
        self.shot_zones = ShotZoneProcessor(audit)
        self.aggregator = Aggregator()
        self.metrics = Metrics()

    def transform_silver(self, batch: pd.DataFrame) -> pd.DataFrame:

        df = self.normalizer.normalize(batch)

        if df.empty:
            return df

        df = self.normalizer.convert_types(df)

        df = self.validator.remove_duplicates(df)
        df = self.validator.validate_matches(df)
        df = self.validator.validate_shots(df)
        df = self.validator.validate_points(df)
        df = self.validator.validate_minutes(df)

        if df.empty:
            return df

        # Process shot zones
        df_zones = self.shot_zones.process(batch)

        if not df_zones.empty:

            df = df.merge(
                df_zones,
                on=KEY_COLUMNS,
                how="left",
                validate="one_to_one"
            )

        for column in ZONE_COLUMNS:

            if column not in df.columns:
                df[column] = pd.NA

            df[column] = df[column].astype("Int64")

        df = self.shot_zones.prioritize_original_regions(df)

        return df

    def transform_gold(self, batch: pd.DataFrame) -> pd.DataFrame:

        df = self.aggregator.aggregate(batch)

        if df.empty:
            return df

        df = self.metrics.calculate(df)

        return df