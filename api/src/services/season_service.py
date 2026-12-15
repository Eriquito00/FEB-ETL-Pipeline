from src.database.collections import silver_players
from src.database.queries.season_queries import season_detail_pipeline

from src.utils.filters import build_filters
from src.exceptions.exceptions import NotFoundException

class SeasonService:
    async def get_seasons(
        self,
        competition_id: str | None = None
    ):
        filters = build_filters(exact={
            "competition_feb_id": competition_id
        })

        seasons = await silver_players().distinct(
            "season_id",
            filters
        )

        return {"seasons": sorted(seasons, reverse=True)}

    async def get_season_by_id(self, season_id: str):
        records = await silver_players().aggregate(
            season_detail_pipeline(season_id)
        ).to_list(length=1)

        if not records:
            raise NotFoundException(
                f"Season {season_id} not found"
            )

        return records[0]