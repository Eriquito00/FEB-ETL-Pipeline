import pandas as pd

from audit.audit import AuditLogger

from transform.silver.schema import (
    INTEGER_COLUMNS,
    FLOAT_COLUMNS,
    STRING_COLUMNS
)

class Normalizer:

    def __init__(self, audit: AuditLogger):
        self.audit = audit

    def normalize(self, batch: pd.DataFrame) -> pd.DataFrame:

        records = []

        for match in batch.to_dict("records"):

            match_id = match.get("match_feb_id")

            if pd.isna(match_id) or not str(match_id).strip():
                self.audit.log(
                    error_type="INVALID_MATCH_ID",
                    description="Match without identifier"
                )
                continue

            match_data = {
                "match_feb_id": match_id,
                "competition_feb_id": match.get("competition_feb_id"),
                "competition_name": match.get("competition_name"),
                "season_id": match.get("season_id"),
                "data": match.get("data")
            }

            teams = [
                match.get("team_home"),
                match.get("team_visiting")
            ]

            if any(
                not isinstance(team, dict)
                or not isinstance(team.get("players"), list)
                or not team["players"]
                or not all(isinstance(player, dict)
                        for player in team["players"])
                for team in teams
            ):
                self.audit.log(
                    error_type="INVALID_TEAM_STRUCTURE",
                    description="Missing team or invalid player list",
                    match_id=match_id
                )
                continue

            for team in teams:

                team_data = {
                    "team_feb_id": team.get("team_feb_id"),
                    "team_name": team.get("team_name"),
                    "local": team.get("local")
                }

                for player in team["players"]:

                    player = self._flatten_court_regions(player)

                    record = {
                        **player,
                        **match_data,
                        **team_data
                    }

                    records.append(record)

        return pd.DataFrame(records)

    def convert_types(self, df: pd.DataFrame) -> pd.DataFrame:

        df = df.copy()

        self._convert_numeric(
            df, INTEGER_COLUMNS, "Int64"
        )

        self._convert_numeric(
            df, FLOAT_COLUMNS, "Float64"
        )

        for column in STRING_COLUMNS:

            if column in df.columns:
                df[column] = df[column].astype("string")

        return df

    def _convert_numeric(self, df, columns, dtype):

        for column in columns:

            if column not in df.columns:
                continue

            original = df[column]

            converted = pd.to_numeric(
                original,
                errors="coerce"
            )

            converted = converted.replace(
                [float("inf"), float("-inf")],
                float("nan")
            )

            if dtype == "Int64":
                converted = converted.where(
                    converted.mod(1).eq(0)
                )

            invalid_mask = (
                original.notna()
                & converted.isna()
            )

            self.audit.logs(
                records=df.loc[invalid_mask],
                error_type="INVALID_DATA_TYPE",
                description=lambda row: (
                    f"Column {column}: invalid value "
                    f"'{row[column]}' converted to null"
                ),
                action="CORRECTED"
            )

            df[column] = converted.astype(dtype)

    def _flatten_court_regions(self, player: dict) -> dict:

        player = player.copy()

        regions = player.pop("court_regions", None)

        if not isinstance(regions, dict):
            return player

        for stat in ["made", "attempted"]:

            values = regions.get(stat, {})

            if not isinstance(values, dict):
                continue

            for region, value in values.items():

                column = f"rc_{region.lower()}_{stat}"

                player[column] = value

        return player