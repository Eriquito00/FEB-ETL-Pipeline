from datetime import datetime

from pydantic import BaseModel

from src.schemas.team_schemas import TeamResponse

class MatchTeam(BaseModel):
    team_feb_id: str
    team_name: str
    pts: int
    local: bool

class Match(BaseModel):
    match_feb_id: str
    competition_feb_id: str
    competition_name: str
    season_id: str
    data: datetime | str | None = None

    teams: list[MatchTeam]

class MatchDetail(Match):
    winner_team_id: str | None = None
    point_difference: int | None = None

class MatchGoldResponse(BaseModel):
    match_feb_id: str
    teams: list[TeamResponse]