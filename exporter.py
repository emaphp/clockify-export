from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

from parser import ClockifyReport, time_to_decimal

HEADERS = ["Project", "Description", "Time (h)", "Time (decimal)"]
HEADER_FONT = Font(bold=True)


def export_xlsx(report: ClockifyReport, output_path: str | Path) -> None:
    output_path = Path(output_path)
    wb = Workbook()
    ws = wb.active
    ws.title = "Report"

    for col, header in enumerate(HEADERS, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = HEADER_FONT

    row = 2
    for entry in report.detailed_list:
        if entry.is_project:
            ws.cell(row=row, column=1, value=entry.name)
            ws.cell(row=row, column=2, value="")
            ws.cell(row=row, column=3, value=entry.duration)
            ws.cell(row=row, column=4, value=round(time_to_decimal(entry.duration), 2))
            row += 1
        else:
            ws.cell(row=row, column=1, value=entry.project)
            ws.cell(row=row, column=2, value=entry.name)
            ws.cell(row=row, column=3, value=entry.duration)
            ws.cell(row=row, column=4, value=round(time_to_decimal(entry.duration), 2))
            row += 1

    total_label = f"Total ({report.summary.date_range})"
    for col, value in enumerate(
        [total_label, "", report.summary.total, round(time_to_decimal(report.summary.total), 2)], 1
    ):
        cell = ws.cell(row=row, column=col, value=value)
        cell.font = HEADER_FONT
    row += 1

    for col in range(1, len(HEADERS) + 1):
        max_len = len(str(ws.cell(row=1, column=col).value))
        for r in range(2, row):
            val = ws.cell(row=r, column=col).value
            if val is not None:
                max_len = max(max_len, len(str(val)))
        ws.column_dimensions[get_column_letter(col)].width = max_len + 2

    wb.save(output_path)
