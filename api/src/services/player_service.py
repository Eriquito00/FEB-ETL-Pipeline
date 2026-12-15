from src.database.collections import silver_players

from src.database.queries.player_queries import (
    unique_players_pipeline,
    player_detail_pipeline,
    player_summary_pipeline
)

from src.utils.pagination import paginate_list, paginate_collection, paginate_aggregation
from src.utils.filters import build_filters
from src.utils.calculations import calculate_player_metrics

from src.exceptions.exceptions import NotFoundException

class PlayerService:
    async def get_unique_players(
        self,
        name: str | None = None,
        page: int = 1,
        limit: int = 50
    ):
        records = await silver_players().aggregate(
            unique_players_pipeline(name)
        ).to_list(length=None)

        return paginate_list(records, page, limit)

    async def get_player_by_id(self, player_id: str):
        records = await silver_players().aggregate(
            player_detail_pipeline(player_id)
        ).to_list(length=1)

        if not records:
            raise NotFoundException(f"Player {player_id} not found")

        result = records[0]
        result["seasons"].sort()

        return result

    async def get_players(
        self,
        season_id: str | None = None,
        competition_id: str | None = None,
        team_id: str | None = None,
        player_id: str | None = None,
        player_name: str | None = None,
        match_id: str | None = None,
        page: int = 1,
        limit: int = 50
    ):
        filters = build_filters(
            exact={
                "season_id": season_id,
                "competition_feb_id": competition_id,
                "team_feb_id": team_id,
                "player_feb_id": player_id,
                "match_feb_id": match_id
            },
            contains={"player_name": player_name}
        )

        return await paginate_collection(
            collection=silver_players(),
            filters=filters,
            projection={"_id": 0},
            sort=[
                ("match_feb_id", 1),
                ("team_feb_id", 1),
                ("player_feb_id", 1)
            ],
            page=page,
            limit=limit
        )

    async def get_player_history(
        self,
        player_id: str,
        season_id: str | None = None,
        page: int = 1,
        limit: int = 50
    ):
        if not await silver_players().find_one(
            {"player_feb_id": player_id},
            {"_id": 1}
        ):
            raise NotFoundException(f"Player {player_id} not found")

        return await self.get_players(
            player_id=player_id,
            season_id=season_id,
            page=page,
            limit=limit
        )

    async def get_player_summary(
        self,
        player_id: str,
        season_id: str | None = None
    ):
        filters = build_filters(exact={
            "player_feb_id": player_id,
            "season_id": season_id
        })

        records = await silver_players().aggregate(
            player_summary_pipeline(filters)
        ).to_list(length=1)

        if not records:
            raise NotFoundException(
                f"No statistics found for player {player_id}"
            )

        stats = records[0]

        return {
            "player_feb_id": stats["_id"],
            "player_name": stats["player_name"],
            "season_id": season_id,
            "match_count": stats["match_count"],
            **{
                key: value
                for key, value in stats.items()
                if key.startswith("avg_")
            },
            **calculate_player_metrics(stats)
        }
    
    async def get_unique_players(
        self,
        name: str | None = None,
        page: int = 1,
        limit: int = 50
    ):
        return await paginate_aggregation(
            collection=silver_players(),
            pipeline=unique_players_pipeline(name),
            page=page,
            limit=limit
        )