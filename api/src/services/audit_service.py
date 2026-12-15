from pathlib import Path
from collections import Counter

from src.utils.pagination import paginate_list
from src.utils.audit_parser import parse_audit_line
from src.exceptions.exceptions import NotFoundException


class AuditService:
    def __init__(self):
        self.log_path = (
            Path(__file__).resolve().parents[3]
            / "etl"
            / "auditoria.log"
        )

    def _read_logs(self):
        try:
            with self.log_path.open("r", encoding="utf-8") as file:

                records = [
                    parse_audit_line(line)
                    for line in file
                    if line.strip()
                ]

        except FileNotFoundError as exc:
            raise NotFoundException(
                "Audit log file not found"
            ) from exc

        required = {
            "timestamp", "level", "match", "player",
            "error", "description", "action"
        }

        return [
            record for record in reversed(records)
            if required.issubset(record)
        ]

    def get_logs(
        self,
        error_type: str | None = None,
        match_id: str | None = None,
        player_id: str | None = None,
        action: str | None = None,
        page: int = 1,
        limit: int = 20
    ):
        filters = {
            "error": error_type,
            "match": match_id,
            "player": player_id,
            "action": action
        }

        records = [
            record for record in self._read_logs()
            if all(
                value is None
                or record[key].casefold() == value.casefold()
                for key, value in filters.items()
            )
        ]

        return paginate_list(records, page, limit)

    def get_summary(self):
        records = self._read_logs()

        return {
            "total": len(records),

            "by_error": dict(Counter(
                record["error"] for record in records
            )),

            "by_action": dict(Counter(
                record["action"] for record in records
            )),

            "affected_matches": len({
                record["match"] for record in records
                if record["match"] not in ("None", "")
            }),

            "affected_players": len({
                record["player"] for record in records
                if record["player"] not in ("None", "")
            })
        }