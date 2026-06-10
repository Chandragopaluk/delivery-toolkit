"""RAID log workbook generator.

Generates a formatted Excel RAID log (Risks, Assumptions, Issues, Dependencies)
ready for programme use: data validation dropdowns, RAG conditional formatting,
auto-calculated risk scores, and a summary dashboard sheet.

Usage:
    python raid_generator.py [output.xlsx]

Requires: openpyxl
"""

import sys
from datetime import date

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HEADER_FILL = PatternFill("solid", start_color="1F3864")
HEADER_FONT = Font(name="Arial", bold=True, color="FFFFFF", size=10)
BODY_FONT = Font(name="Arial", size=10)
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

RAG_FILLS = {
    "Red": PatternFill("solid", start_color="F4CCCC"),
    "Amber": PatternFill("solid", start_color="FCE5CD"),
    "Green": PatternFill("solid", start_color="D9EAD3"),
}

SHEETS = {
    "Risks": [
        ("ID", 8), ("Raised", 11), ("Description", 50), ("Owner", 16),
        ("Probability (1-5)", 14), ("Impact (1-5)", 12), ("Score", 8),
        ("RAG", 8), ("Mitigation", 45), ("Target date", 12), ("Status", 12),
    ],
    "Assumptions": [
        ("ID", 8), ("Raised", 11), ("Description", 55), ("Owner", 16),
        ("Validation approach", 40), ("Validate by", 12), ("Status", 12),
    ],
    "Issues": [
        ("ID", 8), ("Raised", 11), ("Description", 50), ("Owner", 16),
        ("Severity", 10), ("RAG", 8), ("Action plan", 45),
        ("Target date", 12), ("Status", 12),
    ],
    "Dependencies": [
        ("ID", 8), ("Raised", 11), ("Description", 50), ("Owner", 16),
        ("Depends on", 22), ("Direction", 12), ("Needed by", 12),
        ("RAG", 8), ("Status", 12),
    ],
}

STATUS_OPTIONS = '"Open,Monitoring,Closed,Escalated"'
RAG_OPTIONS = '"Red,Amber,Green"'
SCALE_OPTIONS = '"1,2,3,4,5"'
SEVERITY_OPTIONS = '"Critical,High,Medium,Low"'
DIRECTION_OPTIONS = '"Inbound,Outbound"'

DATA_ROWS = 200


def style_header(ws, columns):
    for col, (title, width) in enumerate(columns, start=1):
        cell = ws.cell(row=1, column=col, value=title)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
        ws.column_dimensions[get_column_letter(col)].width = width
    ws.freeze_panes = "A2"
    ws.row_dimensions[1].height = 28


def add_validation(ws, col_letter, formula):
    dv = DataValidation(type="list", formula1=formula, allow_blank=True)
    dv.error = "Pick a value from the list"
    dv.errorTitle = "Invalid entry"
    ws.add_data_validation(dv)
    dv.add(f"{col_letter}2:{col_letter}{DATA_ROWS + 1}")


def add_rag_formatting(ws, col_letter):
    rng = f"{col_letter}2:{col_letter}{DATA_ROWS + 1}"
    for value, fill in RAG_FILLS.items():
        ws.conditional_formatting.add(
            rng,
            CellIsRule(operator="equal", formula=[f'"{value}"'], fill=fill),
        )


def build_risks(ws):
    style_header(ws, SHEETS["Risks"])
    add_validation(ws, "E", SCALE_OPTIONS)
    add_validation(ws, "F", SCALE_OPTIONS)
    add_validation(ws, "H", RAG_OPTIONS)
    add_validation(ws, "K", STATUS_OPTIONS)
    add_rag_formatting(ws, "H")
    for row in range(2, DATA_ROWS + 2):
        score = ws.cell(row=row, column=7)
        score.value = f'=IF(AND(E{row}<>"",F{row}<>""),E{row}*F{row},"")'
        score.font = BODY_FONT
        rag = ws.cell(row=row, column=8)
        rag.value = (
            f'=IF(G{row}="","",IF(G{row}>=15,"Red",IF(G{row}>=8,"Amber","Green")))'
        )
        rag.font = BODY_FONT


def build_simple(ws, name, validations):
    style_header(ws, SHEETS[name])
    for col_letter, formula in validations:
        add_validation(ws, col_letter, formula)


def build_summary(wb):
    ws = wb.create_sheet("Summary", 0)
    ws.sheet_view.showGridLines = False
    title = ws.cell(row=1, column=2, value="RAID Summary")
    title.font = Font(name="Arial", bold=True, size=16, color="1F3864")
    ws.cell(row=2, column=2, value=f"Generated {date.today().isoformat()}").font = Font(
        name="Arial", size=9, italic=True, color="808080"
    )

    rows = [
        ("Open risks", '=COUNTIF(Risks!K:K,"Open")'),
        ("Red risks", '=COUNTIF(Risks!H:H,"Red")'),
        ("Open issues", '=COUNTIF(Issues!I:I,"Open")'),
        ("Critical issues", '=COUNTIF(Issues!E:E,"Critical")'),
        ("Open dependencies", '=COUNTIF(Dependencies!I:I,"Open")'),
        ("Unvalidated assumptions", '=COUNTIF(Assumptions!G:G,"Open")'),
        ("Escalated items (all)", 
         '=COUNTIF(Risks!K:K,"Escalated")+COUNTIF(Issues!I:I,"Escalated")'
         '+COUNTIF(Dependencies!I:I,"Escalated")+COUNTIF(Assumptions!G:G,"Escalated")'),
    ]
    for i, (label, formula) in enumerate(rows, start=4):
        lab = ws.cell(row=i, column=2, value=label)
        lab.font = Font(name="Arial", size=11)
        val = ws.cell(row=i, column=3, value=formula)
        val.font = Font(name="Arial", bold=True, size=11)
        val.alignment = Alignment(horizontal="center")
    ws.column_dimensions["B"].width = 28
    ws.column_dimensions["C"].width = 10


def main(path="raid_log.xlsx"):
    wb = Workbook()
    wb.remove(wb.active)

    build_risks(wb.create_sheet("Risks"))
    build_simple(wb.create_sheet("Assumptions"), "Assumptions", [("G", STATUS_OPTIONS)])
    build_simple(
        wb.create_sheet("Issues"),
        "Issues",
        [("E", SEVERITY_OPTIONS), ("F", RAG_OPTIONS), ("I", STATUS_OPTIONS)],
    )
    build_simple(
        wb.create_sheet("Dependencies"),
        "Dependencies",
        [("F", DIRECTION_OPTIONS), ("H", RAG_OPTIONS), ("I", STATUS_OPTIONS)],
    )
    add_rag_formatting(wb["Issues"], "F")
    add_rag_formatting(wb["Dependencies"], "H")
    build_summary(wb)

    wb.save(path)
    print(f"RAID log written to {path}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "raid_log.xlsx")
