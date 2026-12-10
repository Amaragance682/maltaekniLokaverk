"""Automatic phone recognition on the experiment's clips: what IPA phones does a multilingual recogniser hear?

    uv run --project tools/phones scripts/phones.py [FILE ...]

Model: facebook/wav2vec2-xlsr-53-espeak-cv-ft (Xu, Baevski and Auli 2021, "Simple and Effective Zero-shot
Cross-lingual Phoneme Recognition"), pinned to a revision. It outputs espeak-style IPA phones, greedy CTC decoding.
Without FILEs: the newest take of every clip in audio/main (data/manifest.csv). Writes data/phones.csv:
name, clip, phones (the whole clip), word (the carrier "Say ... again" stripped off), model, revision.

Limits: the model has no symbols for voiceless r, n, m (only ɬ for a voiceless l), none for Icelandic u [ʏ] or au
[œi] as single phones, and it was not trained on Icelandic. It is a second, automatic listener whose agreement with
Ólafur's ratings has to be measured (scripts/autocheck.py), not a gold standard.
"""
import csv, json, os, subprocess, sys

import numpy as np
import torch
from huggingface_hub import hf_hub_download
from transformers import Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = "facebook/wav2vec2-xlsr-53-espeak-cv-ft"
REVISION = "2c733782da5604684829819a5eb744c193fe9398"
OUT = os.path.join(ROOT, "data", "phones.csv")
CARRIER_END = {"ə", "ʌ", "ɐ"}                 # the "a" of "again" as the model tends to hear it


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def strip_carrier(tokens):
    """'s eː <word> ə ɡ ɛ n' -> <word>. Leaves the tokens as they are if the carrier is not where expected."""
    t = list(tokens)
    if len(t) >= 2 and t[0] == "s" and t[1].startswith("e"):
        t = t[2:]
    if len(t) >= 3 and t[-3:] == ["ɡ", "ɛ", "n"]:
        t = t[:-3]
        if t and t[-1] in CARRIER_END:
            t = t[:-1]
    return t


def main():
    files = sys.argv[1:]
    names = {}
    if not files:
        for r in csv.DictReader(open(os.path.join(ROOT, "data", "manifest.csv"), encoding="utf-8")):
            if r["file"].startswith("audio/main/"):
                names[r["name"]] = r["file"]         # later rows are newer takes
        files = [names[n] for n in sorted(names)]
    else:
        names = {os.path.basename(f).rsplit(".", 1)[0]: f for f in files}
    by_file = {f: n for n, f in names.items()}

    fe = Wav2Vec2FeatureExtractor.from_pretrained(MODEL, revision=REVISION)
    model = Wav2Vec2ForCTC.from_pretrained(MODEL, revision=REVISION).eval()
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(dev)
    vocab = {v: k for k, v in json.load(open(hf_hub_download(MODEL, "vocab.json", revision=REVISION),
                                             encoding="utf-8")).items()}
    skip = {model.config.pad_token_id} | {i for i, t in vocab.items() if t in ("<s>", "</s>", "<unk>", "|")}

    rows = []
    for f in files:
        x = fe(load(os.path.join(ROOT, f)), sampling_rate=16000, return_tensors="pt").input_values.to(dev)
        with torch.no_grad():
            ids = model(x).logits.argmax(-1)[0].tolist()
        tokens, prev = [], None
        for i in ids:                              # greedy CTC: merge repeats, drop blanks
            if i != prev and i not in skip:
                tokens.append(vocab[i])
            prev = i
        rows.append({"name": by_file[f], "clip": f, "phones": " ".join(tokens),
                     "word": " ".join(strip_carrier(tokens)), "model": MODEL, "revision": REVISION})
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(rows)} clips on {dev}")


if __name__ == "__main__":
    main()
