"""
generate_completion_time_stats.py
──────────────────────────────────
Computes summary statistics (mean, SD, min, max, range) of Qualtrics
survey completion time ("Duration" column, in seconds) for the
all-unfiltered subject group.

Output
───────
    demographics/completion_time_unfiltered.csv

Columns: n, Mean, SD, Min, Max, Range   (all in seconds)

Subject selection
──────────────────
Subjects are drawn from SUBJECTS_DIR / "subject_list_unfiltered.csv"
(the top-level, all-countries unfiltered list — mirrors the "unfiltered"
group in generate_demographics.py) and matched against combined_data_all.csv
by ID.

Unmapped / missing values
────────────────────────────
A subject listed in subject_list_unfiltered.csv but missing from
combined_data_all.csv, or with a non-numeric/blank Duration, is flagged
to the console via [FLAG] and excluded from the stats — never silently
dropped or zero-filled.

Usage:
    python generate_completion_time_stats.py
    python python_scripts/generate_completion_time_stats.py   # or via MATLAB pyrunfile()
"""

import os
import sys
import numpy as np
import pandas as pd
from pathlib import Path

# ── Locate project root & load config ─────────────────────────────────────────
# Same pattern as generate_demographics.py: __file__ is unavailable under
# MATLAB's pyrunfile(), so EMBODY_PROJECT_ROOT must be set explicitly by the
# caller.
#   py.os.environ().update(py.dict(pyargs('EMBODY_PROJECT_ROOT', project_root)))
_project_root = os.environ.get("EMBODY_PROJECT_ROOT")
if not _project_root:
    raise RuntimeError(
        "EMBODY_PROJECT_ROOT is not set. This script cannot infer its own "
        "location when run via pyrunfile(), so the caller must set this "
        "environment variable explicitly before invoking generate_completion_time_stats.py.\n"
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

print(f"[DEBUG] SUBJECTS_DIR = {SUBJECTS_DIR}")
print(f"[DEBUG] COMBINED_CSV = {COMBINED_CSV}")

DURATION_COL = "Duration"
LABEL = "unfiltered"

SUBJECT_LIST_UNFILTERED = SUBJECTS_DIR / "subject_list_unfiltered.csv"

# ── Output folder ────────────────────────────────────────────────────────────────
OUTPUT_DIR = PROJECT_ROOT / "demographics"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
print(f"[DEBUG] OUTPUT_DIR = {OUTPUT_DIR}")
OUT_PATH = OUTPUT_DIR / "completion_time_unfiltered.csv"

# ── Load combined data ─────────────────────────────────────────────────────────
print(f"\nLoading combined data: {COMBINED_CSV}")
df_raw = pd.read_csv(COMBINED_CSV, dtype=str)
print(f"[DEBUG] combined_data_all.csv shape (raw): {df_raw.shape}")

if DURATION_COL not in df_raw.columns:
    raise KeyError(f"Expected column '{DURATION_COL}' not found in {COMBINED_CSV}")

df_raw["ID"] = df_raw["ID"].astype(str).str.strip()

# ── Load subject list ────────────────────────────────────────────────────────
print("\n" + "=" * 75)
print(f"  Running completion-time stats for '{LABEL}' group")
print(f"  Subject list: {SUBJECT_LIST_UNFILTERED}")
print("=" * 75)

if not SUBJECT_LIST_UNFILTERED.exists():
    raise FileNotFoundError(f"Subject list not found: {SUBJECT_LIST_UNFILTERED}")

subj_df = pd.read_csv(SUBJECT_LIST_UNFILTERED)
included_subjects = set(subj_df["subject"].astype(str).str.strip())
print(f"  {len(included_subjects)} '{LABEL}' subjects listed.")

df = df_raw[df_raw["ID"].isin(included_subjects)].copy()
n_dropped = len(df_raw) - len(df)
print(f"\n  Rows in combined CSV       : {len(df_raw)}")
print(f"  Rows matching '{LABEL}' list: {len(df)}")
print(f"  Rows dropped (not in list) : {n_dropped}")

missing_from_csv = included_subjects - set(df_raw["ID"])
if missing_from_csv:
    print(f"[FLAG] {len(missing_from_csv)} subject(s) in '{LABEL}' list but NOT "
          f"found in combined CSV; excluded from completion-time stats: "
          f"{sorted(missing_from_csv)}")

# ── Duration parsing ────────────────────────────────────────────────────────
durations = pd.to_numeric(df[DURATION_COL], errors="coerce")

for subj_id, raw_val, parsed_val in zip(df["ID"], df[DURATION_COL], durations):
    if pd.isna(parsed_val) and not pd.isna(raw_val):
        flag_msg = f"[FLAG] Subject '{subj_id}': {DURATION_COL} = {raw_val!r} is not numeric and was excluded."
        print(flag_msg)
    elif pd.isna(raw_val):
        print(f"[FLAG] Subject '{subj_id}': {DURATION_COL} is missing and was excluded.")

valid_durations = durations.dropna()
n_valid = len(valid_durations)
n_excluded = len(df) - n_valid
print(f"\n[DEBUG] Valid Duration values: {n_valid} (excluded: {n_excluded})")

if n_valid == 0:
    raise ValueError(f"No valid '{DURATION_COL}' values found for the '{LABEL}' group.")

mean_dur = valid_durations.mean()
sd_dur = valid_durations.std(ddof=1) if n_valid > 1 else float("nan")
min_dur = valid_durations.min()
max_dur = valid_durations.max()
range_dur = max_dur - min_dur

valid_durations_min = valid_durations / 60.0
mean_dur_min = valid_durations_min.mean()
sd_dur_min = valid_durations_min.std(ddof=1) if n_valid > 1 else float("nan")
min_dur_min = valid_durations_min.min()
max_dur_min = valid_durations_min.max()
range_dur_min = max_dur_min - min_dur_min

summary = pd.Series(
    {
        "n": n_valid,
        "Mean_sec": mean_dur,
        "SD_sec": sd_dur,
        "Min_sec": min_dur,
        "Max_sec": max_dur,
        "Range_sec": range_dur,
        "Mean_min": mean_dur_min,
        "SD_min": sd_dur_min,
        "Min_min": min_dur_min,
        "Max_min": max_dur_min,
        "Range_min": range_dur_min,
    },
    name=LABEL,
)

summary.to_frame().T.to_csv(OUT_PATH, index=False)

print(f"\n[DEBUG] '{LABEL}' completion-time summary (seconds):\n"
      f"n={n_valid}, Mean={mean_dur:.1f}, SD={sd_dur:.1f}, Min={min_dur:.1f}, Max={max_dur:.1f}, Range={range_dur:.1f}")
print(f"[DEBUG] '{LABEL}' completion-time summary (minutes):\n"
      f"n={n_valid}, Mean={mean_dur_min:.2f}, SD={sd_dur_min:.2f}, Min={min_dur_min:.2f}, Max={max_dur_min:.2f}, Range={range_dur_min:.2f}")
print(f"'{LABEL}' completion-time table written to {OUT_PATH}")
print("\nDone.")