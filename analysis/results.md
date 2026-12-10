# Results: Icelandic words in an English TTS voice

Written by `scripts/analyze.py` on 2026-12-10 04:47.

## How to read this

An English-speaking ElevenLabs voice says each Icelandic word in the frame "Say ___ again." twice: **A** gives it the word as spelled (`Say fjall again.`), **B** gives it the checked IPA in slashes (`Say /ˈfjatl̥/ again.`). One native listener rated every clip blind (the condition never shown), on four questions:

- **Framburður**, 1 to 5: 1 sounds like an English word, 5 like native Icelandic.
- **Feature check**, yes or no: the word's own question about the sound it tests.
- **Áhersla**, yes or no: is the main stress on the first syllable, as always in Icelandic?
- **Tónfall**, 1 to 5: 1 the sentence breaks around the word, 5 it flows naturally.

Higher is better on every question. "B minus A" above zero means the IPA helped.

## Overview

| Round | Clips rated | Clips planned | Of them repeats | Words with both conditions |
|:---|---:|---:|---:|---:|
| core | 44 | 44 | 4 | 20 |
| extra | 40 | 40 | 0 | 20 |

Total rating time 39 min 19 s for 84 clips, 28.1 s per clip on average; 69 clips were played more than once. Source: `ratings/ratings.csv`.

## A against B, per dimension

Over the 40 words rated in both conditions (each word heard once as spelling, once as IPA).

| Dimension | A (spelling) | B (IPA) | B minus A | Test | p |
|:---|:---|:---|:---|:---|:---|
| Framburður, mean (median), 1 to 5 | 3.88 (4) | 2.75 (2.5) | -1.12 | Wilcoxon signed-rank, n = 30 | < 0.001 |
| Tónfall, mean (median), 1 to 5 | 4.08 (4) | 3.05 (3) | -1.03 | Wilcoxon signed-rank, n = 28 | < 0.001 |
| Áhersla, yes | 36/40 (90%) | 31/40 (78%) | -12 points | Exact McNemar, 3 vs 8 discordant | 0.227 |
| Feature check, yes | 28/40 (70%) | 30/40 (75%) | +5 points | Exact McNemar, 9 vs 7 discordant | 0.804 |
| Áhersla, words of 2+ syllables only | 25/27 (93%) | 24/27 (89%) | -4 points | Exact McNemar, 2 vs 3 discordant | 1.000 |

- **Framburður:** B was rated higher than A for 4 of 40 words, lower for 26, the same for 10. Exact Wilcoxon signed-rank test on the 30 words that differ (zero differences dropped, tied differences given average ranks): W+ = 49, W- = 416, two-sided p < 0.001.
- **Tónfall:** B was rated higher than A for 5 of 40 words, lower for 23, the same for 12. Exact Wilcoxon signed-rank test on the 28 words that differ (zero differences dropped, tied differences given average ranks): W+ = 43, W- = 363, two-sided p < 0.001.
- **Áhersla:** yes in B only for 3 words, yes in A only for 8, the same answer for 29. Exact McNemar test (a sign test on the 11 words where the answers differ): two-sided p = 0.227.
- **Feature check:** yes in B only for 9 words, yes in A only for 7, the same answer for 24. Exact McNemar test (a sign test on the 16 words where the answers differ): two-sided p = 0.804.
- **Áhersla in one-syllable words:** 13 of the 40 words have one syllable (e.g. nótt, fólk), where first-syllable stress is close to automatic. The row "words of 2+ syllables only" leaves them out.

**How much to trust these p-values.** There are 40 pairs, rated once each by one listener who also designed the experiment, so the tests have little power: a real but modest difference can easily come out with p above 0.05, and a small p says the difference is unlikely to be chance for this listener and these clips, not for listeners in general. Four main tests are run on the same clips (the 2+ syllables row is a supplementary fifth); with a Bonferroni correction the threshold for each of the four is 0.05 / 4 = 0.0125. The tests are exact (every sign assignment counted), so no normal approximation is involved.

### By round

The core round tests what the teacher named (au, ö, u, aðblástur, devoicing before p, t, k); the extra round the other features.

| Round | Words in both | Framburður A | Framburður B | Check yes, A | Check yes, B | Framburður p (Wilcoxon) |
|:---|---:|---:|---:|---:|---:|---:|
| core | 20 | 3.50 | 2.80 | 15/20 (75%) | 18/20 (90%) | 0.070 |
| extra | 20 | 4.25 | 2.70 | 13/20 (65%) | 12/20 (60%) | < 0.001 |

## Per feature: does the word's own check pass?

Each word has one yes/no question for the feature it tests (in data/words.csv), e.g. "an h before the p?" for epli. This counts the yes answers per feature, in A and in B, over every rated clip.

| Feature | n words | Words | Check yes, A | Check yes, B | Framburður A | Framburður B |
|:---|---:|:---|---:|---:|---:|---:|
| au [œi] | 4 | draugur, auga, Laugavegur, draumur | 2/4 (50%) | 3/4 (75%) | 2.75 | 2.50 |
| ö [œ] | 3 | völlur, jökull, jörð | 2/3 (67%) | 3/3 (100%) | 4.33 | 3.00 |
| u [ʏ] | 3 | hundur, hestur, gull | 3/3 (100%) | 2/3 (67%) | 3.67 | 3.33 |
| Preaspiration (aðblástur) | 6 | epli, teppi, Hekla, ekki, vatn, nótt | 5/6 (83%) | 6/6 (100%) | 3.50 | 3.00 |
| Devoicing before p, t, k (afröddun) | 4 | velta, hjarta, fólk, hjálp | 3/4 (75%) | 4/4 (100%) | 3.50 | 2.25 |
| Stop insertion (tl, tn, stl, stn) | 8 | sæll, fjall, snjór, Eyjafjallajökull, björn, Ísland, steinn, Þingvellir | 3/8 (38%) | 5/8 (62%) | 4.38 | 3.12 |
| Voiceless hr, hn | 2 | hrafn, hnífur | 1/2 (50%) | 1/2 (50%) | 4.00 | 2.50 |
| Diphthong before ng, nk | 2 | Langjökull, banki | 2/2 (100%) | 2/2 (100%) | 4.00 | 1.50 |
| Palatal stop [c] | 2 | Geysir, Reykjavík | 2/2 (100%) | 0/2 (0%) | 4.00 | 1.00 |
| Fricatives (ð, f as v, soft g) | 3 | Ólafur, Þórður, saga | 3/3 (100%) | 2/3 (67%) | 4.67 | 2.67 |
| hv as [kv] | 1 | hvalur | 0/1 (0%) | 1/1 (100%) | 4.00 | 3.00 |
| Exception (Guð) | 1 | Guð | 1/1 (100%) | 1/1 (100%) | 4.00 | 4.00 |
| NPC name (Óli) | 1 | Óli | 1/1 (100%) | 0/1 (0%) | 4.00 | 4.00 |
| **All** | 40 |  | 28/40 (70%) | 30/40 (75%) | 3.88 | 2.75 |

With 1 to 8 words per feature these are counts to describe, not to test: one word more or less moves a share by 12 to 100 points.

## Per word

Framb. = framburður (1 to 5), check = the word's own check, stress = main stress on the first syllable, tónf. = tónfall (1 to 5). A dash: not rated yet.

| Word | Feature | A framb. | A check | A stress | A tónf. | B framb. | B check | B stress | B tónf. | Framb. B minus A |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| auga | au [œi] | 2 | n | n | 3 | 4 | y | y | 4 | +2 |
| draugur | au [œi] | 3 | y | y | 4 | 2 | y | y | 2 | -1 |
| draumur | au [œi] | 3 | y | y | 4 | 1 | n | y | 3 | -2 |
| Laugavegur | au [œi] | 3 | n | y | 4 | 3 | y | y | 2 | 0 |
| jökull | ö [œ] | 5 | y | y | 5 | 4 | y | y | 3 | -1 |
| jörð | ö [œ] | 5 | y | y | 5 | 3 | y | n | 2 | -2 |
| völlur | ö [œ] | 3 | n | n | 2 | 2 | y | y | 2 | -1 |
| gull | u [ʏ] | 1 | y | n | 2 | 2 | y | n | 2 | +1 |
| hestur | u [ʏ] | 5 | y | y | 5 | 4 | n | y | 4 | -1 |
| hundur | u [ʏ] | 5 | y | y | 5 | 4 | y | y | 5 | -1 |
| ekki | Preaspiration (aðblástur) | 2 | y | y | 2 | 2 | y | y | 2 | 0 |
| epli | Preaspiration (aðblástur) | 4 | y | y | 4 | 4 | y | y | 4 | 0 |
| Hekla | Preaspiration (aðblástur) | 5 | y | y | 4 | 4 | y | y | 5 | -1 |
| nótt | Preaspiration (aðblástur) | 2 | y | y | 2 | 4 | y | y | 4 | +2 |
| teppi | Preaspiration (aðblástur) | 3 | n | y | 3 | 2 | y | y | 2 | -1 |
| vatn | Preaspiration (aðblástur) | 5 | y | y | 4 | 2 | y | y | 4 | -3 |
| fólk | Devoicing before p, t, k (afröddun) | 1 | n | n | 1 | 2 | y | y | 2 | +1 |
| hjarta | Devoicing before p, t, k (afröddun) | 5 | y | y | 4 | 2 | y | n | 2 | -3 |
| hjálp | Devoicing before p, t, k (afröddun) | 4 | y | y | 5 | 1 | y | y | 2 | -3 |
| velta | Devoicing before p, t, k (afröddun) | 4 | y | y | 5 | 4 | y | y | 3 | 0 |
| björn | Stop insertion (tl, tn, stl, stn) | 4 | n | y | 4 | 2 | n | n | 2 | -2 |
| Eyjafjallajökull | Stop insertion (tl, tn, stl, stn) | 5 | y | y | 5 | 3 | y | y | 3 | -2 |
| fjall | Stop insertion (tl, tn, stl, stn) | 4 | n | y | 4 | 4 | y | y | 4 | 0 |
| snjór | Stop insertion (tl, tn, stl, stn) | 4 | n | y | 4 | 2 | n | y | 4 | -2 |
| steinn | Stop insertion (tl, tn, stl, stn) | 5 | n | y | 5 | 1 | n | n | 2 | -4 |
| sæll | Stop insertion (tl, tn, stl, stn) | 4 | n | y | 4 | 4 | y | n | 3 | 0 |
| Ísland | Stop insertion (tl, tn, stl, stn) | 5 | y | y | 5 | 5 | y | y | 5 | 0 |
| Þingvellir | Stop insertion (tl, tn, stl, stn) | 4 | y | y | 4 | 4 | y | y | 4 | 0 |
| hnífur | Voiceless hr, hn | 5 | n | y | 5 | 3 | y | y | 4 | -2 |
| hrafn | Voiceless hr, hn | 3 | y | y | 3 | 2 | n | n | 2 | -1 |
| banki | Diphthong before ng, nk | 4 | y | y | 5 | 1 | y | n | 2 | -3 |
| Langjökull | Diphthong before ng, nk | 4 | y | y | 5 | 2 | y | y | 1 | -2 |
| Geysir | Palatal stop [c] | 5 | y | y | 5 | 1 | n | n | 1 | -4 |
| Reykjavík | Palatal stop [c] | 3 | y | y | 4 | 1 | n | y | 1 | -2 |
| saga | Fricatives (ð, f as v, soft g) | 5 | y | y | 5 | 4 | n | y | 5 | -1 |
| Ólafur | Fricatives (ð, f as v, soft g) | 4 | y | y | 4 | 2 | y | y | 2 | -2 |
| Þórður | Fricatives (ð, f as v, soft g) | 5 | y | y | 5 | 2 | y | y | 4 | -3 |
| hvalur | hv as [kv] | 4 | n | y | 4 | 3 | y | y | 5 | -1 |
| Guð | Exception (Guð) | 4 | y | y | 5 | 4 | y | y | 5 | 0 |
| Óli | NPC name (Óli) | 4 | y | y | 5 | 4 | n | y | 4 | 0 |

## Words English already knows

Does it matter whether English already has the word (a place name like Reykjavík, or a homograph like gull)? Mean framburður over every rated clip.

| Group | n words | Words | Framburður A | Framburður B | B minus A |
|:---|---:|:---|---:|---:|---:|
| Known in English (names, places) | 6 | Laugavegur, Hekla, Eyjafjallajökull, Þingvellir, Geysir, Reykjavík | 4.17 | 2.67 | -1.50 |
| Also an English word | 2 | saga, gull | 3.00 | 3.00 | +0.00 |
| Neither | 32 | the other 32 | 3.88 | 2.75 | -1.12 |

The first two groups are small, so read this as a hint at most.

## Self-consistency on the repeats

4 clips were played a second time, later in the order, without saying so. Same answer both times:

| Question | Exact agreement | Within one point | Mean absolute difference |
|:---|---:|---:|---:|
| Framburður | 1 of 4 | 4 of 4 | 0.75 |
| Feature check | 3 of 4 | - | - |
| Áhersla | 3 of 4 | - | - |
| Tónfall | 1 of 4 | 4 of 4 | 0.75 |

Each repeat beside its original (framburður, check, stress, tónfall):

| Word | Condition | First time | Second time |
|:---|:---|:---|:---|
| gull | A | 1, y, n, 2 | 2, n, y, 2 |
| velta | B | 4, y, y, 3 | 3, y, y, 4 |
| vatn | A | 5, y, y, 4 | 5, y, y, 5 |
| hjarta | B | 2, y, n, 2 | 3, y, n, 3 |

With so few repeats this only shows whether the scale was used steadily; on a yes/no question, agreeing by chance is likely.
