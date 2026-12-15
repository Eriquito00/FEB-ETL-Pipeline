from fastapi import APIRouter

from src.services.season_service import SeasonService
from src.schemas.season_schemas import (
    SeasonResponse,
    SeasonDetail
)

router = APIRouter(
    prefix="/api/seasons",
    tags=["Seasons"]
)

service = SeasonService()

@router.get("", response_model=SeasonResponse)
async def get_seasons(competition_id: str | None = None):
    return await service.get_seasons(competition_id)

@router.get("/{season_id}", response_model=SeasonDetail)
async def get_season_by_id(season_id: str):
    return await service.get_season_by_id(season_id)