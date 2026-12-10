"""Generate clips with Ólafur's ElevenLabs voice (Miquella V2) for the experiment.

    uv run scripts/tts.py run [SENTENCE_ID ...] [--models eleven_v4] [--dry-run] [--yes]
    uv run scripts/tts.py sanity [WORD_ID ...] [--models eleven_v4,eleven_v3] [--dry-run] [--yes]
    uv run scripts/tts.py text NAME "TEXT" [--models eleven_v4] [--dry-run] [--yes]

run     The experiment's clips: data/sentences.csv (scripts/make_sentences.py), all of it or the IDs given, into
        audio/main/. Sentences that already have a clip from that model are skipped unless named.
sanity  Each word's ipa_tts from data/words.csv, alone in slashes (/ˈfjatl̥/), for Ólafur to check a transcription by
        ear. Without WORD_IDs: the words with no dictionary transcription (ipa_dict empty).
text    Any text, e.g. two ways of writing the same IPA ("/ˈœyːɣa/" against "/ˈœiːɣa/").

Clips go to audio/<main|sanity>/<name>_<model>_<take>.mp3 (model "v3" or "v4"); the take is the next free letter, so a
retake never overwrites. Every clip is added to data/manifest.csv (text, model, voice, settings, hash), which is in git even
though the audio is not.

Rules: the dry run prints the character count; a run over 5,000 characters needs --yes. The key is read
from .env (one line, the bare key) and never printed.
"""
import csv, datetime, hashlib, json, os, string, subprocess, sys, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE_ID = "KoQ4C82PkvyNkYJ5XmsV"            # "Miquella V2", an instant clone
# Miquella's settings (/mnt/data/Skyrim-Miquella-Follower/scripts/voice_tts.py), the real use case
SETTINGS = {"stability": 1.0, "similarity_boost": 0.75, "style": 0.0, "use_speaker_boost": True, "speed": 0.9}
FORMAT = "mp3_44100_128"
MODELS = {"eleven_v4": "v4", "eleven_v3": "v3"}
LIMIT = 5000                                  # characters per run before --yes is needed
WORDS = os.path.join(ROOT, "data", "words.csv")
MANIFEST = os.path.join(ROOT, "data", "manifest.csv")
FIELDS = ["file", "name", "text", "model", "voice_id", "settings", "output_format", "created", "bytes", "duration_s",
          "sha256", "history_item_id"]


def key():
    with open(os.path.join(ROOT, ".env"), encoding="utf-8") as f:
        k = f.read().strip()
    if "=" in k:                              # also accept NAME=value
        k = k.split("=", 1)[1].strip()
    return k


def next_take(folder, stem):
    for letter in string.ascii_lowercase:
        path = os.path.join(folder, f"{stem}_{letter}.mp3")
        if not os.path.exists(path):
            return path
    sys.exit(f"no free take letter for {stem}")


def duration(path):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                             capture_output=True, text=True, timeout=30).stdout.strip()
        return f"{float(out):.2f}"
    except (OSError, ValueError, subprocess.SubprocessError):
        return ""


def speak(text, model, api_key):
    body = {"text": text, "model_id": model, "voice_settings": SETTINGS}
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}?output_format={FORMAT}",
        data=json.dumps(body).encode("utf-8"),
        headers={"xi-api-key": api_key, "Content-Type": "application/json", "Accept": "audio/mpeg"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.read(), r.headers.get("history-item-id", "")
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs refused {text!r} on {model}: HTTP {e.code} {e.read()[:300].decode('utf-8', 'replace')}")


def record(row):
    new = not os.path.exists(MANIFEST)
    with open(MANIFEST, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)


def run(jobs, models, folder, dry, yes, skip_existing=False):
    """jobs: [(name, text)]. Every job is generated once per model."""
    todo = [(n, t, m) for n, t in jobs for m in models
            if not (skip_existing and os.path.exists(os.path.join(folder, f"{n}_{MODELS[m]}_a.mp3")))]
    chars = sum(len(t) for _, t, _ in todo)
    print(f"{len(todo)} clip(s), {chars} characters, voice {VOICE_ID}, models {', '.join(models)}"
          + (f" ({len(jobs) * len(models) - len(todo)} skipped: already generated)" if skip_existing else ""))
    for name, text, model in todo:
        print(f"  {name} [{MODELS[model]}]: {text}")
    if dry or not todo:
        return
    if chars > LIMIT and not yes:
        sys.exit(f"{chars} characters is over {LIMIT}: tell Ólafur first, then rerun with --yes")
    os.makedirs(folder, exist_ok=True)
    api_key = key()
    for name, text, model in todo:
        path = next_take(folder, f"{name}_{MODELS[model]}")
        audio, history_id = speak(text, model, api_key)
        with open(path, "wb") as f:
            f.write(audio)
        rel = os.path.relpath(path, ROOT)
        row = {"file": rel, "name": name, "text": text, "model": model, "voice_id": VOICE_ID,
               "settings": json.dumps(SETTINGS, sort_keys=True), "output_format": FORMAT,
               "created": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
               "bytes": len(audio), "duration_s": duration(path),
               "sha256": hashlib.sha256(audio).hexdigest(), "history_item_id": history_id}
        record(row)
        print(f"WROTE {rel} ({row['duration_s']} s)")


def main():
    argv = sys.argv[1:]
    dry, yes = "--dry-run" in argv, "--yes" in argv
    models = ["eleven_v4"]
    if "--models" in argv:
        i = argv.index("--models")
        models = argv[i + 1].split(",")
        del argv[i:i + 2]
    for m in models:
        if m not in MODELS:
            sys.exit(f"unknown model {m}; known: {', '.join(MODELS)}")
    args = [a for a in argv if a not in ("--dry-run", "--yes")]
    if not args or args[0] not in ("run", "sanity", "text"):
        sys.exit(__doc__)
    if args[0] == "run":
        path = os.path.join(ROOT, "data", "sentences.csv")
        if not os.path.exists(path):
            sys.exit("no data/sentences.csv: run scripts/make_sentences.py first")
        table = {r["id"]: r["text"] for r in csv.DictReader(open(path, encoding="utf-8"))}
        for i in args[1:]:
            if i not in table:
                sys.exit(f"{i} is not in data/sentences.csv")
        ids = args[1:] or list(table)
        run([(i, table[i]) for i in ids], models, os.path.join(ROOT, "audio", "main"), dry, yes,
            skip_existing=not args[1:])
        return
    folder = os.path.join(ROOT, "audio", "sanity")
    if args[0] == "sanity":
        words = {r["id"]: r for r in csv.DictReader(open(WORDS, encoding="utf-8"))}
        ids = args[1:] or [i for i, r in words.items() if not r["ipa_dict"]]
        for i in ids:
            if i not in words:
                sys.exit(f"{i} is not in data/words.csv")
        jobs = [(i, f"/{words[i]['ipa_tts']}/") for i in ids]
    else:
        if len(args) != 3:
            sys.exit(__doc__)
        jobs = [(args[1], args[2])]
    run(jobs, models, folder, dry, yes)


if __name__ == "__main__":
    main()
