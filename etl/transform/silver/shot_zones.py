import pandas as pd
import numpy as np

from audit.audit import AuditLogger
from transform.silver.schema import KEY_COLUMNS


class ShotZoneProcessor:

    def __init__(self, audit: AuditLogger):
        self.audit = audit

    def process(self, batch: pd.DataFrame) -> pd.DataFrame:

        records = []

        for match in batch.to_dict("records"):

            match_id = match.get("match_feb_id")
            shots = match.get("shotchart")

            if pd.isna(match_id):
                continue

            if not isinstance(shots, list) or not shots:
                continue

            for shot in shots:

                if not isinstance(shot, dict):
                    continue

                records.append({
                    **shot,
                    "match_feb_id": match_id
                })

        if not records:
            return pd.DataFrame()

        df = pd.DataFrame(records)

        df["x"] = pd.to_numeric(df["x"], errors="coerce")
        df["y"] = pd.to_numeric(df["y"], errors="coerce")

        invalid_mask = (
            ~df["x"].between(0, 100)
            | ~df["y"].between(0, 100)
            | df[KEY_COLUMNS].isna().any(axis=1)
            | ~df["made"].isin([True, False])
        )

        self.audit.logs(
            records=df.loc[invalid_mask],
            error_type="INVALID_SHOT",
            description="Invalid shot coordinates or fields"
        )

        df = df.loc[~invalid_mask].copy()

        if df.empty:
            return pd.DataFrame()

        for column in KEY_COLUMNS:
            df[column] = df[column].astype("string")

        df = self._classify_zones(df)

        return self._aggregate(df)

    def _classify_zones(self, df: pd.DataFrame) -> pd.DataFrame:

        x = df["x"] / 100 * 28
        y = df["y"] / 100 * 15

        basket_x = np.where(x < 14, 1.575, 26.425)

        distance = np.sqrt(
            (x - basket_x) ** 2
            + (y - 7.5) ** 2
        )

        df["zone"] = np.select(
            [
                distance <= 3,
                (distance >= 6.75)
                | (abs(y - 7.5) >= 6.6)
            ],
            [
                "interior",
                "three"
            ],
            default="midrange"
        )

        return df

    def _aggregate(self, df: pd.DataFrame) -> pd.DataFrame:

        for zone in ["interior", "midrange"]:

            df[f"{zone}_attempted"] = (
                df["zone"] == zone
            ).astype(int)

            df[f"{zone}_made"] = (
                (df["zone"] == zone)
                & df["made"].eq(True)
            ).astype(int)

        return df.groupby(
            KEY_COLUMNS,
            as_index=False
        )[[
            "interior_attempted",
            "interior_made",
            "midrange_attempted",
            "midrange_made"
        ]].sum()

    def prioritize_original_regions(self, df: pd.DataFrame) -> pd.DataFrame:

        df = df.copy()

        zones = {
            "interior": ["pc", "pl", "pr"],
            "midrange": ["mbl", "mbr", "mel", "mer"]
        }

        for zone, regions in zones.items():

            made_columns = [
                f"rc_{region}_made"
                for region in regions
            ]

            attempted_columns = [
                f"rc_{region}_attempted"
                for region in regions
            ]

            required = made_columns + attempted_columns

            if not all(column in df.columns for column in required):
                continue

            valid_mask = (
                df[required].notna().all(axis=1)
                & df[required].ge(0).all(axis=1)
            )

            for made, attempted in zip(made_columns, attempted_columns):
                valid_mask &= df[made].le(df[attempted]).fillna(False)

            has_regions = df[required].notna().any(axis=1)

            invalid_mask = has_regions & ~valid_mask

            self.audit.logs(
                records=df.loc[invalid_mask],
                error_type="INVALID_COURT_REGIONS",
                description=f"Invalid or incomplete {zone} region statistics",
                action="FALLBACK"
            )

            df.loc[valid_mask, f"{zone}_made"] = (
                df.loc[valid_mask, made_columns].sum(axis=1)
            )

            df.loc[valid_mask, f"{zone}_attempted"] = (
                df.loc[valid_mask, attempted_columns].sum(axis=1)
            )

        return df