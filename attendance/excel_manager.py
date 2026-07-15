"""
attendance/excel_manager.py — Create and update daily attendance xlsx files.
"""
import logging
from datetime import date, datetime
from pathlib import Path
import openpyxl
import config

logger = logging.getLogger(__name__)

HEADERS = ["Name", "Date", "Time"]


class ExcelManager:
    """Creates a per-day Excel file and appends attendance rows."""

    def __init__(self, excel_dir: Path = config.EXCEL_DIR):
        self._dir = excel_dir
        self._dir.mkdir(parents=True, exist_ok=True)

    def _today_path(self) -> Path:
        filename = date.today().strftime("%Y-%m-%d") + ".xlsx"
        return self._dir / filename

    def _get_or_create(self) -> tuple[openpyxl.Workbook, Path]:
        path = self._today_path()
        if path.exists():
            try:
                wb = openpyxl.load_workbook(path)
                return wb, path
            except Exception as exc:
                logger.error("Corrupt Excel file — recreating. %s", exc)

        # Create fresh
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Attendance"
        ws.append(HEADERS)
        wb.save(path)
        logger.info("Created attendance file: %s", path.name)
        return wb, path

    def append_row(self, name: str) -> bool:
        """
        Append a row with Name, Date, Time to today's Excel file.
        Returns True on success, False on failure.
        """
        try:
            wb, path = self._get_or_create()
            ws = wb.active
            now = datetime.now()
            ws.append([
                name,
                now.strftime("%d-%m-%Y"),
                now.strftime("%H:%M:%S"),
            ])
            wb.save(path)
            logger.info("Attendance recorded: %s at %s", name, now.strftime("%H:%M:%S"))
            return True
        except PermissionError:
            logger.error("Excel file is open in another application — cannot write.")
            return False
        except Exception as exc:
            logger.error("Excel write error: %s", exc)
            return False
