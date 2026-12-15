from src.database.collections import gold_teams

from src.database.queries.team_queries import (
    unique_teams_pipeline,
    team_detail_pipeline,
    team_summary_pipeline
)

from src.utils.pagination import paginate_list, paginate_collection, paginate_aggregation
from src.utils.filters import build_filters
from src.utils.calculations import calculate_team_metrics

from src.exceptions.exceptions import NotFoundException

class TeamService:
    async def get_teams(
        self,
        season_id: str | None = None,
        competition_id: str | None = None,
        team_id: str | None = None,
        team_name: str | None = None,
        match_id: str | None = None,
        page: int = 1,
        limit: int = 50
    ):
        filters = build_filters(
            exact={
                "season_id": season_id,
                "competition_feb_id": competition_id,
                "team_feb_id": team_id,
                "match_feb_id": match_id
            },
            contains={"team_name": team_name}
        )

        return await paginate_collection(
            collection=gold_teams(),
            filters=filters,
            projection={"_id": 0},
            sort=[
                ("match_feb_id", 1),
                ("team_feb_id", 1)
            ],
            page=page,
            limit=limit
        )

    async def get_unique_teams(
        self,
        name: str | None = None,
        page: int = 1,
        limit: int = 50
    ):
        teams = await gold_teams().aggregate(
            unique_teams_pipeline(name)
        ).to_list(length=None)

        return paginate_list(teams, page, limit)

    async def get_team_by_id(self, team_id: str):
        records = await gold_teams().aggregate(
            team_detail_pipeline(team_id)
        ).to_list(length=1)

        if not records:
            raise NotFoundException(f"Team {team_id} not found")

        result = records[0]
        result["seasons"].sort()

        return result

    async def get_team_history(
        self,
        team_id: str,
        season_id: str | None = None,
        page: int = 1,
        limit: int = 50
    ):
        if not await gold_teams().find_one(
            {"team_feb_id": team_id},
            {"_id": 1}
        ):
            raise NotFoundException(f"Team {team_id} not found")

        return await self.get_teams(
            team_id=team_id,
            season_id=season_id,
            page=page,
            limit=limit
        )

    async def get_team_summary(
        self,
        team_id: str,
        season_id: str | None = None
    ):
        filters = build_filters(exact={
            "team_feb_id": team_id,
            "season_id": season_id
        })

        records = await gold_teams().aggregate(
            team_summary_pipeline(filters)
        ).to_list(length=1)

        if not records:
            raise NotFoundException(
                f"No statistics found for team {team_id}"
            )

        stats = records[0]

        return {
            "team_feb_id": stats["_id"],
            "team_name": stats["team_name"],
            "season_id": season_id,
            "match_count": stats["match_count"],
            "avg_pts": stats["avg_pts"],
            "avg_poss": stats["avg_poss"],
            **calculate_team_metrics(stats)
        }
    
    async def get_unique_teams(
        self,
        name: str | None = None,
        page: int = 1,
        limit: int = 50
    ):
        return await paginate_aggregation(
            collection=gold_teams(),
            pipeline=unique_teams_pipeline(name),
            page=page,
            limit=limit
        )