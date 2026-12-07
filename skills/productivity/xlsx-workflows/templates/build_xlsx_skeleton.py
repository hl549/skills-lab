#!/usr/bin/env python3
"""Skeleton for a multi-sheet xlsx generator. Copy to <workdir>/build_xlsx.py,
then append one table data block (T1 = [...], T2 = [...], ...) per small patch,
always re-including the sentinel line `data = json.load(...)` verbatim in both
old_string and new_string so it is never lost. See SKILL.md for the full workflow."""
import json
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill

D = "/home/<user>/.hermes/paper-digest"  # <-- point at your source dir
OUT = f"{D}/deliverable.xlsx"            # <-- output path

HDR_FILL = PatternFill("solid", fgColor="2F5B7C")
WRAP = Alignment(wrap_text=True, vertical="top")


def sheet(ws, header, rows, widths):
    """Write header + data rows with bold white-on-blue header and wrapped cells."""
    ws.append(header)
    for cell in ws[1]:
        cell.fill = HDR_FILL
        cell.font = Font(bold=True, color="FFFFFF")
    for row in rows:
        ws.append(row)
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[chr(64 + i)].width = w
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = WRAP


def note_row(ws, label, text, merge_end_col, height=50):
    """Bold label + merged wrapped summary/note row below a table."""
    r = ws.max_row + 2
    ws.cell(row=r, column=1, value=label).font = Font(bold=True)
    c = ws.cell(row=r, column=2, value=text)
    c.alignment = WRAP
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=merge_end_col)
    ws.row_dimensions[r].height = height


wb = Workbook()

# ---------- Sheet 1 example: article list from a JSON source ----------
data = json.load(open(f"{D}/source.json"))          # SENTINEL — keep this line in every patch below it
kept = data["kept"]                                  # adapt to your schema (score/year sort etc.)
rows1 = []
for i, p in enumerate(kept, 1):
    doi = (p.get("doi") or "").strip()
    rows1.append([i, p.get("title", ""), p.get("journal", ""),
                  p.get("year", ""), f"https://doi.org/{doi}" if doi else ""])
ws1 = wb.active
ws1.title = "Articles"
sheet(ws1, ["No.", "Title", "Journal", "Year", "Web Link (DOI)"], rows1, [5, 70, 32, 8, 44])

# ---------- Append more sheets here, one small patch per table: ----------
# ws = wb.create_sheet("Table1")
# sheet(ws, [...], T1, [...]); note_row(ws, "Summary", T1_NOTE, len(headers))

wb.save(OUT)
print("SAVED", OUT, "sheets:", wb.sheetnames)
