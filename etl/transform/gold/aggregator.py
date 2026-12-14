import pandas as pd

from transform.gold.schema import (
    KEY_COLUMNS,
    METADATA_COLUMNS,
    SUM_COLUMNS,
    ZONE_COLUMNS
)

class Aggregator:

    def aggregate(self, df: pd.DataFrame) -> pd.DataFrame:

        if df.empty:
            return pd.DataFrame()

        df = df.copy()

        grouped = df.groupby(KEY_COLUMNS)

        # Team metadata
        metadata = grouped[METADATA_COLUMNS].first()

        # Basic statistics
        statistics = grouped[SUM_COLUMNS].sum(min_count=1)

        # Shot zone statistics
        zones = grouped[ZONE_COLUMNS].sum(min_count=1)

        # Number of player records
        players = grouped.size().rename("player_count")

        # Shot zone coverage
        coverage = grouped[ZONE_COLUMNS].count()

        coverage = coverage.div(players, axis=0)

        coverage = coverage.add_suffix("_coverage")

        # Combine aggregated data
        result = pd.concat(
            [
                metadata,
                statistics,
                zones,
                players,
                coverage
            ],
            axis=1
        )

        return result.reset_index()