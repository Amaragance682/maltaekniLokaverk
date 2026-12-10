# The sounds this project tests

A plain-language guide to each feature: what it is, an example, what an English voice probably does instead, and
where to read more ("slides" = `sources/glærur.pdf`, "Eiríkur" = `sources/hh_2013.pdf`). Transcriptions follow the
pronunciation dictionary, which writes au as [œy] (the slides write [œi]) and does not mark long consonants (the
slides write pabbi [pʰapːɪ], the dictionary [pʰapɪ]). The few examples here with a long consonant follow the slides.

**Symbols that look odd**
- `ː` after a sound: it is long. `ˈ` before a syllable: main stress. `ˌ`: secondary stress.
- A small ring under a letter (`r̥`, `l̥`, `n̥`): voiceless. The vocal cords do not vibrate, so it comes out breathy,
  like a whispered r or l.
- `ʰ` after a stop: aspirated, a puff of air after it (English "pin").

## 1. Vowels English does not have (slides 2.2)
- **ö [œ]:** lips rounded as for "o" while the tongue says "e", as in German *Köln*. An English voice says "o" (go) or
  "uh". jökull [jœːkʏtl̥], völlur [vœtlʏr].
- **u [ʏ]:** the vowel of "bit" with rounded lips. An English voice reads "u" as in "hut" or "hoot". hundur [hʏntʏr].
- **au [œy]:** starts on ö and glides toward a rounded i. An English voice reads "ow" (cow) or "aw". draugur, auga.
- Weak test cases, since English has something close: á [au] (cow), ó [ou] (go), æ [ai] (eye), ei/ey [ei] (day).

## 2. Aðblástur, preaspiration (slides 2.5; Eiríkur 7.3.3, 9.1.3)
An [h] before a stop in the middle or at the end of a word: epli [ɛhplɪ], roughly "eh-h-plih". It comes with pp, tt,
kk, and with p, t, k before l or n (Hekla [hɛhkla]). Not with bb, dd, gg (pabbi [pʰapːɪ]) and not with fl, fn, gl, gn.
English has nothing like it, so an English voice says a plain p. In a spectrogram it shows as a stretch of noise
with no voicing between the vowel and the silence of the stop.

Not the same as **fráblástur** (aspiration, slides 2.3.4): the puff of air *after* p, t, k at the start of a word.

## 3. No voiced stops (slides 2.3.4)
Icelandic has no [b d g]. Written p, t, k at the start of a word are aspirated [pʰ tʰ kʰ] (English "pin"). Written
b, d, g are unaspirated [p t k] (English "spin"), still voiceless. An English voice will voice them: Guð comes out
with an English g, draugur with an English d. In the middle of a word, single p, t, k are unaspirated in standard
pronunciation (api [aːpɪ]); the north aspirates them (harðmæli, out of scope).

## 4. Afröddun, devoicing (slides 2.3.6, 2.3.7; Eiríkur 9.1.1)
Voiceless l, r, n, m in three places:
- **Before p, t, k:** velta [vɛl̥ta], hjarta [çar̥ta].
- **hr, hl, hn at the start of a word:** hrafn [r̥apn̥].
- **At the end of a word,** strongest at the end of an utterance: hestur [hɛstʏr̥], sæll [saitl̥]. Marking this is
  optional in transcription (slides 2.3.6), and the dictionary leaves it out except after t (fjall [fjatl̥]).

An English voice keeps l, r and n voiced, so fjall ends in a plain, voiced l.

## 5. Lokhljóðsinnskot, stop insertion (slides 2.6)
A [t] that is not written:
- **ll → [tl]:** fjall [fjatl̥], jökull [jœːkʏtl̥]. Not in pet names and loanwords (Palli [pʰalːɪ]).
- **sl, sn → [stl], [stn]:** snjór [stnjouːr]. No exceptions.
- **rl, rn → [rtl], [rtn]:** varla [vartla], barna [partna].
- **nn → [tn]** after long vowels and diphthongs: steinn [steitn̥]. Not in the definite article.

An English voice says "fyall" and "snyor".

## 6. Fricatives (slides 2.3.5)
- **hj → [ç]**, the sound in German *ich*: hjarta [çar̥ta]. An English voice says "h-yarta".
- **g between vowels → [ɣ]**, a soft, throaty "gh": draugur [trœyːɣʏr]. An English voice says a hard g.
- **ð [ð]** as in "this", **þ [θ]** as in "thin": Þórður [θourðʏr]. An English voice may read ð as d.
- **f between vowels → [v]:** Ólafur [ouːlavʏr]. **f before l or n → [p]:** hrafn [r̥apn̥].
- **j is [j]**, the English "y" sound. An English voice may read it as in "jam".

## 7. Before ng, nk and j (slides 2.7; Eiríkur 9.2, 9.7)
- **Diphthongs before ng, nk:** a → [au], e → [ei], ö → [œy]: langur [lauŋkʏr], lengi [leiɲcɪ].
- **Palatal stops:** k and g before front vowels or j move forward to [c] (like "ky"): ekki [ɛhcɪ], gjöf [cœːv].
  In Langjökull the g and the j merge into one sound: [lauɲcœkʏtl̥].

## 8. Vowel length (slides 2.4)
A stressed vowel is long before one consonant or none, short before two or more: Hekla [hɛhkla] short,
jökull [jœːkʏtl̥] long. Exceptions: long before p, t, k, s followed by v, j, r (Esja [ɛːsja]). Probably a minor issue
for the TTS.

## 9. Áhersla, stress (slides 2.9)
Always on the first syllable. Compounds get secondary stress on later parts: Eyjafjallajökull
[ˈeiːjaˌfjatlaˌjœːkʏtl̥]. An English voice guesses stress from English patterns and may say "Lau-ga-VE-gur".

## 10. Tónfall, intonation (slides 3.1)
The melody of the whole sentence. The question is whether the Icelandic word breaks the English melody: a pause or
hesitation, an odd jump in pitch, the word set apart as if in quotes, or a question losing its rise.
