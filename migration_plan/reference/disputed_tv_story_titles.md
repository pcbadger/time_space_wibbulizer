# Disputed TV story titles — finite exception policy

**Status:** research notes, not approved catalogue changes. **Source:** user-supplied saved HTML, *Disputed story titles | Tardis | Fandom* (MediaWiki revision 3758421), plus user's corrections dated 2026-12-18. This is a fan-maintained secondary source; preserve its claims as evidence, not as universal canonical authority. **Branch:** `chore/graph-lord-migration-plan`; source data branch `chas/doctor-timeline-editor`.

## Human summary

Most disputed television serial titles concern the First Doctor because earlier stories had episode titles on screen but no overall serial title. After that era, handle a small, explicitly enumerated set of exceptions rather than general-purpose fuzzy rewriting. A single broadcast umbrella can contain multiple narrative units (*The Trial of a Time Lord*), while a narrative can have no on-screen title (1996 movie, 2005 Children in Need mini-episode).

## AI matching model

Store **claims**, not one undifferentiated alias list:

```text
title_claim = {raw_text, scope: [serial|episode|chapter|season_arc|film|mini_episode|novelisation|edition],
  title_kind: [onscreen|script|working|broadcast|home_video|reference|fan|novelisation|production|other],
  evidence_source, evidence_status, notes}
relationship = {from_work, to_work, kind: [contains|framed_by|prologue_to|adaptation_of|edition_of|alias_of]}
```

Never infer story counts solely from on-screen title counts, number of writers, volumes, DVD cases or title equality. Keep all raw titles and full timeline beats. Explicit exception mappings outrank generic novelisation-prefix stripping.

## Exception cases

### First Doctor serial titles

- **An Unearthly Child**: episodes *An Unearthly Child*, *The Cave of Skulls*, *The Forest of Fear*, *The Firemaker*. Retroactive serial title *An Unearthly Child*; production title *100,000 BC*; working title *The Tribe of Gum*. The user's earlier `1,00,000 BC` spelling remains an unverified transcription variant, not a silently corrected canonical title.
- **The Daleks**: seven individual episode titles; alternative serial labels *The Mutants*, *The Dead Planet*, and historical production labels *The Survivors* and *Beyond the Sun*. `The Mutants` collides with a distinct Third Doctor serial; `The Dead Planet` is also the first episode's title. Separate from the novelisation's changing book titles.
- **The Edge of Destruction**: also *Inside the Spaceship*; *Beyond the Sun* is an erroneous attribution in some references, **not** a valid alias for this serial.
- **Mission to the Unknown**: on-screen episode title; production/reference title *Dalek Cutaway*. A standalone televised episode functioning as prologue to *The Daleks' Master Plan*. The novelisation volume *Mission to the Unknown* covers part of the latter: **title collision is not identity**.
- **The Massacre**: also *The Massacre of St Bartholomew's Eve*; overseas-document variant *The Massacre of St Bartholomew*. Its four individual episode titles are not full-serial identities.
- These examples are **not** a complete First Doctor serial-title mapping; retain the separate seasons 1–3 episode list and investigate season 4.

### Third Doctor: Doctor Who and the Silurians

The on-screen title includes `Doctor Who and the`; it is not merely a novelisation prefix. The user identifies this as an exceptional TV title. The saved reference describes a production/credits discrepancy and notes that the 1992 novelisation edition was titled *The Silurians*. Preserve on-screen and producer-preferred claims separately; do not globally strip the prefix.

### Sixth Doctor: The Trial of a Time Lord

- One continuous **14-episode season/umbrella title**, *The Trial of a Time Lord*, shown on screen.
- Four narrative chapters with script/novelisation names: *The Mysterious Planet*, *Mindwarp*, *Terror of the Vervoids*, *The Ultimate Foe*.
- A continuous trial/framing device connects them; the fourth chapter also resolves the framing story.
- **Confirmed editorial decision (2026-12-18): exactly four canonical adventures.** The trial framing is part of *The Ultimate Foe* (its beats extend through the season), not a separate fifth adventure. *The Trial of a Time Lord* is an umbrella/grouping title, not an additional canonical adventure. Preserve the 14 episodes and all individual timeline beats; the four narrative titles are the timeline display titles. This confirmed ruling supersedes earlier speculative framing models.

### Eighth Doctor: 1996 television movie

- No distinctive on-screen story title; broadcast as *Doctor Who*. The script was also simply *Doctor Who* according to the user.
- Common descriptive title *The TV Movie*; producer-suggested *The Enemy Within*; DVD *Doctor Who: The Movie*; later novelisation/audiobook edition *The TV Movie*. Other labels include *Out of the Ashes* and *Doctor Who: The Film* by implication.
- **Executive display-title ruling:** *The TV Movie*. Treat other labels as title claims for **one film**, with editions/adaptations separately; do not conflate the generic `Doctor Who` title with the series or a new story.

### Tenth Doctor: 2005 Children in Need mini-episode

- No on-screen episode title. User reports script title *CIN Cutaway*.
- Often called *Born Again*; other titles include *Children in Need Special*, *Children in Need*, and *Pudsey Cutaway*.
- The saved Fandom reference says *Born Again* was used in a 2009 licensed reference book and *Children in Need Special* on BBC DVD; that makes `Born Again` a **reference title**, not an on-screen title. **Executive display-title ruling:** *Born Again*. Treat as **one mini-episode**, not multiple adventures.

### Other cases from the supplied reference (outside core TV migration)

- 1966 theatrical film *Daleks' Invasion Earth 2150 A.D.* has title-sequence/poster typography variants.
- Continuous *TV Century 21* Dalek comics were retrospectively segmented and titled; title boundaries require editorial evidence.
- Modern two-part TV episodes generally have individual on-screen titles; do not manufacture an umbrella story title just because they form one plot. *The End of Time* and *Spyfall* are examples where both episodes share a title.
- *The Sarah Jane Adventures* mini-episode *From Raxacoricofallapatorius with Love* also has disputed broadcast/publicity labels. Include only if spin-off datasets enter scope.

## Acceptance / regression tests

1. First Doctor *The Daleks* vs Third Doctor *The Mutants*: never merge.
2. *The Edge of Destruction* must not accept *Beyond the Sun* as a valid alias.
3. *Mission to the Unknown* TV episode and same-title novelisation volume: distinct work/source relationships.
4. *Doctor Who and the Silurians* TV: preserve full on-screen title.
5. *Trial of a Time Lord*: 14 episodes, **exactly four canonical adventures**; trial framing belongs to *The Ultimate Foe*; no fifth standalone framing adventure.
6. 1996 movie: `Doctor Who`, `The TV Movie`, `The Enemy Within` are candidate claims for one film.
7. 2005 mini-episode: `CIN Cutaway`, `Born Again`, `Children in Need Special` are candidate claims for one mini-episode.
8. Preserve all original labels and provenance; no auto-mutation of dataset.

## Verification limits

The HTML is a **saved snapshot**, not proof that the current Fandom page remains identical. Some claims explicitly describe disputes or lack citation. Source-title assertions from physical media, script or BBC records should outrank fan labels when deciding what a specific source actually printed or broadcast; canonical display title is a separate editorial choice.
