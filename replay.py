"""Regenerate the survey workbook published with Al Mazrouei et al. (2026) from one NumPy seed.

    np.random.seed(123)
    8 demographic columns: np.random.shuffle of an array built from the counts in Table 1
    60 questionnaire items: np.clip(np.round(np.random.normal(mean, sd, 500)), 1, top)
                            with (mean, sd) = the subscale's Table 3 values

All columns are drawn from one stream, in spreadsheet column order. `survey_data.csv` holds the
published workbook (JPPP_A_2650578_SM9995.xlsx, Sheet1). The script writes `compare.csv`
(published, generated, diff for every column) and exits non-zero on any mismatch.

For the questionnaire items `generated` is the exact draw, before rounding and clipping. A
published value matches when it equals the draw rounded to the nearest whole number and clipped to
the scale (1-4 for the DHL items, 1-5 for all others). For the demographic columns `generated` is
the category label that the shuffle puts in that row, and `diff` is left blank.

Needs only NumPy.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 500

# (column, [(category, count), ...]); counts are those printed in Table 1 of the paper
DEMOGRAPHICS = [
    ("AgeGroup", [("21-29", 205), ("30-39", 151), ("40-49", 95), ("50+", 49)]),
    ("Gender", [("Female", 405), ("Male", 95)]),
    ("Experience", [("<1", 76), ("1-5", 174), ("6-10", 129), (">10", 121)]),
    ("Education", [("Diploma", 100), ("BSc", 350), ("MSc", 38), ("PhD", 12)]),
    ("Role", [("Staff Nurse", 375), ("Charge Nurse", 75), ("Nurse Manager", 50)]),
    ("ClinicalUnit", [("Medical-Surgical", 200), ("ICU", 100), ("Emergency", 100), ("Outpatient", 75), ("Other", 25)]),
    ("HospitalType", [("Public", 210), ("Private", 165), ("University", 125)]),
    ("WeeklyHours", [("<40", 133), ("40-49", 279), (">=50", 88)]),
]

# (column prefix, number of items, mean, sd, top of scale); mean and sd are the subscale's
# "Mean (SD)" in Table 3, scale range 1-4 for the DHLI and 1-5 for every other instrument
ITEMS = [
    ("DHL_Operational", 4, 3.65, 0.45, 4),
    ("DHL_Navigation", 4, 3.54, 0.52, 4),
    ("DHL_Information", 4, 3.21, 0.68, 4),
    ("DHL_Reliability", 4, 2.91, 0.74, 4),
    ("DHL_Relevance", 4, 3.12, 0.65, 4),
    ("DHL_Privacy", 4, 3.25, 0.70, 4),
    ("PSC_Teamwork", 2, 4.21, 0.72, 5),
    ("PSC_Safety", 2, 3.80, 0.81, 5),
    ("PSC_JobSat", 2, 3.70, 0.95, 5),
    ("PSC_Stress", 2, 3.55, 1.05, 5),
    ("PSC_Mgmt", 2, 3.34, 0.92, 5),
    ("PSC_WorkCond", 2, 3.65, 0.88, 5),
    ("CDMNS_Alt", 2, 3.75, 0.75, 5),
    ("CDMNS_Obj", 2, 4.05, 0.70, 5),
    ("CDMNS_Cons", 2, 3.90, 0.72, 5),
    ("CDMNS_Info", 2, 4.10, 0.65, 5),
    ("TA_PU", 2, 4.27, 0.75, 5),
    ("TA_PEOU", 2, 3.83, 0.90, 5),
    ("TA_BI", 2, 3.29, 0.84, 5),
    ("ATT_", 4, 4.08, 0.75, 5),
    ("Barrier", 4, 3.61, 1.04, 5),
    ("Facilitator", 4, 3.84, 0.88, 5),
]


def generate():
    """Return {column: (generated values, rule)} in spreadsheet column order."""
    np.random.seed(123)
    out = {}
    for col, cats in DEMOGRAPHICS:
        arr = np.repeat([c for c, _ in cats], [n for _, n in cats])
        np.random.shuffle(arr)
        out[col] = arr
    for prefix, k, mean, sd, top in ITEMS:
        for i in range(1, k + 1):
            col = f"{prefix}{i}" if prefix.endswith("_") else f"{prefix}_{i}"
            out[col] = (np.random.normal(mean, sd, N), top)
    return out


def main():
    with open(HERE / "survey_data.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == N
    gen = generate()
    columns = list(rows[0])
    assert columns[0] == "ID" and columns[1:] == list(gen), "column order differs from the workbook"

    header = ["ID"]
    for c in columns[1:]:
        header += [f"{c}_published", f"{c}_generated", f"{c}_diff"]
    out = [[r["ID"]] for r in rows]
    per_col = {}
    for c in columns[1:]:
        ok = 0
        for i, r in enumerate(rows):
            if c in dict(DEMOGRAPHICS):
                g = str(gen[c][i])
                out[i] += [r[c], g, ""]
                ok += r[c] == g
            else:
                draw, top = gen[c]
                g = float(draw[i])
                p = float(r[c])
                d = p - g
                out[i] += [r[c], repr(g), "0" if d == 0 else f"{d:.2e}"]
                ok += p == min(max(float(np.round(g)), 1.0), float(top))
        per_col[c] = ok
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(out)

    demo = [c for c, _ in DEMOGRAPHICS]
    d_ok = sum(per_col[c] for c in demo)
    i_ok = sum(v for c, v in per_col.items() if c not in demo)
    print(f"demographic columns (np.random.shuffle of the Table 1 counts): {d_ok} of {N * len(demo)} cells reproduced")
    print(f"questionnaire items (clip(round(normal(Table 3 mean, sd)))):   {i_ok} of {N * (len(columns) - 1 - len(demo))} cells reproduced")
    bad = [c for c, v in per_col.items() if v != N]
    for c in bad:
        print(f"  mismatch in {c}: {N - per_col[c]} cells")
    total = d_ok + i_ok
    n = N * (len(columns) - 1)
    print(f"\n{total} of {n} cells reproduced (ID, the row number 1-{N}, is not drawn).")
    sys.exit(0 if total == n else 1)


if __name__ == "__main__":
    main()
