# QA report: Video 3 V4 — "They Banned Wine, So California Sold It as a Brick"

Status: FINAL for review (7 Dec 2026). The V4 master was published on YouTube on 7 Dec 2026, 01:31 WIB (https://www.youtube.com/watch?v=5-hGEQrNyh8), before this external review, at the channel owner's request. Fixes from this review can still go into the title, thumbnail, description and pinned comment, or into a re-upload.

| | v3 (before) | V4 (this version) |
|---|---|---|
| Length | 5:15.6 | 5:17.6 |
| Shots | 139 | 141 |
| Engine / art direction | Blender 5.3 EEVEE, 2D Pepsi-rig cards in a 3D toon world | same (no rebuild) |
| Render | laptop RTX 4050, 1920×1080, 24 fps | same |
| External audit | 79/100 | pending: this package is for that review |

## 1. What changed, by audit priority

### Priority 1: retention
| Shots | Audit request | V4 change | Evidence |
|---|---|---|---|
| 0–5 | Comedic acting, eye direction, anticipation, reaction | The salesman leans in with shifty eyes. The customer answers with a deadpan slow blink and a glance to camera. The salesman winks (a readable closed-eye arch, turned toward the lens). Hard cut to the pour: wine rises in the glass. | storyboard shots 1–4, gate clip 1 |
| 9–13 | Replace slideshow inserts with connected storytelling | Each "don't" now happens in the same kitchen: the brick drops into a crock of water, sugar is spooned in, the customer shakes a jug labelled JUICE, the week calendar flips, wine is poured. This replaces stamped slides. | shots 9–13 |
| 14–19 | Less exposition; keep the lawyer reveal | The hook keeps only the billboard + $1.3M loan (check tagged ILLUSTRATION). The Willebrandt line was cut from the hook; her reveal stays at 1:49. | shots 14–19 |
| 45–52 | Dramatise the financial crisis | Crates pile up, a grower shakes his head, grapes are dumped beside a slumping grower, seven colour-coded co-op crates slide together into FRUIT INDUSTRIES, and a grower stands hat-in-hand before the Farm Board. The unsourced price chart is gone. | shots 45–52, gate clip 2 |
| 55–62 | Precise prosecutor → industry-lawyer match cut | Shots 59 → 60 use an identical camera and pose. At the cut the DOJ plaque, desk plate, flag and case files swap for a Vine-Glo poster, a Fruit Industries plate and a keg, and her expression changes from determined to smug. | shots 59/60, gate clip 2 |
| 66–74 | Meaningful cellar progression | The calendar goes DAY 1 → 30 → 60 while the shelves fill from empty to half to full of bottles. The homeowner goes from sceptical (arms crossed) to sniffing to smiling to a toast. The serviceman checks, filters and bottles. | shots 66–74 |
| 92–104 | Suspense through lighting, composition, reactions | Night set with silhouetted Capone, a car headlight sweeping over a nervous druggist (sweat, darting eyes), a push-in on his face, a streetlamp that flickers out, "?" and an UNPROVEN stamp | shots 92–104, gate clip 3 |
| 127–133 | Climax shows intent through evidence | A rack focus pulls from the UKIAH keg to the judge. The judge raises a bottle to the light. Red strings link the keg, the salesman's pitch card, the "service" log and the bottle, ending in an INTENT stamp. | shots 127–131, gate clip 4 |
| 136–138 | Remove repetition; better Heatball transition | Billboard callback, then the RECIPE stamp on the warning label, then a match cut from the brick label to a HEATBALL box in the same spot, then a light bulb, then the end card | shots 136–140 |

### Priority 2: visual direction
- Push-in audit: v3 had 97 push-ins in 139 shots. V4 has 23 in 141. The 23 that remain each serve a reveal, a punchline or a build of tension. Dialogue and reaction shots are now static, and only motivated moves remain (pans that follow a walk, tilt-ups to billboards, orbits on reveals).
- Yellow caption boxes: 61 in v3 → 18 in V4. They now carry only names, places + dates, and companies, and never repeat the VO word for word. The provenance labels (ILLUSTRATION / RECONSTRUCTED, 15 of them) are small dark tags in the top-left corner, not yellow boxes.
- Character integration: each shot has a key-light gradient on the 2D cards, set from that set's sun or lamp direction, plus a per-set tint and per-set contact-shadow darkness (warm kitchen, cool office, dim cellar, blue-night Chicago).
- New acting moves: lean-in, shifty eyes, slow blink, wink-to-camera, innocent look-away, jug shake, hat-in-hand, cross-arms, sniff, hold-bottle-to-light, react (anticipation → hit → settle with overshoot).
- Depth: foreground props in the inserts (crock, jug, glasses, bottles), OTS framing in dialogue, background characters in the street and courtroom.
- Character design is unchanged (Pepsi rig v2).

### Priority 3: historical accuracy
See `../audit/historical_correction_log_v4.md`.

### Priority 4: packaging
- Title unchanged.
- Thumbnail D: a large brick with a red WARNING band, a large glass of red wine, and "LEGAL WINE?!" on a dark corner, with no small text. Checked at 320×180 and 160×90 (`ff3_thumbs_hp.jpg`).
- Thumbnail E (`ff3_thumb_E_gpt.jpg`): the same concept (brick + WARNING, glass, "LEGAL WINE?!") redrawn with ChatGPT image generation from frames of the video, plus a suspicious fedora character peeking in. At 160×90 it fills the frame better and has more contrast than D, so **E is the live thumbnail**. D is the backup. Side-by-side check: `thumb_D_vs_E_hp.jpg`.
- Thumbnail G (ChatGPT, winking man + $1.3M cheque) was rejected in its first form: too much small text at 160×90, a character style that does not match the video, and it puts Vino Sano and Fruit Industries in one man's hands (against P3). It may come back as a simplified A/B test variant.

## 2. Quality passes run
| Pass | Scope | Findings | Status |
|---|---|---|---|
| Storyboard V4-1 (141 stills) | all shots + thumbnails | 1. **Animation bug:** Blender 5 copies a CONSTANT key's interpolation onto the next key, so the wine fill, the cheque slide and the co-op merge jumped at the end instead of moving. 2. The pour glass filled the whole frame. 3. The jug was out of frame. 4. The facepalm in profile read as a grey blob. 5. The dumped grapes were out of frame. 6. The FRUIT INDUSTRIES sign appeared before 1929. 7. Characters overlapped in the cellar. 8. The calendar was cropped. 9. A face was cut off at the frame edge in an insert. 10. Thumbnail D was mis-framed. | all fixed |
| Storyboard V4-2 | all shots + thumbnails | 1. Plain crates were the same colour as the dirt and read as cardboard walls. 2. The thumbnail D headline was cropped. | fixed (plank texture; two-line headline) |
| Quality-gate clips (960p, full sound, watched frame by frame at 8 fps) | 0:00–0:43 (shots 0–20), 1:26–2:10 (45–62), 3:14–3:46 (92–105), 4:15–4:55 (119–134) | Working as intended: the hook acting (lean-in, shifty eyes, deadpan slow blink, wink), the pour and fill, the week calendar flip, the co-op merge, the match cut at 2:04.5, the druggist's nervous push-in, the judge raising the bottle, the evidence strings converging, and dialogue lip-sync. Problems found: 1. White subtitles were hard to read over the bright tablecloth. 2. The dropped brick appeared to float in front of the customer's face. 3. The subtitle covered the JUICE jug label. 4. The grower before the Farm Board was seen only from behind. 5. An OTS shot was half covered by the back of a head. 6. The UNPROVEN and INTENT stamps (dark ink) were nearly invisible on the dark night/courtroom backgrounds. 7. The streetlamp flicker did not read because only the light flickered, not the bulb. 8. The headlight sweep was faint. 9. A blank chart sheet showed under the cheque. Also a **Windows-only** failure: the 159-SFX ffmpeg command went over the command-line length limit. | all fixed before the master |
| V4 master (1920×1080) | full video: contact sheets every 2 s (`ff3_sheet_*`), frame checks | 7622 frames = 317.58 s at 24 fps; integrated loudness −14.5 LUFS, LRA 3.8. Shot 111 counts up and holds "3,000 BRICKS SEIZED" for about 1.5 s before the cut (checked at 0.5 s steps). UNPROVEN and INTENT stamps are readable. The match cut, the RECIPE stamp, the Heatball match cut and the end card are present. Subtitles have the translucent box. No glitches found on the 2-second sheets. | pass |
| Before/after clips | `before_after_1–4` cut from the v3 and V4 masters | the four gated sections, v3 then V4 | made |

## 3. Self-assessment (honest, on the audit's scale)
Our own estimate is **82–85**, not a claimed 85+. The P1 retention sections, the push-in and caption cuts, and the history corrections are done, and the frame evidence is in this package. What holds the score down is the craft ceiling of the engine (section 4): no cast shadows on cards, amplitude lip-sync, and no secondary motion. These look the same as in v3 and were out of scope ("do not rebuild the engine"). A score of 85 or more depends on the external reviewer agreeing that the retention fixes land when watched, not on stills.

## 4. Unresolved weaknesses (known now)
- 2D cards do not receive cast shadows from set lights. They get only a per-shot key-light gradient, a tint and a contact shadow.
- Lip-sync follows the loudness of the voice, not phonemes.
- No secondary motion on hats, ties or coats (cloth does not swing on its own).
- Walk cycles are basic, and characters do not turn on the spot with anticipation.
- A few holds of about 3 s are still static: the Capitol exterior, the Vine-Glo billboard, the NO-glass insert, and the "Fruit Industries answered" billboard.
- The master went live before this review. Picture or sound changes would need a re-upload.
- Several facts rest on a single source (the Fifth Avenue raid, "I never take Prohibition cases", the Capone report). The narration words them carefully.
