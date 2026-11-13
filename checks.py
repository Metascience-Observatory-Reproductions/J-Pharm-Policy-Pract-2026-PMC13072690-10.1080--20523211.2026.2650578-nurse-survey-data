"""Consistency checks on the published workbook that need no random-number generator.

Compares the workbook (survey_data.csv = JPPP_A_2650578_SM9995.xlsx, Sheet1) with the numbers the
paper prints in Tables 1, 2, 3, 5 and 6 and in its text. Needs NumPy and SciPy.
"""
import itertools

import numpy as np
import pandas as pd
from scipy import stats

d = pd.read_csv("survey_data.csv")
n = len(d)
print(f"workbook: {n} rows, {d.shape[1]} columns\n")


def alpha(x):
    x = np.asarray(x, float)
    k = x.shape[1]
    return k / (k - 1) * (1 - x.var(0, ddof=1).sum() / x.sum(1).var(ddof=1))


# --- 1. Table 1 counts -----------------------------------------------------------------------
TABLE1 = {
    "AgeGroup": {"21-29": 205, "30-39": 151, "40-49": 95, "50+": 49},
    "Gender": {"Female": 405, "Male": 95},
    "Experience": {"<1": 76, "1-5": 174, "6-10": 129, ">10": 121},
    "Education": {"Diploma": 100, "BSc": 350, "MSc": 38, "PhD": 12},
    "Role": {"Staff Nurse": 375, "Charge Nurse": 75, "Nurse Manager": 50},
    "ClinicalUnit": {"Medical-Surgical": 200, "ICU": 100, "Emergency": 100, "Outpatient": 75, "Other": 25},
    "HospitalType": {"Public": 210, "Private": 165, "University": 125},
    "WeeklyHours": {"<40": 133, "40-49": 279, ">=50": 88},
}
print("1. Table 1 counts against the workbook")
same = 0
for col, counts in TABLE1.items():
    got = d[col].value_counts().to_dict()
    same += got == counts
    print(f"   {col:13s} {'identical' if got == counts else 'DIFFERENT'}: {got}")
print(f"   {same} of {len(TABLE1)} demographic columns have exactly the Table 1 counts\n")

# --- 2. Table 3 mean (SD) against the workbook ------------------------------------------------
TABLE3 = {  # item-column prefix: (Table 3 mean, Table 3 SD)
    "DHL_Operational": (3.65, 0.45), "DHL_Navigation": (3.54, 0.52), "DHL_Information": (3.21, 0.68),
    "DHL_Reliability": (2.91, 0.74), "DHL_Relevance": (3.12, 0.65), "DHL_Privacy": (3.25, 0.70),
    "PSC_Teamwork": (4.21, 0.72), "PSC_Safety": (3.80, 0.81), "PSC_JobSat": (3.70, 0.95),
    "PSC_Stress": (3.55, 1.05), "PSC_Mgmt": (3.34, 0.92), "PSC_WorkCond": (3.65, 0.88),
    "CDMNS_Alt": (3.75, 0.75), "CDMNS_Obj": (4.05, 0.70), "CDMNS_Cons": (3.90, 0.72), "CDMNS_Info": (4.10, 0.65),
    "TA_PU": (4.27, 0.75), "TA_PEOU": (3.83, 0.90), "TA_BI": (3.29, 0.84),
    "ATT_": (4.08, 0.75), "Barrier": (3.61, 1.04), "Facilitator": (3.84, 0.88),
}
ALPHA2 = {  # Table 2 subscale alphas, same order (ATT: overall 0.78; B&F: 0.79, 0.81)
    "DHL_Operational": .85, "DHL_Navigation": .83, "DHL_Information": .81, "DHL_Reliability": .78,
    "DHL_Relevance": .79, "DHL_Privacy": .75, "PSC_Teamwork": .88, "PSC_Safety": .85, "PSC_JobSat": .84,
    "PSC_Stress": .77, "PSC_Mgmt": .89, "PSC_WorkCond": .82, "CDMNS_Alt": .92, "CDMNS_Obj": .88,
    "CDMNS_Cons": .94, "CDMNS_Info": .89, "TA_PU": .88, "TA_PEOU": .86, "TA_BI": .84,
    "ATT_": .78, "Barrier": .79, "Facilitator": .81,
}


def items(prefix):
    return [c for c in d.columns if c.startswith(prefix) and c[len(prefix):].lstrip("_").isdigit()]


print("2. Table 3 mean (SD) of each subscale against the workbook")
print("   'items' pools the subscale's item columns; 'score' is the per-nurse subscale mean")
print(f"   {'subscale':16s} {'Table 3':>12s} {'items':>12s} {'score':>12s}")
closer = 0
for p, (m, s) in TABLE3.items():
    x = d[items(p)]
    item_sd = x.values.std(ddof=1)
    score_sd = x.mean(1).std(ddof=1)
    closer += abs(item_sd - s) < abs(score_sd - s)
    print(f"   {p.rstrip('_'):16s} {m:5.2f} ({s:4.2f}) {x.values.mean():5.2f} ({item_sd:4.2f}) {x.mean(1).mean():5.2f} ({score_sd:4.2f})")
print(f"   {closer} of {len(TABLE3)} printed SDs are closer to the SD of the pooled items than to the SD of the per-nurse score\n")

# --- 3. Cronbach's alpha (Table 2) -------------------------------------------------------------
print("3. Cronbach's alpha: Table 2 against the workbook")
vals = []
for p, a in ALPHA2.items():
    got = alpha(d[items(p)])
    vals.append(got)
    print(f"   {p.rstrip('_'):16s} Table 2 {a:.2f}   workbook {got:+.2f}")
print(f"   subscales: workbook alpha ranges {min(vals):+.2f} to {max(vals):+.2f}; Table 2 ranges 0.75 to 0.94")
for fam, a in (("DHL", .92), ("PSC", .94), ("CDMNS", .91), ("TA", .93)):
    cols = [c for c in d.columns if c.startswith(fam)]
    print(f"   {fam:5s} overall ({len(cols)} items) Table 2 {a:.2f}   workbook {alpha(d[cols]):+.2f}")
print()

# --- 4. correlations between items and between constructs ------------------------------------
it = d.iloc[:, 9:]
c = np.corrcoef(it.values.T)
iu = np.triu_indices_from(c, 1)
print("4. Correlations")
print(f"   {len(iu[0])} item pairs: mean r = {c[iu].mean():+.4f}, SD of r = {c[iu].std():.4f} "
      f"(sampling SD for independent items at n=500: {1 / np.sqrt(n - 1):.4f}), largest |r| = {np.abs(c[iu]).max():.3f}")
dhl = d[[x for x in d.columns if x.startswith("DHL")]].mean(1)
psc = d[[x for x in d.columns if x.startswith("PSC")]].mean(1)
r, p = stats.pearsonr(dhl, psc)
print(f"   DHL score (mean of 24 items) vs PSC score (mean of 12 items): r = {r:+.3f}, r^2 = {r * r:.5f}, p = {p:.2f}")
print("   Table 5 reports a standardised path of 0.42 and R^2 = 0.281\n")

# --- 5. Table 6 --------------------------------------------------------------------------------
TABLE6 = {"AgeGroup": ("F", 0.89, "0.445"), "Gender": ("t", 0.98, "0.327"), "Experience": ("F", 0.26, "0.851"),
          "Education": ("F", 9.21, "<0.001"), "Role": ("F", 1.67, "0.189"), "ClinicalUnit": ("F", 4.15, "0.008"),
          "HospitalType": ("F", 6.88, "0.001"), "WeeklyHours": ("F", 0.45, "0.638")}
print("5. Table 6: DHL score (mean of the 24 DHL items) by subgroup, recomputed")
print(f"   {'group':13s} {'Table 6':>20s}   {'workbook':>20s}")
for g, (kind, stat, pv) in TABLE6.items():
    groups = [dhl[d[g] == k].values for k in d[g].unique()]
    res = stats.ttest_ind(*groups) if kind == "t" else stats.f_oneway(*groups)
    print(f"   {g:13s} {kind} = {stat:5.2f}, p {pv:>6s}   {kind} = {res.statistic:5.2f}, p = {res.pvalue:.3f}")
print("   Table 6 reports p < 0.05 for Education, Clinical Unit and Hospital Type\n")

# --- 6. relationships between the demographic columns ----------------------------------------
cols = list(TABLE1)
ps = []
for a, b in itertools.combinations(cols, 2):
    ps.append(stats.chi2_contingency(pd.crosstab(d[a], d[b]))[1])
print("6. Demographic columns against each other")
print(f"   {len(ps)} pairwise chi-square tests: {sum(p < 0.05 for p in ps)} with p < 0.05 "
      f"({0.05 * len(ps):.1f} expected if the columns were independent)")
young = d[d.AgeGroup == "21-29"]
print(f"   Nurses aged 21-29: {(young.Experience == '>10').sum()} of {len(young)} report more than 10 years of experience")
print("   Cross-tabulation, age group by years of experience:")
print("\n".join("   " + l for l in pd.crosstab(d.AgeGroup, d.Experience)[["<1", "1-5", "6-10", ">10"]].to_string().splitlines()))
print()

# --- 7. arithmetic inside the paper ------------------------------------------------------------
print("7. Arithmetic within the paper's own numbers")
dm = [3.65, 3.54, 3.21, 2.91, 3.12, 3.25]
pm = [4.21, 3.80, 3.70, 3.55, 3.34, 3.65]
cm = [3.75, 4.05, 3.90, 4.10]
print(f"   mean of the six DHLI subscale means = {np.mean(dm):.3f} (Table 3 overall DHLI: 3.28)")
print(f"   mean of the six PSC subscale means  = {np.mean(pm):.3f} (Table 3 overall PSC: 3.71)")
print(f"   mean of the four CDMNS subscale means = {np.mean(cm):.3f} (Table 3 overall CDMNS: 3.95)")
print(f"   Table 5: beta = 0.42 gives beta^2 = {0.42 ** 2:.3f}; the same row reports R^2 = 0.281")
print("   Results text: PSC 'SD = 0.68'; Table 3: PSC SD 0.65")
print(f"   Response rate: 500 / 714 eligible = {500 / 714:.1%} (paper: 70%)")

# --- 8. where the questionnaire items start in the stream ----------------------------------------
# The eight shuffles of the demographic columns end at a fixed position of the seed-123 stream.
# Count it in 32-bit words, by advancing a fresh generator one word at a time until its state
# matches. (The questionnaire items start there.)
rs = np.random.RandomState(123)
for _ in TABLE1:
    rs.shuffle(np.arange(n))
target = rs.get_state()
fresh = np.random.RandomState(123)
words = 0
while True:
    s = fresh.get_state()
    if s[2] == target[2] and np.array_equal(s[1], target[1]):
        break
    fresh.randint(0, 2 ** 32, dtype=np.uint32)   # consumes one 32-bit word
    words += 1
print("\n8. Stream position")
print(f"   After seed(123) and the eight shuffles of {n} elements, {words} 32-bit words have been consumed.")
