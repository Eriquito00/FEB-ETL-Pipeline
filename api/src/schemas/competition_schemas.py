from pydantic import BaseModel

class Competition(BaseModel):
    competition_feb_id: str
    competition_name: str

class CompetitionResponse(BaseModel):
    competicions: list[str]
    data: list[Competition]

class CompetitionDetail(Competition):
    seasons: list[str]
    team_count: int
    player_count: int
    match_count: int

class CompetitionDetail(Competition):
    seasons: list[str]
    team_count: int
    player_count: int
    match_count: int