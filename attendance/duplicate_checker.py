"""
attendance/duplicate_checker.py — Cooldown guard to prevent repeated entries.
"""
import time
import logging
import config

logger = logging.getLogger(__name__)


class DuplicateChecker:
    """Keeps track of last-recorded timestamps per person."""

    def __init__(self, cooldown: int = config.ATTENDANCE_COOLDOWN_SECONDS):
        self._cooldown = cooldown
        self._last_seen: dict[str, float] = {}

    def can_record(self, name: str) -> bool:
        """True if enough time has passed since the last record for this person."""
        last = self._last_seen.get(name, 0.0)
        return (time.time() - last) >= self._cooldown

    def mark(self, name: str):
        """Record that attendance was just marked for this person."""
        self._last_seen[name] = time.time()
        logger.debug("Cooldown started for '%s'.", name)
