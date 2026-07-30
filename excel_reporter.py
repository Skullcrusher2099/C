"""
Excel Reporter — writes each test result as a row in pollution_database.xlsx
"""
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from openpyxl import Workbook, load_workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

logger = logging.getLogger(__name__)

SHEET  = "Pollution Tests"
SUMSH  = "Summary"

COLS = [
    ("S.No",           "serial",            6),
    ("Timestamp",      "timestamp",        22),
    ("Car Number",     "car_number",       16),
    ("CO (ppm)",       "co_ppm",           12),
    ("CO Limit",       "co_limit_ppm",     10),
    ("CO Result",      "co_pass",          10),
    ("AQI",            "air_quality_index",10),
    ("AQI Limit",      "aqi_limit",        10),
    ("AQI Category",   "aqi_category",     16),
    ("AQI Result",     "aqi_pass",         10),
    ("Standard",       "standard_applied", 20),
    ("OVERALL",        "result_label",     12),
    ("Remarks",        "remarks",          50),
]

def _border():
    s = Side(style="thin", color="AAAAAA")
    return Border(left=s, right=s, top=s, bottom=s)

def _header(ws):
    hfill = PatternFill("solid", fgColor="1F4E79")
    hfont = Font(bold=True, color="FFFFFF", size=11)
    for ci, (h, _, w) in enumerate(COLS, 1):
        c = ws.cell(row=1, column=ci, value=h)
        c.fill = hfill; c.font = hfont
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = _border()
        ws.column_dimensions[get_column_letter(ci)].width = w
    ws.row_dimensions[1].height = 26
    ws.freeze_panes = "A2"

def _row(ws, row_num, data, serial):
    is_pass = data.get("overall_pass", False)
    bg = "C6EFCE" if is_pass else "FFC7CE"
    vals = [
        serial,
        data.get("timestamp",""),
        data.get("car_number",""),
        round(data.get("co_ppm",0),1),
        round(data.get("co_limit_ppm",0),0),
        "PASS" if data.get("co_pass") else "FAIL",
        round(data.get("air_quality_index",0),1),
        round(data.get("aqi_limit",0),0),
        data.get("aqi_category",""),
        "PASS" if data.get("aqi_pass") else "FAIL",
        data.get("standard_applied",""),
        data.get("result_label",""),
        data.get("remarks",""),
    ]
    for ci, v in enumerate(vals, 1):
        c = ws.cell(row=row_num, column=ci, value=v)
        c.border = _border()
        c.alignment = Alignment(vertical="center")
        if COLS[ci-1][1] == "result_label":
            c.fill = PatternFill("solid", fgColor=bg)
            c.font = Font(bold=True)
            c.alignment = Alignment(horizontal="center", vertical="center")
        elif COLS[ci-1][1] in ("co_pass","aqi_pass"):
            pbg = "C6EFCE" if v=="PASS" else "FFC7CE"
            c.fill = PatternFill("solid", fgColor=pbg)
            c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[row_num].height = 18


class ExcelReporter:
    def __init__(self, filepath="output/pollution_database.xlsx"):
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        self._records = []
        if self.filepath.exists():
            self._wb = load_workbook(self.filepath)
            if SHEET not in self._wb.sheetnames:
                self._wb.create_sheet(SHEET, 0)
            self._ws = self._wb[SHEET]
            self._reload()
            logger.info("Loaded %d existing records", len(self._records))
        else:
            self._wb = Workbook()
            self._ws = self._wb.active
            self._ws.title = SHEET
            _header(self._ws)

    def _reload(self):
        self._records = []
        hmap = {c.value: i for i, c in enumerate(self._ws[1])}
        for row in self._ws.iter_rows(min_row=2, values_only=True):
            if not any(row): continue
            rec = {}
            for col_name, field, _ in COLS:
                idx = hmap.get(col_name)
                if idx is not None: rec[field] = row[idx]
            rec["overall_pass"] = (rec.get("result_label") == "PASS")
            self._records.append(rec)

    def append_verdict(self, d: dict) -> int:
        serial = len(self._records) + 1
        _row(self._ws, self._ws.max_row + 1, d, serial)
        self._records.append(d)
        return serial

    def save(self) -> str:
        # Rebuild summary sheet
        if SUMSH in self._wb.sheetnames:
            del self._wb[SUMSH]
        ws2 = self._wb.create_sheet(SUMSH)
        total  = len(self._records)
        passed = sum(1 for r in self._records if r.get("overall_pass"))
        ws2["A1"] = "Pollution Test Summary"
        ws2["A1"].font = Font(bold=True, size=14, color="1F4E79")
        ws2["A2"] = f"Generated: {datetime.now().strftime('%d-%b-%Y %H:%M')}"
        ws2["A4"] = "Total Tested";  ws2["B4"] = total
        ws2["A5"] = "Passed";        ws2["B5"] = passed
        ws2["A6"] = "Failed";        ws2["B6"] = total - passed
        ws2["A7"] = "Pass Rate (%)"; ws2["B7"] = round(passed/total*100,1) if total else 0
        ws2["B5"].fill = PatternFill("solid", fgColor="C6EFCE")
        ws2["B6"].fill = PatternFill("solid", fgColor="FFC7CE")
        ws2.column_dimensions["A"].width = 20
        ws2.column_dimensions["B"].width = 12
        self._wb.active = self._wb[SHEET]
        self._wb.save(self.filepath)
        logger.info("Saved → %s", self.filepath)
        return str(self.filepath)

    def append_and_save(self, d: dict) -> str:
        self.append_verdict(d)
        return self.save()

    def get_all_records(self): return list(self._records)
    def get_stats(self):
        t = len(self._records)
        p = sum(1 for r in self._records if r.get("overall_pass"))
        return {"total":t,"passed":p,"failed":t-p,"pass_rate_pct":round(p/t*100,1) if t else 0}
