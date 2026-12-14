import logging
from pathlib import Path

class AuditLogger:

    def __init__(self):
        log_path = Path(__file__).resolve().parents[1] / "auditoria.log"

        self.logger = logging.getLogger("ETL_AUDIT")
        self.logger.setLevel(logging.INFO)
        self.logger.propagate = False

        if not self.logger.handlers:

            handler = logging.FileHandler(
                log_path,
                mode="a",
                encoding="utf-8"
            )

            formatter = logging.Formatter(
                "%(asctime)s | %(levelname)s | %(message)s"
            )

            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

    def log(self, error_type, description, match_id=None, player_id=None, action="DISCARDED"):
        self.logger.warning(
            f"Match: {match_id} | "
            f"Player: {player_id} | "
            f"Error: {error_type} | "
            f"Description: {description} | "
            f"Action: {action}"
        )

    def logs(self, records, error_type, description, action="DISCARDED"):
        for _, row in records.iterrows():
            message = description(row) if callable(description) else description
            self.log(
                error_type=error_type,
                description=message,
                match_id=row.get("match_feb_id"),
                player_id=row.get("player_feb_id"),
                action=action
            )