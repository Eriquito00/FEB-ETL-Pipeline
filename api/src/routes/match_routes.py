from fastapi import APIRouter, Query

from src.services.match_service import MatchService

from src.schemas.match_schema import (
    Match,
    MatchDetail,
    MatchGoldResponse
)

from src.schemas.player_schemas import PlayerResponse
from src.schemas.pagination_schemas import PaginationResponse

router = APIRouter(
    prefix="/api",
    tags=["Matches"]
)

service = MatchService()

@router.get(
    "/matches",
    response_model=PaginationResponse[Match]
)
async def get_matches(
    season_id: str | None = None,
    competition_id: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=500)
):

    return await service.get_matches(
        season_id=season_id,
        competition_id=competition_id,
        page=page,
        limit=limit
    )

@router.get(
    "/matches/{match_id}",
    response_model=MatchDetail
)
async def get_match_by_id(match_id: str):

    return await service.get_match_by_id(match_id)

@router.get(
    "/gold/matches/{match_id}",
    response_model=MatchGoldResponse
)
async def get_gold_match(match_id: str):

    return await service.get_gold_match(match_id)

@router.get(
    "/silver/matches/{match_id}",
    response_model=PaginationResponse[PlayerResponse]
)
async def get_silver_match(
    match_id: str,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=500)
):

    return await service.get_silver_match(
        match_id=match_id,
        page=page,
        limit=limit
    )