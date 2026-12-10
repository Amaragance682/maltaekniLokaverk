# Literature: background and related work

An annotated bibliography for the report's background and discussion, compiled on 2026-12-09.
It adds to `sources.md` and does not repeat it.

**How to read it**
- Grouped by five questions (the section headings). An entry that also answers another question says so.
- Each entry gives the citation, a link (DOI where there is one), what kind of source it is, and its status.
  **Verified** means the page or the full text was opened on 2026-12-09; **checked twice** means its key quotes or
  numbers were also re-read in a second, separate check. **Partly verified** and **not verified** say what was
  missing. Quotes are exact.
- Icelandic authors are listed by patronymic, as English-language bibliographies do. In Icelandic text, cite them by
  first name (Kristján Árnason 2011).
- 30 main entries. Shorter notes on sources that were checked but are less central are under "Also checked".

## 1. Foreign words in neural TTS

**Zhang, Y., Weiss, R. J., Zen, H., Wu, Y., Chen, Z., Skerry-Ryan, R. J., Jia, Y., Rosenberg, A. and Ramabhadran, B.
(2019).** Learning to speak fluently in a foreign language: Multilingual speech synthesis and cross-language voice
cloning. *Proc. Interspeech 2019*, pp. 2080-2084. https://doi.org/10.21437/Interspeech.2019-2668
*Peer reviewed. Verified (full text). Also answers question 2.*
A Tacotron 2 model with phoneme input and a language setting makes English voices speak Spanish and Chinese. Accent
and voice turned out to be tied: an English voice speaking Spanish sounded more natural with the Spanish language
setting (4.20 against 3.68) but more like the original speaker with the English one (similarity 4.06 against 3.50),
so "accent and speaker identity are not fully disentangled". They used phonemes "since this guarantees that
pronunciations are correct", yet the accent stayed: the closest research analogue to condition B.

**Sitaram, S., Chandu, K. R., Rallabandi, S. K. and Black, A. W. (2019).** A survey of code-switched speech and
language processing. arXiv:1904.00784. https://arxiv.org/abs/1904.00784
*Preprint (submitted to Computer Speech and Language; no published version found). Verified.*
The standard overview of mixed-language speech technology, with a section on TTS. A voice built for one language
will "speak out the wrong/accented version at best or completely leave the words from the other language out at
worst", and swapping each foreign sound for the closest native one gives "strongly accented speech". Good framing for
the background: the experiment tests a modern system on an old problem.

**Badino, L., Barolo, C. and Quazza, S. (2004).** A general approach to TTS reading of mixed-language texts. *Proc.
Interspeech 2004 (ICSLP)*, pp. 849-852. https://doi.org/10.21437/Interspeech.2004-312
*Peer reviewed. Verified (full text).*
A pre-neural system that transcribes a foreign word with that language's rules, then maps each sound onto the
nearest sound the voice has. Its examples predict this project's errors: French [y] became English [u] (rounding
kept, frontness lost), and an English listener "may perceive the non-aspirated plosive as its voiced counterpart",
which bears on Icelandic b, d, g. The outcome is "basically correct but carrying a strong foreign accent", a useful
yardstick for what an English voice can be expected to reach.

**Lee, C. H., Park, S., Kang, D., Lee, D., Cho, Y., Kim, H. and Yoon, S. (2026).** Phrase-localized
language-contrastive guidance: Training-free localized accent control for code-switching text-to-speech. *Proc.
EMNLP 2026 (Main)*, Budapest, pp. 30185-30202. https://aclanthology.org/2026.emnlp-main.1325/
*Peer reviewed. Verified (full text).*
The same setting as this project: a foreign phrase inside a carrier sentence in another language. Even a model
trained on over 600 languages gave the embedded phrase the carrier's accent ("this accent leakage persists even in
massive multilingual models"); Whisper recognised the phrase's language only 23.3% of the time, 51.8% with their
fix. They blame one language setting applied to the whole sentence, a plausible mechanism for an English voice
clone too, though ElevenLabs does not document how its models work inside.

**Manku, R. R., Tang, Y., Shi, X., Li, M. and Smola, A. (2025).** EmergentTTS-Eval: Evaluating TTS models on
complex prosodic, expressiveness, and linguistic challenges using model-as-a-judge. *NeurIPS 2025, Datasets and
Benchmarks Track.*
https://proceedings.neurips.cc/paper_files/paper/2025/file/04970a25af46918606ba2cf0a3d7905d-Paper-Datasets_and_Benchmarks_Track.pdf
*Peer reviewed. Verified (full text, checked twice).*
A benchmark with a "Foreign Words" category: words from 15 languages inside English sentences, written in plain
Latin letters only (so nothing like þ, ð or ö). ElevenLabs Multilingual v2 (voice Brian) won 35.53% of comparisons
against gpt-4o-mini-tts there, with an AI model as the judge, and one open model "anglicizes pronunciation to the
extent of being phonetically incorrect". The only peer-reviewed test of an ElevenLabs model on foreign words in
English that we found; an older model and a machine judge, so it frames this project's results rather than predicting
them.

## 2. Phoneme and IPA input to neural TTS

**Taylor, J. and Richmond, K. (2019).** Analysis of pronunciation learning in end-to-end speech synthesis. *Proc.
Interspeech 2019*, Graz, pp. 2070-2074. https://doi.org/10.21437/Interspeech.2019-2830
*Peer reviewed. Verified (full text, checked twice). Also answers questions 1 and 3.*
A TTS model that reads spelling learns pronunciation only from its training words, and it mispronounces the same
kinds of words a letter-to-sound model gets wrong, foreign names and loanwords among them: "explicit knowledge of a
pronunciation is often necessary to ensure correct synthesis". The design is a close precedent for this one: test
words in the carrier sentence "Now we will say ___ again." and a single expert listener.

**Fong, J., Taylor, J., Richmond, K. and King, S. (2019).** A comparison of letters and phones as input to
sequence-to-sequence models for speech synthesis. *Proc. 10th ISCA Speech Synthesis Workshop (SSW 10)*, pp. 223-227.
https://doi.org/10.21437/SSW.2019-40
*Peer reviewed. Verified (full text).*
Puts a number on the gap: the same model scored 51.8 with phone input and 39.6 with letter input in a listening test
(a "23.5% relative drop"), about as low as a phone-input model trained on transcriptions with a quarter of the words
wrong. A phone-input model was not significantly worse with up to 15% of its training words wrong. That concerns
training data, not input at synthesis time, so it is only loosely relevant to how good a G2P must be.

**Kastner, K., Santos, J. F., Bengio, Y. and Courville, A. (2019).** Representation mixing for TTS synthesis.
*Proc. ICASSP 2019*, pp. 5906-5910. https://doi.org/10.1109/ICASSP.2019.8682880 (arXiv:
https://arxiv.org/abs/1811.07240)
*Peer reviewed. Verified (arXiv full text; the published details confirmed through Crossref).*
The research version of inline IPA: one model trained on sentences where each word comes as letters or as phonemes
at random ("with probability .5 for each word"), so the two can be mixed in one sentence. Listeners preferred phoneme
input in 58.5% of answers (86 of 147). One English voice and a preference test, not foreign words, but it shows that
mixing spelling and phonemes in one sentence is an established design.

**Staib, M., Teh, T. H., Torresquintero, A., Mohan, D. S. R., Foglianti, L., Lenain, R. and Gao, J. (2020).**
Phonological features for 0-shot multilingual speech synthesis. *Proc. Interspeech 2020*, pp. 2942-2946.
https://doi.org/10.21437/Interspeech.2020-1821
*Peer reviewed. Verified (full text).*
A model trained on English and given German as IPA features could speak German it had never heard, but "most of the
OOS phonemes collapse to neighbouring in-sample phonemes": a sound missing from training (out of sample) comes out as
the nearest sound the model knows. The lost intelligibility "is likely due to the strong English accent". The best
prediction for what IPA input does with ö, u or preaspiration if the voice has no experience of them.

**ElevenLabs (2026a).** Best practices (Text to Speech), section "IPA with Eleven v4". ElevenLabs documentation,
page dated 2026-09-28. https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices (accessed
2026-12-09)
*Vendor documentation. Verified (checked twice).*
The documented basis for condition B: "Eleven v4 understands IPA symbols when they are wrapped in forward slashes in
your text". No reliability figure is given: "results can still vary by voice and phrase", and "if you need a
consistent result, generate more than once and select the best result". Every example puts double quotes around the
slashes (the syntax line reads `"/IPA_transcription/"`), which this project's sentences do not. SSML phoneme tags work
"only" with `eleven_flash_v2`, and the Eleven v3 section does not mention pronunciation or IPA.

**ElevenLabs (2026b).** Eleven v4. ElevenLabs documentation, page dated 2026-12-08.
https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4 (accessed 2026-12-09)
*Vendor documentation. Verified (checked twice).*
When the generated language matches the reference voice's language, "the original accent is preserved exactly as
before"; otherwise v4 aims for fluent speech in the target language. A `language_code` parameter sets the language
for a whole request, with no way to mark a single word; this project did not set it, so each sentence presumably
counted as English. "SSML is not supported", and "its behavior may shift over time as quality improves", so the
generation date (2026-12-02) belongs in the method section.

## 3. Evaluating pronunciation

**Wester, M., Valentini-Botinhao, C. and Henter, G. E. (2015).** Are we using enough listeners? No! An
empirically-supported critique of Interspeech 2014 TTS evaluations. *Proc. Interspeech 2015*, Dresden, pp. 3476-3480.
https://doi.org/10.21437/Interspeech.2015-689
*Peer reviewed. Verified (full text).*
A survey of TTS listening tests at Interspeech 2014: "around 40% of studies include only between one and ten
listeners". From a re-analysis of Blizzard Challenge data they recommend "at least 30 listeners" and about 150
judgements per mean score, and warn that expert listeners' "preferences may differ from those of the general
public". The honest framing for this project: a single expert listener's case study, not a population score.

**Kirkland, A., Mehta, S., Lameris, H., Henter, G. E., Székely, É. and Gustafson, J. (2023).** Stuck in the MOS pit:
A critical analysis of MOS test methodology in TTS evaluation. *Proc. 12th ISCA Speech Synthesis Workshop (SSW
2023)*, pp. 41-47. https://doi.org/10.21437/SSW.2023-7
*Peer reviewed. Verified (full text).*
"More than 75% of papers did not state which increments they used", and most left out the scale labels and the
instructions; in their own test, changing the instructions and the scale steps moved the scores. For the report:
state the exact labels, steps and question wording of the framburður and tónfall scales, since a 1 to 5
pronunciation score is not a standard MOS.

**McHugh, M. L. (2012).** Interrater reliability: the kappa statistic. *Biochemia Medica* 22(3), 276-282.
https://doi.org/10.11613/BM.2012.031
*Peer reviewed, open access. Verified.*
A readable guide to Cohen's kappa: the usual bands (0.21 to 0.40 "fair", 0.41 to 0.60 "moderate", and so on), her
view that they are too lenient ("any kappa below 0.60 indicates inadequate agreement"), and the advice to "calculate
both percent agreement and kappa". It also defines intra-rater reliability, which is what the repeated clips
measure. Cite with the original, **Cohen, J. (1960).** A coefficient of agreement for nominal scales. *Educational
and Psychological Measurement* 20(1), 37-46. https://doi.org/10.1177/001316446002000104 (Crossref record checked;
the paper itself not verified).

**Zhu, J., Samir, F., Chodroff, E. and Mortensen, D. R. (2025).** ZIPA: A family of efficient models for
multilingual phone recognition. *Proc. 63rd Annual Meeting of the ACL (Long Papers)*, Vienna, pp. 19568-19585.
https://doi.org/10.18653/v1/2025.acl-long.961
*Peer reviewed. Verified (full text, checked twice).*
It evaluates the exact checkpoint this project uses (facebook/wav2vec2-xlsr-53-espeak-cv-ft, called
W2V2P-xlsr-53-ft) on languages it never saw: phonetic feature error 0.58 on VoxAngeles (single words from 95
languages, the setting closest to ours), better than Allosaurus (1.35). The key caveat: "Phone recognition models
tend to smooth out the phonetic variation", and on non-native speech the same checkpoint matches the dictionary
pronunciation (error 3.69) better than what was actually said (4.09). So when the recogniser and Ólafur disagree, the
recogniser may be hearing what the word should sound like.

**Taguchi, C., Sakai, Y., Haghani, P. and Chiang, D. (2023).** Universal automatic phonetic transcription into the
International Phonetic Alphabet. *Proc. Interspeech 2023*, pp. 2548-2552.
https://doi.org/10.21437/Interspeech.2023-2584
*Peer reviewed. Verified (arXiv full text, 2308.03917).*
On four unseen languages, phone error rates are high for every system (Allosaurus 91.8%, Wav2Vec2Phoneme 65.8%), and
two trained human transcribers disagreed with each other at 53.3%. Because "PER ignores phonetic similarities among
phones", they prefer a feature-weighted error rate (PFER). This supports checking one feature per word rather than
scoring whole transcriptions.

## 4. Icelandic language technology

**Nikulásdóttir, A. B., Guðnason, J., Ingason, A. K., Loftsson, H., Rögnvaldsson, E., Sigurðsson, E. F. and
Steingrímsson, S. (2020).** Language Technology Programme for Icelandic 2019-2023. *Proc. LREC 2020*, Marseille,
pp. 3414-3422. https://aclanthology.org/2020.lrec-1.418/
*Peer reviewed. Verified (full text).*
Why Icelandic needed a national programme: "only about 350,000 people speak Icelandic as their native language",
so it "is therefore seldom on the list of supported languages in LT software". Speech synthesis was one of five core
projects, in a programme of around 14 million euros. The follow-up, Máltækniáætlun 2, runs to 2027 under
Almannarómur (government news item, 1 October 2024, in Icelandic:
https://www.stjornarradid.is/efst-a-baugi/frettir/stok-frett/2024/10/01/Almannaromur-efldur-og-Maltaekniaaetlun-2-hleypt-af-stad-/).

**Nikulásdóttir, A. B., Arnardóttir, Þ., Barkarson, S., Guðnason, J., Gunnarsson, Þ. D., Ingason, A. K., Jónsson,
H. P., Loftsson, H., Óladóttir, H., Rögnvaldsson, E., Sigurðsson, E. F., Sigurgeirsson, A. Þ., Snæbjarnarson, V.,
Steingrímsson, S. and Örnólfsson, G. T. (2022).** Help yourself from the buffet: National language technology
infrastructure initiative on CLARIN-IS. In Monachini, M. and Eskevich, M. (eds.), *Selected Papers from the CLARIN
Annual Conference 2021*, Linköping Electronic Conference Proceedings 189, pp. 109-125.
https://ecp.ep.liu.se/index.php/clarin/article/download/422/380/387
*Peer reviewed (selected conference papers). Verified (full text).*
The nearest thing to a paper on the pronunciation dictionary and ice-g2p together; no dedicated paper on either was
found. It describes the dictionary ("around 65,000 manually verified entries, covering the four main pronunciation
variants") and a g2p module "including language detection, syllabification and stress labelling", with one model
"trained on Icelandic transcriptions of English words". Cite it beside the repositories; its own reference to the
dictionary garbles an author's name, so don't copy that reference.

**Nikulásdóttir, A. B., Guðnason, J. and Rögnvaldsson, E. (2018).** An Icelandic pronunciation dictionary for TTS.
*2018 IEEE Spoken Language Technology Workshop (SLT)*, Athens, pp. 339-345.
https://doi.org/10.1109/SLT.2018.8639590
*Peer reviewed. Partly verified (abstract and metadata only; the full text could not be opened).*
The forerunner of the dictionary used here. The entries were cleaned and corrected "to create a consistent training
set for grapheme-to-phoneme conversion modeling", with "a clear benefit of using clean data for training". The
origin of the transcriptions that condition B is built on.

**Ármannsson, B. (2021).** *Grapheme-to-phoneme transcription of English words in Icelandic text.* Master's thesis
in language technology, Uppsala University. https://uu.diva-portal.org/smash/get/diva2:1571500/FULLTEXT01.pdf
*Thesis, not peer reviewed. Verified (full text). Also answers question 1.*
The mirror image of this project: English words inside Icelandic TTS, the basis of ice-g2p's English-word model. A
plain Icelandic g2p got 88.88% of 3,632 English words wrong, against about 45% for dedicated rule-based and LSTM
models. It quotes Campbell (2001) that mapping foreign words onto the native sounds, "an 'accent'", is "a natural and
acceptable feature of a multilingual TTS system", a counterpoint worth weighing when judging the English voice.

**Sigurgeirsson, A., Gunnarsson, Þ., Örnólfsson, G., Magnúsdóttir, E., Þórhallsdóttir, R., Jónsson, S. and
Guðnason, J. (2021).** Talrómur: A large Icelandic TTS corpus. *Proc. NoDaLiDa 2021*, pp. 440-444.
https://aclanthology.org/2021.nodalida-main.50/
*Peer reviewed (short paper). Verified (full text).*
The main Icelandic TTS corpus: "122,417 single utterance recordings equating to approximately 213 hours", 8
speakers, with a script chosen to cover Icelandic sound pairs. Its listening test rated the human recordings, not
synthetic voices. Talrómur 2 exists as a dataset only (40 speakers, http://hdl.handle.net/20.500.12537/167).

**Pratap, V., Tjandra, A., Shi, B., Tomasello, P., Babu, A., Kundu, S., Elkahky, A., Ni, Z., Vyas, A.,
Fazel-Zarandi, M., Baevski, A., Adi, Y., Zhang, X., Hsu, W.-N., Conneau, A. and Auli, M. (2024).** Scaling speech
technology to 1,000+ languages. *Journal of Machine Learning Research* 25(97), 1-52.
https://jmlr.org/papers/v25/23-1318.html
*Peer reviewed. Verified (full text).*
Meta's MMS does ASR and TTS for over 1,100 languages, including an Icelandic TTS voice
(https://huggingface.co/facebook/mms-tts-isl, licence CC BY-NC 4.0). Its TTS reads letters, not phonemes, because
pronunciation "lexicons are not available for most low resource languages". A free point of comparison: an
Icelandic voice that reads spelling directly.

**ElevenLabs (2026c).** Models. ElevenLabs documentation. https://elevenlabs.io/docs/models (accessed 2026-12-09)
*Vendor documentation. Verified (checked twice). Also answers question 2.*
Icelandic is listed as a supported language for the Eleven v4 family ("supports 90+ languages") and for Eleven v3
("70+ languages"), but not for Multilingual v2 or Flash v2.5. So the model in this experiment is meant to handle
Icelandic, even though the voice clone is English: condition A tests an English voice in a multilingual model, not a
purely English system, which matters when interpreting it. The page says nothing about IPA.

## 5. Icelandic phonetics for the discussion

**Árnason, K. (2011).** *The Phonology of Icelandic and Faroese.* Oxford University Press (The Phonology of the
World's Languages). https://doi.org/10.1093/acprof:oso/9780199229314.001.0001
*Book. Verified (contents and chapter abstracts; the full text is paywalled).*
The standard English-language reference for every feature tested: vowels and diphthongs (ch. 4, pp. 56-67),
consonants including voiceless sonorants (ch. 6, pp. 98-113), preaspiration (ch. 11, pp. 214-233) and stress
(ch. 13, pp. 270-284). "The ubiquity of voiceless sonorants is another special characteristic of the phonological
structure"; the stress chapter notes that some loanwords have moved stress off the first syllable. The anchor
citation in English, beside Eiríkur Rögnvaldsson (2013).

**Helgason, P. (2002).** *Preaspiration in the Nordic Languages: Synchronic and Diachronic Aspects.* PhD
dissertation, Stockholm University. https://www.diva-portal.org/smash/get/diva2:193411/FULLTEXT01.pdf
*Thesis. Verified (full text).*
The main study of preaspiration. In Pind's experiments, summarised here, Icelandic listeners heard a stop as
preaspirated from about 27 to 34 ms of [h], so a short breath is enough; yet preaspiration "is a fairly unobtrusive
phonetic feature that tends to escape detection", since it sounds like the vowel fading out. It also notes that
Tyneside (Newcastle) English preaspirates (p. 94). Useful for the discussion and for the autocheck's threshold.

**Bombien, L. (2006).** Voicing alternations in Icelandic sonorants: a photoglottographic and acoustic analysis.
*AIPUK* (working papers of the Institute of Phonetics, University of Kiel) 37, 63-82.
https://www.phonetik.uni-muenchen.de/forschung/publikationen/37_6_Bombien_akfra.pdf
*Working paper, not journal peer review. Verified (full text; volume and pages from citing sources).*
Measures hl, hr, hn and l, r, n before p, t, k in two speakers, exactly the project's devoicing items. The
"voiceless" sonorants are not simply voiceless: they are longer, often breathy and noisier ("more frication"), most
so for r, then l, least for n. Tells the rater and the autocheck what cues to listen for, and why n is the hardest
case.

**Hejná, M. and Kimper, W. (2018).** Pre-closure laryngeal properties as cues to the fortis-lenis plosive contrast
in British varieties of English. *Yearbook of the Poznan Linguistic Meeting* 4(1), 179-211.
https://doi.org/10.2478/yplm-2018-0008
*Peer reviewed. Verified (abstract).*
Preaspiration is not wholly foreign to English: some British accents use it, and "listeners of a range of accents of
British English use pre-aspiration as a cue" to tell p, t, k from b, d, g (latter against ladder). An English-trained
voice may therefore have heard preaspiration-like breath, but only as an optional cue, never as a required sound.
This may help explain partial success in condition A.

**Strange, W., Levy, E. S. and Law, F. F. II (2009).** Cross-language categorization of French and German vowels by
naïve American listeners. *Journal of the Acoustical Society of America* 126(3), 1461-1476.
https://doi.org/10.1121/1.3179666
*Peer reviewed. Verified (abstract).*
"Front, rounded vowels were assimilated primarily to back AE vowels, despite their acoustic similarity to front AE
vowels": American listeners file vowels like German ö and ü under English vowels like those in "book" and "boat".
The prediction here is that an English voice moves ö [œ] and u [ʏ] backward rather than unrounding them. It is also
the standard application of Best's Perceptual Assimilation Model.

**Bade, S. and Sigurjónsdóttir, E. H. (2024).** Employing intelligibility ratings of accentedness for
learner-centred pronunciation instruction in Icelandic as a second language. In Bédi, B. and Štvrtecká, L. (eds.),
*Novel Techniques and Approaches in Language Teaching (NoTALaT): Short Papers*, Reykjavík, pp. 7-15. University of
Iceland.
https://malvis.hi.is/sites/malvis.hi.is/files/2024-06/Novel%20Techniques%20and%20Approaches%20in%20Language%20Teaching.pdf
*Short conference paper, a pilot study. Verified (full text, checked twice).*
The closest match to this project's method: one trained native listener judged five learners of Icelandic (first
languages Danish, American English, Lithuanian, Polish and Tagalog). "The most common deviations were atypical vowel
quality, lack of preaspiration and voiced consonants in a devoicing environment", the very features tested here, and
/ɪ/ and /ʏ/ were confused with the lower /ɛ/ and /œ/. A human baseline to set the voice's errors against.

**Bade, S. (2025).** Voice-placing strategies and folk ideas of L2-accented Icelandic: Perceptions of familiarity,
cultural stereotypes, and phonological features. *Linguistik Online* 134(2), 83-104.
https://doi.org/10.13092/lo.134.12181
*Peer reviewed. Verified (full text).*
Thirty-two native Icelanders in focus groups heard six voices, one an American English speaker of Icelandic, and
named preaspiration and voiceless sonorants as what gives a foreigner away ("PP og LL og NN og svona einhver
blástur"); one noticed u said as a back [u]. Evidence that native ears are tuned to exactly the features checked
here, which supports using a native rater.

## Also checked

Verified unless marked, but less central. Cite if a point needs them.

- **Question 1.** Xue, L., Song, W., Xu, G., Xie, L. and Wu, Z. (2019). Building a mixed-lingual neural TTS system
  with only monolingual data. *Proc. Interspeech 2019*, pp. 2060-2064, https://doi.org/10.21437/Interspeech.2019-3191.
  Mandarin with English words; next to English words, "the tones of Mandarin words become inaccurate", a reminder to
  listen for damage around the Icelandic word, not only in it.
- Sitaram, S., Rallabandi, S. K., Rijhwani, S. and Black, A. W. (2016). Experiments with cross-lingual systems for
  synthesis of code-mixed text. *Proc. SSW 9*, pp. 76-81, https://doi.org/10.21437/SSW.2016-13. English voices read
  German words through a German front end mapped to English sounds; listeners preferred it only modestly.
- Casanova, E. et al. (2022). YourTTS. *ICML 2022*, PMLR 162:2709-2720,
  https://proceedings.mlr.press/v162/casanova22a.html; and Casanova, E. et al. (2024). XTTS. *Proc. Interspeech
  2024*, pp. 4978-4982, https://doi.org/10.21437/Interspeech.2024-2016. Spelling-input multilingual voice cloning;
  YourTTS reports mispronunciations because it uses no phonetic transcriptions. Neither covers Icelandic.
- Akti, S. and Waibel, A. (2026). KIT's submission to cross-lingual voice cloning in IWSLT 2026. *Proc. IWSLT
  2026*, pp. 78-83, https://doi.org/10.18653/v1/2026.iwslt-1.8. Speakers with strong accents keep them across
  languages.
- **Question 2.** Lux, F. and Vu, N. T. (2022). Language-agnostic meta-learning for low-resource text-to-speech with
  articulatory features. *Proc. ACL 2022*, pp. 6858-6868, https://doi.org/10.18653/v1/2022.acl-long.472. Agrees with
  Staib et al. that unseen sounds come out only approximately.
- Tånnander, C., Mehta, S., Beskow, J. and Edlund, J. (2024). Beyond graphemes and phonemes: continuous phonological
  features in neural text-to-speech synthesis. *Proc. Interspeech 2024*, pp. 2815-2819,
  https://doi.org/10.21437/Interspeech.2024-1565. Proposes feature input for foreign names; not tested on them.
- Perquin, A., Cooper, E. and Yamagishi, J. (2021). An investigation of the relation between grapheme embeddings and
  pronunciation for Tacotron-based systems. arXiv:2010.10694 (preprint). The counter-case: on a clean French dataset,
  letters and phonemes did equally well.
- Delalez, S. and Akue, L. (2023). Neural TTS in French: comparing graphemic and phonetic inputs. arXiv:2304.08209
  (preprint). Phoneme input gave "significantly better pronunciation accuracy".
- Koriyama, T. (2026). Benchmarking large language models for grapheme-to-phoneme conversion: a Japanese case study.
  arXiv:2606.22009 (preprint, says accepted to Interspeech 2026). Includes an ElevenLabs model reading raw Japanese.
- ElevenLabs. Using pronunciation dictionaries (how-to guide),
  https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/pronunciation-dictionaries (accessed
  2026-12-09). Dictionary phoneme rules work with eleven_v4, eleven_v4_turbo, eleven_flash_v2 and eleven_v3; IPA in
  languages other than English needs v4.
- ElevenLabs blog (2026). Pronunciation dictionary guide, https://elevenlabs.io/blog/pronunciation-dictionary-guide,
  and SSML explained, https://elevenlabs.io/blog/ssml-tags-explained (vendor blog posts). Both say Eleven v3 reads
  inline IPA too, which the official documentation does not say. Changelog 2026-09-28,
  https://elevenlabs.io/docs/changelog/2026/9/28: the launch of Eleven v4; no changelog entry mentions IPA.
- **Question 3.** Rosenberg, A. and Ramabhadran, B. (2017). Bias and statistical significance in evaluating speech
  synthesis with mean opinion scores. *Proc. Interspeech 2017*, pp. 3976-3980,
  https://doi.org/10.21437/Interspeech.2017-479 (abstract only). Raters differ by "over 2 MOS points" on average;
  recommends non-parametric tests. Supports the Wilcoxon test and the paired A against B design.
- Cooper, E. and Yamagishi, J. (2023). Investigating range-equalizing bias in mean opinion score ratings of
  synthesized speech. *Proc. Interspeech 2023*, pp. 1104-1108, https://doi.org/10.21437/Interspeech.2023-1076.
  "MOS is a relative rather than absolute measure": listeners use the whole scale whatever the range of quality.
- ITU-T (1996). Recommendation P.800, https://www.itu.int/rec/T-REC-P.800-199608-I/en. Where the 5-point MOS comes
  from; listeners should not be involved in the work assessed, and sessions should ideally last under 20 minutes.
  A telephony standard, so cite it for the origin of MOS only.
- Li, X. et al. (2020). Universal phone recognition with a multilingual allophone system (Allosaurus). *Proc. ICASSP
  2020*, pp. 8249-8253, https://doi.org/10.1109/ICASSP40776.2020.9054362. Phone error rates of 77 to 84% on two
  unseen languages, mostly swaps between similar vowels.
- Witt, S. M. and Young, S. J. (2000). Phone-level pronunciation scoring and assessment for interactive language
  learning. *Speech Communication* 30(2-3), 95-108, https://doi.org/10.1016/S0167-6393(99)00044-8. The classic
  "goodness of pronunciation" score; needs an acoustic model of the target language, so it does not fit here.
- Bharadwaj et al. (2026). PRiSM: Benchmarking phone realization in speech models. arXiv:2601.14046 (venue not
  verified). Also finds that model transcriptions "often normalize toward standard pronunciations".
- **Question 4.** Gorman, K., Ashby, L. F. E., Goyzueta, A., McCarthy, A. D., Wu, S. and You, D. (2020). The
  SIGMORPHON 2020 shared task on multilingual grapheme-to-phoneme conversion. *Proc. SIGMORPHON 2020*, pp. 40-50,
  https://aclanthology.org/2020.sigmorphon-1.2/. Icelandic word error rate 9.11 for the best systems, on a coarser
  Wiktionary transcription than iceprondict's; relevant if the G2P is built.
- Radford, A. et al. (2023). Robust speech recognition via large-scale weak supervision (Whisper). *ICML 2023*, PMLR
  202:28492-28518, https://proceedings.mlr.press/v202/radford23a.html. Only 16 hours of Icelandic training data;
  word error rate 38.2% on Icelandic FLEURS.
- Mollberg, D. E. et al. (2020). Samrómur: Crowd-sourcing data collection for Icelandic speech recognition. *Proc.
  LREC 2020*, pp. 3463-3467, https://aclanthology.org/2020.lrec-1.425/.
- **Question 5.** Flege, J. E. (1987). The production of "new" and "similar" phones in a foreign language. *Journal
  of Phonetics* 15, 47-65 (author's copy opened:
  https://bpb-us-e2.wpmucdn.com/websites.umass.edu/dist/c/2494/files/2015/08/Flege_new_similar_JP_1987.pdf). The
  study behind the Speech Learning Model: English learners mastered the new French /y/ but not the similar /u/.
- Jessen, M. and Pétursson, M. (1998). Voiceless nasal phonemes in Icelandic. *Journal of the International
  Phonetic Association* 28(1-2), 43-53, https://doi.org/10.1017/S002510030000623X (abstract only).
- Pind, J. (1996). Rate-dependent perception of aspiration and pre-aspiration in Icelandic. *Quarterly Journal of
  Experimental Psychology* 49A(3), 745-764, https://doi.org/10.1080/713755645 (abstract only). How Icelanders hear
  preaspiration depends on speaking rate.
- Thráinsson, H. (1978). On the phonology of Icelandic preaspiration. *Nordic Journal of Linguistics* 1(1), 3-54,
  https://doi.org/10.1017/S0332586500000196 (abstract only).
- Richter, C. L. et al. (2025). Assessed and annotated vowel lengths in spoken Icelandic sentences for L1 and L2
  speakers. *Proc. NoDaLiDa/Baltic-HLT 2025*, pp. 518-524, https://aclanthology.org/2025.nodalida-1.56/.
- Best, C. T. and Tyler, M. D. (2007). Nonnative and second-language speech perception: commonalities and
  complementarities. In *Language Learning & Language Teaching* 17, pp. 13-34, John Benjamins,
  https://doi.org/10.1075/lllt.17.07bes (abstract only). The second-language version of the Perceptual Assimilation
  Model.
- Flego, S. and Berkson, K. H. (2020). A phonetic illustration of the sound system of Icelandic. *IULC Working
  Papers* 20(1) (working paper). One speaker, plain descriptions with spectrograms.

## Suggested additions to sources.md

Not made here, since this session writes only this file.
- The phone recogniser's paper has a peer-reviewed version: Xu, Q., Baevski, A. and Auli, M. (2022). Simple and
  effective zero-shot cross-lingual phoneme recognition. *Proc. Interspeech 2022*, pp. 2113-2117,
  https://doi.org/10.21437/Interspeech.2022-60. Cite this rather than the arXiv preprint.
- The ElevenLabs best-practices entry can add that every official example puts the slashed IPA in double quotes, and
  that inline IPA is documented for v4 only (vendor blog posts claim v3 too).
- The dictionary's CLARIN-IS handle for release 22.01 is http://hdl.handle.net/20.500.12537/181, as cited in
  Nikulásdóttir et al. (2022) (not opened).

## Points the sources raise for the report

Notes for Ólafur, not text for the essay.
- **IPA syntax.** ElevenLabs' examples write `"/ˌsænfrənˈsɪskoʊ/"` with double quotes; this project's B sentences
  write `Say /ˈtrœiːɣʏr/ again.` without them. Worth one sentence in the method section; whether the quotes change
  anything was not tested.
- **Condition A is not a purely English system.** Eleven v4 lists Icelandic as a supported language, and no
  `language_code` was sent, so each sentence was presumably treated as English, which by the v4 page keeps the
  English voice's accent. What A measures is how a multilingual model reads an Icelandic word inside English.
- **One take.** ElevenLabs itself advises generating more than once and choosing the best. One take per sentence
  measures a typical result, not the best case. That is a defensible choice, but say it is one.
- **One rater.** Wester et al. and ITU-T P.800 both point the same way: present the ratings as one expert listener's
  judgments, lean on the paired A against B differences, and name the fact that the rater designed the experiment.
- **When the machine and Ólafur disagree,** Zhu et al. show that this recogniser leans toward the dictionary
  pronunciation, and Taguchi et al. that even trained humans disagree at the phone level. The recogniser is a second
  opinion, not a referee.
- **Aðblástur in A (3 of 6) but not B (0 of 6)** in the autocheck: Hejná and Kimper show that English voices can
  carry optional preaspiration-like breath, and Helgason reports that about 30 ms of [h] is enough for Icelandic
  ears. Both are worth having to hand when the ratings come in.
- **Expected vowel errors:** Strange et al. and Badino et al. predict that ö and u move toward English back vowels;
  Bade and Sigurjónsdóttir found the same vowel, preaspiration and devoicing errors in human learners.

## Looked for and not found
- Any study of Icelandic (or other Nordic) words in English TTS, any independent test of eleven_v4 or of its inline
  IPA, and any reliability figure from ElevenLabs. An "80 to 90%" figure for v3 IPA appears only in a search snippet
  of an older ElevenLabs page, not on the current one.
- A published phone error rate for any universal phone recogniser on Icelandic.
- A study of one listener's test-retest consistency in TTS listening tests.
- An experiment on English speakers producing or perceiving Icelandic preaspiration, voiceless sonorants or ö, u and
  au directly. The closest are the two Bade papers and the French and German vowel studies.
- A dedicated paper on iceprondict 22.01 or ice-g2p, a Talrómur 2 paper, or a published listening test of synthetic
  Icelandic voices.

## Five to cite first
1. **Zhu et al. (2025), ZIPA.** The only paper that tests this project's exact phone recogniser on unseen languages,
   and it shows the recogniser leans toward dictionary pronunciations. That shapes how the autocheck and its
   agreement with the ratings are read.
2. **ElevenLabs (2026a), Best practices.** The only documentation of inline IPA, the basis for condition B. It gives
   no reliability figure and uses a slightly different syntax (double quotes), so the method section needs it.
3. **Taylor and Richmond (2019).** Peer-reviewed precedent for the whole design: spelling-reading TTS mispronounces
   foreign words, explicit pronunciation is often needed, and they used a "say ___ again" carrier sentence with a
   single expert listener.
4. **Wester et al. (2015).** The standard citation on how many listeners a TTS test needs; it lets the report state
   the one-rater limitation plainly and with a source.
5. **Bade and Sigurjónsdóttir (2024).** A native listener at the University of Iceland found the same three error
   types (vowel quality, missing preaspiration, voiced sonorants) in human learners of Icelandic, which gives the
   voice's errors a human comparison.
