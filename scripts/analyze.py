"""The analysis of the blind ratings: tables, paired tests and figures for the essay.

    uv run scripts/analyze.py                      ratings/ratings.csv -> analysis/results.md, fig_features.png,
                                                   fig_dimensions.png
    uv run scripts/analyze.py --ratings PATH --out DIR
    uv run scripts/analyze.py --spectrograms       only analysis/fig_spectrograms.png: epli, teppi and velta in A and
                                                   B (the newest take of each, from data/manifest.csv); no ratings
    uv run scripts/analyze.py --selftest           checks the exact tests on hand-checkable examples

Repeat clips (repeat_of set) are left out of the main analysis and used only for self-consistency. Descriptive numbers
use every rated clip; the paired tests (and the A vs B summary table) use only words rated in both conditions.
No pandas or scipy: the exact Wilcoxon and McNemar tests are computed here with plain integers.
"""
import argparse, csv, datetime, itertools, math, os, statistics, sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib import patheffects

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDS = os.path.join(ROOT, "data", "words.csv")
MANIFEST = os.path.join(ROOT, "data", "manifest.csv")
CORE = {"vowel_au", "vowel_ö", "vowel_u", "preaspiration", "sonorant_devoicing"}   # as in rate.py
CORE_REPEATS = 4
REQUIRED = ["round", "blind_id", "clip", "word_id", "condition", "repeat_of", "framburdur", "check", "ahersla",
            "tonfall", "plays", "seconds"]
SCALES, BINARY = ("framburdur", "tonfall"), ("ahersla", "check")
NAMES = {"framburdur": "Framburður", "tonfall": "Tónfall", "ahersla": "Áhersla", "check": "Feature check"}
FEATURES = {   # check_feature: a plain label, in the order of docs/phonology.md (core round first)
    "vowel_au": "au [œi]",
    "vowel_ö": "ö [œ]",
    "vowel_u": "u [ʏ]",
    "preaspiration": "Preaspiration (aðblástur)",
    "sonorant_devoicing": "Devoicing before p, t, k (afröddun)",
    "stop_insertion": "Stop insertion (tl, tn, stl, stn)",
    "voiceless_initial": "Voiceless hr, hn",
    "diphthong_ng": "Diphthong before ng, nk",
    "palatal_stop": "Palatal stop [c]",
    "fricative": "Fricatives (ð, f as v, soft g)",
    "hv": "hv as [kv]",
    "exception": "Exception (Guð)",
    "npc_name": "NPC name (Óli)",
}
IN_ENGLISH = {"known": "Known in English (names, places)", "homograph": "Also an English word", "": "Neither"}
SPECTRO_WORDS = ("epli", "teppi", "velta")

# Chart tokens (the dataviz reference palette): one hue, two shades for before (A) and after (B).
SURFACE, INK, INK2 = "#ffffff", "#191919", "#666666"
GRID, AXIS = "#e7e7e7", "#c2c2c2"
A_COLOR, B_COLOR, PITCH = "#6aabf1", "#1757ac", "#257de0"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": AXIS, "figure.facecolor": SURFACE,
                     "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE})


def fail(message):
    sys.exit(f"analyze.py: {message}")


def warn(message):
    print(f"analyze.py: warning: {message}", file=sys.stderr)


# ---------------------------------------------------------------- statistics

def average_ranks(values):
    """Ranks 1..n of the values, ties sharing the average of the ranks they span."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks, i = [0.0] * len(values), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return ranks


def wilcoxon(diffs):
    """Exact two-sided Wilcoxon signed-rank test on paired differences.

    Zero differences are dropped, tied absolute differences get average ranks. Under the null each of the 2^n sign
    assignments is equally likely; they are counted exactly by the sum of positive ranks (ranks doubled, so half ranks
    from ties become whole numbers), which is the same as enumerating them all but fast for any n.
    """
    d = [x for x in diffs if x != 0]
    n = len(d)
    out = {"n": n, "zeros": len(diffs) - n, "up": sum(x > 0 for x in d), "down": sum(x < 0 for x in d)}
    if n == 0:
        return dict(out, w_plus=0.0, w_minus=0.0, p=1.0)
    ranks = average_ranks([abs(x) for x in d])
    w_plus = sum(r for r, x in zip(ranks, d) if x > 0)
    twice = [round(2 * r) for r in ranks]
    counts = [1] + [0] * sum(twice)
    for t in twice:
        for s in range(len(counts) - 1, t - 1, -1):
            counts[s] += counts[s - t]
    w = round(2 * w_plus)
    lower, upper = sum(counts[:w + 1]), sum(counts[w:])
    return dict(out, w_plus=w_plus, w_minus=sum(ranks) - w_plus, p=min(1.0, 2 * min(lower, upper) / 2 ** n))


def wilcoxon_brute(diffs):
    """The same p-value by listing every sign assignment (for --selftest; slow above n = 20)."""
    d = [x for x in diffs if x != 0]
    if not d:
        return 1.0
    ranks = average_ranks([abs(x) for x in d])
    w = sum(r for r, x in zip(ranks, d) if x > 0)
    sums = [sum(r for r, s in zip(ranks, signs) if s) for signs in itertools.product((0, 1), repeat=len(d))]
    lower = sum(s <= w + 1e-9 for s in sums)
    upper = sum(s >= w - 1e-9 for s in sums)
    return min(1.0, 2 * min(lower, upper) / 2 ** len(d))


def mcnemar(b, c):
    """Exact McNemar test (a two-sided sign test on the b + c discordant pairs)."""
    m = b + c
    if m == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(m, k) for k in range(min(b, c) + 1)) / 2 ** m)


def selftest():
    checks = [
        ("all 3 differences positive: p = 2/8", wilcoxon([1, 2, 3])["p"], 0.25),
        ("zeros are dropped: [0, 0, 1, 2, 3] is the case above", wilcoxon([0, 0, 1, 2, 3])["p"], 0.25),
        ("ties: [1, 1, -2] has ranks 1.5, 1.5, 3 and W+ = 3, p = 1", wilcoxon([1, 1, -2])["p"], 1.0),
        ("ties: five equal positive differences, p = 2/32", wilcoxon([2] * 5)["p"], 0.0625),
        ("n = 10, W- = 8: 25 of 1024 assignments in each tail", wilcoxon([1, -2, 3, 4, 5, -6, 7, 8, 9, 10])["p"],
         50 / 1024),
        ("Darwin's maize data (scipy's docs give p = 0.041259765625)",
         wilcoxon([6, 8, 14, 16, 23, 24, 28, 29, 41, -48, 49, 56, 60, -67, 75])["p"], 0.041259765625),
        ("McNemar, 1 vs 5 discordant: 2 * (1 + 6) / 64", mcnemar(1, 5), 14 / 64),
        ("McNemar, 0 vs 6 discordant: 2 / 64", mcnemar(0, 6), 2 / 64),
        ("McNemar, no discordant pairs: p = 1", mcnemar(0, 0), 1.0),
    ]
    import random
    rng = random.Random(1)
    for k in range(200):   # random 1-5 ratings: many ties and zeros, as in the real data
        diffs = [rng.randint(1, 5) - rng.randint(1, 5) for _ in range(rng.randint(1, 14))]
        checks.append((f"random case {k}: counting = listing every assignment", wilcoxon(diffs)["p"],
                       wilcoxon_brute(diffs)))
    bad = [(name, got, want) for name, got, want in checks if not math.isclose(got, want, rel_tol=1e-12)]
    for name, got, want in bad:
        print(f"FAIL  {name}: got {got}, expected {want}")
    shown = [c for c in checks if not c[0].startswith("random")]
    for name, got, _ in shown:
        print(f"ok    {name}: p = {got:.12g}")
    print(f"{len(checks) - len(bad)} of {len(checks)} checks pass (incl. 200 random cases against brute force).")
    return not bad


# ---------------------------------------------------------------- data

def load_words():
    return {r["id"]: r for r in csv.DictReader(open(WORDS, encoding="utf-8"))}


def syllables(ipa):
    """Vowel nuclei in an IPA string (a diphthong counts once): enough to tell one-syllable words apart."""
    vowels = set("aeiouyæøœɛɪʏɔəɑʊɐ")
    plain = "".join(ch for ch in ipa if ch not in "ˈˌː")
    return sum(1 for i, ch in enumerate(plain) if ch in vowels and (i == 0 or plain[i - 1] not in vowels))


def load_ratings(path, words):
    if not os.path.exists(path):
        fail(f"no ratings file at {path}. Rate first (uv run scripts/rate.py) or point --ratings at a file.")
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        header, rows = reader.fieldnames, list(reader)
    if not header:
        fail(f"{path} is empty: no header and no ratings yet. Rate first (uv run scripts/rate.py).")
    missing = [c for c in REQUIRED if c not in header]
    if missing:
        fail(f"{path} lacks the column(s) {', '.join(missing)}; expected the columns scripts/rate.py writes.")
    if not rows:
        fail(f"{path} has a header but no ratings yet. Rate first (uv run scripts/rate.py).")
    by_id = {}
    for line, r in enumerate(rows, 2):
        problems = []
        if r["word_id"] not in words:
            problems.append(f"word_id {r['word_id']!r} is not in data/words.csv")
        if r["condition"] not in ("A", "B"):
            problems.append(f"condition {r['condition']!r} is not A or B")
        problems += [f"{k} {r[k]!r} is not 1 to 5" for k in SCALES if r[k] not in tuple("12345")]
        problems += [f"{k} {r[k]!r} is not y or n" for k in BINARY if r[k] not in ("y", "n")]
        if problems:
            fail(f"{path}, line {line}: " + "; ".join(problems))
        row = dict(r, framburdur=int(r["framburdur"]), tonfall=int(r["tonfall"]), check=r["check"] == "y",
                   ahersla=r["ahersla"] == "y", repeat_of=(r["repeat_of"] or "").strip(),
                   seconds=float(r["seconds"] or 0), plays=int(r["plays"] or 1), round=r["round"] or "core")
        key = (row["round"], r["blind_id"])
        if key in by_id:
            warn(f"blind_id {r['blind_id']} ({row['round']}) is rated twice; the later answer is used (line {line})")
        by_id[key] = row
    return list(by_id.values())


def split(rows):
    """{(word_id, condition): row} for originals, and the list of repeats."""
    main, repeats = {}, []
    for r in rows:
        if r["repeat_of"]:
            repeats.append(r)
        else:
            if (r["word_id"], r["condition"]) in main:
                warn(f"{r['word_id']} {r['condition']} has two original clips rated; the later one is used")
            main[(r["word_id"], r["condition"])] = r
    return main, repeats


def feature_order(features):
    known = [f for f in FEATURES if f in features]
    return known + sorted(f for f in features if f not in FEATURES)


# ---------------------------------------------------------------- formatting

def fmt_p(p):
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def p_text(p):
    """For running text: 'p < 0.001' or 'p = 0.070'."""
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def num(x, digits=2):
    return "-" if x is None else f"{x:.{digits}f}"


def signed(x, digits=2):
    return "-" if x is None else f"{x:+.{digits}f}"


def share(k, n):
    return "-" if not n else f"{k}/{n} ({100 * k / n:.0f}%)"


def mean(xs):
    return statistics.fmean(xs) if xs else None


def table(header, rows, align):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(":---" if a == "l" else "---:" for a in align) + "|"]
    return out + ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]


def yn(b):
    return "y" if b else "n"


def minutes(seconds):
    m, s = divmod(round(seconds), 60)
    return f"{m} min {s} s"


# ---------------------------------------------------------------- the report

def paired_tests(main, pairs, words):
    """A vs B on the words rated in both: descriptives and the exact tests, one dict per dimension."""
    results = {}
    for k in SCALES:
        a = [main[(w, "A")][k] for w in pairs]
        b = [main[(w, "B")][k] for w in pairs]
        results[k] = dict(a=a, b=b, test=wilcoxon([y - x for x, y in zip(a, b)]))
    for k, subset in (("ahersla", pairs), ("check", pairs),
                      ("ahersla_poly", [w for w in pairs if syllables(words[w]["ipa_tts"]) > 1])):
        key = "ahersla" if k == "ahersla_poly" else k
        a = [main[(w, "A")][key] for w in subset]
        b = [main[(w, "B")][key] for w in subset]
        only_b = sum(y and not x for x, y in zip(a, b))
        only_a = sum(x and not y for x, y in zip(a, b))
        results[k] = dict(a=a, b=b, only_a=only_a, only_b=only_b, p=mcnemar(only_a, only_b))
    return results


def dimension_section(main, pairs, words):
    lines = ["## A against B, per dimension", ""]
    n = len(pairs)
    if n == 0:
        return lines + ["No word has been rated in both conditions yet, so there is nothing to compare.", ""], None
    t = paired_tests(main, pairs, words)
    rows = []
    for k in SCALES:
        a, b, w = t[k]["a"], t[k]["b"], t[k]["test"]
        rows.append([f"{NAMES[k]}, mean (median), 1 to 5",
                     f"{mean(a):.2f} ({statistics.median(a):g})", f"{mean(b):.2f} ({statistics.median(b):g})",
                     signed(mean(b) - mean(a)), f"Wilcoxon signed-rank, n = {w['n']}", fmt_p(w["p"])])
    for k in ("ahersla", "check", "ahersla_poly"):
        a, b = t[k]["a"], t[k]["b"]
        if not a:
            continue
        name = (f"{NAMES['ahersla']}, words of 2+ syllables only" if k == "ahersla_poly"
                else f"{NAMES[k]}, yes")
        rows.append([name, share(sum(a), len(a)), share(sum(b), len(b)),
                     f"{100 * (sum(b) - sum(a)) / len(a):+.0f} points",
                     f"Exact McNemar, {t[k]['only_b']} vs {t[k]['only_a']} discordant", fmt_p(t[k]["p"])])
    lines += [f"Over the {n} words rated in both conditions (each word heard once as spelling, once as IPA).", ""]
    lines += table(["Dimension", "A (spelling)", "B (IPA)", "B minus A", "Test", "p"], rows, "llllll")
    lines.append("")
    for k in SCALES:
        w = t[k]["test"]
        lines.append(f"- **{NAMES[k]}:** B was rated higher than A for {w['up']} of {n} words, lower for {w['down']}, "
                     f"the same for {w['zeros']}. Exact Wilcoxon signed-rank test on the {w['n']} words that differ "
                     f"(zero differences dropped, tied differences given average ranks): W+ = {w['w_plus']:g}, "
                     f"W- = {w['w_minus']:g}, two-sided {p_text(w['p'])}."
                     + (f" With only {w['n']} such words the smallest possible p is {2 / 2 ** w['n']:.3f}."
                        if 0 < w["n"] <= 6 else ""))
    for k in ("ahersla", "check"):
        m = t[k]["only_a"] + t[k]["only_b"]
        lines.append(f"- **{NAMES[k]}:** yes in B only for {t[k]['only_b']} words, yes in A only for "
                     f"{t[k]['only_a']}, the same answer for {n - m}. Exact McNemar test (a sign test on the {m} words "
                     f"where the answers differ): two-sided {p_text(t[k]['p'])}."
                     + (f" With only {m} such words the smallest possible p is {2 / 2 ** m:.3f}."
                        if 0 < m <= 5 else ""))
    mono = n - len(t["ahersla_poly"]["a"])
    lines += [
        f"- **Áhersla in one-syllable words:** {mono} of the {n} words have one syllable (e.g. nótt, fólk), where "
        "first-syllable stress is close to automatic. The row \"words of 2+ syllables only\" leaves them out.",
        "",
        f"**How much to trust these p-values.** There are {n} pairs, rated once each by one listener who also designed "
        "the experiment, so the tests have little power: a real but modest difference can easily come out with "
        "p above 0.05, and a small p says the difference is unlikely to be chance for this listener and these clips, "
        "not for listeners in general. Four main tests are run on the same clips (the 2+ syllables row is a "
        "supplementary fifth); with a Bonferroni correction the threshold for each of the four is 0.05 / 4 = 0.0125. "
        "The tests are exact (every sign assignment counted), so no normal approximation is involved.",
        "",
    ]
    return lines, t


def round_section(main, words, rounds):
    """A small breakdown when more than one round has paired words."""
    per = []
    for name in rounds:
        pairs = [w for w in words if words_round(words[w]) == name and (w, "A") in main and (w, "B") in main]
        if pairs:
            per.append((name, pairs))
    if len(per) < 2:
        return []
    rows = []
    for name, pairs in per:
        fa = [main[(w, "A")]["framburdur"] for w in pairs]
        fb = [main[(w, "B")]["framburdur"] for w in pairs]
        ca = sum(main[(w, "A")]["check"] for w in pairs)
        cb = sum(main[(w, "B")]["check"] for w in pairs)
        rows.append([name, len(pairs), num(mean(fa)), num(mean(fb)), share(ca, len(pairs)), share(cb, len(pairs)),
                     fmt_p(wilcoxon([y - x for x, y in zip(fa, fb)])["p"])])
    return ["### By round", "",
            "The core round tests what the teacher named (au, ö, u, aðblástur, devoicing before p, t, k); the extra "
            "round the other features.", ""] + \
        table(["Round", "Words in both", "Framburður A", "Framburður B", "Check yes, A", "Check yes, B",
               "Framburður p (Wilcoxon)"], rows, "lrrrrrr") + [""]


def words_round(w):
    return "core" if w["check_feature"] in CORE else "extra"


def feature_rows(main, words):
    """Per check_feature: (feature, word ids, check yes/n in A, in B, framburður lists A, B), every rated clip."""
    present = {words[w]["check_feature"] for w, _ in main}
    out = []
    for f in feature_order(present):
        ids = [w for w in words if words[w]["check_feature"] == f and ((w, "A") in main or (w, "B") in main)]
        rated = {c: [main[(w, c)] for w in ids if (w, c) in main] for c in "AB"}
        out.append(dict(feature=f, ids=ids, rated=rated))
    return out


def feature_section(main, words):
    lines = ["## Per feature: does the word's own check pass?", "",
             "Each word has one yes/no question for the feature it tests (in data/words.csv), e.g. \"an h before the "
             "p?\" for epli. This counts the yes answers per feature, in A and in B, over every rated clip.", ""]
    rows, tot = [], {c: [0, 0, []] for c in "AB"}
    for fr in feature_rows(main, words):
        cells = []
        for c in "AB":
            r = fr["rated"][c]
            k = sum(x["check"] for x in r)
            tot[c][0] += k
            tot[c][1] += len(r)
            tot[c][2] += [x["framburdur"] for x in r]
            cells.append((share(k, len(r)), num(mean([x["framburdur"] for x in r]))))
        rows.append([FEATURES.get(fr["feature"], fr["feature"]), len(fr["ids"]),
                     ", ".join(words[w]["word"] for w in fr["ids"]),
                     cells[0][0], cells[1][0], cells[0][1], cells[1][1]])
    rows.append(["**All**", sum(r[1] for r in rows), "", share(tot["A"][0], tot["A"][1]),
                 share(tot["B"][0], tot["B"][1]), num(mean(tot["A"][2])), num(mean(tot["B"][2]))])
    lines += table(["Feature", "n words", "Words", "Check yes, A", "Check yes, B", "Framburður A", "Framburður B"],
                   rows, "lrlrrrr")
    sizes = [r[1] for r in rows[:-1]]
    lines += ["", f"With {min(sizes)} to {max(sizes)} words per feature these are counts to describe, not to test: "
              f"one word more or less moves a share by {100 / max(sizes):.0f} to {100 / min(sizes):.0f} points.", ""]
    return lines


def word_section(main, words):
    lines = ["## Per word", "",
             "Framb. = framburður (1 to 5), check = the word's own check, stress = main stress on the first syllable, "
             "tónf. = tónfall (1 to 5). A dash: not rated yet.", ""]
    rows = []
    present = {words[w]["check_feature"] for w, _ in main}
    for f in feature_order(present):
        for w in sorted((w for w in words if words[w]["check_feature"] == f), key=lambda w: words[w]["word"].lower()):
            if (w, "A") not in main and (w, "B") not in main:
                continue
            row = [words[w]["word"], FEATURES.get(f, f)]
            for c in "AB":
                r = main.get((w, c))
                row += ["-"] * 4 if r is None else [r["framburdur"], yn(r["check"]), yn(r["ahersla"]), r["tonfall"]]
            both = (w, "A") in main and (w, "B") in main
            d = main[(w, "B")]["framburdur"] - main[(w, "A")]["framburdur"] if both else None
            row.append("-" if d is None else f"{d:+d}" if d else "0")
            rows.append(row)
    lines += table(["Word", "Feature", "A framb.", "A check", "A stress", "A tónf.", "B framb.", "B check",
                    "B stress", "B tónf.", "Framb. B minus A"], rows, "llrrrrrrrrr")
    return lines + [""]


def english_section(main, words):
    lines = ["## Words English already knows", "",
             "Does it matter whether English already has the word (a place name like Reykjavík, or a homograph like "
             "gull)? Mean framburður over every rated clip.", ""]
    rows = []
    for key, label in IN_ENGLISH.items():
        ids = [w for w in words if words[w]["in_english"] == key and ((w, "A") in main or (w, "B") in main)]
        if not ids:
            continue
        fa = [main[(w, "A")]["framburdur"] for w in ids if (w, "A") in main]
        fb = [main[(w, "B")]["framburdur"] for w in ids if (w, "B") in main]
        diff = mean(fb) - mean(fa) if fa and fb else None
        names = ", ".join(words[w]["word"] for w in ids) if key else f"the other {len(ids)}"
        rows.append([label, len(ids), names, num(mean(fa)), num(mean(fb)), signed(diff)])
    lines += table(["Group", "n words", "Words", "Framburður A", "Framburður B", "B minus A"], rows, "lrlrrr")
    return lines + ["", "The first two groups are small, so read this as a hint at most.", ""]


def repeat_section(rows, words):
    lines = ["## Self-consistency on the repeats", ""]
    by_id = {(r["round"], r["blind_id"]): r for r in rows}
    pairs = [(by_id[(r["round"], r["repeat_of"])], r) for r in rows
             if r["repeat_of"] and (r["round"], r["repeat_of"]) in by_id]
    orphans = sum(1 for r in rows if r["repeat_of"] and (r["round"], r["repeat_of"]) not in by_id)
    if orphans:
        warn(f"{orphans} repeat(s) point to an original that is not in the ratings file; left out")
    if not pairs:
        return lines + ["No repeated clip has been rated yet.", ""]
    n = len(pairs)
    lines += [f"{n} clips were played a second time, later in the order, without saying so. Same answer both times:",
              ""]
    tab = []
    for k in ("framburdur", "check", "ahersla", "tonfall"):
        same = sum(o[k] == r[k] for o, r in pairs)
        mad = f"{mean([abs(o[k] - r[k]) for o, r in pairs]):.2f}" if k in SCALES else "-"
        within1 = f"{sum(abs(o[k] - r[k]) <= 1 for o, r in pairs)} of {n}" if k in SCALES else "-"
        tab.append([NAMES[k], f"{same} of {n}", within1, mad])
    lines += table(["Question", "Exact agreement", "Within one point", "Mean absolute difference"], tab, "lrrr")
    lines += ["", "Each repeat beside its original (framburður, check, stress, tónfall):", ""]
    detail = [[words[o["word_id"]]["word"], o["condition"],
               f"{o['framburdur']}, {yn(o['check'])}, {yn(o['ahersla'])}, {o['tonfall']}",
               f"{r['framburdur']}, {yn(r['check'])}, {yn(r['ahersla'])}, {r['tonfall']}"] for o, r in pairs]
    lines += table(["Word", "Condition", "First time", "Second time"], detail, "llll")
    return lines + ["", "With so few repeats this only shows whether the scale was used steadily; on a yes/no "
                    "question, agreeing by chance is likely.", ""]


def overview_section(rows, main, words, path):
    lines = ["## Overview", ""]
    rounds = [x for x in ("core", "extra") if any(r["round"] == x for r in rows)]
    rounds += sorted({r["round"] for r in rows} - set(rounds))
    tab = []
    for name in rounds:
        mine = [r for r in rows if r["round"] == name]
        planned = 2 * sum(words_round(w) == name for w in words.values()) + (CORE_REPEATS if name == "core" else 0)
        both = sum(1 for w in words if words_round(words[w]) == name and (w, "A") in main and (w, "B") in main)
        tab.append([name, len(mine), planned, sum(bool(r["repeat_of"]) for r in mine), both])
    lines += table(["Round", "Clips rated", "Clips planned", "Of them repeats", "Words with both conditions"], tab,
                   "lrrrr")
    secs = [r["seconds"] for r in rows]
    replayed = sum(r["plays"] > 1 for r in rows)
    lines += ["", f"Total rating time {minutes(sum(secs))} for {len(rows)} clips, {mean(secs):.1f} s per clip on "
              f"average; {replayed} clips were played more than once. Source: `{path}`.", ""]
    unfinished = [f"{t[0]} ({t[1]} of {t[2]})" for t in tab if t[1] < t[2]]
    if unfinished:
        lines += [f"Not finished: {', '.join(unfinished)}. Everything below covers only what has been rated.", ""]
    return lines, rounds


def write_report(rows, words, path, out):
    main, _ = split(rows)
    pairs = [w for w in words if (w, "A") in main and (w, "B") in main]
    when = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = ["# Results: Icelandic words in an English TTS voice", "",
             f"Written by `scripts/analyze.py` on {when}.", "",
             "## How to read this", "",
             "An English-speaking ElevenLabs voice says each Icelandic word in the frame \"Say ___ again.\" twice: "
             "**A** gives it the word as spelled (`Say fjall again.`), **B** gives it the checked IPA in slashes "
             "(`Say /ˈfjatl̥/ again.`). One native listener rated every clip blind (the condition never shown), on "
             "four questions:", "",
             "- **Framburður**, 1 to 5: 1 sounds like an English word, 5 like native Icelandic.",
             "- **Feature check**, yes or no: the word's own question about the sound it tests.",
             "- **Áhersla**, yes or no: is the main stress on the first syllable, as always in Icelandic?",
             "- **Tónfall**, 1 to 5: 1 the sentence breaks around the word, 5 it flows naturally.", "",
             "Higher is better on every question. \"B minus A\" above zero means the IPA helped.", ""]
    overview, rounds = overview_section(rows, main, words, os.path.relpath(path, ROOT) if path.startswith(ROOT)
                                        else path)
    lines += overview
    dims, tests = dimension_section(main, pairs, words)
    lines += dims + round_section(main, words, rounds)
    lines += feature_section(main, words) + word_section(main, words) + english_section(main, words)
    lines += repeat_section(rows, words)
    text = "\n".join(lines).rstrip() + "\n"
    assert "—" not in text and "–" not in text, "no em or en dashes in the report"
    with open(os.path.join(out, "results.md"), "w", encoding="utf-8") as f:
        f.write(text)
    return main, pairs, tests


# ---------------------------------------------------------------- figures

def dumbbell(ax, rows, lo, hi, ticks, ticklabels):
    """One row per item, top to bottom: a light dot for A, a dark dot for B, joined by a grey line.

    rows: (label, a, b, a_text, b_text); a or b may be None. Each value is labelled beside its dot, the lower one on
    the left and the higher on the right, so close values never collide.
    """
    n = len(rows)
    for i, (label, a, b, ta, tb) in enumerate(rows):
        y = n - 1 - i
        if a is not None and b is not None:
            ax.plot([a, b], [y, y], color=AXIS, lw=2, solid_capstyle="round", zorder=1)
        dots = [(v, f"{c} {t}", col) for v, t, c, col in ((a, ta, "A", A_COLOR), (b, tb, "B", B_COLOR))
                if v is not None]
        for v, _, col in dots:
            ax.plot([v], [y], "o", ms=9, color=col, mec=SURFACE, mew=1.5, zorder=3)
        label = dict(textcoords="offset points", va="center", fontsize=9, color=INK)
        if len(dots) == 2 and math.isclose(a, b):
            ax.annotate(f"A and B {tb}", (b, y), xytext=(9, 0), ha="left", **label)
        elif len(dots) == 2:
            (v1, t1, _), (v2, t2, _) = sorted(dots, key=lambda d: d[0])
            ax.annotate(t1, (v1, y), xytext=(-9, 0), ha="right", **label)
            ax.annotate(t2, (v2, y), xytext=(9, 0), ha="left", **label)
        elif dots:
            ax.annotate(dots[0][1], (dots[0][0], y), xytext=(9, 0), ha="left", **label)
    pad = (hi - lo) * 0.2
    ax.set_xlim(lo - pad, hi + pad)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in reversed(rows)], color=INK, fontsize=9.5)
    ax.set_xticks(ticks)
    ax.set_xticklabels(ticklabels)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_bounds(lo, hi)
    ax.spines["bottom"].set_linewidth(0.8)
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", length=3, width=0.8, labelsize=9)


def legend_handles():
    return [Line2D([], [], ls="", marker="o", ms=9, color=A_COLOR, mec=SURFACE, label="A, spelling"),
            Line2D([], [], ls="", marker="o", ms=9, color=B_COLOR, mec=SURFACE, label="B, IPA")]


def header(fig, title, subtitle, legend=True):
    fig.text(0.02, 0.985, title, fontsize=13, fontweight="bold", color=INK, va="top")
    fig.text(0.02, 0.985 - 0.075 * 4.6 / fig.get_figheight(), subtitle, fontsize=9.5, color=INK2, va="top")
    if legend:
        fig.legend(handles=legend_handles(), loc="upper right", bbox_to_anchor=(0.98, 0.99), ncol=2, frameon=False,
                   fontsize=9.5, handletextpad=0.3, columnspacing=1.2, labelcolor=INK)


def fig_features(main, words, out):
    frs = feature_rows(main, words)
    if not frs:
        return None
    rows = []
    for fr in frs:
        vals = []
        for c in "AB":
            r = fr["rated"][c]
            k = sum(x["check"] for x in r)
            vals.append((100 * k / len(r), f"{k}/{len(r)}") if r else (None, ""))
        n = len(fr["ids"])
        label = f"{FEATURES.get(fr['feature'], fr['feature'])}\nn = {n} word{'s' if n > 1 else ''}"
        rows.append((label, vals[0][0], vals[1][0], vals[0][1], vals[1][1]))
    height = 1.5 + 0.62 * len(rows)
    fig, ax = plt.subplots(figsize=(8, height))
    fig.subplots_adjust(left=0.30, right=0.97, top=1 - 0.95 / height, bottom=0.55 / height)
    dumbbell(ax, rows, 0, 100, [0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("Words where the rater heard the feature", fontsize=9)
    header(fig, "Which Icelandic features survive", "Share of words passing their feature check, "
           "spelling (A) against IPA (B)")
    path = os.path.join(out, "fig_features.png")
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path


def fig_dimensions(tests, n, out):
    if not tests:
        return None
    scale_rows = [(f"{NAMES[k]}\n{'how Icelandic' if k == 'framburdur' else 'sentence flow'}",
                   mean(tests[k]["a"]), mean(tests[k]["b"]), f"{mean(tests[k]['a']):.2f}",
                   f"{mean(tests[k]['b']):.2f}") for k in SCALES]
    yes_rows = []
    for k, sub in (("check", "the word's own question"), ("ahersla", "stress on the first syllable")):
        a, b = tests[k]["a"], tests[k]["b"]
        yes_rows.append((f"{NAMES[k]}\n{sub}", 100 * sum(a) / len(a), 100 * sum(b) / len(b),
                         f"{100 * sum(a) / len(a):.0f}%", f"{100 * sum(b) / len(b):.0f}%"))
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(8, 4.6), gridspec_kw={"hspace": 0.9})
    fig.subplots_adjust(left=0.27, right=0.97, top=0.79, bottom=0.11)
    dumbbell(top, scale_rows, 1, 5, [1, 2, 3, 4, 5], ["1", "2", "3", "4", "5"])
    top.set_title("Mean rating, 1 to 5", loc="left", fontsize=9.5, color=INK2, pad=6)
    dumbbell(bottom, yes_rows, 0, 100, [0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    bottom.set_title("Share answered yes", loc="left", fontsize=9.5, color=INK2, pad=6)
    header(fig, "Spelling against IPA, four questions", f"The {n} words rated in both conditions; "
           "higher is better everywhere")
    path = os.path.join(out, "fig_dimensions.png")
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path


def newest_takes():
    latest = {}
    for r in csv.DictReader(open(MANIFEST, encoding="utf-8")):
        if r["file"].startswith("audio/main/"):
            latest[r["name"]] = r          # later rows are newer takes
    return latest


def fig_spectrograms(out):
    import numpy as np
    import parselmouth
    words, latest = load_words(), newest_takes()
    clips = []
    for w in SPECTRO_WORDS:
        for c in "AB":
            r = latest.get(f"{w}_{c}")
            if r is None:
                fail(f"no clip for {w}_{c} in data/manifest.csv")
            path = os.path.join(ROOT, r["file"])
            if not os.path.exists(path):
                fail(f"{r['file']} is in data/manifest.csv but not on disk")
            clips.append((words[w]["word"], c, r["text"], path))
    sounds = [parselmouth.Sound(p) for *_, p in clips]
    longest = max(s.duration for s in sounds)
    fig, axes = plt.subplots(len(SPECTRO_WORDS), 2, figsize=(11, 2.55 * len(SPECTRO_WORDS) + 1.0), sharex=True,
                             sharey=True)
    fig.subplots_adjust(left=0.065, right=0.935, top=0.86, bottom=0.07, hspace=0.42, wspace=0.28)
    for ax, (word, c, text, _), snd in zip(axes.flat, clips, sounds):
        spec = snd.to_spectrogram(window_length=0.005, maximum_frequency=8000)
        db = 10 * np.log10(np.maximum(spec.values, 1e-30))
        top = db.max()
        ax.pcolormesh(spec.x_grid(), spec.y_grid(), db, vmin=top - 70, vmax=top, cmap="Greys", shading="flat",
                      rasterized=True)
        pitch = snd.to_pitch(pitch_floor=60, pitch_ceiling=500)
        f0 = pitch.selected_array["frequency"].astype(float)
        f0[f0 == 0] = np.nan
        right = ax.twinx()
        right.plot(pitch.xs(), f0, color=PITCH, lw=2, solid_capstyle="round",
                   path_effects=[patheffects.withStroke(linewidth=4, foreground=SURFACE)])
        right.set_ylim(0, 500)
        right.set_yticks([0, 100, 200, 300, 400, 500])
        right.tick_params(labelsize=8, length=3, width=0.8)
        right.set_ylabel("Pitch (Hz)", fontsize=9, color=INK2)
        ax.set_xlim(0, longest)
        ax.set_ylim(0, 8000)
        ax.set_yticks([0, 2000, 4000, 6000, 8000])
        ax.set_yticklabels(["0", "2", "4", "6", "8"])
        ax.tick_params(labelsize=8, length=3, width=0.8)
        for a in (ax, right):
            for s in a.spines.values():
                s.set_linewidth(0.8)
        ax.set_title(f"{word}, {c} ({'spelling' if c == 'A' else 'IPA'})", loc="left", fontsize=10.5,
                     fontweight="bold", color=INK, pad=5)
        ax.set_title(text, loc="right", fontsize=9, color=INK2, pad=5)
        if c == "A":
            ax.set_ylabel("Frequency (kHz)", fontsize=9)
    for ax in axes[-1]:
        ax.set_xlabel("Time (s)", fontsize=9)
    fig.text(0.02, 0.985, "Aðblástur and afröddun in the voice: epli, teppi, velta", fontsize=13, fontweight="bold",
             color=INK, va="top")
    fig.text(0.02, 0.945, "Broadband spectrogram of the whole sentence, 0 to 8 kHz (5 ms window, 70 dB range); "
             "pitch track, 60 to 500 Hz, on the right axis.", fontsize=9.5, color=INK2, va="top")
    fig.legend(handles=[Line2D([], [], color=PITCH, lw=2, label="Pitch (Hz)")], loc="upper right",
               bbox_to_anchor=(0.98, 0.99), frameon=False, fontsize=9.5, labelcolor=INK)
    path = os.path.join(out, "fig_spectrograms.png")
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ratings", default=os.path.join(ROOT, "ratings", "ratings.csv"), help="the ratings CSV")
    ap.add_argument("--out", default=os.path.join(ROOT, "analysis"), help="where results.md and figures go")
    ap.add_argument("--spectrograms", action="store_true", help="only write fig_spectrograms.png (needs no ratings)")
    ap.add_argument("--selftest", action="store_true", help="check the exact tests on known examples")
    args = ap.parse_args()
    if args.selftest:
        sys.exit(0 if selftest() else 1)
    if args.spectrograms:
        os.makedirs(args.out, exist_ok=True)
        print(f"wrote {fig_spectrograms(args.out)}")
        return
    words = load_words()
    path = os.path.abspath(args.ratings)
    rows = load_ratings(path, words)
    os.makedirs(args.out, exist_ok=True)
    main_rows, pairs, tests = write_report(rows, words, path, args.out)
    print(f"wrote {os.path.join(args.out, 'results.md')} ({len(rows)} rated clips, {len(pairs)} words in both "
          "conditions)")
    for p in (fig_features(main_rows, words, args.out), fig_dimensions(tests, len(pairs), args.out)):
        if p:
            print(f"wrote {p}")


if __name__ == "__main__":
    main()
