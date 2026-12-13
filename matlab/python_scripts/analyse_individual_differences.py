"""
analyse_individual_differences.py
─────────────────────────────────
Computes descriptive statistics (n, mean, SD) of the individual-difference
measures, by country and overall, to fill Table S5:

    SES   – SES_country_score  (country-specific subjective SES ladder)
    BMRQ  – BMRQ_score         (Barcelona Music Reward Questionnaire)
    SNS   – SNS_score          (Southampton Nostalgia Scale)

Cohort semantics
────────────────
The trait-regression script (pixel_regression_traits_subjectlevel.m) uses the
.mat files in <subjects_dir>/all/unfiltered, i.e. every subject regardless of
whether they have a nostalgia/control pair. Table S5 therefore defaults to the
matching list, subject_list_unfiltered.csv. Set COHORT = "preprocessed" below
(or the EMBODY_COHORT environment variable) to restrict to subjects with at
least one matched pair, as in analyse_ratings.py.

Missing-data semantics
──────────────────────
Mirrors read_trait() in the regression script: blanks and "DATA_EXPIRED" become
NaN and are excluded from that measure only. Each measure's mean/SD is
computed over participants with a valid score for that measure, so the
per-measure n can be smaller than the cohort n. The table's 'n' column is the
number of cohort participants (matched to the CSV) in that country; the
per-measure valid n's are printed and saved in the long-format CSV.

Caveat: SES_country_score comes from a country-specific ladder, so the
'Overall' SES row pools scores that are not strictly on a common scale.

Outputs (in PROJECT_ROOT):
    individual_differences_table_s5.csv      – formatted "mean (SD)" table
    individual_differences_descriptives.csv  – numeric, with per-measure n

Usage:
    python analyse_individual_differences.py
    (from MATLAB: set EMBODY_PROJECT_ROOT via py.os.environ() as in
     analyse_ratings.py, then call pyrunfile())
"""

import os
import sys
import numpy as np
import pandas as pd
from pathlib import Path

# ── Locate project root & load config ─────────────────────────────────────────
_project_root = os.environ.get("EMBODY_PROJECT_ROOT")
if not _project_root:
    raise RuntimeError(
        "EMBODY_PROJECT_ROOT is not set. This script cannot infer its own "
        "location when run via pyrunfile(), so the caller must set this "
        "environment variable explicitly before invoking it.\n"
        "From MATLAB, set it via:\n"
        "  py.os.environ().update(py.dict(pyargs('EMBODY_PROJECT_ROOT', project_root)))"
    )
PROJECT_ROOT = Path(_project_root)
print(f"[DEBUG] PROJECT_ROOT = {PROJECT_ROOT}")

sys.path.insert(0, str(PROJECT_ROOT / "config"))
from config_loader import load_config

cfg = load_config(PROJECT_ROOT / "config" / "config.toml")

SUBJECTS_DIR = cfg.subjects_dir
COMBINED_CSV = cfg.combined_csv

# ── Settings ───────────────────────────────────────────────────────────────────
COHORT = os.environ.get("EMBODY_COHORT", "unfiltered").strip().lower()
if COHORT not in ("unfiltered", "preprocessed"):
    raise ValueError(f"COHORT must be 'unfiltered' or 'preprocessed', got '{COHORT}'")

SUBJECT_LIST = SUBJECTS_DIR / f"subject_list_{COHORT}.csv"

# (display label, CSV column) – order matches the table columns
TRAITS = [
    ("SES",  "SES_country_score"),
    ("BMRQ", "BMRQ_score"),
    ("SNS",  "SNS_score"),
]

# Table row order and display names (config country codes -> names)
COUNTRY_ORDER = ["US", "IN", "BR", "SP", "JP"]
COUNTRY_NAMES = {
    "US": "United States",
    "IN": "India",
    "BR": "Brazil",
    "SP": "Spain",
    "JP": "Japan",
}

print(f"[DEBUG] COHORT        = {COHORT}")
print(f"[DEBUG] SUBJECTS_DIR  = {SUBJECTS_DIR}")
print(f"[DEBUG] COMBINED_CSV  = {COMBINED_CSV}")
print(f"[DEBUG] SUBJECT_LIST  = {SUBJECT_LIST}")

# ── Load subject list ──────────────────────────────────────────────────────────
print(f"\nLoading subject list: {SUBJECT_LIST}")
subj_df = pd.read_csv(SUBJECT_LIST, dtype=str)
subj_df["subject"] = subj_df["subject"].astype(str).str.strip()
subj_df["country"] = subj_df["country"].astype(str).str.strip()
subj_df = subj_df.drop_duplicates(subset="subject")
print(f"  {len(subj_df)} subjects listed.")
print(f"[DEBUG] Subjects per country (list):\n{subj_df['country'].value_counts().to_string()}")

# ── Load combined data ─────────────────────────────────────────────────────────
print(f"\nLoading combined data: {COMBINED_CSV}")
df_raw = pd.read_csv(COMBINED_CSV, dtype=str)
print(f"[DEBUG] combined_data_all.csv shape (raw): {df_raw.shape}")

missing_cols = [c for _, c in TRAITS if c not in df_raw.columns]
if missing_cols:
    raise KeyError(
        f"Expected column(s) {missing_cols} not found in {COMBINED_CSV}. "
        "Re-run build_combined_data.py first."
    )

df = df_raw.copy()
df["ID"] = df["ID"].astype(str).str.strip()
if "PROLIFIC_PID" in df.columns:
    df["PROLIFIC_PID"] = df["PROLIFIC_PID"].astype(str).str.strip()

# Convert trait columns to numeric; blanks / "DATA_EXPIRED" / junk -> NaN
# (same behaviour as read_trait() in the regression script)
for _, col in TRAITS:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# ── Match subject list -> CSV rows (ID first, PROLIFIC_PID as fallback) ───────
trait_cols = [c for _, c in TRAITS]
by_id = df.drop_duplicates(subset="ID").set_index("ID")[trait_cols]

rows = []
unmatched = []
n_pid_fallback = 0
pid_lookup = None
if "PROLIFIC_PID" in df.columns:
    pid_lookup = df.drop_duplicates(subset="PROLIFIC_PID").set_index("PROLIFIC_PID")[trait_cols]

for _, r in subj_df.iterrows():
    sid = r["subject"]
    if sid in by_id.index:
        vals = by_id.loc[sid]
    elif pid_lookup is not None and sid in pid_lookup.index:
        vals = pid_lookup.loc[sid]
        n_pid_fallback += 1
    else:
        unmatched.append(sid)
        continue
    rec = {"subject": sid, "country": r["country"]}
    rec.update(vals.to_dict())
    rows.append(rec)

data = pd.DataFrame(rows)
print(f"\n  Subjects in list               : {len(subj_df)}")
print(f"  Matched to combined CSV        : {len(data)}")
print(f"  Matched via PROLIFIC_PID only  : {n_pid_fallback}")
print(f"  Not found in combined CSV      : {len(unmatched)}")
if unmatched:
    print(f"[DEBUG] Sample unmatched IDs: {[repr(s) for s in unmatched[:5]]}")
if data.empty:
    raise RuntimeError("No subjects matched between subject list and combined CSV.")

# Countries present in data but not in our table order (shouldn't happen)
extra = sorted(set(data["country"]) - set(COUNTRY_ORDER))
if extra:
    print(f"[DEBUG] WARNING: countries in data not in table order (ignored in rows, "
          f"still counted in Overall): {extra}")

# Per-trait missingness report
print("\n[DEBUG] Missing scores per trait (within matched cohort):")
for label, col in TRAITS:
    n_miss = int(data[col].isna().sum())
    print(f"  {label:<5} ({col}): {n_miss} missing of {len(data)}")
    if n_miss:
        by_c = data.loc[data[col].isna(), "country"].value_counts().to_dict()
        print(f"         by country: {by_c}")


# ── Descriptive statistics ─────────────────────────────────────────────────────
def describe(sub: pd.DataFrame) -> dict:
    out = {"n": len(sub)}
    for label, col in TRAITS:
        v = sub[col].dropna()
        out[f"{label}_n"]    = int(len(v))
        out[f"{label}_mean"] = v.mean() if len(v) >= 1 else np.nan
        out[f"{label}_sd"]   = v.std(ddof=1) if len(v) >= 2 else np.nan
    return out


def fmt(mean, sd, digits=2):
    if pd.isna(mean):
        return "—"
    if pd.isna(sd):
        return f"{mean:.{digits}f} (—)"
    return f"{mean:.{digits}f} ({sd:.{digits}f})"


records = []
for code in COUNTRY_ORDER:
    sub = data[data["country"] == code]
    rec = {"Country": COUNTRY_NAMES[code], "code": code}
    rec.update(describe(sub))
    records.append(rec)

overall = {"Country": "Overall", "code": "ALL"}
overall.update(describe(data))
records.append(overall)

desc_df = pd.DataFrame(records)

# ── Formatted table ────────────────────────────────────────────────────────────
table = pd.DataFrame({
    "Country":    desc_df["Country"],
    "n":          desc_df["n"],
    "SES (SD)":   [fmt(m, s) for m, s in zip(desc_df["SES_mean"],  desc_df["SES_sd"])],
    "BMRQ (SD)":  [fmt(m, s) for m, s in zip(desc_df["BMRQ_mean"], desc_df["BMRQ_sd"])],
    "SNS (SD)":   [fmt(m, s) for m, s in zip(desc_df["SNS_mean"],  desc_df["SNS_sd"])],
})

print("\n" + "=" * 78)
print(f"  Table S5. Descriptive statistics for individual-difference measures "
      f"(cohort: {COHORT})")
print("=" * 78)
print(table.to_string(index=False))
print("=" * 78)

# Flag rows where a measure's valid n differs from the cohort n
print("\n[DEBUG] Per-measure valid n (differs from table n when scores are missing):")
for _, r in desc_df.iterrows():
    flag = "" if all(r[f"{l}_n"] == r["n"] for l, _ in TRAITS) else "   <-- differs"
    print(f"  {r['Country']:<14} n={r['n']:<4} "
          f"SES={r['SES_n']:<4} BMRQ={r['BMRQ_n']:<4} SNS={r['SNS_n']:<4}{flag}")

# ── Save ───────────────────────────────────────────────────────────────────────
table_path = PROJECT_ROOT / "individual_differences_table_s5.csv"
desc_path  = PROJECT_ROOT / "individual_differences_descriptives.csv"
table.to_csv(table_path, index=False, encoding="utf-8-sig")   # utf-8-sig keeps "—" intact in Excel
desc_df.to_csv(desc_path, index=False)
print(f"\nFormatted table written to {table_path}")
print(f"Numeric descriptives written to {desc_path}")
print("\nDone.")
