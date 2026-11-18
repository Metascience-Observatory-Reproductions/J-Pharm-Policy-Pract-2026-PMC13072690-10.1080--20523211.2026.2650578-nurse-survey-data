# Reproducing data in "Digital health literacy as a predictor of patient safety culture: evidence from a multi-centre study of Jordanian nurses" with a random number generator

**Summary**
- All **35,000 cells** of the supplementary survey workbook (500 nurses, 70 columns) are reproduced
  by one NumPy program with `np.random.seed(123)`. Only the row number `ID` is not drawn.
- The recipe is: eight `np.random.shuffle` calls on arrays built from the **Table 1 counts**,
  then 62 questionnaire items, each `clip(round(np.random.normal(mean, sd, 500)))` with the
  **Table 3 subscale mean and SD** as parameters.
- The paper presents the workbook as the data of a survey in which 500 nurses "completed the
  survey". It does not mention simulation or synthetic data.
- Recomputed from the workbook, the paper's reliability and association statistics do not hold:
  Cronbach's alpha is between -0.15 and +0.16 for every subscale (Table 2 reports 0.75 to 0.94), and the
  DHL and PSC scores are uncorrelated (r = -0.009; Table 5 reports a path of 0.42).

## Paper

Al Mazrouei N., Al-Kubaisi K. A., Abdel-Qader D. H., Abduelkarem A. R., Alzoubi K. H., Shara M. A.,
Mottershead R. "Digital health literacy as a predictor of patient safety culture: evidence from a
multi-centre study of Jordanian nurses." *Journal of Pharmaceutical Policy and Practice* 2026;
19(1): 2650578, published 13 April 2026.
[doi:10.1080/20523211.2026.2650578](https://doi.org/10.1080/20523211.2026.2650578) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC13072690).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The article lists "Supplementary File 1 Data.xlsx" (the publisher's file is
`JPPP_A_2650578_SM9995.xlsx`; one sheet, 500 rows, 71 columns). `survey_data.csv` is that sheet
transcribed. The columns are `ID`, eight demographic columns, and 62 Likert items (24 DHLI, 12 PSC,
8 CDMNS, 6 TA, 4 ATT, 4 barrier and 4 facilitator items).

What the paper says about these data:
- Abstract: "A sample of 500 registered nurses was recruited using stratified random sampling."
- Data collection procedure: "In total, 800 nurses were approached, of which 714 were deemed
  eligible based on the inclusion criteria. A final sample of 500 completed the survey, yielding a
  response rate of 70%".
- Data availability statement: "All data analysed during this study are included in this published
  article and its Supplemental Material".
- The instruments are scored on a "4-point Likert scale" (DHLI) and 5-point scales (the others).

## Finding

```python
np.random.seed(123)
for column, categories in TABLE1:                   # 8 columns, in workbook order
    a = np.repeat(labels, counts); np.random.shuffle(a)
for item in ITEMS:                                  # 62 columns, in workbook order
    x = np.random.normal(TABLE3_MEAN, TABLE3_SD, 500)
    published = np.clip(np.round(x), 1, 4 or 5)     # 4 for the DHL items, 5 for the rest
```

- **Demographic columns: 4,000 of 4,000 cells.** Each column is an array holding exactly the Table 1
  counts (for example 405 Female and 95 Male), shuffled in place. The eight shuffles come first and
  in column order: age group, gender, experience, education, role, clinical unit, hospital type,
  weekly hours.
- **Questionnaire items: 31,000 of 31,000 cells.** Each item is one block of 500 normal draws,
  continuing the same stream, in column order.
  - The mean and SD of every block are the paper's **Table 3** "Mean (SD)" for the subscale. Every
    item of a subscale uses the same pair, for example all four Operational Skills items use 3.65
    and 0.45, and both Safety Climate items use 3.80 and 0.81.
  - Draws are rounded to the nearest whole number and clipped to the scale: 1 to 4 for the DHLI
    items, 1 to 5 for the others.
- The paper does not say the values were simulated.

`python replay.py` (NumPy only) regenerates every cell, writes `compare.csv` and exits non-zero on
any mismatch. It prints:

    demographic columns (np.random.shuffle of the Table 1 counts): 4000 of 4000 cells reproduced
    questionnaire items (clip(round(normal(Table 3 mean, sd)))):   31000 of 31000 cells reproduced

    35000 of 35000 cells reproduced (ID, the row number 1-500, is not drawn).

## Published vs generated values

First and last rows of five of the 70 columns; `compare.csv` has all of them. For an item,
"generated" is the draw rounded to a whole number and clipped to the scale, and "draw" is the exact
generator output.

<table>
<tr><th rowspan="2">ID</th><th colspan="2">AgeGroup</th><th colspan="2">Education</th><th colspan="3">DHL_Operational_1</th><th colspan="3">PSC_Safety_1</th><th colspan="3">TA_BI_1</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>draw</th><th>published</th><th>generated</th><th>draw</th><th>published</th><th>generated</th><th>draw</th></tr>
<tr><td>1</td><td>30-39</td><td>30-39</td><td>BSc</td><td>BSc</td><td>4</td><td>4</td><td>3.706</td><td>4</td><td>4</td><td>4.047</td><td>3</td><td>3</td><td>3.265</td></tr>
<tr><td>2</td><td>30-39</td><td>30-39</td><td>BSc</td><td>BSc</td><td>4</td><td>4</td><td>4.029</td><td>2</td><td>2</td><td>1.713</td><td>5</td><td>5</td><td>4.898</td></tr>
<tr><td>3</td><td>30-39</td><td>30-39</td><td>BSc</td><td>BSc</td><td>3</td><td>3</td><td>3.277</td><td>4</td><td>4</td><td>3.779</td><td>2</td><td>2</td><td>2.462</td></tr>
<tr><td>4</td><td>40-49</td><td>40-49</td><td>BSc</td><td>BSc</td><td>3</td><td>3</td><td>2.889</td><td>2</td><td>2</td><td>2.397</td><td>1</td><td>1</td><td>1.415</td></tr>
<tr><td colspan="14">…</td></tr>
<tr><td>498</td><td>30-39</td><td>30-39</td><td>BSc</td><td>BSc</td><td>3</td><td>3</td><td>3.129</td><td>5</td><td>5</td><td>4.831</td><td>4</td><td>4</td><td>3.614</td></tr>
<tr><td>499</td><td>40-49</td><td>40-49</td><td>BSc</td><td>BSc</td><td>3</td><td>3</td><td>3.485</td><td>4</td><td>4</td><td>3.835</td><td>3</td><td>3</td><td>2.547</td></tr>
<tr><td>500</td><td>40-49</td><td>40-49</td><td>BSc</td><td>BSc</td><td>3</td><td>3</td><td>2.864</td><td>3</td><td>3</td><td>2.927</td><td>2</td><td>2</td><td>2.165</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Table 1 is the generator's input.** All eight demographic columns have exactly the Table 1
   counts (8 of 8).
2. **Table 3 reports the generator's parameters.** For 22 of 22 subscales the printed SD is closer
   to the SD of the pooled item values than to the SD of the per-nurse subscale score. Example:
   Operational Skills prints 0.45; the workbook's items have SD 0.49 and the four-item score
   has SD 0.24. The workbook's item means are close to, but not equal to, the printed means
   (differences up to 0.08, for example Teamwork Climate 4.13 against 4.21).
3. **Cronbach's alpha (Table 2).** The workbook gives -0.15 to +0.16 for all 22 subscales,
   against 0.75 to 0.94 printed. Overall alpha is +0.02 (DHL, 24 items), -0.00 (PSC), -0.04
   (CDMNS) and -0.16 (TA), against 0.92, 0.94, 0.91 and 0.93.
4. **Items are uncorrelated.** Across all 1,891 item pairs the mean correlation is -0.0015 and
   the SD is 0.0455, which is what independent items give at n = 500 (0.0448). The largest
   |r| is 0.160.
5. **DHL and PSC (Table 5).** The correlation between the DHL score (mean of 24 items) and the PSC
   score (mean of 12 items) is r = -0.009 (r^2 = 0.00008, p = 0.84). Table 5 reports a standardised
   path of 0.42 and R^2 = 0.281.
6. **Subgroup tests (Table 6).** Recomputed on the DHL score, Education gives F = 0.08 (paper:
   F = 9.21, p < 0.001), Clinical Unit F = 0.33 (paper: 4.15, p = 0.008) and Hospital Type F = 0.88
   (paper: 6.88, p = 0.001). The only subgroup test with p < 0.05 in the workbook is Role
   (F = 3.05, p = 0.048), which the paper reports as not significant (F = 1.67).
7. **Demographic columns are mutually independent.** 3 of 28 pairwise chi-square tests have
   p < 0.05 (1.4 expected by chance). 43 of the 205 nurses aged 21 to 29 report more than 10 years
   of experience.
8. **Arithmetic within the paper.** Table 5 has beta = 0.42 and R^2 = 0.281 (beta^2 = 0.176). The
   Results text gives the PSC SD as 0.68 and Table 3 as 0.65. The overall DHLI, PSC and CDMNS means
   in Table 3 are the plain means of their subscale means (3.280, 3.708, 3.950).

## Not explained

- **`ID`** is the row number 1 to 500 and takes no draws.
- **Tables 2, 5 and 6 and the SEM.** The values do not follow from the workbook (observations 3 to
  6). They may come from other data, from a different version of the file, or from another
  source; the repository cannot say which. Table 4 (SEM fit indices) was not recomputed.
- **How the values entered the paper.** A reproduced match does not show it. Possible neutral
  explanations include a placeholder or demonstration dataset uploaded in place of the real file.

## Open checks

- Whether the authors' institution or an earlier version of the work (thesis, preprint) holds a
  different dataset. No earlier version was searched for.
- Whether the workbook is identical to the article's "Supplementary File 1 Data.xlsx" (the
  publisher's file is named `JPPP_A_2650578_SM9995.xlsx`).
- Table 1 percentages and the age, experience and hours means in the text cannot be tested: the
  workbook holds only the categories.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-11).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the
  values entered the paper.

## Technical notes

- **Stream position.** `np.random.seed(123)` is the legacy Mersenne Twister. The eight shuffles
  consume 5,626 32-bit words (`checks.py`, item 8). The item blocks start there. The screen, which models only normal draws, located
  `PSC_Safety_1` at normal draw 15,174 with one two-word offset ("odd" alignment). The 26 item
  columns before it (24 DHL and 2 Teamwork) take 13,000 draws, so the first item block starts at
  draw 2,174 on that axis. The 62 item blocks are consecutive, 500 draws each.
- **Why the replay kit differs.** The "Generator details" row above (479 of 494) is the kit's own
  block, not this reproduction. The screen found only `PSC_Safety_1`, as an affine fit
  (3.786 + 0.7795 z) to a column with five distinct values. A fit is not the recipe: it reproduces
  479 of 494 values at the printed precision. The Table 3 parameters (3.80, 0.81) with
  clipping reproduce all 500.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | JPPP_A_2650578_SM9995.xlsx [Sheet1], column 'PSC_Safety_1' | `np.random.seed(123)`, then `np.random.random_sample()`, then `np.random.normal(3.786067277357654, 0.7795028897871303, 15674)` | — | 15174–15673 | 479 of 494 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the recipe, checks, what is not explained, status |
| `survey_data.csv` | the published workbook (Sheet1), transcribed |
| `replay.py` | regenerates the values with NumPy and compares every cell; writes `compare.csv`; exits non-zero on any mismatch |
| `checks.py` | consistency checks that need no generator (Tables 1 to 6, reliability, correlations) |
| `compare.csv` | published, generated and diff (published - generated) for every column |
| `requirements.txt` | Python dependencies |
| `sources/` | the workbook and article, for local reference; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "Open Access funding provided by the Qatar National Library."
