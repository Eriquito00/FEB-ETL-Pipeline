from pydantic import BaseModel, ConfigDict

class TeamResponse(BaseModel):
    model_config = ConfigDict(extra="allow")

    match_feb_id: str
    team_feb_id: str
    team_name: str
    competition_feb_id: str
    competition_name: str
    season_id: str

    pts: int

    poss: float | None = None
    efg: float | None = None
    ts: float | None = None
    ortg: float | None = None
    ast_tov: float | None = None

    interior_pct: float | None = None
    midrange_pct: float | None = None
    three_pct: float | None = None

class Team(BaseModel):
    team_feb_id: str
    team_name: str


class TeamDetail(Team):
    seasons: list[str]
    competition_count: int
    match_count: int


class TeamSummary(Team):
    season_id: str | None = None

    match_count: int

    avg_pts: float | None = None
    avg_poss: float | None = None

    efg: float | None = None
    ts: float | None = None
    ortg: float | None = None
    ast_tov: float | None = None

    three_pct: float | None = None