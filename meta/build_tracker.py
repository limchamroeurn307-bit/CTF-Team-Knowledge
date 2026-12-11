#!/usr/bin/env python3
"""Build dist/CTF_Team_Progress_Tracker.xlsx (formulas live; recalc with the xlsx skill's recalc.py)."""
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "meta"))
from taxonomy import CATEGORIES, iter_types, load_status, status_of  # noqa: E402

F = "Arial"
HDR_FILL = PatternFill("solid", fgColor="2E5597")
INPUT = PatternFill("solid", fgColor="FFF2CC")
EXAMPLE = PatternFill("solid", fgColor="EDEDED")
THIN = Side(style="thin", color="C7CDD6")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
MEMBERS = ["P1", "P2", "P3", "P4"]
CATS = [v["title"] for v in CATEGORIES.values()]
LOG_ROWS = 500


def header(ws, row, cols, widths=None):
    for i, c in enumerate(cols, 1):
        cell = ws.cell(row=row, column=i, value=c)
        cell.font = Font(name=F, bold=True, color="FFFFFF")
        cell.fill = HDR_FILL
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        cell.border = BORDER
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = ws.cell(row=row + 1, column=1)


def style_range(ws, r1, r2, c1, c2, fill=None, fmt=None):
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            cell = ws.cell(row=r, column=c)
            cell.font = Font(name=F, size=10)
            cell.border = BORDER
            if fill:
                cell.fill = fill
            if fmt:
                cell.number_format = fmt


def title(ws, text, sub):
    ws["A1"] = text
    ws["A1"].font = Font(name=F, size=14, bold=True, color="1F3864")
    ws["A2"] = sub
    ws["A2"].font = Font(name=F, size=9, italic=True, color="555555")


def dv_list(ws, items, rng):
    dv = DataValidation(type="list", formula1='"' + ",".join(items) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(rng)


wb = Workbook()

# ---------------- How to use
ws = wb.active
ws.title = "How to use"
title(ws, "CTF Team Progress Tracker", "v0.1 · generated from the CTF-Team-Knowledge repository (meta/build_tracker.py)")
rows = [
    ("Yellow cells", "Inputs: type or pick from the drop-down. Everything else is calculated."),
    ("Grey rows", "Example rows showing the expected format. Overwrite or delete them (they are counted until you do)."),
    ("Members", "Rename players in the Members sheet; all other sheets use the codes P1–P4."),
    ("Practice Log", "One row per attempt (exercise, external challenge, or mock challenge). Feeds Dashboard and Type Coverage."),
    ("Skills Matrix", "Self/peer rating 0–4 per category, reviewed monthly. Gap = target − current."),
    ("Type Coverage", "All 247 taxonomy challenge types with attempts and solves per member (from Practice Log). "
                      "'KB status' shows whether the handbook chapter exists yet."),
    ("Dashboard", "Attempts, solves, success rate, median-ish time (average), AI-assisted share and hints per member and category."),
    ("Weak Areas", "Areas to improve, with evidence and a plan. Review in every retro."),
    ("Training Progress", "12-week milestones from TRAINING/README.md; mark Done with a date."),
    ("Mock Competitions", "One row per mock; per-member solves feed the Dashboard."),
    ("Competition Log", "Live challenge tracker for real events (same columns as TEMPLATES/competition_log_template.md)."),
    ("Rating scale", "0 = never practised · 1 = beginner exercises with hints · 2 = beginner without hints · "
                     "3 = intermediate within timebox · 4 = advanced / can teach it"),
]
for i, (k, v) in enumerate(rows, 4):
    ws.cell(row=i, column=1, value=k).font = Font(name=F, bold=True)
    ws.cell(row=i, column=2, value=v).font = Font(name=F)
    ws.cell(row=i, column=2).alignment = Alignment(wrap_text=True)
ws.column_dimensions["A"].width = 20
ws.column_dimensions["B"].width = 110

# ---------------- Members
ws = wb.create_sheet("Members")
title(ws, "Members", "Edit the yellow cells.")
header(ws, 4, ["Code", "Name", "Specialty", "Secondary", "Notes"], [8, 22, 34, 20, 40])
spec = [("P1", "Player 1", "Reverse Engineering + Digital Forensics"), ("P2", "Player 2", "Cryptography"),
        ("P3", "Player 3", "PWN / Binary Exploitation"), ("P4", "Player 4", "Web Exploitation")]
for i, (c, n, s) in enumerate(spec, 5):
    ws.cell(row=i, column=1, value=c)
    ws.cell(row=i, column=2, value=n)
    ws.cell(row=i, column=3, value=s)
    ws.cell(row=i, column=4, value="OSINT, Misc")
style_range(ws, 5, 8, 1, 5)
style_range(ws, 5, 8, 2, 2, INPUT)
style_range(ws, 5, 8, 5, 5, INPUT)

# ---------------- Skills Matrix
ws = wb.create_sheet("Skills Matrix")
title(ws, "Skills Matrix", "Rate 0–4 (see 'How to use'). Target: specialty 4, other categories 2, Shared Fundamentals 3.")
cols = ["Category"] + [f"{m} current" for m in MEMBERS] + [f"{m} target" for m in MEMBERS] + [f"{m} gap" for m in MEMBERS]
header(ws, 4, cols, [26] + [11] * 12)
spec_cat = {"P1": ["Reverse Engineering", "Digital Forensics"], "P2": ["Cryptography"],
            "P3": ["PWN / Binary Exploitation"], "P4": ["Web Exploitation"]}
for r, cat in enumerate(CATS, 5):
    ws.cell(row=r, column=1, value=cat)
    for j, m in enumerate(MEMBERS):
        ws.cell(row=r, column=2 + j, value=0)
        tgt = 4 if cat in spec_cat[m] else (3 if cat == "Shared Fundamentals" else 2)
        ws.cell(row=r, column=6 + j, value=tgt)
        cur, tg = get_column_letter(2 + j), get_column_letter(6 + j)
        ws.cell(row=r, column=10 + j, value=f"=MAX(0,{tg}{r}-{cur}{r})")
last = 4 + len(CATS)
style_range(ws, 5, last, 1, 13)
style_range(ws, 5, last, 2, 9, INPUT)
ws.cell(row=last + 1, column=1, value="Average current").font = Font(name=F, bold=True)
for j in range(4):
    col = get_column_letter(2 + j)
    c = ws.cell(row=last + 1, column=2 + j, value=f"=AVERAGE({col}5:{col}{last})")
    c.number_format = "0.0"
    c.font = Font(name=F, bold=True)
dv = DataValidation(type="whole", operator="between", formula1="0", formula2="4")
ws.add_data_validation(dv)
dv.add(f"B5:I{last}")

# ---------------- Practice Log
ws = wb.create_sheet("Practice Log")
title(ws, "Practice Log", "One row per attempt. Grey row = example; overwrite it.")
cols = ["Date", "Member", "Source", "Exercise / challenge", "Category", "Challenge type", "Difficulty",
        "Solved (Y/N)", "Time (min)", "Hints used", "AI used (Y/N)", "Record link", "Notes"]
header(ws, 4, cols, [12, 9, 16, 26, 24, 34, 13, 11, 10, 10, 11, 30, 30])
ex = ["2026-12-12", "P4", "web-lab", "W08 Catalogue search", "Web Exploitation", "SQL injection", "Beginner",
      "Y", 18, 0, "N", "CHALLENGES/…/writeup.md", "example row"]
for i, v in enumerate(ex, 1):
    ws.cell(row=5, column=i, value=v)
style_range(ws, 5, 5, 1, 13, EXAMPLE)
style_range(ws, 6, 4 + LOG_ROWS, 1, 13, INPUT)
for r in range(5, 5 + LOG_ROWS):
    ws.cell(row=r, column=1).number_format = "yyyy-mm-dd"
dv_list(ws, MEMBERS, f"B5:B{4 + LOG_ROWS}")
dv_list(ws, ["Beginner", "Intermediate", "Advanced"], f"G5:G{4 + LOG_ROWS}")
dv_list(ws, ["Y", "N"], f"H5:H{4 + LOG_ROWS}")
dv_list(ws, ["Y", "N"], f"K5:K{4 + LOG_ROWS}")
# Category list via Type Coverage sheet would exceed the inline limit; use a short inline list
dv_list(ws, ["Shared Fundamentals", "Web Exploitation", "Reverse Engineering", "Digital Forensics", "Cryptography",
             "PWN / Binary Exploitation", "OSINT", "Miscellaneous"], f"E5:E{4 + LOG_ROWS}")
PL = f"'Practice Log'!$B$5:$B${4 + LOG_ROWS}"
PE = f"'Practice Log'!$E$5:$E${4 + LOG_ROWS}"
PF = f"'Practice Log'!$F$5:$F${4 + LOG_ROWS}"
PH = f"'Practice Log'!$H$5:$H${4 + LOG_ROWS}"
PI = f"'Practice Log'!$I$5:$I${4 + LOG_ROWS}"
PJ = f"'Practice Log'!$J$5:$J${4 + LOG_ROWS}"
PK = f"'Practice Log'!$K$5:$K${4 + LOG_ROWS}"

# ---------------- Type Coverage
ws = wb.create_sheet("Type Coverage")
title(ws, "Challenge Type Coverage", "Attempts / solves per member, counted from Practice Log column F (type name must match).")
cols = ["Category", "Challenge type", "KB status"] + [f"{m} attempts" for m in MEMBERS] + [f"{m} solved" for m in MEMBERS] + ["Team solved"]
header(ws, 4, cols, [24, 40, 11] + [10] * 9)
status = load_status()
r = 5
for cat, g, n, t, rel in iter_types():
    ws.cell(row=r, column=1, value=CATEGORIES[cat]["title"])
    ws.cell(row=r, column=2, value=t)
    ws.cell(row=r, column=3, value=status_of(rel, status))
    for j, m in enumerate(MEMBERS):
        ws.cell(row=r, column=4 + j, value=f'=COUNTIFS({PL},"{m}",{PF},$B{r})')
        ws.cell(row=r, column=8 + j, value=f'=COUNTIFS({PL},"{m}",{PF},$B{r},{PH},"Y")')
    ws.cell(row=r, column=12, value=f"=SUM(H{r}:K{r})")
    r += 1
TC_LAST = r - 1
style_range(ws, 5, TC_LAST, 1, 12)
ws.auto_filter.ref = f"A4:L{TC_LAST}"

# ---------------- Mock Competitions
ws = wb.create_sheet("Mock Competitions")
title(ws, "Mock Competitions", "One row per mock. Grey row = example.")
cols = ["Date", "Mock #", "Duration (h)", "AI allowed (Y/N)", "Challenges offered"] + [f"{m} solves" for m in MEMBERS] + \
       ["Team solves", "Team solve rate", "Score", "Retro notes"]
header(ws, 4, cols, [12, 8, 11, 11, 12, 9, 9, 9, 9, 11, 12, 10, 40])
ex = ["2026-12-26", 1, 2, "Y", 8, 1, 1, 1, 2, None, None, 500, "example row: hand-overs were slow"]
for i, v in enumerate(ex, 1):
    ws.cell(row=5, column=i, value=v)
for rr in range(5, 25):
    ws.cell(row=rr, column=10, value=f'=IF(COUNT(F{rr}:I{rr})=0,"",SUM(F{rr}:I{rr}))')
    ws.cell(row=rr, column=11, value=f'=IF(OR(E{rr}="",E{rr}=0,J{rr}=""),"",J{rr}/E{rr})')
    ws.cell(row=rr, column=11).number_format = "0.0%"
    ws.cell(row=rr, column=1).number_format = "yyyy-mm-dd"
style_range(ws, 5, 5, 1, 13, EXAMPLE)
style_range(ws, 6, 24, 1, 13, INPUT)
style_range(ws, 5, 24, 10, 11)
for rr in range(5, 25):
    ws.cell(row=rr, column=11).number_format = "0.0%"
    ws.cell(row=rr, column=1).number_format = "yyyy-mm-dd"

# ---------------- Dashboard
ws = wb.create_sheet("Dashboard", 1)
title(ws, "Dashboard", "All values are formulas over Practice Log and Mock Competitions. Includes example rows until you delete them.")
header(ws, 4, ["Member", "Name", "Attempts", "Solved", "Success rate", "Avg time (min)", "Avg hints",
               "AI-assisted share", "Mock solves", "Types practised"], [10, 18, 10, 10, 12, 13, 10, 14, 11, 13])
for i, m in enumerate(MEMBERS, 5):
    ws.cell(row=i, column=1, value=m)
    ws.cell(row=i, column=2, value=f"=INDEX(Members!$B$5:$B$8,MATCH(A{i},Members!$A$5:$A$8,0))")
    ws.cell(row=i, column=3, value=f'=COUNTIFS({PL},A{i})')
    ws.cell(row=i, column=4, value=f'=COUNTIFS({PL},A{i},{PH},"Y")')
    ws.cell(row=i, column=5, value=f'=IF(C{i}=0,"",D{i}/C{i})')
    ws.cell(row=i, column=6, value=f'=IFERROR(AVERAGEIFS({PI},{PL},A{i}),"")')
    ws.cell(row=i, column=7, value=f'=IFERROR(AVERAGEIFS({PJ},{PL},A{i}),"")')
    ws.cell(row=i, column=8, value=f'=IF(C{i}=0,"",COUNTIFS({PL},A{i},{PK},"Y")/C{i})')
    mc = get_column_letter(6 + MEMBERS.index(m))
    ws.cell(row=i, column=9, value=f"=SUM('Mock Competitions'!{mc}5:{mc}24)")
    tc = get_column_letter(4 + MEMBERS.index(m))
    ws.cell(row=i, column=10, value=f"=COUNTIF('Type Coverage'!{tc}5:{tc}{TC_LAST},\">0\")")
style_range(ws, 5, 8, 1, 10)
for i in range(5, 9):
    ws.cell(row=i, column=5).number_format = "0.0%"
    ws.cell(row=i, column=8).number_format = "0.0%"
    ws.cell(row=i, column=6).number_format = "0.0"
    ws.cell(row=i, column=7).number_format = "0.0"
ws.cell(row=9, column=1, value="Team").font = Font(name=F, bold=True)
ws["C9"] = "=SUM(C5:C8)"
ws["D9"] = "=SUM(D5:D8)"
ws["E9"] = '=IF(C9=0,"",D9/C9)'
ws["E9"].number_format = "0.0%"
ws["H9"] = f'=IF(C9=0,"",COUNTIFS({PK},"Y")/C9)'
ws["H9"].number_format = "0.0%"
style_range(ws, 9, 9, 1, 10)
for c in range(1, 11):
    ws.cell(row=9, column=c).font = Font(name=F, bold=True)
ws["E9"].number_format = "0.0%"
ws["H9"].number_format = "0.0%"

ws.cell(row=12, column=1, value="By category").font = Font(name=F, size=12, bold=True, color="1F3864")
for j, h in enumerate(["Category", "Attempts", "Solved", "Success rate", "KB types", "KB complete/written"]):
    c = ws.cell(row=13, column=1 + j, value=h)
    c.font = Font(name=F, bold=True, color="FFFFFF")
    c.fill = HDR_FILL
for i, cat in enumerate(CATS, 14):
    ws.cell(row=i, column=1, value=cat)
    ws.cell(row=i, column=2, value=f"=COUNTIFS({PE},A{i})")
    ws.cell(row=i, column=3, value=f'=COUNTIFS({PE},A{i},{PH},"Y")')
    ws.cell(row=i, column=4, value=f'=IF(B{i}=0,"",C{i}/B{i})')
    ws.cell(row=i, column=4).number_format = "0.0%"
    ws.cell(row=i, column=5, value=f"=COUNTIF('Type Coverage'!$A$5:$A${TC_LAST},A{i})")
    ws.cell(row=i, column=6, value=f"=COUNTIFS('Type Coverage'!$A$5:$A${TC_LAST},A{i},'Type Coverage'!$C$5:$C${TC_LAST},\"<>planned\")")
style_range(ws, 14, 13 + len(CATS), 1, 6)
for i in range(14, 14 + len(CATS)):
    ws.cell(row=i, column=4).number_format = "0.0%"
ws.column_dimensions["A"].width = 26

# ---------------- Weak Areas
ws = wb.create_sheet("Weak Areas")
title(ws, "Weak Areas", "Review in every retro.")
header(ws, 4, ["Member", "Area / challenge type", "Evidence", "Plan (exercise, resource)", "Target date", "Status"],
       [9, 30, 40, 40, 12, 12])
for i, v in enumerate(["P2", "Blind SQL injection", "W09 took 70 min with both hints", "Redo W09 without hints; PortSwigger blind SQLi labs",
                       "2027-01-15", "Open"], 1):
    ws.cell(row=5, column=i, value=v)
style_range(ws, 5, 5, 1, 6, EXAMPLE)
style_range(ws, 6, 60, 1, 6, INPUT)
dv_list(ws, MEMBERS, "A5:A60")
dv_list(ws, ["Open", "In progress", "Done"], "F5:F60")

# ---------------- Training Progress
ws = wb.create_sheet("Training Progress")
title(ws, "Training Progress (12-week plan)", "From TRAINING/README.md. Mark Done with a completion date.")
header(ws, 4, ["Weeks", "Milestone", "Member(s)", "Status", "Completed on", "Notes"], [9, 70, 12, 12, 13, 30])
ms = [("1–2", "All players: 4 beginner web exercises solved (W01, W03, W06, W07)", "All"),
      ("3–4", "P4: all Beginner web exercises, ≥ 80% within timebox", "P4"),
      ("3–4", "Cross-training: W08, W11, W12 solved by P1–P3", "P1–P3"),
      ("5–6", "Mock #1 (2 h, mixed) held and retro recorded", "All"),
      ("7–8", "P4: ≥ 70% of Intermediate web exercises within timebox", "P4"),
      ("9–10", "Mock #2 (4 h, full team) held and retro recorded", "All"),
      ("11–12", "P4: ≥ 50% of Advanced web exercises; teaches one session", "P4"),
      ("11–12", "Mock #3 (AI off) held and retro recorded", "All"),
      ("ongoing", "Each player: 2 toolkit contributions with tests", "All"),
      ("ongoing", "AI-assisted share in Practice Log decreasing month over month", "All")]
for i, (w, m, who) in enumerate(ms, 5):
    ws.cell(row=i, column=1, value=w)
    ws.cell(row=i, column=2, value=m)
    ws.cell(row=i, column=3, value=who)
    ws.cell(row=i, column=4, value="Not started")
    ws.cell(row=i, column=5).number_format = "yyyy-mm-dd"
style_range(ws, 5, 4 + len(ms), 1, 6)
style_range(ws, 5, 4 + len(ms), 4, 6, INPUT)
dv_list(ws, ["Not started", "In progress", "Done"], f"D5:D{4 + len(ms)}")

# ---------------- Competition Log
ws = wb.create_sheet("Competition Log")
title(ws, "Competition Log (live challenge tracker)", "Event: ____  · Flag text never goes here: write 'accepted'.")
header(ws, 4, ["Challenge", "Category", "Difficulty", "Assigned", "Status", "Current hypothesis", "Useful findings",
               "Blockers", "Time spent (min)", "Flag verified", "Writeup completed"],
       [22, 14, 11, 10, 11, 34, 34, 24, 10, 10, 10])
for i, v in enumerate(["login-portal", "Web", "easy", "P4", "solved", "JSON null password", "null accepted", "", 10,
                       "Y", "Y"], 1):
    ws.cell(row=5, column=i, value=v)
style_range(ws, 5, 5, 1, 11, EXAMPLE)
style_range(ws, 6, 80, 1, 11, INPUT)
dv_list(ws, ["new", "triage", "working", "blocked", "solved", "parked", "abandoned"], "E5:E80")
dv_list(ws, ["Y", "N"], "J5:K80")
ws.cell(row=82, column=1, value="Solved").font = Font(name=F, bold=True)
ws.cell(row=82, column=2, value='=COUNTIF(E5:E80,"solved")')
ws.cell(row=83, column=1, value="Flags verified").font = Font(name=F, bold=True)
ws.cell(row=83, column=2, value='=COUNTIF(J5:J80,"Y")')
ws.cell(row=84, column=1, value="Total time (h)").font = Font(name=F, bold=True)
ws.cell(row=84, column=2, value="=SUM(I5:I80)/60")
ws.cell(row=84, column=2).number_format = "0.0"

for sheet in wb.worksheets:
    for row in sheet.iter_rows():
        for c in row:
            if c.font is None or c.font.name != F:
                c.font = Font(name=F, size=c.font.size if c.font else 10, bold=c.font.bold if c.font else False,
                              italic=c.font.italic if c.font else False, color=c.font.color if c.font else None)

out = ROOT / "dist" / "CTF_Team_Progress_Tracker.xlsx"
out.parent.mkdir(exist_ok=True)
wb.save(out)
print("wrote", out)
