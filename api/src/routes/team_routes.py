from fastapi import APIRouter, Query

from src.services.team_service import TeamService

from src.schemas.team_schemas import (
    Team,
    TeamDetail,
    TeamResponse,
    TeamSummary
)

from src.schemas.pagination_schemas import PaginationResponse

router = APIRouter(
    prefix="/api",
    tags=["Teams"]
)

service = TeamService()

@router.get(
    "/teams",
    response_model=PaginationResponse[Team]
)
async def get_unique_teams(
    name: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=500)
):
    return await service.get_unique_teams(
        name=name,
        page=page,
        limit=limit
    )

@router.get(
    "/teams/{team_id}",
    response_model=TeamDetail
)
async def get_team_by_id(team_id: str):
    return await service.get_team_by_id(team_id)

@router.get(
    "/gold/teams",
    response_model=PaginationResponse[TeamResponse]
)
async def get_teams(
    season_id: str | None = None,
    competition_id: str | None = None,
    team_id: str | None = None,
    team_name: str | None = None,
    match_id: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=1000)
):
    return await service.get_teams(
        season_id=season_id,
        competition_id=competition_id,
        team_id=team_id,
        team_name=team_name,
        match_id=match_id,
        page=page,
        limit=limit
    )


@router.get(
    "/gold/teams/{team_id}",
    response_model=PaginationResponse[TeamResponse]
)
async def get_team_history(
    team_id: str,
    season_id: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=1000)
):
    return await service.get_team_history(
        team_id=team_id,
        season_id=season_id,
        page=page,
        limit=limit
    )

@router.get(
    "/gold/teams/{team_id}/summary",
    response_model=TeamSummary
)
async def get_team_summary(
    team_id: str,
    season_id: str | None = None
):
    return await service.get_team_summary(
        team_id=team_id,
        season_id=season_id
    )