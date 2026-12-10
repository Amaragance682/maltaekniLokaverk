# Icelandic words in English text-to-speech

Final project for MLT301F Íslenskt málkerfi og máltækni, University of Iceland, autumn 2026.
**The report (in Icelandic): [report/skyrsla-lokautgafa.pdf](report/skyrsla-lokautgafa.pdf).**

An English-speaking ElevenLabs voice clone (`eleven_v4`) says 40 Icelandic words in the carrier sentence
"Say ___ again.", once from normal spelling (A) and once from IPA (B). The words test sounds English does not have:
the vowels au, ö and u, preaspiration (aðblástur), devoicing (afröddun), stop insertion and more. One native
listener rated all 80 clips blind on pronunciation (framburður), one feature check per word, first-syllable stress
(áhersla) and sentence flow (tónfall). A multilingual phone recogniser checked the same features automatically.

## Results (40 words, paired)

| | Spelling (A) | IPA (B) | Test |
|---|---|---|---|
| Framburður, mean of 1 to 5 | 3.88 | 2.75 | Wilcoxon, p < 0.001 |
| Tónfall, mean of 1 to 5 | 4.08 | 3.05 | Wilcoxon, p < 0.001 |
| The word's feature heard | 70% | 75% | McNemar, p = 0.80 |
| Stress on the first syllable | 90% | 78% | McNemar, p = 0.23 |

The IPA made the words sound less Icelandic and broke the sentence flow, without getting the features in
significantly more often. The phone recogniser agreed with the listener on 33 of 72 clips (Cohen's kappa 0.16).
Full tables: [analysis/results.md](analysis/results.md) and [analysis/autocheck.md](analysis/autocheck.md).

## Layout
- `report/`: the report as PDF and Word, and its figures (`report/figures/`).
- `data/`: `words.csv` (the words, their IPA, the feature each one tests), `sentences.csv`, `manifest.csv` (every
  generated clip: text, model, settings, hash).
- `ratings/`: the blind rating order, the ratings, the rater's comments.
- `analysis/`: result tables, figures, the automatic checks.
- `scripts/`: `tts.py` (ElevenLabs generation), `rate.py` (blind rating in the terminal), `phones.py` and
  `autocheck.py` (phone recognition and the feature rules), `analyze.py` (tables and tests), `report_figures.py`.
- `docs/`: the experiment plan, a guide to the sounds tested, the rating guide, sources and literature.

## Reproducing the analysis
```sh
uv sync                                          # Python 3.12 or 3.13
uv run scripts/analyze.py                        # analysis/results.md and figures
uv run scripts/report_figures.py                 # report/figures/
uv run --project tools/phones scripts/phones.py  # phone recognition (needs the audio)
uv run scripts/autocheck.py
```
Generating audio needs an ElevenLabs key in `.env` and access to the voice.

## Not included
- The generated audio: the voice is a clone of a real person's voice, used with their consent, not published.
- The course slides, Eiríkur Rögnvaldsson's *Hljóðkerfi og orðhlutakerfi íslensku* (2013), and Grammatek's
  *Icelandic Pronunciation Dictionary for Language Technology* (CC BY 4.0; how to fetch it: `docs/sources.md`).

A rule-based G2P (spelling to IPA) was planned but is left as a next step; the report explains why.
