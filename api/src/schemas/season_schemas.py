from pydantic import BaseModel

class SeasonResponse(BaseModel):
    seasons: list[str]

class SeasonDetail(BaseModel):
    season_id: str
    competition_count: int
    team_count: int
    player_count: int
    match_count: int