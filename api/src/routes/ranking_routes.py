from fastapi import APIRouter, Query

from src.services.ranking_service import RankingService

from src.schemas.ranking_schemas import (
    RankingMetric,
    TeamRankingMetric,
    RankingRecord
)

from src.schemas.pagination_schemas import PaginationResponse

router = APIRouter(
    prefix="/api",
    tags=["Rankings"]
)

service = RankingService()

@router.get(
    "/gold/rankings/teams",
    response_model=PaginationResponse[RankingRecord]
)
async def get_team_ranking(
    metric: TeamRankingMetric = TeamRankingMetric.ORTG,
    season_id: str | None = None,
    competition_id: str | None = None,
    min_matches: int = Query(5, ge=1),
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=500)
):
    return await service.get_ranking(
        entity="team",
        metric=metric.value,
        season_id=season_id,
        competition_id=competition_id,
        min_matches=min_matches,
        page=page,
        limit=limit
    )

@router.get(
    "/silver/rankings/players",
    response_model=PaginationResponse[RankingRecord]
)
async def get_player_ranking(
    metric: RankingMetric = RankingMetric.PTS,
    season_id: str | None = None,
    competition_id: str | None = None,
    min_matches: int = Query(5, ge=1),
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=500)
):
    return await service.get_ranking(
        entity="player",
        metric=metric.value,
        season_id=season_id,
        competition_id=competition_id,
        min_matches=min_matches,
        page=page,
        limit=limit
    )