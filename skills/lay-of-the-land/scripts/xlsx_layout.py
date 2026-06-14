"""xlsx_layout — consistent, formula-free multi-sheet "lay of the land" workbooks.

Why this exists: a reference/inventory workbook should look the same every time —
dark headers, a legend row, frozen panes, wrapped cells that size themselves,
section blocks, and semantic colour-coding by column. Hand-tuning that per
project is tedious and drifts. These helpers bake it in. No Excel formulas are
ever used, so there is nothing to recalculate and no #REF!/#VALUE! can occur.

Quick start:
    from xlsx_layout import (new_workbook, add_sheet, set_widths, title_block,
                             section, header_row, write_rows, freeze, finalize, by)
    wb = new_workbook()
    ws = add_sheet(wb, "2 · Inventory")
    set_widths(ws, [24, 16, 10, 50])
    r = title_block(ws, 4, "My Project — Inventory", "Legend: green=keep ...")
    r = header_row(ws, r, ["Name", "Owner", "Status", "What it does"])
    r = write_rows(ws, r, rows, cell_fill={3: by({"on": "good", "off": "muted"})})
    freeze(ws, "B" + str(r - len(rows)))   # freeze header + first column
    names, ok = finalize(wb, "/path/out.xlsx")

Colour keys (pass the KEY, not the hex, so palettes stay swappable):
    good=green  warn=yellow  bad=red  muted=grey  info=blue  accent=purple
    header=dark-slate  subhead=slate  intro=pale-blue  band=zebra
"""
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

FONT = "Arial"

COLORS = {
    "header":  "2F3A4A",  # dark slate — titles / header rows
    "subhead": "5B6B7B",  # slate — section sub-headers
    "intro":   "EAF0F6",  # pale blue — legend / intro row
    "band":    "F7F9FB",  # near-white — zebra banding
    "good":    "E2EFDA",  # green  — keep / ready / pass / read-only / safe
    "warn":    "FFF2CC",  # yellow — merge / needs-attention / in-between
    "bad":     "FCE4D6",  # red    — retire / needs-build / live effect / risk
    "muted":   "F2F2F2",  # grey   — disabled / N-A / by-design
    "info":    "DDEBF7",  # blue   — push / external / notable
    "accent":  "EDE3F2",  # purple — secondary category
    "white":   "FFFFFF",
    "ink":     "000000",
}

_thin = Side(style="thin", color="C8D0D8")
BORDER = Border(left=_thin, right=_thin, top=_thin, bottom=_thin)
_BAD_TITLE = set(r'/\?*[]:')


def _hex(key):
    return COLORS.get(key, key) if key else None


def _fill(key):
    h = _hex(key)
    return PatternFill("solid", fgColor=h) if h else None


def new_workbook():
    wb = Workbook()
    wb.remove(wb.active)  # start clean; add named sheets explicitly
    return wb


def open_workbook(path):
    return load_workbook(path)


def add_sheet(wb, name):
    """Add a sheet, sanitizing characters Excel forbids in tab names."""
    safe = "".join(("·" if c in _BAD_TITLE else c) for c in name)[:31]
    return wb.create_sheet(safe)


def style_cell(cell, *, fill=None, bold=False, color="ink", size=10,
               align="left", valign="top", wrap=True):
    cell.font = Font(name=FONT, size=size, bold=bold, color=_hex(color))
    cell.alignment = Alignment(wrap_text=wrap, vertical=valign, horizontal=align)
    cell.border = BORDER
    f = _fill(fill)
    if f:
        cell.fill = f


def auto_row_height(ws, row, texts):
    """Size a row to the tallest wrapped cell (by newline count). Cap so a giant
    cell can't blow out the row; viewers wrap the rest."""
    lines = 1
    for t in texts:
        if t is not None:
            lines = max(lines, str(t).count("\n") + 1)
    ws.row_dimensions[row].height = min(240, lines * 13.5 + 6)


def set_widths(ws, widths):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def title_block(ws, ncols, title, intro=None):
    """Row 1 = big title (merged). Row 2 = legend/intro (merged), if given.
    Returns the next free row."""
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    style_cell(ws.cell(1, 1, title), fill="header", bold=True, color="white",
               size=14, valign="center")
    ws.row_dimensions[1].height = 26
    if intro:
        ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
        style_cell(ws.cell(2, 1, intro), fill="intro", size=9, color="33414F")
        auto_row_height(ws, 2, [intro])
        return 3
    return 2


def section(ws, row, ncols, text, fill="subhead"):
    """A merged sub-header bar that splits a sheet into blocks. Returns next row."""
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncols)
    style_cell(ws.cell(row, 1, text), fill=fill, bold=True, color="white",
               valign="center")
    ws.row_dimensions[row].height = 22
    return row + 1


def header_row(ws, row, headers):
    for i, h in enumerate(headers, start=1):
        style_cell(ws.cell(row, i, h), fill="header", bold=True, color="white",
                   valign="center")
    ws.row_dimensions[row].height = 28
    return row + 1


def write_rows(ws, start_row, rows, *, bold_first=True, band=True, cell_fill=None):
    """Write data rows with banding + auto height.

    rows      : list of lists (each inner list is one row of cell values)
    bold_first: bold the first column (the row's name/key)
    band      : zebra-stripe alternate rows for readability
    cell_fill : optional {col_index(1-based): fn(value)->colour_key|None} to
                colour specific cells by their value — e.g. a status/verdict
                column. Use by({...}) to build such a function quickly.
    Returns the next free row.
    """
    r = start_row
    for row in rows:
        base = "band" if (band and (r - start_row) % 2 == 1) else None
        for i, v in enumerate(row, start=1):
            style_cell(ws.cell(r, i, v), bold=(bold_first and i == 1), fill=base)
            if cell_fill and i in cell_fill:
                key = cell_fill[i](v)
                if key:
                    ws.cell(r, i).fill = _fill(key)
                    ws.cell(r, i).font = Font(name=FONT, size=10, bold=True)
        auto_row_height(ws, r, row)
        r += 1
    return r


def by(mapping, default=None, contains=False):
    """Build a value->colour-key function for write_rows(cell_fill=...).

    by({"KEEP": "good", "RETIRE": "bad"})           # exact match
    by({"keep": "good"}, contains=True)             # substring match (case-insensitive)
    """
    def fn(v):
        s = str(v)
        if contains:
            low = s.lower()
            for k, c in mapping.items():
                if k.lower() in low:
                    return c
            return default
        return mapping.get(s, default)
    return fn


def freeze(ws, cell):
    """Freeze panes at a cell. 'A3' freezes rows 1-2; 'B3' also freezes column A."""
    ws.freeze_panes = cell


def finalize(wb, path):
    """Save, then reload to confirm the file is valid (no formulas => no recalc
    step needed). Returns (sheetnames, ok)."""
    wb.save(path)
    check = load_workbook(path)
    return check.sheetnames, True
