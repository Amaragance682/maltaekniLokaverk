# Sources

Everything under `sources/` is git-ignored. This page says what each source is and how to get it again.

## Linguistic references
- **Course slides:** Mirko Garofalo, *Íslenskt málkerfi og máltækni, MLT301F*, glærur 2026 to 2027
  (`sources/glærur.pdf`, 233 pages). Most relevant: 2.1 to 2.11 (hljóðfræði, IPA, SAMPA), 3.1 to 3.4 (talgerving
  and Icelandic TTS history). From Canvas.
- **Eiríkur Rögnvaldsson (2013).** *Hljóðkerfi og orðhlutakerfi íslensku.* Reykjavík. (`sources/hh_2013.pdf`.)
  Most relevant: ch. 2 (hljóðritun), 5 (hljóð í samfelldu tali: áhersla, ítónun, lengd), 7 (hljóðkerfi íslensku,
  incl. 7.3.3 aðblástur), 9 (hljóðferli: 9.1 afröddun and aðblástur, 9.2 framgómun, 9.7 tvíhljóðun).
- **Eiríkur Rögnvaldsson (2020).** *Icelandic Pronunciation.* CLARIN-IS,
  http://hdl.handle.net/20.500.12537/82. A short overview in English, in IPA and X-SAMPA versions (also in the
  dictionary repo as `IPA_Pronunciation.pdf`). Not downloaded yet; useful if the essay is in English.

## Data
- **Icelandic Pronunciation Dictionary for Language Technology** (Grammatek; Nikulásdóttir, Ármannsson,
  Bergþórsdóttir, Rögnvaldsson), CC BY 4.0. https://github.com/grammatek/iceprondict, commit
  `467223848d7acd09fd59fbdb6272e3f3dfa94747`; release 22.01 on CLARIN-IS, http://hdl.handle.net/20.500.12537/181
  (resolves, checked 2026-12-09). In `sources/iceprondict/`:
  `ice_pron_dict_standard_clear_IPA.csv` (48k words, standard pronunciation, IPA, phones separated by spaces),
  `ice_pron_dict_standard_clear.csv` (the same in X-SAMPA), `sampa_ipa_single.tsv` (the symbol mapping),
  `standard_clear_dev.tsv` and `standard_clear_test.tsv` (1,000 words each, for the G2P), `testset_syllab_stress.csv`.
  To fetch again:
  ```sh
  sha=467223848d7acd09fd59fbdb6272e3f3dfa94747; mkdir -p sources/iceprondict
  for p in README.md cc-by-4-0.txt sampa_ipa_single.tsv dictionaries/ice_pron_dict_standard_clear_IPA.csv \
    dictionaries/ice_pron_dict_standard_clear.csv train_dev_test/test/standard_clear_test.tsv \
    train_dev_test/dev/standard_clear_dev.tsv syllab_stress/testset_syllab_stress.csv; do
    curl -sfL "https://raw.githubusercontent.com/grammatek/iceprondict/$sha/$p" -o "sources/iceprondict/$(basename $p)"
  done
  ```
- **Hjal pronunciation dictionary** (Árni Magnússon Institute), about 65,000 word forms in IPA and SAMPA,
  http://hdl.handle.net/20.500.12537/198. Older; not used so far.

## Tools and models
- **ElevenLabs text-to-speech best practices** (accessed 2026-11-23 and 2026-12-09), section "IPA with Eleven v4":
  https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices. Inline IPA is documented for v4
  only (vendor blog posts claim v3 too). Its syntax line is `"/IPA_transcription/"` and every example puts the
  slashed IPA in double quotes inside the text itself (the cURL example escapes them: `\"/fəˈnɛtɪks/\"`). Condition B
  has no quotes; condition Q tests the quoted form (machine-checked only).
- **Report that eleven_v3 reads inline IPA:** https://github.com/kobikis/turncall/issues/153 (tested 2026-09-27).
- **ice-g2p** (Grammatek), an existing Icelandic G2P: https://github.com/grammatek/ice-g2p. A point of comparison for
  ours; not checked yet.
- **Praat** (Boersma and Weenink) through **parselmouth** (Jadoul, Thompson and de Boer 2018) for the acoustic plots.
- **Phone recogniser:** facebook/wav2vec2-xlsr-53-espeak-cv-ft, revision `2c733782da5604684829819a5eb744c193fe9398`,
  https://huggingface.co/facebook/wav2vec2-xlsr-53-espeak-cv-ft. Cite the peer-reviewed paper: Xu, Q., Baevski, A.
  and Auli, M. (2022). Simple and effective zero-shot cross-lingual phoneme recognition. *Proc. Interspeech 2022*,
  pp. 2113-2117, https://doi.org/10.21437/Interspeech.2022-60 (resolves, checked 2026-12-09); preprint
  https://arxiv.org/abs/2109.11680. Fine-tuned on Common Voice to output phonetic labels (model card, 2026-12-09).
- **Background literature:** `docs/literature.md` (a parallel research session, 2026-12-09): 30 annotated sources on
  foreign words in TTS, IPA input, evaluation, Icelandic language technology and phonetics, with five to cite first.
