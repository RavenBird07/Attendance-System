"""
attendance/attendance.py — Orchestrates duplicate checking + Excel writing.
"""
import logging
from attendance.duplicate_checker import DuplicateChecker
from attendance.excel_manager import ExcelManager

logger = logging.getLogger(__name__)


class AttendanceManager:
    """High-level attendance controller."""

    def __init__(self):
        self._checker = DuplicateChecker()
        self._excel   = ExcelManager()

    def record(self, name: str) -> bool:
        """
        Attempt to record attendance for `name`.
        Returns True  → attendance written.
        Returns False → duplicate (cooldown) or Excel error.
        """
        if not self._checker.can_record(name):
            logger.debug("Duplicate ignored for '%s'.", name)
            return False

        ok = self._excel.append_row(name)
        if ok:
            self._checker.mark(name)
        return ok
