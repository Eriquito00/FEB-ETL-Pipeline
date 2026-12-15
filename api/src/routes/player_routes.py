from fastapi import APIRouter, Query

from src.services.player_service import PlayerService

from src.schemas.player_schemas import (
    Player,
    PlayerDetail,
    PlayerResponse,
    PlayerSummary
)

from src.schemas.pagination_schemas import PaginationResponse

router = APIRouter(
    prefix="/api",
    tags=["Players"]
)

service = PlayerService()

@router.get(
    "/players",
    response_model=PaginationResponse[Player]
)
async def get_unique_players(
    name: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=500)
):

    return await service.get_unique_players(
        name=name,
        page=page,
        limit=limit
    )

@router.get("/players/{player_id}", response_model=PlayerDetail)
async def get_player_by_id(player_id: str):
    return await service.get_player_by_id(player_id)

@router.get(
    "/silver/players",
    response_model=PaginationResponse[PlayerResponse]
)
async def get_players(
    season_id: str | None = None,
    competition_id: str | None = None,
    team_id: str | None = None,
    player_id: str | None = None,
    player_name: str | None = None,
    match_id: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=1000)
):
    return await service.get_players(
        season_id=season_id,
        competition_id=competition_id,
        team_id=team_id,
        player_id=player_id,
        player_name=player_name,
        match_id=match_id,
        page=page,
        limit=limit
    )

@router.get(
    "/silver/players/{player_id}",
    response_model=PaginationResponse[PlayerResponse]
)
async def get_player_history(
    player_id: str,
    season_id: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=1000)
):
    return await service.get_player_history(
        player_id=player_id,
        season_id=season_id,
        page=page,
        limit=limit
    )

@router.get(
    "/silver/players/{player_id}/summary",
    response_model=PlayerSummary
)
async def get_player_summary(
    player_id: str,
    season_id: str | None = None
):
    return await service.get_player_summary(
        player_id=player_id,
        season_id=season_id
    )