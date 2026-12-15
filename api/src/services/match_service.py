from src.database.collections import gold_teams
from src.database.queries.match_queries import matches_pipeline

from src.services.team_service import TeamService
from src.services.player_service import PlayerService

from src.utils.filters import build_filters
from src.utils.pagination import paginate_aggregation
from src.exceptions.exceptions import NotFoundException

class MatchService:

    def __init__(self):

        self.team_service = TeamService()
        self.player_service = PlayerService()

    async def get_matches(
        self,
        season_id: str | None = None,
        competition_id: str | None = None,
        page: int = 1,
        limit: int = 50
    ):
        filters = build_filters(exact={
            "season_id": season_id,
            "competition_feb_id": competition_id
        })

        return await paginate_aggregation(
            collection=gold_teams(),
            pipeline=matches_pipeline(filters),
            page=page,
            limit=limit
        )

    async def get_match_by_id(self, match_id: str):
        records = await gold_teams().aggregate(
            matches_pipeline({"match_feb_id": match_id})
        ).to_list(length=1)

        if not records:
            raise NotFoundException(f"Match {match_id} not found")

        match = records[0]

        teams = sorted(
            match["teams"],
            key=lambda team: team["pts"],
            reverse=True
        )

        winner = None
        difference = None

        if len(teams) == 2:
            difference = teams[0]["pts"] - teams[1]["pts"]

            if difference > 0:
                winner = teams[0]["team_feb_id"]

        return {
            **match,
            "winner_team_id": winner,
            "point_difference": difference
        }

    async def get_gold_match(self, match_id: str):
        result = await self.team_service.get_teams(
            match_id=match_id,
            page=1,
            limit=2
        )

        if not result.data:
            raise NotFoundException(f"Match {match_id} not found")

        return {
            "match_feb_id": match_id,
            "teams": result.data
        }

    async def get_silver_match(
        self,
        match_id: str,
        page: int = 1,
        limit: int = 50
    ):

        result = await self.player_service.get_players(
            match_id=match_id,
            page=page,
            limit=limit
        )

        if result.total == 0:
            raise NotFoundException(f"Match {match_id} not found")

        return result