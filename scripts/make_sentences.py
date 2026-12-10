"""Build data/sentences.csv from data/words.csv: every word in one carrier sentence, in each condition.

    uv run scripts/make_sentences.py

The carrier is "Say ___ again." (a standard frame in phonetics): the word sits in the middle, away from the end of
the utterance, where this voice tends to go breathy (docs/plan.md), and every clip is about 2 seconds, which keeps
rating to about 20 minutes. Conditions:
  A  the word as spelled             Say fjall again.
  B  the checked IPA in slashes      Say /ˈfjatl̥/ again.
  Q  B in double quotes              Say "/ˈfjatl̥/" again.   ElevenLabs' documented form (every example in its best
                                     practices quotes the slashed IPA); added 2026-12-09 as a machine-checked side
                                     test, after rating had started on B, so it is not in the rating sheets
  C  the G2P's IPA in slashes        only for words where scripts/g2p.py differs from B (added when the G2P exists)
"""
import csv, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRAME = "Say {} again."


def main():
    words = list(csv.DictReader(open(os.path.join(ROOT, "data", "words.csv"), encoding="utf-8")))
    out = os.path.join(ROOT, "data", "sentences.csv")
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "word_id", "condition", "text"])
        for r in words:
            w.writerow([f"{r['id']}_A", r["id"], "A", FRAME.format(r["word"])])
            w.writerow([f"{r['id']}_B", r["id"], "B", FRAME.format(f"/{r['ipa_tts']}/")])
            w.writerow([f"{r['id']}_Q", r["id"], "Q", FRAME.format(f"\"/{r['ipa_tts']}/\"")])
    print(f"wrote {os.path.relpath(out, ROOT)}: {3 * len(words)} sentences")


if __name__ == "__main__":
    main()
