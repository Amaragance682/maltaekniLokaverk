# Automatic feature checks

A multilingual phone recogniser (wav2vec2 XLSR-53, espeak IPA; `scripts/phones.py`) transcribes every clip, and one rule per feature decides whether the word's Icelandic feature is there (`scripts/autocheck.py`). A = the word as spelled, B = the word as IPA in slashes, Q = the same IPA in double quotes as well (ElevenLabs' documented form; machine-checked only, not rated).

## Per feature

| Feature | Rule | Words | A: present | B: present | Q: present |
|---|---|---|---|---|---|
| preaspiration | h, x or ç directly before a stop (p t k, or b d g, as the model labels unaspirated stops) | 6 | 3 of 6 | 0 of 6 | 0 of 6 |
| vowel_ö | a rounded front vowel (ø, œ) | 3 | 1 of 3 | 1 of 3 | 0 of 3 |
| vowel_u | a rounded front or central vowel (ø, œ, y, ɵ) | 3 | 0 of 3 | 2 of 3 | 2 of 3 |
| vowel_au | ø or œ directly followed by i, ɪ, y or j | 4 | 0 of 4 | 0 of 4 | 0 of 4 |
| sonorant_devoicing | a voiceless l (ɬ); voiceless r cannot be heard by this model | 4 | 0 of 3 | 0 of 3 | 0 of 3 |
| stop_insertion | t or d directly before l, ɬ or n | 8 | 1 of 8 | 1 of 8 | 4 of 8 |
| voiceless_initial | not checkable (no voiceless r or n in the model) | 2 | not checkable | not checkable | not checkable |
| diphthong_ng | au or aʊ (or a then u or ʊ) | 2 | 0 of 2 | 1 of 2 | 2 of 2 |
| palatal_stop | c or ɟ, or k or g directly followed by j | 2 | 1 of 2 | 0 of 2 | 0 of 2 |
| fricative | saga: ɣ; Þórður: ð; Ólafur: v | 3 | 1 of 3 | 2 of 3 | 2 of 3 |
| hv | k directly followed by v | 1 | 0 of 1 | 0 of 1 | 0 of 1 |
| exception | k directly followed by v | 1 | 0 of 1 | 0 of 1 | 0 of 1 |
| npc_name | not checked | 1 | not checkable | not checkable | not checkable |
| **All checkable** | | | **7 of 36** | **7 of 36** | **10 of 36** |

## Per word

| Word | Feature | A heard | A | B heard | B | Q heard | Q |
|---|---|---|---|---|---|---|---|
| draugur | vowel_au | d r aʊ ɡ ʊ r | n | t r oː ɡ uː | n | t r oː ɡ y | n |
| auga | vowel_au | ɔ ɡ a | n | oː ɡ a | n | oː j a | n |
| Laugavegur | vowel_au | l aʊ ɡ ɑː v eː ɡ ʊ ʃ | n | l uː iː ɡ a v ɛ ɡ ʊ r | n | l uː ɡ a v ɛ ɡ ʊ r a | n |
| völlur | vowel_ö | f ʌ ʃ l ə r | n | v ɚ t l uː | n | v ʌ t l uː | n |
| hundur | vowel_u | h ʌ n d ə r | n | h ø n t ø r | y | h y n t ø ð | y |
| jökull | vowel_ö | j ø k ʊ ɬ | y | j ø k ə r | y | j oː ɡ i t ə | n |
| epli | preaspiration | ɛ p l iː | n | ɛ p l i | n | ɛ p l i | n |
| teppi | preaspiration | d ɛ b ɨ | n | t eː p iː | n | t ɛ p iː | n |
| Hekla | preaspiration | h ɛ k l a | n | h ɛ k l a | n | h ɛ k l a | n |
| ekki | preaspiration | eː x ɡ iː | y | ɛ x ɨ | n | ɛ k iː | n |
| hestur | vowel_u | h ʌ s t ə r | n | s ɛ h ɛ s t ɚ | n | h ɛ s t ɚ | n |
| sæll | stop_insertion | s aɪ ɬ | n | s aɪ t | n | s aɪ d ɬ | y |
| velta | sonorant_devoicing | v ɛ l t a | n | v ɛ l d a | n | v ɛ l t a a | n |
| hjarta | sonorant_devoicing | ç a r t a | – | tʃ a r t a | – | k a r t a | – |
| hrafn | voiceless_initial | h r a f ə n | – | r a p ə n a | – | r a p ə n | – |
| fjall | stop_insertion | f iː a l | n | f iː a t ə | n | f a t ə | n |
| snjór | stop_insertion | s n j uː r | n | s n uː r | n | s t n uː r | y |
| Ólafur | fricative | oː l ʌ f ø r | n | oː l ʌ v iː r | y | oː l ɔ v ø r | y |
| Þórður | fricative | θ oː r ð ø r | y | θ ø ð ə | y | θ uː ð oː | y |
| Guð | exception | ɡ ø θ | n | k uː ð | n | s ɛ ɡ uː ð | n |
| Langjökull | diphthong_ng | l ʌ ŋ j ø k ʌ ɬ | n | l aʊ x ə k y t l | y | l aʊ n x uː k ə ɬ | y |
| Eyjafjallajökull | stop_insertion | əɪ a f j a d l aɪ ø ɡ ʊ ɬ | y | a j a f j a t l a j ø k ə | y | eː j a f j a t l a j ø k ə l t | y |
| draumur | vowel_au | d r aʊ m ø r | n | t r oː m uː | n | t r ɔ m y | n |
| jörð | vowel_ö | j ʌ r θ | n | j oː θ | n | j uː r θ | n |
| björn | stop_insertion | b j ɔ n | n | p j oː d ə n | n | p j uː t ə n | n |
| vatn | preaspiration | v a x t ə n | y | v a h ə n | n | v a x n | n |
| nótt | preaspiration | s əɪ n uː x t | y | n oː t | n | n oʊ t | n |
| fólk | sonorant_devoicing | f oː x | n | f oː k | n | f oː k | n |
| hjálp | sonorant_devoicing | s əɪ ç ɑː l p | n | tʃ aʊ p | n | tʃ aʊ p | n |
| banki | diphthong_ng | b a ŋ k i | n | b ɑː n a k i | n | b aʊ n t iː | y |
| Ísland | stop_insertion | iː s l a n d | n | iː s l a n t | n | iː s l a n t | n |
| steinn | stop_insertion | s t eɪ n | n | ʃ d aɪ n θ | n | ʃ t aɪ d ə n | n |
| saga | fricative | s ɑː ɡ a | n | s ɑː ɡ ʌ | n | s a r a | n |
| hvalur | hv | x v ɑː l ø r | n | k ɑː l uː r | n | k ɑː l ø r | n |
| Þingvellir | stop_insertion | θ ø ŋ v ɛ l ɨ r | n | θ ɪ ŋ k v ɛ l ə | n | θ ɪ ŋ k v ɛ t l ɚ ɐ ɡ ɛ n n | y |
| hnífur | voiceless_initial | ç n iː v ø r | – | n iː v ɚ | – | n iː v ɚ | – |
| Geysir | palatal_stop | s ɡ əɪ s ø r | n | s s eɪ s ə | n | k eɪ s ə | n |
| Reykjavík | palatal_stop | r eː ç ɡ j ɔ v ø k | y | r iː a k ʌ v ɨ k | n | r r eː k ʌ v ɨ k | n |
| Óli | npc_name | oː l i | – | oː l iː | – | uː l i | – |
| gull | vowel_u | ɡ ɔ | n | k ø r ç a ð | y | k ø t ə | y |

## Agreement with Ólafur

On the 72 clips both judged: agreement 33 of 72 (46%), Cohen's kappa 0.16.

| | Ólafur y | Ólafur n |
|---|---|---|
| Machine y | 14 | 0 |
| Machine n | 39 | 19 |
