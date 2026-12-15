from src.database.collections import silver_players

from src.database.queries.competition_queries import (
    COMPETITIONS_PIPELINE,
    competition_detail_pipeline
)

from src.schemas.competition_schemas import (
    Competition,
    CompetitionDetail,
    CompetitionResponse
)

from src.exceptions.exceptions import NotFoundException

class CompetitionService:
    async def get_competitions(self):
        records = await silver_players().aggregate(
            COMPETITIONS_PIPELINE
        ).to_list(length=None)

        competitions = [
            Competition(**record)
            for record in records
        ]

        return CompetitionResponse(
            competicions=sorted({
                competition.competition_name
                for competition in competitions
            }),
            data=competitions
        )

    async def get_competition_by_id(self, competition_id: str):
        records = await silver_players().aggregate(
            competition_detail_pipeline(competition_id)
        ).to_list(length=1)

        if not records:
            raise NotFoundException(
                f"Competition {competition_id} not found"
            )

        result = records[0]
        result["seasons"].sort()

        return CompetitionDetail(**result)