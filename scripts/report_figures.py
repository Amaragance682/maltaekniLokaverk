"""The report's two figures at print quality, in Icelandic: report/figures/mynd1.png and mynd2.png (+ .svg).

    uv run scripts/report_figures.py

Everything is computed from ratings/ratings.csv (repeats left out) and data/words.csv. Same design as the charts in
the online report; the score scale is blue to red with a grey midpoint (readable with colour blindness and in
greyscale print). Colours checked with the dataviz validator: every adjacent pair clears CVD and normal-vision
separation. Sizes match the figures in the Word export (aspect 1344:522 and 1344:738), so they can replace them 1:1.
"""
import csv, os
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "report", "figures")
DPI = 400
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
SCALE = ["#c8302f", "#ec8282", "#e6e6e6", "#7db3f0", "#1b64be"]   # scores 1..5: red, light red, grey, light blue, blue
ON_DARK = {0, 4}                                                   # white labels on the two dark ends
A_GREY, B_BLUE = "#858585", "#257de0"
LABELS = {"vowel_au": "au [œi]", "vowel_ö": "ö [œ]", "vowel_u": "u [ʏ]", "preaspiration": "Aðblástur",
          "sonorant_devoicing": "Afröddun á undan p, t, k", "stop_insertion": "Lokhljóðsinnskot",
          "voiceless_initial": "Óraddað hr, hn", "diphthong_ng": "Tvíhljóðun á undan ng, nk",
          "palatal_stop": "Framgómað lokhljóð", "fricative": "Önghljóð (ð, v, ɣ)", "hv": "hv sem [kv]",
          "exception": "Undantekningin Guð", "npc_name": "Nafnið Óli"}

plt.rcParams.update({"font.family": "Noto Sans", "font.size": 11, "text.color": INK, "svg.fonttype": "none"})


def load():
    words = {r["id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "data", "words.csv"), encoding="utf-8"))}
    rows = [r for r in csv.DictReader(open(os.path.join(ROOT, "ratings", "ratings.csv"), encoding="utf-8"))
            if not r["repeat_of"]]
    by = {(r["word_id"], r["condition"]): r for r in rows}
    return words, by


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), dpi=DPI, facecolor="white")
    plt.close(fig)


def mynd1(words, by):
    """Diverging stacked bars of the 1-5 scores, spelling against IPA, for framburður and tónfall."""
    counts = {(q, c): Counter(int(by[(w, c)][q]) for w in words) for q in ("framburdur", "tonfall") for c in "AB"}
    low = {c: counts[("framburdur", c)][1] + counts[("framburdur", c)][2] for c in "AB"}
    n = len(words)
    fig = plt.figure(figsize=(10, 10 * 522 / 1344))
    fig.text(0.03, 0.93, f"Með IPA fengu {low['B']} af {n} orðum 1 eða 2 í framburði, úr stafsetningu {low['A']}",
             fontsize=15, fontweight="bold", va="top")
    fig.text(0.03, 0.845, "Fjöldi orða eftir einkunn; brotalínan er miðja einkunnarinnar 3", color=INK2, va="top")
    ax = fig.add_axes([0.21, 0.03, 0.76, 0.66])
    bars = [("framburdur", "A", 3.15), ("framburdur", "B", 2.35), ("tonfall", "A", 0.8), ("tonfall", "B", 0.0)]
    for q, c, y in bars:
        k = [counts[(q, c)][s] for s in range(1, 6)]
        x = -(k[0] + k[1] + k[2] / 2)
        for i, v in enumerate(k):
            if v:
                ax.barh(y, v, left=x, height=0.62, color=SCALE[i], edgecolor="white", linewidth=1.6)
                if v >= 1.6:
                    ax.text(x + v / 2, y, str(v), ha="center", va="center", fontsize=10.5,
                            color="white" if i in ON_DARK else INK)
            x += v
        ax.text(-0.155, y, "Stafsetning (A)" if c == "A" else "IPA (B)", transform=ax.get_yaxis_transform(),
                ha="left", va="center", color=INK2)
    for label, y in (("Framburður", 3.75), ("Tónfall", 1.4)):
        ax.text(-0.155, y, label, transform=ax.get_yaxis_transform(), ha="left", va="center", fontweight="bold")
    ax.axvline(0, color=AXIS, linestyle=(0, (3, 3)), linewidth=1, zorder=0)
    ax.set_xlim(-24, 36)
    ax.set_ylim(-0.45, 4.0)
    ax.axis("off")
    handles = [Patch(facecolor=col, edgecolor="none", label=str(i + 1)) for i, col in enumerate(SCALE)]
    leg = fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.025, 0.79), ncol=5, frameon=False,
                     handlelength=1.0, handleheight=1.0, columnspacing=1.1, handletextpad=0.4)
    for t in leg.get_texts():
        t.set_color(INK2)
    fig.canvas.draw()                                            # place the note on the legend's own row
    box = leg.get_window_extent().transformed(fig.transFigure.inverted())
    fig.text(box.x1 + 0.02, (box.y0 + box.y1) / 2, "1 = enskt orð eða brotin setning, 5 = eðlileg íslenska eða "
             "eðlilegt flæði", color=INK2, va="center")
    save(fig, "mynd1")


def mynd2(words, by):
    """Dot plot: mean framburður per feature, spelling against IPA, sorted by the drop; check counts on the right."""
    feats = {}
    for w, r in words.items():
        f = feats.setdefault(r["check_feature"], {"k": 0, "fa": 0, "fb": 0, "ca": 0, "cb": 0})
        f["k"] += 1
        f["fa"] += int(by[(w, "A")]["framburdur"])
        f["fb"] += int(by[(w, "B")]["framburdur"])
        f["ca"] += by[(w, "A")]["check"] == "y"
        f["cb"] += by[(w, "B")]["check"] == "y"
    rows = [(LABELS[key], v["k"], v["fa"] / v["k"], v["fb"] / v["k"], v["ca"], v["cb"]) for key, v in feats.items()]
    rows.sort(key=lambda r: -(r[2] - r[3]))                      # stable: ties keep the word list's order
    lower = sum(1 for r in rows if r[3] < r[2])
    fig = plt.figure(figsize=(10, 10 * 738 / 1344))
    fig.text(0.03, 0.955, f"IPA lækkaði meðaleinkunn framburðar í {lower} af {len(rows)} einkennum",
             fontsize=15, fontweight="bold", va="top")
    fig.text(0.03, 0.895, "Meðaleinkunn framburðar eftir einkennum, raðað eftir því hve mikið hún lækkaði með IPA.",
             color=INK2, va="top")
    fig.text(0.03, 0.855, "Fjöldi orða í sviga. Hægri dálkur: í hve mörgum orðum einkennið heyrðist.", color=INK2,
             va="top")
    ax = fig.add_axes([0.33, 0.03, 0.50, 0.71])
    n = len(rows)
    for i, (label, k, ma, mb, ca, cb) in enumerate(rows):
        y = n - 1 - i
        ax.plot([ma, mb], [y, y], color=AXIS, linewidth=2, zorder=1, solid_capstyle="round")
        ax.scatter([ma], [y], s=70, color=A_GREY, edgecolor="white", linewidth=1.5, zorder=2)
        ax.scatter([mb], [y], s=70, color=B_BLUE, edgecolor="white", linewidth=1.5, zorder=3)
        ax.text(-0.02, y, f"{label} ({k})", transform=ax.get_yaxis_transform(), ha="right", va="center")
        ax.text(1.04, y, f"A {ca}/{k}, B {cb}/{k}", transform=ax.get_yaxis_transform(), ha="left", va="center",
                color=INK2, fontsize=10)
    ax.text(1.04, n - 0.25, "Heyrðist", transform=ax.get_yaxis_transform(), ha="left", va="bottom", color=INK2)
    ax.set_xlim(0.85, 5.15)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_xticks([1, 2, 3, 4, 5])
    ax.xaxis.tick_top()
    ax.tick_params(axis="x", length=0, colors=INK2, labelsize=10.5)
    ax.set_yticks([])
    ax.grid(axis="x", color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)
    handles = [Line2D([], [], marker="o", linestyle="none", markersize=8, markerfacecolor=A_GREY,
                      markeredgecolor="white", label="Stafsetning (A)"),
               Line2D([], [], marker="o", linestyle="none", markersize=8, markerfacecolor=B_BLUE,
                      markeredgecolor="white", label="IPA (B)")]
    leg = fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.022, 0.83), ncol=2, frameon=False,
                     handletextpad=0.3, columnspacing=1.4)
    for t in leg.get_texts():
        t.set_color(INK2)
    save(fig, "mynd2")


def main():
    words, by = load()
    mynd1(words, by)
    mynd2(words, by)
    print("wrote", ", ".join(sorted(os.listdir(OUT))), "in", os.path.relpath(OUT, ROOT))


if __name__ == "__main__":
    main()
