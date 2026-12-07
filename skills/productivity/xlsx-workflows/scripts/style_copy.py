"""Copy formatting only; deliberately does not copy values or restructure sheets."""
from copy import copy

def clone_row_style(ws, target_row, source_row, ncols):
    dim = copy(ws.row_dimensions[source_row])
    dim.index = target_row
    ws.row_dimensions[target_row] = dim
    for col in range(1, ncols + 1):
        src, dst = ws.cell(source_row, col), ws.cell(target_row, col)
        dst.font = copy(src.font)
        dst.fill = copy(src.fill)
        dst.border = copy(src.border)
        dst.alignment = copy(src.alignment)
        dst.number_format = src.number_format
        dst.protection = copy(src.protection)
