from fastapi import APIRouter, Query

from src.services.audit_service import AuditService
from src.schemas.audit_schemas import AuditRecord, AuditSummary
from src.schemas.pagination_schemas import PaginationResponse

router = APIRouter(
    prefix="/api/audit",
    tags=["Audit"]
)

service = AuditService()

@router.get("", response_model=PaginationResponse[AuditRecord])
def get_audit(
    error_type: str | None = None,
    match_id: str | None = None,
    player_id: str | None = None,
    action: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=500)
):
    return service.get_logs(
        error_type=error_type,
        match_id=match_id,
        player_id=player_id,
        action=action,
        page=page,
        limit=limit
    )

@router.get("/summary", response_model=AuditSummary)
def get_summary():
    return service.get_summary()