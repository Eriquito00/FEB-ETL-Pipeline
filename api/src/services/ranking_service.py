from src.database.collections import gold_teams, silver_players
from src.database.queries.ranking_queries import ranking_pipeline

from src.utils.filters import build_filters
from src.utils.pagination import paginate_aggregation

class RankingService:
    async def get_ranking(
        self,
        entity: str,
        metric: str,
        season_id: str | None = None,
        competition_id: str | None = None,
        min_matches: int = 5,
        page: int = 1,
        limit: int = 50
    ):
        collection = (
            gold_teams()
            if entity == "team"
            else silver_players()
        )

        filters = build_filters(exact={
            "season_id": season_id,
            "competition_feb_id": competition_id
        })

        result = await paginate_aggregation(
            collection=collection,
            pipeline=ranking_pipeline(
                entity=entity,
                metric=metric,
                filters=filters,
                min_matches=min_matches
            ),
            page=page,
            limit=limit
        )

        offset = (page - 1) * limit

        for index, record in enumerate(result.data, start=1):
            record["position"] = offset + index

        return result