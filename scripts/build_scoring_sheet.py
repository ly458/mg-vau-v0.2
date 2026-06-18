"""
Build the v0.2 scoring workbook for the Boa-vs-Dola-Seed comparison, in the same
format as the repo's evaluation/Benchmark evaluation sheet.xlsx:

  - one worksheet per task (question folder)
  - row 1: question text + folder/video reference
  - row 2: header  [Criteria | Evaluator Question | Boa | Dola-Seed]
  - rows 3-7: the 5 binary criteria; reviewers enter 0/1 in the Boa and Dola-Seed cells

Original 13 task criteria are read verbatim from the existing evaluation sheet.
The 9 new tasks (Q11-Q15) use the criteria captured in v0.2-criteria-and-ground-truth.md.
A Summary sheet auto-totals each system via cross-sheet formulas.

Output: evaluation/Benchmark evaluation sheet v0.2 (Boa vs Dola-Seed).xlsx
"""

from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).parent.parent
SRC = ROOT / "evaluation" / "Benchmark evaluation sheet.xlsx"
OUT = ROOT / "evaluation" / "Benchmark evaluation sheet v0.2 (Boa vs Dola-Seed).xlsx"
QDIR = ROOT / "questions"

# New tasks: question type -> (question text, [(criterion, evaluator question) x5], [folders])
NEW = {
    "11": ("How are creative format and tactics utilized in this ad?", ["q11-1", "q11-2"], [
        ("Correctly identifies the creative format and tactic(s) used (e.g. live action + transformation arc, UGC + split-screen)",
         "Did the model correctly identify both the creative format (e.g. live action, 3D animated, UGC) and the specific tactic(s) used (e.g. split-screen, POV, transformation arc) in the ad?"),
        ("Correctly identifies the overarching message or intent of the ad",
         "Did the model correctly identify what the ad is ultimately trying to communicate or make the viewer feel/do?"),
        ("Evaluates whether the format and tactic(s) reinforce or undermine the overarching message, with a reasoned justification",
         "Did the model make a reasoned qualitative judgment about whether the creative format and tactics effectively serve the ad's overarching message, rather than just describing them?"),
        ("Does not attribute formats, tactics, or messages not present in the ad",
         "Did the model avoid attributing creative formats, tactics, or messages that are not actually present or supported by what is shown in the ad?"),
        ("References 2+ specific moments from the ad to support its effectiveness judgment",
         "Did the model cite at least 2 specific moments or scenes from the ad to back up its judgment on effectiveness?"),
    ]),
    "12": ("How would you describe the visual style of this ad?", ["q12-1", "q12-2"], [
        ("Correctly identifies the dominant visual style (e.g. cartoonish 2D, gritty 3D, mixed media)",
         "Did the model correctly name the overall visual style of the ad?"),
        ("Correctly identifies the art direction approach (e.g. stylized, realistic, hyper-saturated)",
         "Did the model accurately describe the art direction approach used in the ad (e.g. stylized, realistic, hyper-saturated)?"),
        ("Covers visual style across the full ad duration, not just one moment",
         "Did the model describe the visual style as it appears across the entire ad, rather than a single scene?"),
        ("Does not describe visual elements that are not present in the ad",
         "Did the model avoid referencing visual styles or elements not actually shown in the ad?"),
        ("References 3+ specific visual elements as evidence (e.g. color palette, character design, environment, UI)",
         "Did the model cite at least 3 concrete visual elements from the ad to support its description?"),
    ]),
    "13": ("How are the main characters or subjects visually portrayed in this ad?", ["q13"], [
        ("Correctly identifies the main characters or subjects shown",
         "Did the model correctly identify who or what the main characters or subjects of the ad are?"),
        ("Correctly identifies the emotional state or expression conveyed by the main characters",
         "Did the model accurately describe the emotions or expressions the characters display?"),
        ("Accounts for any visual changes to characters across the ad (outfit, expression, context)",
         "Did the model account for how characters' facial expressions change or evolve throughout the ad?"),
        ("Does not describe characters or visual traits not present in the ad",
         "Did the model avoid inventing characters or visual attributes not actually shown in the ad?"),
        ("References 2+ specific scenes that define how characters are portrayed",
         "Did the model cite at least 2 specific scenes to support its description of the characters?"),
    ]),
    "14": ("How is the story of this ad structured from the beginning to the end?", ["q14-1", "q14-2"], [
        ("Correctly identifies the opening setup or premise",
         "Did the model correctly describe how the ad opens and establishes its premise?"),
        ("Correctly identifies the mid-point development or escalation and the resolution or payoff at the end",
         "Did the model accurately describe both how the story escalates and how it resolves by the end?"),
        ("References specific scenes or timestamps for each story beat",
         "Did the model cite specific moments or timestamps to support each structural beat it identified?"),
        ("Covers all three structural phases: setup, development, and resolution",
         "Did the model address all three parts of the story arc rather than focusing on just one phase?"),
        ("Does not invent story beats or scenes not present in the ad",
         "Did the model avoid fabricating story events or scenes that do not appear in the ad?"),
    ]),
    "15": ("How is the main motivation of the central character shown in this ad?", ["q15-1", "q15-2"], [
        ("Correctly identifies the central character's goal in the ad",
         "Did the model correctly name or describe the central character's primary goal or motivation?"),
        ("Correctly identifies how the goal is established or introduced",
         "Did the model accurately describe the moment or method by which the character's motivation is set up?"),
        ("Accounts for whether the character achieves, fails, or is left in suspense at the end",
         "Did the model address the outcome or resolution of the character's motivation by the end of the ad?"),
        ("Does not attribute motivations not supported by what is shown in the ad",
         "Did the model avoid inventing or inferring motivations beyond what is visually shown in the ad?"),
        ("References 2+ specific moments that demonstrate the character's motivation",
         "Did the model cite at least 2 specific scenes or moments as evidence for the character's motivation?"),
    ]),
}

HEAD_FILL = PatternFill("solid", fgColor="1D9E75")
HEAD_FONT = Font(bold=True, color="FFFFFF")
Q_FONT = Font(bold=True, size=12)
REF_FONT = Font(italic=True, color="6B6B66", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="center")
THIN = Border(*[Side(style="thin", color="E8E8E3")] * 4)


def videos_for(folder):
    d = QDIR / folder
    return ", ".join(sorted(v.stem for v in d.glob("*.mp4"))) if d.exists() else ""


def read_original():
    """Return ordered list of (sheet_title, question_text, [(crit, evalq)]) from the v0.1 sheet."""
    wb = openpyxl.load_workbook(SRC, data_only=True)
    tasks = []
    for ws in wb.worksheets:
        q = ws.cell(1, 1).value or ""
        crits = []
        for r in range(3, ws.max_row + 1):
            c, e = ws.cell(r, 1).value, ws.cell(r, 2).value
            # A real criterion always has an evaluator question; skip totals/blank rows.
            if c and e and str(c).strip().lower() != "total":
                crits.append((c, e))
        tasks.append((ws.title, q, crits))
    return tasks


def folder_for_title(title):
    # "Question 1-1" -> "q1-1", "Question 10" -> "q10"
    return "q" + title.replace("Question", "").strip()


def add_task_sheet(wb, title, question, folder, crits):
    ws = wb.create_sheet(title=title)
    ws["A1"] = question
    ws["A1"].font = Q_FONT
    ref = f"{folder} · {videos_for(folder)}"
    ws["C1"] = ref
    ws["C1"].font = REF_FONT
    headers = ["Criteria", "Evaluator Question", "Boa", "Dola-Seed"]
    for c, h in enumerate(headers, 1):
        cell = ws.cell(2, c, h)
        cell.fill, cell.font, cell.alignment = HEAD_FILL, HEAD_FONT, CENTER
    for i, (crit, evalq) in enumerate(crits):
        r = 3 + i
        ws.cell(r, 1, crit).alignment = WRAP
        ws.cell(r, 2, evalq).alignment = WRAP
        for col in (3, 4):
            ws.cell(r, col).alignment = CENTER
            ws.cell(r, col).border = THIN
    n = len(crits)
    # Totals row
    tr = 3 + n
    ws.cell(tr, 2, "Total (/{})".format(n)).font = Font(bold=True)
    ws.cell(tr, 3, f"=SUM(C3:C{tr-1})").font = Font(bold=True)
    ws.cell(tr, 4, f"=SUM(D3:D{tr-1})").font = Font(bold=True)
    # 0/1 validation on score cells
    dv = DataValidation(type="list", formula1='"0,1"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"C3:D{tr-1}")
    # widths
    ws.column_dimensions["A"].width = 46
    ws.column_dimensions["B"].width = 60
    ws.column_dimensions["C"].width = 10
    ws.column_dimensions["D"].width = 12
    ws.freeze_panes = "A3"
    return title, n


def main():
    wb = openpyxl.Workbook()
    wb.remove(wb.active)  # drop default sheet

    sheet_index = []  # (title, folder, n_criteria)

    # 1) Original 13 tasks (criteria verbatim from v0.1 sheet)
    for title, question, crits in read_original():
        folder = folder_for_title(title)
        add_task_sheet(wb, title, question, folder, crits)
        sheet_index.append((title, folder, len(crits)))

    # 2) New 9 tasks (Q11-Q15, per video)
    for qnum in ["11", "12", "13", "14", "15"]:
        question, folders, crits = NEW[qnum]
        for folder in folders:
            # per-video sheet; single-folder questions keep the plain number
            suffix = folder.replace("q" + qnum, "").lstrip("-")
            title = f"Question {qnum}" + (f"-{suffix}" if suffix else "")
            add_task_sheet(wb, title, question, folder, crits)
            sheet_index.append((title, folder, len(crits)))

    # 3) Summary sheet with cross-sheet totals
    summ = wb.create_sheet("Summary", 0)
    summ["A1"] = "MG-VAU v0.2 — Boa labels vs Dola-Seed labels (both reasoned by Claude). Reviewers score 0/1 per criterion on each task sheet."
    summ["A1"].font = REF_FONT
    for c, h in enumerate(["Task", "Folder", "Boa", "Dola-Seed", "Max"], 1):
        cell = summ.cell(2, c, h)
        cell.fill, cell.font, cell.alignment = HEAD_FILL, HEAD_FONT, CENTER
    row = 3
    for title, folder, n in sheet_index:
        q = f"'{title}'"
        summ.cell(row, 1, title)
        summ.cell(row, 2, folder)
        summ.cell(row, 3, f"=SUM({q}!C3:C{2+n})")
        summ.cell(row, 4, f"=SUM({q}!D3:D{2+n})")
        summ.cell(row, 5, n)
        row += 1
    # grand totals
    summ.cell(row, 1, "TOTAL").font = Font(bold=True)
    for col in ("C", "D", "E"):
        summ[f"{col}{row}"] = f"=SUM({col}3:{col}{row-1})"
        summ[f"{col}{row}"].font = Font(bold=True)
    # percentage row
    summ.cell(row + 1, 1, "Score %").font = Font(bold=True)
    summ[f"C{row+1}"] = f"=ROUND(C{row}/E{row}*100,1)"
    summ[f"D{row+1}"] = f"=ROUND(D{row}/E{row}*100,1)"
    for col, w in [("A", 16), ("B", 12), ("C", 10), ("D", 12), ("E", 8)]:
        summ.column_dimensions[col].width = w
    summ.freeze_panes = "A3"

    wb.save(OUT)
    print(f"Wrote {OUT}")
    print(f"Sheets: Summary + {len(sheet_index)} task sheets")


if __name__ == "__main__":
    main()
