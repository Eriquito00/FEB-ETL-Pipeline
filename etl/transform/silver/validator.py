import pandas as pd

from audit.audit import AuditLogger
from transform.silver.schema import KEY_COLUMNS

class Validator:

    def __init__(self, audit: AuditLogger):
        self.audit = audit

    def remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:

        df = df.copy()

        duplicates = df[df.duplicated(keep="first")]

        self.audit.logs(
            records=duplicates,
            error_type="EXACT_DUPLICATE",
            description="Identical player record removed",
            action="CORRECTED"
        )

        df = df.drop_duplicates()

        conflict_mask = df.duplicated(
            subset=KEY_COLUMNS,
            keep=False
        )

        conflicts = df.loc[conflict_mask]

        self.audit.logs(
            records=conflicts,
            error_type="CONFLICTING_DUPLICATE",
            description="Same composite key with different data"
        )

        conflicting_matches = conflicts["match_feb_id"].unique()

        return df[
            ~df["match_feb_id"].isin(conflicting_matches)
        ].reset_index(drop=True)

    def validate_shots(self, df: pd.DataFrame) -> pd.DataFrame:

        df = df.copy()

        shot_columns = [
            "2pm", "2pa",
            "3pm", "3pa",
            "ftm", "fta"
        ]

        invalid_mask = (
            (df["2pm"] > df["2pa"])
            | (df["3pm"] > df["3pa"])
            | (df["ftm"] > df["fta"])
            | df[shot_columns].isna().any(axis=1)
            | (df[shot_columns] < 0).any(axis=1)
        )

        invalid_records = df.loc[invalid_mask]

        self.audit.logs(
            records=invalid_records,
            error_type="INVALID_SHOTS",
            description=lambda row: (
                f"2PM/2PA: {row['2pm']}/{row['2pa']} | "
                f"3PM/3PA: {row['3pm']}/{row['3pa']} | "
                f"FTM/FTA: {row['ftm']}/{row['fta']}"
            )
        )

        invalid_matches = invalid_records["match_feb_id"].unique()

        return df[
            ~df["match_feb_id"].isin(invalid_matches)
        ].reset_index(drop=True)

    def validate_points(self, df: pd.DataFrame) -> pd.DataFrame:

        df = df.copy()

        expected_pts = (
            2 * df["2pm"]
            + 3 * df["3pm"]
            + df["ftm"]
        )

        invalid_mask = (
            (df["pts"] != expected_pts)
            | df["pts"].isna()
            | expected_pts.isna()
        )

        invalid_records = df.loc[invalid_mask]

        self.audit.logs(
            records=invalid_records,
            error_type="INVALID_POINTS",
            description=lambda row: (
                f"Actual points: {row['pts']} | "
                f"Expected points: {expected_pts.loc[row.name]}"
            )
        )

        invalid_matches = invalid_records["match_feb_id"].unique()

        return df[
            ~df["match_feb_id"].isin(invalid_matches)
        ].reset_index(drop=True)


    def validate_matches(self, df: pd.DataFrame) -> pd.DataFrame:

        df = df.copy()

        invalid_mask = (
            df[KEY_COLUMNS].isna().any(axis=1)
            | ~df["local"].isin([0, 1])
        )

        self.audit.logs(
            records=df.loc[invalid_mask],
            error_type="INVALID_IDENTIFIER_OR_LOCAL",
            description="Missing identifier or invalid local flag"
        )

        invalid_ids = df.loc[
            invalid_mask, "match_feb_id"
        ].dropna().unique()

        df = df.loc[
            ~invalid_mask
            & ~df["match_feb_id"].isin(invalid_ids)
        ]

        match_analysis = df.groupby("match_feb_id").agg(
            teams=("team_feb_id", "nunique"),
            local_min=("local", "min"),
            local_max=("local", "max")
        )

        invalid_matches = match_analysis[
            (match_analysis["teams"] != 2)
            | (match_analysis["local_min"] != 0)
            | (match_analysis["local_max"] != 1)
        ].index

        team_analysis = df.groupby(
            ["match_feb_id", "team_feb_id"]
        )["local"].nunique()

        inconsistent_teams = team_analysis[
            team_analysis != 1
        ].index.get_level_values("match_feb_id")

        invalid_matches = invalid_matches.union(inconsistent_teams)

        self.audit.logs(
            records=pd.DataFrame({
                "match_feb_id": invalid_matches
            }),
            error_type="INVALID_MATCH_STRUCTURE",
            description="Incorrect number of teams or inconsistent local flag"
        )

        return df[
            ~df["match_feb_id"].isin(invalid_matches)
        ].reset_index(drop=True)

    def validate_minutes(self, df: pd.DataFrame) -> pd.DataFrame:

        df = df.copy()

        invalid_players = df[
            df["minutes"].isna()
            | (df["minutes"] < 0)
        ]

        team_minutes = df.groupby(
            ["match_feb_id", "team_feb_id"]
        )["minutes"].sum(min_count=1)

        invalid_mask = (
            (team_minutes < 12000)
            | ((team_minutes - 12000) % 1500 != 0)
            | team_minutes.isna()
        )

        invalid_teams = team_minutes[invalid_mask]

        match_minutes = team_minutes.groupby(
            level="match_feb_id"
        ).nunique()

        inconsistent_matches = match_minutes[
            match_minutes != 1
        ].index

        invalid_matches = set(
            invalid_teams.index.get_level_values("match_feb_id")
        )

        invalid_matches.update(inconsistent_matches)
        invalid_matches.update(invalid_players["match_feb_id"])

        self.audit.logs(
            records=invalid_players,
            error_type="INVALID_PLAYER_MINUTES",
            description=lambda row: (
                f"Invalid minutes: {row['minutes']}"
            )
        )

        self.audit.logs(
            records=invalid_teams.reset_index(name="minutes"),
            error_type="INVALID_TEAM_MINUTES",
            description=lambda row: (
                f"Team {row['team_feb_id']} "
                f"has {row['minutes']} seconds played"
            )
        )

        self.audit.logs(
            records=pd.DataFrame({
                "match_feb_id": inconsistent_matches
            }),
            error_type="INCONSISTENT_MATCH_MINUTES",
            description="Teams have different total playing times"
        )

        return df[
            ~df["match_feb_id"].isin(invalid_matches)
        ].reset_index(drop=True)