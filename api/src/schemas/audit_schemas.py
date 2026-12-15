from pydantic import BaseModel

class AuditResponse(BaseModel):
    total_mostrades: int
    logs: list[str]

class AuditRecord(BaseModel):
    timestamp: str
    level: str
    match: str
    player: str
    error: str
    description: str
    action: str


class AuditSummary(BaseModel):
    total: int
    by_error: dict[str, int]
    by_action: dict[str, int]
    affected_matches: int
    affected_players: int