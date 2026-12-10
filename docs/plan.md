# Experiment plan

The final design: about 20 minutes of rating instead of the 3 hours of the first design.

## Research question
How well does an English-speaking ElevenLabs voice clone pronounce Icelandic words embedded in English sentences?
Does giving the model the IPA fix it, and which Icelandic features survive and which fail? Can a rule-based G2P
produce IPA good enough to use in place of a hand-checked transcription?

## Words
40 words, chosen for sounds English does not have (`data/words.csv`, `phonology.md`). Every transcription is checked
against the pronunciation dictionary; the two missing from it (Langjökull, Þingvellir) are checked by Ólafur by ear
(`scripts/tts.py sanity`). Each word has **one feature check**, a yes/no question answerable by ear (`check_feature`,
`check_question`), and every feature the teacher named has at least 3 words: au 4, ö 3, u 3, aðblástur 6,
devoicing before p/t/k 4; also stop insertion 8, and 2 or 3 each for voiceless hr/hn, ng/nk diphthongs, palatal
stops and fricatives. The `in_english` column marks words English already knows (Reykjavík, Geysir, Hekla) and words
that are also English words (gull, saga).

## Conditions
- **A, spelling:** the Icelandic word as written. `Say fjall again.`
- **B, IPA:** the checked IPA in slashes, with stress marks. `Say /ˈfjatl̥/ again.`
- **Q, quoted IPA (added 2026-12-09, machine-checked only):** B in double quotes as well, `Say "/ˈfjatl̥/" again.`,
  the form every ElevenLabs example uses. Found by the research session after rating had started on B, so it is
  checked by the phone recogniser and not rated.
- **C, G2P (planned, not built):** the IPA from a rule-based G2P, for words where it differs from B.

## Sentences
One carrier for every word, **"Say ___ again."**, a standard frame in phonetics. The word sits in the middle, so the
voice's breathy word endings (below) do not land on it, and every clip is 1.6 to 2.7 seconds long. Tónfall is judged
within this frame: does the sentence still flow, or does the word come with a pause, a pitch jump or a pasted-in
sound? The cost: no question intonation and no NPC-style sentences. A few NPC sentences can be shown as examples in
the essay without being rated.

## Generation
- `eleven_v4`, voice Miquella V2, Miquella's settings (stability 1.0, similarity 0.75, style 0,
  speed 0.9), one take per sentence. The pilot clips
  (`audio/pilot/`, probably v3) can be mentioned as an earlier, informal comparison.
- `scripts/make_sentences.py` writes `data/sentences.csv`; `scripts/tts.py run` writes `audio/main/` and logs every
  clip in `data/manifest.csv` (text, model, settings, hash). 80 clips, 1,514 characters, generated 2026-12-02.

## Rating (about 10 minutes, in batches)
**Changed 2026-12-09:** the rating comes in two rounds and runs of 11 clips. The **core round** is the 20 words for
the features the teacher named (au, ö, u, aðblástur, devoicing before p/t/k): 40 clips plus 4 repeats. The **extra
round** (the other 20 words, 40 clips, no repeats) is optional; where it is not rated, the automatic checks below
stand in, with their agreement on the core round as their reliability. The rest of this section still holds.

`uv run scripts/rate.py`: a terminal tool that plays each clip and takes one key per answer:
1. **Framburður**, 1 (an English word) to 5 (native Icelandic).
2. **The word's feature check**, y/n, e.g. "an h before the p?" for epli.
3. **Áhersla**, y/n: main stress on the first syllable?
4. **Tónfall**, 1 (broken) to 5 (flows naturally).

88 clips: the 80, plus 8 repeats placed 16 to 70 clips after their originals, to measure how consistent one rater is
(agreement on the repeats). Blind: the order is fixed but shuffled (no more than 3 clips of one condition in a row,
a word's two clips at least 10 apart) and the screen shows the word, never the condition. Answers are saved after
every clip; `q` quits and the same command carries on.

No inference is needed: every clip gets rated. Cutting the clips (one frame, one take) and the questions (four keys)
is what brings it to about 20 minutes, not sampling.

## Automatic checks (added 2026-12-09)
A second, automatic listener for every clip. `scripts/phones.py` runs a multilingual phone recogniser
(facebook/wav2vec2-xlsr-53-espeak-cv-ft, Xu, Baevski and Auli 2021, pinned revision) on all clips and strips the
carrier; `scripts/autocheck.py` applies one strict rule per feature (e.g. aðblástur: h, x or ç directly before a stop)
and writes `data/autocheck.csv` and `analysis/autocheck.md`. Not checkable: voiceless r and n (the model has no such
symbols), the name Óli. Once Ólafur has rated, the same report shows the machine's agreement with his feature check
(per clip, Cohen's kappa). The recogniser was not trained on Icelandic, so it is a check on the ratings and a way to
cover unrated words, not a gold standard.

## Analysis
- Per dimension: condition A against B on the same word (paired): framburður and tónfall means, áhersla and the
  feature check as proportions. With 40 pairs, a sign test or Wilcoxon signed-rank test is enough.
- Per feature: how often the check succeeds in A and in B (e.g. aðblástur 1 of 6 in A, 5 of 6 in B). This is the
  table the essay is built around: which features survive, which fail, which IPA fixes.
- Familiar words (`in_english`) against the rest.
- Self-consistency on the 8 repeats.
- **Acoustics as illustration, not measurement:** spectrograms of a few teacher examples (epli, teppi, velta) in A
  and B, to show what aðblástur and afröddun look like. The voice seems to go breathy at the end of words (even
  vowel-final auga, `analysis/sanity/spectrograms.png`), so word-final devoicing is not measured.
- **The G2P (not done):** word accuracy and phone error rate on the dictionary's 1,000-word test split.
- **Limitations for the essay:** one rater who also designed the experiment; one voice, one model, one take; a
  single carrier sentence.
- **Method points from the research session** (`docs/literature.md`, "Points the sources raise"):
  - B writes the IPA without the double quotes ElevenLabs' examples use; Q tests the quoted form by machine.
  - Condition A is not a purely English system: eleven_v4 lists Icelandic, and no `language_code` was sent. A measures
    how a multilingual model reads an Icelandic word inside English.
  - One take per sentence measures a typical result, not the best; ElevenLabs itself advises generating several and
    picking. Name it as a choice. Give the generation dates (2026-12-02, au and Q clips 2026-12-09): the v4 page says
    its behaviour may shift over time.
  - Present the ratings as one expert listener's judgments, lean on the paired A against B differences (Wester et al.
    2015). Taylor and Richmond (2019) is a precedent for the "say ___ again" carrier with one expert listener.
  - The recogniser leans toward dictionary pronunciations (Zhu et al. 2025, ZIPA): a second opinion, not a referee.

## The G2P
`scripts/g2p.py`: spelling to IPA for single words, standard pronunciation, rules from slides 2.2 to 2.10 and
Eiríkur 2013 ch. 7 and 9. An exception list for words like Guð (slides 3.1). Compound boundaries can be marked in
the input (`Eyja+fjalla+jökull`) to place secondary stress. In the end it was not built; the report names it as a next step,
and condition C was dropped with it.
