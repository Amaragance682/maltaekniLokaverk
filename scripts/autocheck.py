"""Automatic feature checks: does the phone recogniser hear each word's Icelandic feature? Then, once Ólafur has
rated, how often does it agree with him?

    uv run scripts/autocheck.py

Reads data/phones.csv (scripts/phones.py) and data/words.csv; writes data/autocheck.csv (one row per clip:
y, n, or empty where the recogniser cannot tell) and analysis/autocheck.md (per feature, A against B; and, if
ratings/ratings.csv exists, agreement with Ólafur's own feature check, per clip, with Cohen's kappa).

The rules are deliberately strict and simple, so they can be stated in the report in one line each (RULES below).
Not checkable with this recogniser: voiceless r and n (hjarta, hrafn, hnífur), and the name Óli.
"""
import csv, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICELESS_STOPS = {"p", "t", "k", "c", "pʰ", "tʰ", "kʰ", "cʰ"}
# Icelandic unaspirated stops are voiceless, but a model trained on other languages labels them b, d, g (slides 2.3.4:
# written b, d, g are unaspirated p, t, k). So aðblástur counts an h before any stop label. Decided 2026-12-09,
# before any rating existed.
ANY_STOP = VOICELESS_STOPS | {"b", "d", "ɡ", "ɟ"}
ROUNDED_FRONT = {"ø", "œ", "y", "ɵ", "ʏ"}


def base(tok):
    return tok.rstrip("ː")


def seq(t, firsts, seconds):
    """Is there a phone from firsts directly followed by one from seconds?"""
    return any(base(a) in firsts and base(b) in seconds for a, b in zip(t, t[1:]))


def has(t, phones):
    return any(base(x) in phones for x in t)


# check_feature -> (rule in words, function of the word's phones, or None where it cannot be checked)
RULES = {
    "preaspiration": ("h, x or ç directly before a stop (p t k, or b d g, as the model labels unaspirated stops)",
                      lambda t, w: seq(t, {"h", "x", "ç"}, ANY_STOP)),
    "vowel_ö": ("a rounded front vowel (ø, œ)", lambda t, w: has(t, {"ø", "œ"})),
    "vowel_u": ("a rounded front or central vowel (ø, œ, y, ɵ)", lambda t, w: has(t, ROUNDED_FRONT)),
    "vowel_au": ("ø or œ directly followed by i, ɪ, y or j", lambda t, w: seq(t, {"ø", "œ"}, {"i", "ɪ", "y", "j", "ʏ"})),
    "sonorant_devoicing": ("a voiceless l (ɬ); voiceless r cannot be heard by this model",
                           lambda t, w: has(t, {"ɬ"}) if w["id"] != "hjarta" else None),
    "stop_insertion": ("t or d directly before l, ɬ or n", lambda t, w: seq(t, {"t", "d"}, {"l", "ɬ", "n"})),
    "voiceless_initial": ("not checkable (no voiceless r or n in the model)", lambda t, w: None),
    "diphthong_ng": ("au or aʊ (or a then u or ʊ)", lambda t, w: has(t, {"au", "aʊ"}) or seq(t, {"a"}, {"u", "ʊ"})),
    "palatal_stop": ("c or ɟ, or k or g directly followed by j", lambda t, w: has(t, {"c", "ɟ"}) or
                     seq(t, {"k", "kʰ", "ɡ"}, {"j"})),
    "fricative": ("saga: ɣ; Þórður: ð; Ólafur: v", lambda t, w: has(t, {{"saga": "ɣ", "thordur": "ð",
                                                                         "olafur": "v"}[w["id"]]})),
    "hv": ("k directly followed by v", lambda t, w: seq(t, {"k", "kʰ"}, {"v"})),
    "exception": ("k directly followed by v", lambda t, w: seq(t, {"k", "kʰ"}, {"v"})),
    "npc_name": ("not checked", lambda t, w: None),
}


def kappa(pairs):
    """Cohen's kappa for two raters' y/n answers."""
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    pa, pb = sum(a == "y" for a, _ in pairs) / n, sum(b == "y" for _, b in pairs) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return None if pe == 1 else (po - pe) / (1 - pe)


def main():
    words = {r["id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "data", "words.csv"), encoding="utf-8"))}
    rows = []
    for r in csv.DictReader(open(os.path.join(ROOT, "data", "phones.csv"), encoding="utf-8")):
        word_id, cond = r["name"].rsplit("_", 1)
        w = words[word_id]
        result = RULES[w["check_feature"]][1](r["word"].split(), w)
        rows.append({"name": r["name"], "word_id": word_id, "condition": cond, "check_feature": w["check_feature"],
                     "word_phones": r["word"], "auto": "" if result is None else ("y" if result else "n")})
    with open(os.path.join(ROOT, "data", "autocheck.csv"), "w", encoding="utf-8", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)

    conds = [c for c in ("A", "B", "Q") if any(r["condition"] == c for r in rows)]
    lines = ["# Automatic feature checks", "",
             "A multilingual phone recogniser (wav2vec2 XLSR-53, espeak IPA; `scripts/phones.py`) transcribes every "
             "clip, and one rule per feature decides whether the word's Icelandic feature is there "
             "(`scripts/autocheck.py`). A = the word as spelled, B = the word as IPA in slashes, Q = the same IPA in "
             "double quotes as well (ElevenLabs' documented form; machine-checked only, not rated).", "",
             "## Per feature", "",
             "| Feature | Rule | Words | " + " | ".join(f"{c}: present" for c in conds) + " |",
             "|---|---|---|" + "---|" * len(conds)]
    feats = sorted({r["check_feature"] for r in rows}, key=lambda f: list(RULES).index(f))
    totals = {c: [0, 0] for c in conds}
    for feat in feats:
        rs = [r for r in rows if r["check_feature"] == feat]
        cells = []
        for c in conds:
            judged = [r for r in rs if r["condition"] == c and r["auto"]]
            yes = sum(r["auto"] == "y" for r in judged)
            totals[c][0] += yes
            totals[c][1] += len(judged)
            cells.append(f"{yes} of {len(judged)}" if judged else "not checkable")
        lines.append(f"| {feat} | {RULES[feat][0]} | {len({r['word_id'] for r in rs})} | " + " | ".join(cells) + " |")
    lines.append("| **All checkable** | | | " + " | ".join(f"**{totals[c][0]} of {totals[c][1]}**" for c in conds) + " |")
    lines += ["", "## Per word", "",
              "| Word | Feature | " + " | ".join(f"{c} heard | {c}" for c in conds) + " |",
              "|---|---|" + "---|---|" * len(conds)]
    for word_id in words:
        found = [next((r for r in rows if r["word_id"] == word_id and r["condition"] == c), None) for c in conds]
        if all(found):
            lines.append(f"| {words[word_id]['word']} | {found[0]['check_feature']} | "
                         + " | ".join(f"{r['word_phones']} | {r['auto'] or '–'}" for r in found) + " |")

    ratings = os.path.join(ROOT, "ratings", "ratings.csv")
    lines += ["", "## Agreement with Ólafur", ""]
    if os.path.exists(ratings):
        auto = {(r["word_id"], r["condition"]): r["auto"] for r in rows}
        pairs = [(auto[(h["word_id"], h["condition"])], h["check"])
                 for h in csv.DictReader(open(ratings, encoding="utf-8"))
                 if not h["repeat_of"] and auto.get((h["word_id"], h["condition"]))]
        if pairs:
            agree = sum(a == b for a, b in pairs)
            k = kappa(pairs)
            table = {(a, b): sum(p == (a, b) for p in pairs) for a in "yn" for b in "yn"}
            lines += [f"On the {len(pairs)} clips both judged: agreement {agree} of {len(pairs)} "
                      f"({100 * agree / len(pairs):.0f}%), Cohen's kappa {'n/a' if k is None else f'{k:.2f}'}.", "",
                      "| | Ólafur y | Ólafur n |", "|---|---|---|",
                      f"| Machine y | {table[('y', 'y')]} | {table[('y', 'n')]} |",
                      f"| Machine n | {table[('n', 'y')]} | {table[('n', 'n')]} |"]
        else:
            lines.append("No rated clip can be compared yet.")
    else:
        lines.append("Not yet: `ratings/ratings.csv` does not exist.")
    os.makedirs(os.path.join(ROOT, "analysis"), exist_ok=True)
    with open(os.path.join(ROOT, "analysis", "autocheck.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote data/autocheck.csv and analysis/autocheck.md")


if __name__ == "__main__":
    main()
