"""Blind rating of the experiment's clips in the terminal, in short batches.

    uv run scripts/rate.py            the next batch of the core round (20 words, 44 clips, about 10 minutes)
    uv run scripts/rate.py --extra    the next batch of the extra round (the other 20 words, 40 clips), optional
    uv run scripts/rate.py --sheet    only build the sheets (the shuffled orders), do not rate

Each run rates one batch of 11 clips (about 2.5 minutes) and stops; run it again for the next one. A clip plays by
itself, then four questions, one key each (no Enter):
  1. Framburður: how Icelandic does the word sound?   1 English word ... 5 native Icelandic
  2. The word's own check (data/words.csv), e.g. "an h before the p?"   y / n
  3. Áhersla: main stress on the first syllable?        y / n
  4. Tónfall: does the sentence flow naturally around the word?   1 broken ... 5 natural
Keys at any question: r plays the clip again, b starts this clip over, u goes back one clip, q stops (saved).

The core round is the 20 words that test what the teacher named: au, ö, u, aðblástur and devoicing before p/t/k.
Blind: the order is fixed but shuffled, and the screen shows the word, never the condition (spelling or IPA).
A few clips come back a second time, to measure how consistent one rater is. Answers are saved to
ratings/ratings.csv after every clip; don't open the CSV files until you are done.
"""
import csv, datetime, os, random, subprocess, sys, termios, time, tty

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "ratings", "ratings.csv")
CORE = {"vowel_au", "vowel_ö", "vowel_u", "preaspiration", "sonorant_devoicing"}
ROUNDS = {   # name: (sheet, which words, repeats, blind ids, seed)
    "core": (os.path.join(ROOT, "ratings", "sheet.csv"), lambda w: w["check_feature"] in CORE, 4, (100, 1000), 20261209),
    "extra": (os.path.join(ROOT, "ratings", "sheet_extra.csv"), lambda w: w["check_feature"] not in CORE, 0,
              (1000, 2000), 20261210),
}
BATCH = 11
PLAYER = os.environ.get("RATE_PLAYER", "ffplay -nodisp -autoexit -loglevel quiet").split()
RESULT_FIELDS = ["round", "order", "blind_id", "clip", "word_id", "condition", "repeat_of", "framburdur", "check",
                 "ahersla", "tonfall", "plays", "seconds", "rated_at"]


def words():
    return {r["id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "data", "words.csv"), encoding="utf-8"))}


def max_run(rows):
    best = run = 1
    for a, b in zip(rows, rows[1:]):
        run = run + 1 if a["condition"] == b["condition"] else 1
        best = max(best, run)
    return best


def min_pair_gap(rows):
    """The smallest distance between any two clips of the same word (originals and repeats alike)."""
    seen, gap = {}, len(rows)
    for i, r in enumerate(rows):
        if r["word_id"] in seen:
            gap = min(gap, i - seen[r["word_id"]])
        seen[r["word_id"]] = i
    return gap


def build_sheet(name):
    """The newest take of each chosen sentence in audio/main (data/manifest.csv), in a blind order."""
    path, keep, repeats, (lo, hi), seed = ROUNDS[name]
    chosen = {i for i, w in words().items() if keep(w)}
    latest = {}
    for r in csv.DictReader(open(os.path.join(ROOT, "data", "manifest.csv"), encoding="utf-8")):
        # only A and B are rated; Q (quoted IPA, a machine-checked side test) stays out of the sheets
        if r["file"].startswith("audio/main/") and r["name"].rsplit("_", 1)[0] in chosen \
                and r["name"].rsplit("_", 1)[1] in ("A", "B"):
            latest[r["name"]] = r["file"]           # later rows are newer takes
    originals = [{"clip": f, "word_id": n.rsplit("_", 1)[0], "condition": n.rsplit("_", 1)[1], "repeat_of": ""}
                 for n, f in sorted(latest.items())]
    rng = random.Random(seed)
    # An order that gives nothing away: no more than 3 clips of one condition in a row, any two clips of the same word
    # at least 8 apart, every repeat at least 12 after its original. Built one clip at a time, picking at random among
    # the clips that keep those rules, restarted when stuck (fixed seed: the same order every time).
    for _ in range(20000):
        repeated = rng.sample(range(len(originals)), repeats)
        pool = [dict(o, key=i) for i, o in enumerate(originals)] + \
               [dict(originals[i], key=f"r{i}", repeat_of="?", of=i) for i in repeated]
        rows, placed = [], {}
        while pool:
            def fits(x):
                if "of" in x and (x["of"] not in placed or len(rows) - placed[x["of"]] < 12):
                    return False
                if len(rows) >= 3 and all(r["condition"] == x["condition"] for r in rows[-3:]):
                    return False
                return all(r["word_id"] != x["word_id"] for r in rows[-7:])
            choices = [x for x in pool if fits(x)]
            if not choices:
                break
            x = rng.choice(choices)
            pool.remove(x)
            placed[x["key"]] = len(rows)
            rows.append(x)
        if not pool and max_run(rows) <= 3 and min_pair_gap(rows) >= 8:
            break
    else:
        sys.exit("no order met the constraints")
    for row, bid in zip(rows, rng.sample(range(lo, hi), len(rows))):
        row["blind_id"] = str(bid)
    for row in rows:                                 # point each repeat at its original's blind id
        if row["repeat_of"] == "?":
            row["repeat_of"] = next(r["blind_id"] for r in rows if r["clip"] == row["clip"] and not r["repeat_of"])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["order", "blind_id", "clip", "word_id", "condition", "repeat_of"])
        w.writeheader()
        for i, row in enumerate(rows, 1):
            w.writerow({"order": i, **{k: row[k] for k in ("blind_id", "clip", "word_id", "condition", "repeat_of")}})
    return rows


def load_sheet(name):
    path = ROUNDS[name][0]
    if not os.path.exists(path):
        build_sheet(name)
    return list(csv.DictReader(open(path, encoding="utf-8")))


def load_results():
    if not os.path.exists(RESULTS):
        return []
    return list(csv.DictReader(open(RESULTS, encoding="utf-8")))


def save_results(rows):
    with open(RESULTS, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=RESULT_FIELDS)
        w.writeheader()
        w.writerows(rows)


class Player:
    def __init__(self):
        self.proc = None

    def play(self, path):
        self.stop()
        self.proc = subprocess.Popen(PLAYER + [os.path.join(ROOT, path)], stdin=subprocess.DEVNULL,
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.kill()
        self.proc = None


def key(allowed):
    while True:
        k = sys.stdin.read(1).lower()
        if k in allowed:
            return k


def rate(name, sheet, results, player):
    """Rates up to BATCH clips of the round. Returns how many were rated, or None if stopped with q."""
    w = words()
    done = {r["blind_id"] for r in results}
    total, rated, i = len(sheet), 0, 0
    while i < len(sheet) and rated < BATCH:
        item = sheet[i]
        if item["blind_id"] in done:
            i += 1
            continue
        word = w[item["word_id"]]
        questions = [
            ("framburdur", "Framburður: 1 English word ... 5 native Icelandic", "12345"),
            ("check", word["check_question"], "yn"),
            ("ahersla", "Main stress on the first syllable?", "yn"),
            ("tonfall", "Tónfall: 1 broken ... 5 flows naturally", "12345"),
        ]
        position = sum(1 for s in sheet if s["blind_id"] in done) + 1
        print(f"\n[{position}/{total}]  {word['word']}")
        start, plays = time.time(), 1
        player.play(item["clip"])
        answers, q = {}, 0
        while q < len(questions):
            qname, text, allowed = questions[q]
            sys.stdout.write(f"  {text} [{'/'.join(allowed) if len(allowed) == 2 else '1-5'}]: ")
            sys.stdout.flush()
            k = key(allowed + "rbuq")
            if k == "r":
                player.play(item["clip"])
                plays += 1
                print("(again)")
                continue
            if k == "q":
                player.stop()
                print("\nStopped and saved. Run the same command to carry on.")
                return None
            if k == "b":
                print("(over)")
                answers, q = {}, 0
                continue
            if k == "u":
                mine = [j for j, r in enumerate(results) if r["round"] == name]
                if not mine:
                    print("(nothing to go back to)")
                    continue
                last = results.pop(mine[-1])
                save_results(results)
                done.discard(last["blind_id"])
                rated = max(0, rated - 1)
                print("(back one clip)")
                player.stop()
                i = next(j for j, s in enumerate(sheet) if s["blind_id"] == last["blind_id"])
                break
            print(k)
            answers[qname] = k
            q += 1
        else:
            player.stop()
            results.append({"round": name, "order": item["order"], "blind_id": item["blind_id"], "clip": item["clip"],
                            "word_id": item["word_id"], "condition": item["condition"],
                            "repeat_of": item["repeat_of"], **answers, "plays": plays,
                            "seconds": round(time.time() - start, 1),
                            "rated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds")})
            save_results(results)
            done.add(item["blind_id"])
            rated += 1
            i += 1
    return rated


def main():
    if "--sheet" in sys.argv:
        for name in ROUNDS:
            rows = build_sheet(name)
            print(f"wrote {os.path.relpath(ROUNDS[name][0], ROOT)}: {len(rows)} clips ({ROUNDS[name][2]} repeats)")
        return
    name = "extra" if "--extra" in sys.argv else "core"
    sheet, results = load_sheet(name), load_results()
    left = len({s["blind_id"] for s in sheet} - {r["blind_id"] for r in results})
    if not left:
        print(f"The {name} round is done: all {len(sheet)} clips rated."
              + ("" if name == "extra" else " The extra round is optional: uv run scripts/rate.py --extra"))
        return
    print(f"{name.capitalize()} round: {left} of {len(sheet)} clips to go. This batch: up to {BATCH} clips.")
    print("Each clip plays by itself. Answer with one key each: framburður 1-5, the word's check y/n,")
    print("stress on the first syllable y/n, tónfall 1-5.  r = hear again, b = redo clip, u = back one, q = stop.")
    print("Press any key to start.")
    fd, player = sys.stdin.fileno(), Player()
    old = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        sys.stdin.read(1)
        rated = rate(name, sheet, results, player)
        if rated is not None:
            left = len({s["blind_id"] for s in sheet} - {r["blind_id"] for r in load_results()})
            if left:
                print(f"\nBatch done. {left} clips left in the {name} round: run the same command for the next batch.")
            else:
                print(f"\nThe {name} round is done. Thank you!"
                      + ("" if name == "extra" else " (The extra round is optional: uv run scripts/rate.py --extra)"))
    finally:
        player.stop()
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


if __name__ == "__main__":
    main()
