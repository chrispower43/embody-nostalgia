"""Nostalgia and enjoyment ratings by country and condition, plus a combined
two-part manuscript figure (A: nostalgia/enjoyment box plots, B: affect circumplex).

Outputs (next to this script):
  nostalgia_enjoyment_by_country.png/.pdf      box plots only
  figure_nostalgia_enjoyment_circumplex.png/.pdf   A (top) / B (bottom)
  nostalgia_enjoyment_by_country_summary.csv

Data notes
- All ratings are read from embody-nostalgia/matlab/combined_data_all.csv,
  written by embody-nostalgia/matlab/python_scripts/build_combined_data.py
  (the analysis pipeline). Nothing is re-derived here. Scales: nostalgia and
  enjoyment 1-9; pos/neg/act/deact 0-10.
- Control nostalgia (C<k>_nost) follows that script's rule: of the up-to-4
  candidate songs screened for a control slot (slot 4 = Q381, Q396, Q406,
  Q413 -> C4.1-C4.4), the first rated < 5 is kept, so control nostalgia is
  <= 4 by design.
- Participants and trials: the same as manuscript Table 3 (analyse_ratings.py):
  only matched nostalgia/control trial pairs are used, which leaves the 329
  participants with at least one accepted control song.
- Each participant's ratings are averaged over their matched trials in a
  condition before plotting.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec, GridSpecFromSubplotSpec
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
COUNTRIES = ["US", "IN", "BR", "SP", "JP"]
NAMES = {"US": "US", "IN": "India", "BR": "Brazil", "SP": "Spain", "JP": "Japan"}
COLORS = dict(zip(COUNTRIES, ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]))
CONDS = {"N": "Nostalgia songs", "C": "Familiar Control songs"}
COND_SHORT = {"N": "Nostalgia", "C": "Control"}

# circumplex settings (match plot_circumplex_by_country.py)
DIMS = ["pos", "act", "neg", "deact"]
LABELS = ["Positive\nvalence", "High arousal\n(activated)", "Negative\nvalence", "Low arousal\n(deactivated)"]
ANGLES = np.deg2rad([0, 90, 180, 270])
RMAX = 10

# ---- data -----------------------------------------------------------------
PIPELINE_DIR = HERE.parents[2] / "embody-nostalgia" / "matlab"
df = pd.read_csv(PIPELINE_DIR / "combined_data_all.csv")

SUBJ_DIR = PIPELINE_DIR / "subjects"
keep = {p.name for k in COUNTRIES for p in (SUBJ_DIR / k / "subjects").iterdir()
        if not p.name.startswith(".")}
assert set(df.ID) == keep, "combined_data_all.csv IDs differ from the regression subject folders"

# Restrict to Table 3's sample and trials (same logic as analyse_ratings.py):
# nostalgia trial i and control trial i are kept only if both exist for that
# participant (Ni_nost and Ci_nost present); participants with no matched
# pair are dropped. This leaves the 329 participants of the paired analyses.
MEASURES_ALL = ["nost", "pos", "neg", "act", "deact", "enjoy"]
pair_mask = {i: df[f"N{i}_nost"].notna() & df[f"C{i}_nost"].notna() for i in range(1, 5)}
for i in range(1, 5):
    for p in "NC":
        for m in MEASURES_ALL:
            df[f"{p}{i}_{m}"] = pd.to_numeric(df[f"{p}{i}_{m}"], errors="coerce").where(pair_mask[i])
df = df[sum(pair_mask[i].astype(int) for i in range(1, 5)) > 0]
assert len(df) == 329, f"expected Table 3's 329 paired participants, got {len(df)}"
N_INCLUDED = df.country.value_counts()
print("Included participants:", N_INCLUDED.to_dict())


def to_long(dims):
    out = []
    for p in CONDS:
        for dim in dims:
            vals = df[[f"{p}{i}_{dim}" for i in range(1, 5)]].apply(pd.to_numeric, errors="coerce")
            out.append(pd.DataFrame({"ID": df.ID, "country": df.country, "cond": p,
                                     "dim": dim, "value": vals.mean(axis=1)}))
    return pd.concat(out).dropna(subset=["value"])


ne = to_long(["nost", "enjoy"])
ne_summ = (ne.groupby(["dim", "cond", "country"])["value"]
           .agg(n="size", mean="mean", sd="std", median="median",
                q1=lambda x: x.quantile(.25), q3=lambda x: x.quantile(.75)).reset_index())
ne_summ.to_csv(HERE / "nostalgia_enjoyment_by_country_summary.csv", index=False)

circ = to_long(DIMS)
circ_summ = (circ.groupby(["cond", "country", "dim"])["value"]
             .agg(m="mean", se=lambda x: x.std(ddof=1) / np.sqrt(len(x))).reset_index())


# ---- drawing helpers ------------------------------------------------------
def draw_boxes(ax, dim, title, show_ylabel=True):
    width, gap = 0.15, 0.02
    rng = np.random.default_rng(1)
    for ci, p in enumerate(CONDS):
        for j, k in enumerate(COUNTRIES):
            x = ci + (j - 2) * (width + gap)
            v = ne[(ne.dim == dim) & (ne.cond == p) & (ne.country == k)].value.to_numpy()
            c = COLORS[k]
            ax.boxplot(v, positions=[x], widths=width, patch_artist=True, showfliers=False,
                       boxprops=dict(facecolor=c + "55", edgecolor=c, lw=1.4),
                       medianprops=dict(color=c, lw=2.2),
                       whiskerprops=dict(color=c, lw=1.2), capprops=dict(color=c, lw=1.2))
            ax.scatter(x + rng.uniform(-width * .32, width * .32, len(v)), v, s=7,
                       color=c, alpha=.45, lw=0, zorder=3)
    ax.set_xticks(range(len(CONDS)))
    ax.set_xticklabels([COND_SHORT[p] for p in CONDS])
    ax.set_xlim(-.6, len(CONDS) - .4)
    ax.set_ylim(.5, 9.5)
    ax.set_yticks(range(1, 10))
    if show_ylabel:
        ax.set_ylabel("Rating (1–9)")
    ax.set_title(title, fontweight="bold", pad=10)
    ax.grid(axis="y", color="#e6e6e6", lw=.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#999999")


def draw_circumplex(ax, p, title, tick_fs):
    for k in COUNTRIES:
        s = circ_summ[(circ_summ.cond == p) & (circ_summ.country == k)].set_index("dim").loc[DIMS]
        m, se = s.m.to_numpy(), s.se.to_numpy()
        a_closed = np.append(ANGLES, ANGLES[0])
        ax.plot(a_closed, np.append(m, m[0]), color=COLORS[k], lw=2)
        ax.fill(a_closed, np.append(m, m[0]), color=COLORS[k], alpha=0.06)
        ax.errorbar(ANGLES, m, yerr=se, fmt="o", ms=6, color=COLORS[k],
                    mec="white", mew=1.2, elinewidth=1.4, capsize=2.5)
    ax.set_xticks(ANGLES)
    ax.set_xticklabels(LABELS, color="#333333")
    ax.tick_params(axis="x", pad=20)
    ax.set_ylim(0, RMAX)
    ax.set_yticks([2, 4, 6, 8, 10])
    ax.set_yticklabels(["2", "4", "6", "8", "10"], color="#888888", fontsize=tick_fs)
    ax.set_rlabel_position(45)
    ax.grid(color="#dddddd", lw=0.8)
    ax.spines["polar"].set_color("#cccccc")
    ax.set_title(title, pad=30, fontweight="bold")


def country_legend(fig, **kw):
    handles = [Patch(facecolor=COLORS[k] + "55", edgecolor=COLORS[k], lw=1.4,
                     label=f"{NAMES[k]} (n={N_INCLUDED[k]})") for k in COUNTRIES]
    return fig.legend(handles=handles, frameon=False, title="Country", labelspacing=1.0, **kw)


def save(fig, name):
    out = HERE / name
    fig.savefig(f"{out}.png", dpi=300, bbox_inches="tight", pad_inches=0.2)
    fig.savefig(f"{out}.pdf", bbox_inches="tight", pad_inches=0.2)
    print(out)


# ---- figure 1: box plots only ---------------------------------------------
plt.rcParams.update({"font.family": "Arial", "font.size": 15, "legend.title_fontsize": 15})
fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)
draw_boxes(axes[0], "nost", "Nostalgia")
draw_boxes(axes[1], "enjoy", "Enjoyment", show_ylabel=False)
axes[1].tick_params(labelleft=True)
country_legend(fig, loc="center left", bbox_to_anchor=(0.86, 0.5))
fig.tight_layout(rect=[0, 0, 0.86, 1])
save(fig, "nostalgia_enjoyment_by_country")

# ---- figure 2: A (box plots) over B (circumplex) --------------------------
fig = plt.figure(figsize=(15, 14))
gs = GridSpec(2, 1, figure=fig, height_ratios=[1, 1.25], hspace=0.38,
              left=0.07, right=0.82, top=0.95, bottom=0.04)
gsA = GridSpecFromSubplotSpec(1, 2, subplot_spec=gs[0], wspace=0.2)
gsB = GridSpecFromSubplotSpec(1, 2, subplot_spec=gs[1], wspace=0.55)
axA = [fig.add_subplot(gsA[0]), fig.add_subplot(gsA[1])]
axA[1].sharey(axA[0])
draw_boxes(axA[0], "nost", "Nostalgia")
draw_boxes(axA[1], "enjoy", "Enjoyment", show_ylabel=False)
axB = [fig.add_subplot(gsB[c], polar=True) for c in range(2)]
for ax, (p, title) in zip(axB, CONDS.items()):
    draw_circumplex(ax, p, title, tick_fs=12)
country_legend(fig, loc="center left", bbox_to_anchor=(0.845, 0.5))

for lab, ax in (("A", axA[0]), ("B", axB[0])):
    y = ax.get_position().y1
    fig.text(0.01, y + (0.025 if lab == "A" else 0.055), lab, fontsize=24,
             fontweight="bold", va="bottom")
save(fig, "figure_nostalgia_enjoyment_circumplex")

print(ne_summ.pivot_table(index=["dim", "cond"], columns="country", values="mean")
      .round(2)[COUNTRIES])
