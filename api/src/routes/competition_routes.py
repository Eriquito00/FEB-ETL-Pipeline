from fastapi import APIRouter

from src.services.competition_service import CompetitionService
from src.schemas.competition_schemas import (
    CompetitionResponse,
    CompetitionDetail
)

router = APIRouter(
    prefix="/api/competitions",
    tags=["Competitions"]
)

service = CompetitionService()

@router.get("", response_model=CompetitionResponse)
async def get_competitions():
    return await service.get_competitions()

@router.get("/{competition_id}", response_model=CompetitionDetail)
async def get_competition_by_id(competition_id: str):
    return await service.get_competition_by_id(competition_id)