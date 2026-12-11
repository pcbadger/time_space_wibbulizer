# First Doctor rulings (for the build guide)

**Soul (variant):** the only First Doctor beat is the pilot version of *An Unearthly Child*, two weeks before the broadcast version on the main timeline. It does not connect to earlier stories. It connects only to episode 2 of *An Unearthly Child* (the trip to 100,000 BCE — owner final answer). The main timeline continues as normal.

**TV additions**
- *The Name of the Doctor*: an echo of Clara directs the First Doctor to the TARDIS to steal as he leaves Gallifrey with Susan.
- *The Doctor Falls*: the end of the story is at the same time and place as the end of *The Tenth Planet*. The First Doctor meets the Twelfth immediately before *Twice Upon a Time*.
- *The Witch's Familiar*: not counted. The flashback is probably the Fourth Doctor.
- *Dimensions in Time*: the First and Second Doctors are taken out of time into a time eddy. They do not meet or take part in the narrative, but the event goes on both timelines.
- *Mission to the Unknown*: included. Add Mavic Chen to the cast list.

**Peter Cushing's Dr. Who:** not a variant. When Ian and Barbara returned to Earth they sold the rights, and the films were made. Record the making of the films as untelevised adventures on Ian and Barbara's timelines. Otherwise ignore.

**Deathworld:** multi-Doctor (First, Second and Third), shared UNIT-era encounter set in 1973 under the owner-approved 1970s convention.

**Comics:** TV Comic, TV Action and Countdown often printed stories without titles, so many variant titles exist. Many First and Second Doctor strips were reprinted with later Doctors inserted. Two comics are called *Shark Bait*: a TV Comic story with the First Doctor, John and Gillian, and a Doctor Who Adventures story with the Tenth Doctor and Donna.

**Other media**
- *The Daleks* (1966 LP): soundtrack, ignore.
- *Doctors Assemble!* (2020 webcast): the Doctors never meet, but the Fourth Doctor calls them up, so each has a beat. The First Doctor is in the TARDIS after Barbara has joined. Date unclear.
- *The Storyteller*: an elderly Vicki telling stories about 50 years after *The Myth Makers*, in the same area.
- *Curse of the Cyclops*: the First Doctor, Vicki and Steven, stumbling into a Dalek trap after *The Chase*.

**Frederick Muller novels:** Target adaptations, ignore.

**The Sons of the Crab (1966 Annual, ANN-66-01):** solo First Doctor story, at some point after *An Unearthly Child*. Final answer (owner, 2026-12-10). No companions; revised working preference is the Massacre interlude for otherwise unplaced solo adventures (Exchange 06).

**An Unearthly Child episode 2:** 100,000 BCE. Final answer (owner, 2026-12-10). Supersedes the earlier "10,000 BCE" wording.

**1966/1967 annuals (owner, physical copy, 2026-12-10):** *The Monsters from Earth* and *Peril in Mechanistria* feature John and Gillian (Massacre interlude placement). The other 1966 stories are solo. The 1966 annual has six stories (owner corrected an earlier miscount of five). All 1967 annual stories are solo (John and Gillian appear on the cover only).

**Categorical Imperative (Short Trips: Repercussions):** multi-Doctor: Doctors 1–8 with Susan, Jamie, Jo, Sarah Jane, Tegan, Peri, Ace, Charley respectively. Fourth Doctor is the lead. One beat per Doctor.

## Exchange 06 owner rulings
- Unplaced solo First Doctor stories preferentially occur in The Massacre interlude; this is a default, not an absolute override of narrative evidence. John and Gillian placement remains locked. Their nature remains unresolved.
- Use `Solo` for confirmed solo; blank for unknown.
- The Constant Doctor is a Fifth/Twelfth Doctor story; exclude from First Doctor active telemetry.
- Official story titles and IDs unchanged; only descriptive beat labels corrected.
- Superseded by Exchange 07: 1970s UNIT convention approved; Deathworld 1973.
- Interpolation is last resort, cap 2000 years, retained.

## Exchange 07 owner rulings
- Use early-to-mid 1970s UNIT dating as the working convention; no blanket +10 shift. The `unit-date` flag identifies any year dependent on this convention, including spatial-only continuations. Explicit independently established dates are not flagged merely because UNIT appears. Keep `date-estimate` for estimates; use a readable UNIT dating suffix in `yearLabel`. CSV flags are comma-separated in working tables; production JSON will use its existing array format when integration is approved.
- Deathworld shared UNIT encounter: 1973; record in the cross-Doctor date register.
- The Dalek Invasion of Earth: invasion begins 2164; arrival, defeat and Susan’s departure in 2174. Barbara’s 2164 calendar is interpreted by the owner as a surviving pre-occupation artefact; the owner considers calendar production during ten years of occupation unlikely. This is a locked project interpretation, not a claim of universally accepted or independently verified dating.

## Exchange 08 owner rulings
- *A Stitch in Time* is set at the Doctor's arrival in 2174.
- *Deathworld*: the First Doctor travels solo; 1973 UNIT-style date confirmed.
- *Nostalgia Corner*: set in Storyland, another dimension like the land of fiction; the Doctor meets William Tell.
- *The Doctor Who History Tour Number Nine*: prehistoric Earth with cave people.
- *Categorical Imperative*: separate beats created/updated for Doctors 2–8 (see `categorical_imperative_other_doctors.csv`).

## Exchange 09 owner rulings
- Massacre interlude annuals: option A, 12 annual stories spread 2270–2435 at 15-year steps in annual order (Ten Fathom Pirates stays 1715.5). *Nostalgia Corner* ~2450.
- Categorical Imperative: all eight beats share one story date, 2028 (owner ruling; Fourth Doctor lead with Sarah Jane).
- Deathworld: Second and Third Doctor beats dated 1973 (UNIT dating); Second Doctor beat created.

## Exchange 10 owner rulings
- Excluded from First Doctor active data (IDs kept for audit in `excluded_first_doctor_appearances_exchange10.csv`): *Timeslip* (Fourth Doctor regression story), *Funhouse* (Sixth Doctor), *Nightshade* (Seventh Doctor and Ace; Susan and the First Doctor only mentioned), *Cold Fusion* (First Doctor only in a flashback), *Lungbarrow* (flashbacks to Susan's childhood and mother, and to The Other; no First Doctor), *State of Change* (Sixth Doctor; no First Doctor).
- *Number Nine*: -100000, final.
- If Susan's childhood or The Other are ever tracked, Lungbarrow's flashbacks use Gallifrey time and no details are given.


## Exchange 11 implementation notes (not new owner rulings)
- Annual dates and Categorical Imperative reconstructed from Exchange 09 written rulings, not missing original CSVs.
- Storyteller remains a companion-only Vicki record, excluded from First Doctor active count.
- Newly researched settings marked location-researched; dates with only inherited placeholders retain year-placeholder. Coordinates are editorial and negative bands untouched.
- No proposed participation exclusions other than Storyteller activated; review candidates in gaps file.

## Exchange 12 owner ruling
- Negative spatial bands follow `Math.floor(y)`: -01 is -1.0 to -0.01 (Parallel Earths), -02 is -2.0 to -1.01 (Pocket universes), -03 is -3.0 to -2.01 (Vortex and dimensions). Legacy sign-and-fraction values were shifted up by 1 (14 beats). The owner likes the idea of separating the vortex from other dimensions later; not applied.
- Spec text for `y` range should read -3.0 to 13.99 (for the owner).

## Exchange 13 owner rulings
- *An Unearthly Child* shows the departure from Totter's Lane, not an arrival; the arrival detail in earlier notes is an early-draft artefact. So *The Rag and Bone Man's Story* (arrival at Coal Hill) is a scene not covered elsewhere and is kept.
- Excluded: *The Boy and the Dalek* (same event as *The Daleks*) and *Imaginary Friends* (departure encounter). *The Knight, the Fool and the Dead* merged into baseline 1b (Cave of Skulls scene) as a proposal.
- Kept: *Life from Lifelessness*, *Divided Loyalties*. *The Exiles* kept as a variant.
- *The Juror's Story*: summer 1963, Shoreditch, the First Doctor as "Dr Foreman" with Susan; multi-Doctor with Doctors 2, 3, 5, 8, all solo, same time and place.

## Exchange 14 owner rulings (evidence corrections)
- *Five Card Draw*: Solo; the Doctor left the TARDIS elsewhere and travelled by conventional means (he cannot control it in this period).
- *Room for Improvement*: Ian only; conventional travel; Susan and Barbara nearby in the same period.
- *The Arboreals*: human colony ship, later date (2300 CE estimate). *Mars*: later date (2150 CE estimate).
- *All I Want for Christmas*: entirely within the TARDIS, mostly a dream, any time.
- *Making History*: on an asteroid on the human/alien border outside Earth's solar system (11.95).

## Exchange 15 owner rulings (transit)
- `local` means conventional planetary travel (planes, trains, automobiles). `space` replaces `ship` for travel by spaceship. `stationary` is kept for now.
- Open for later review: `scoop` and `summons` are nearly the same; `eddy` means no travel (stuck in an eddy); blank transits (60 beats) and `stationary` need a policy.

## Exchange 16–18
- Owner: Kiria City, Urbinia is regular space in a divergent timeline, use parallel-world band -01. Fraction -0.70 provisional.
- Transit audit deferred; no transit fields changed.
- Separate branch IDs provisional; origin unresolved.

## Exchange 19 owner rulings
- *That Time I Nearly Destroyed the World Whilst Looking for a Dress*: a Polly story. Some time after leaving the Doctor she hops through time and meets the First Doctor in a 1930s guest house (Bide-a-Wee setting), with Susan. Multi-Doctor (First, Second, Fifth).
- *The End* (Short Trips: Life Science): a solo First Doctor appearance at the end of the universe (Eighth Doctor lead).

## Exchange 20 owner rulings
- *Echoes of Future Past*: First and Seventh Doctors meet in a dark street near 76 Totter's Lane, 1963, on the way to take Susan home from school. Susan not present (Solo). The Seventh Doctor gives him the Hand of Omega.
- Hologram appearances are not kept unless there is a good indication of when the hologram was recorded: *One Virtue, and a Thousand Crimes* excluded.

## Exchange 22 owner rulings
- Mention-only stories dropped: *From Eternity*, *The Eight Doctors of Christmas*, *The Little Things*.
- Games are kept. Where several Doctors are playable, use the latest Doctor unless the narrative explicitly has the Doctors meet. Applied: *Time of the Daleks*, *Bigger on the Inside* and *Lost in Time* have no First Doctor beat; *Legacy* keeps its First Doctor (explicit meetings); *Destiny of the Doctors* keeps its non-playable First Doctor segment.

## Exchange 26 integration (Chas Ex25)
- An Unearthly Bonfire: London, 5 Nov 1963, y 1.4, pre-AUC (owner synopsis). Curse of the Cyclops: Athenos, ocean colony world, ~3500 (owner ruling).
- All-Consuming Fire: Jabalhabad, India, 1843, Susan; end-of-book cameo location unresolved (participation-review kept).
- Stormcage: Kembel/4000 kept as candidate placeholder; cast left blank (hypothesis only).
- Sonic Adventure: team Captain Jack Harkness, Mickey Smith, Jo Grant, River Song; band -1 y -0.51; chronology unplaced (afterTV Undated).
