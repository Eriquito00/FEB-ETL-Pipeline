from enum import StrEnum

from pydantic import BaseModel

class RankingMetric(StrEnum):
    PTS = "pts"
    AST = "ast"
    TRB = "trb"
    STL = "stl"
    BLK = "blk"
    EFG = "efg"
    TS = "ts"
    AST_TOV = "ast_tov"
    THREE_PCT = "three_pct"

class TeamRankingMetric(StrEnum):
    PTS = "pts"
    AST = "ast"
    TRB = "trb"
    STL = "stl"
    BLK = "blk"
    EFG = "efg"
    TS = "ts"
    AST_TOV = "ast_tov"
    THREE_PCT = "three_pct"
    ORTG = "ortg"
    POSS = "poss"

class RankingRecord(BaseModel):
    position: int
    entity_id: str
    entity_name: str
    match_count: int
    metric: str
    value: float