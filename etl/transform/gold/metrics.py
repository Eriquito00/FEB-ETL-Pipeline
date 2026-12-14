import pandas as pd


class Metrics:

    @staticmethod
    def _safe_divide(
        numerator: pd.Series,
        denominator: pd.Series
    ) -> pd.Series:

        return numerator.div(
            denominator.where(denominator > 0)
        ).astype("Float64")

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:

        df = df.copy()

        # Estimated possessions
        df["poss"] = (
            df["fga"]
            + 0.44 * df["fta"]
            - df["orb"]
            + df["tov"]
        )

        # Effective Field Goal Percentage
        df["efg"] = self._safe_divide(
            df["fgm"] + 0.5 * df["3pm"],
            df["fga"]
        )

        # True Shooting Percentage
        df["ts"] = self._safe_divide(
            df["pts"],
            2 * (df["fga"] + 0.44 * df["fta"])
        )

        # Offensive Rating
        df["ortg"] = self._safe_divide(
            100 * df["pts"],
            df["poss"]
        )

        # Assist to Turnover Ratio
        df["ast_tov"] = self._safe_divide(
            df["ast"],
            df["tov"]
        )

        # Shot zone percentages
        df["interior_pct"] = self._safe_divide(
            df["interior_made"],
            df["interior_attempted"]
        )

        df["midrange_pct"] = self._safe_divide(
            df["midrange_made"],
            df["midrange_attempted"]
        )

        df["three_pct"] = self._safe_divide(
            df["3pm"],
            df["3pa"]
        )

        return df