from pydantic import BaseModel, ConfigDict

class Player(BaseModel):
    player_feb_id: str
    player_name: str

class PlayerDetail(Player):
    seasons: list[str]
    team_count: int
    competition_count: int
    match_count: int

class PlayerResponse(Player):
    model_config = ConfigDict(extra="allow")

    match_feb_id: str
    team_feb_id: str
    team_name: str
    competition_feb_id: str
    competition_name: str
    season_id: str

class PlayerSummary(Player):
    season_id: str | None = None

    match_count: int

    avg_pts: float | None = None
    avg_ast: float | None = None
    avg_trb: float | None = None
    avg_stl: float | None = None
    avg_blk: float | None = None
    avg_tov: float | None = None

    efg: float | None = None
    ts: float | None = None
    ast_tov: float | None = None
    three_pct: float | None = None