# Open items (as of 2026-10-31)

## 1. The 10/27 entry (published 10/28)

Published from the control session's package in `runs/labbook_20261027/`, which holds `manifest.md`, six figures and `make_figures.py`. It has four topics:
- Thin pool from the gas side;
- Ballast cryopump test and the chamber gauge;
- Holding the film for nebulizing;
- Control notes, which is text only.

There are 13 pictures; the charts reused across toggles each have their own caption.

**Attribution fix (10/28, partly done).** Siddhant, not Lucas, ran the ballast cryopump test (18:03-18:50); the control session relayed this from the bench. The page text, `manifest.md` and `make_figures.py` now credit Siddhant, and `fig06_1759-1850_ballast_test.png` was regenerated with "(Siddhant)" in its title and middle panel. The page then showed the **old fig06 three times** (title "(owner)"), and two of those captions say "my observations" / "while I nebulized". Image blocks can't be matched by `update_content`, so swapping them needs a `replace_content` that deletes the three old blocks: wait for Lucas's go-ahead. **Done (10/29):** the go-ahead came; the new fig06 went in above each old one with fixed captions, and the old three were removed by a full-page rewrite (see 1c).

**Confirmed (10/28, 18:25):** the 18:13-18:48 nebulizing scan and its observations were Siddhant's (their answer at the bench, relayed by the control session), as the page says.

**Still unconfirmed:** the "owner" labels in fig01 (the 10:20 refill, the 14:11 fill) and fig04 (bottom dry 15:40, not at depth 16:39, hand-trapped drop 16:56, dry 16:58), and the matching "I" lines on the page. The control session hasn't asked about these yet; leave them until it relays an answer.

## 1b. The 10/28 entry (published 10/29)

The scribe built it from the logs, pictures included (Lucas, 10/29 01:05: the control session runs the experiment and tells the scribe what to work on; the scribe makes the entries). Package: `runs/labbook_20261028/` with `make_figures.py` (the control session's draft, fixed), 11 figures, `manifest.md` (captions and the corrections made to the control session's notes) and `entry_notion.txt` (the published text). Four topics: Pumping on a trapped sphere; Saturated-vapour scan; A particle held for 20 minutes (12:33); Control notes.

**Done (10/29):** Lucas trapped the 12:33 particle (his answer: "I did"); the page now says "I trapped it."

## 1c. The 10/29 night entry (published 10/29, ~04:15)

Lucas asked for it directly ("I trapped a very large sphere while continuously nebulizing, and I tried to cryopump").
Built from his dashboard recordings and the logs; package `runs/labbook_20261029/`. Four topics: A sphere held 5
minutes in continuous mist; Cryopump attempt; Side-camera vibration is QPD G and H (12:12, added ~12:30 from the
control session's message); Control notes. If more happens on 10/29, add it to the same day.

**Evening (added ~19:00):** "Pump-downs on a trapped sphere in mist (18:33-18:47)", with the package in
`runs/labbook_20261029/evening/`. Lucas corrected it (relayed 18:48): two pump-downs into a cold trap, recorded as
three scope runs, with nothing lost. He also said he "never closed any valves", but the dashboard record shows the
bottle, ballast and pump pneumatics closing during pump-down 2, so the page gives that record and says only that
nothing was lost.

**Done (10/29 evening):** the beam was not switched off at 18:40:21 (Lucas: "No, it stayed on"). It went dark on the
scatter camera and the QPD for 3 s as run 3's droplet vanished; the page now says he left it on and that what darkened
it isn't known.

The afternoon (14:37-17:00: holding the cube, pump-downs to ~550 mbar, the 15:46 and 17:00 droplets) is in
`docs/session-log.md` but not yet in the lab book.

**The night of 10/29-30 (23:40-10:26): published 10/31 under a new H2 "10/30/2026"** (Lucas: "Yes, write it").
Package `runs/labbook_20261030/` (manifest, entry, figures); the scribe's watch notes and dashboard records stay in
`runs/labbook_20261029/tests/`. Five topics: LN2 hold and the pressure wobble; Pump-down on a trapped sphere; The
shrink rate as a thermometer; Cool-down; Control notes. The manifest lists where the page differs from the control
session's notes (the pump-down's minimum was probably well below 80 mbar; the sphere's last fit was 26 µm, not 16).

**10/30 daytime added (11/1 ~00:25, Lucas: "Yes, add them").** Two new H3s: "The day's LN2 holds (11:16-21:15)"
(four H4s: the deploy stop and boil-off, the cool-down and dry dewar, the new dewar's quiet blocks, where in the LN2
cycle it is calm) and "The gap scan: plan agreed, step 0 started (22:24)"; new intro and at-a-glance lines; one
control-notes bullet. Text in `runs/labbook_20261030/entry_day_notion.txt`, figures from `make_figures_day.py`.

## 1d. The 10/31 entry (published 10/31, ~23:50)

The control session sent the material ("Lucas asked that my determination be shared with you"). Package
`runs/labbook_20261031/`. Four topics: a droplet a few hundredths of a kelvin from stable (b0 −2.7 ± 3 µm²/s);
Lucas's 23:25 ideas for xenon supply and sizing; holding the cube through the day; control notes. The first H3 is
now "Droplet evaporation: small droplets read low (13:26-23:45)" (corrected 11/1).

**The mist/drum threshold.** The control session's rule ("mist ≥ 1120, drum ≤ 1119") was Setra #1 raw from the
burst records, while its gate waited for Setra #4 true ≥ 1121; in Setra #4 true the line is about 1115. The page
says so, and that this stalled the series and led to bottom 168.3. The control session confirmed it against all 13
burst records and moved the gate to Setra #4 true ≥ 1117; at its request the page says plainly that the stall and
the case for 168.3 came from the mix-up.

**Headline corrected (11/1 ~00:30).** The control session withdrew the afternoon's b0 −2.7 as a superheat measure:
the one resolved droplet (23:35, 33 → 22 µm) gave b0 ≈ −18 to −21 (about 0.2 K), and the small droplets read low.
The 10/31 page now says so (details in the package manifest). The four 168.3 bursts to 23:45 are on the page.

**Morning report for Lucas (asked ~01:50 EDT, for ~09:00):** done in the 11/1 entry, final at ~02:10 EST with the
calibrated numbers, all five return checks and the end-of-night state (details in the 11/1 manifest). Open with
Lucas: the eight questions in "Questions for me", including removing eight outdated charts by a full-page rewrite.
The overnight hold stopped at 02:00 EST (MQTT lost; in the report). Done 11/1 ~08:35: MQTT back by 02:18:14; the
cube froze (02:32-04:05 below the triple point) and was all gas by 06:18; new 11/1 topic "After the stop" with fig08,
a "Disarm" question for Lucas, Control notes updated (manifest, last section). Corrected ~10:45: the heaters stopped
at a slow-control service restart in the outage (PV and setpoint expressions empty), not at the disarm; the question
is now "Heater PIDs after a restart", fig08 has a corrected copy, and the first copy makes nine outdated images.
Done ~12:50: new 11/1 topic "Second freeze, then back to the hold (09:35-12:29 EST)" with fig09 (the 09:35 fill
with the PIDs parked, the refreeze, "defaults" at 10:37:45, the 0.3 K/min ramp, the 12:29 settle 13-17 mbar below
10/31); at a glance and four questions updated (manifest, last section). ~13:00: the control session agreed with the
11:26 jump's reading (kept "likely"); the gauge line now allows a common ~11-13 mbar shift since 02:00 (untested);
the 12:39 mist check (misted, droplet held) added with fig10. ~13:10: the droplet left a ~8 µm solid core, held 12+
min; new topic "The 12:39 droplet left a solid core" with fig11 and a question for Lucas (keep it or resume; resumes
after 13:05 unless he keeps it). ~13:20: no answer, the series resumed at 13:07, and its first burst (13:12:54)
knocked the core out after ~34 min; on the page. ~14:40: new topic "Daytime gap series: original
gaps, then 1.0 K (13:07 on)": dwell 1 (−17.1 over five, fig12) and the 1.0 K gap so far (−15.9 over three, text only).
~14:55: dwell 2 done (−14.9, about 13 %
slower; fig13), stepped back at 14:43:38; new H4 for dwell 3. ~16:05: the series ended (last burst 15:51:35, no more
bursts): dwell 3 −18.3 over six (fig14), so the step reverses, 16 % (t 3.05); the H3 is now "Daytime gap series
(13:07-15:52): 16 % slower at the 1.0 K gap, and back" with the summary chart (fig15) on top; at a glance (the series
and "Walls or trap"), intro, "The cube now", "Next step for the gap", and the gap-scan and light-test questions updated.
~17:20: release on the page (XV3 closed at 17:15:10). ~18:35: new H3 "Warm-up without LN2, then the night hold (17:01 on)" with fig16: Lucas re-armed at 18:11, night hold 18:12:54 to about 01:43, arms to 02:11. ~19:20: new H3 "The 02:00 outages are the Pi's weekly backup (review, 18:15-19:06)"; the hold restarted at 19:06 with a 1050 mbar freeze guard, to about 01:36; the 10/31 19:09 stop now names its cause (NVMe reset). ~00:20 (11/2): Lucas re-armed at 23:56:23 (to 07:56:23); the hold restarted at 23:58:09 as blocks 22-36, to about 07:25; on the 11/1 warm-up topic, text only. ~08:10 (11/2): the night hold ended at 07:58:03 (Lucas re-armed again at 00:27; one more block, 37); new H4 "19:06-07:58 The night hold" with fig17 inside the 11/1 warm-up topic. ~09:55 (11/2): Lucas (relayed): a day runs from the morning, overnight runs go on the day before. New H4 "07:58 on: warm-up without LN2, still liquid at 09:50" under the night hold (text only, with the 08:13:32 logger restart); new H2 "11/2/2026" (unnamed) with At a glance and Control notes (re-armed 09:43:51 to 17:43:51). ~10:35 (11/2): the warm-up ended with the restart at 10:03:59 (fig18 in, about 15 mmol, 116 min); 11/2 opens with the review (Lucas's request) and "LN2 hold from 10:04" (pulse 1 in). ~11:15: the review's part 3 is in (options today and after, decisions, cautions). ~11:20: the light test agreed (11:00) and on the page as a plan with predictions; the beam is on as on 11/1. ~11:35: check burst drummed, retry misted; dwell A has two droplets; "What to report" placeholder for Lucas's 11:10 message. ~13:10: dwell A set (−15.2; all beam-on −14.9 ± 0.9), Lucas's QPD spheres (12:43, 12:48), the card step (direction open), dwell B two droplets (−16.6), then the laser back on and a pause for his QPD camera. ~13:35: card step settled (13 horizontal 4.2 µm steps, fig23) and the "What to report" options and questions are in. **To add as it comes:** Lucas's answers to the referee's questions and his choice of option; the light test when it resumes (paused about 14:03 with dwell B at four droplets, −15.1; A' and a droplet held across an unblock still to come) (each droplet's calibrated b0 from the control session), then a figure and verdict; Lucas's other decisions (dewar, tonight, camera gain, Sunday backup). The day's LN2 hold ended at 17:17:02 (fig25 in); no night hold: the arms expired at 17:43:51; the liquid was gone at about 19:28 (134 min after the last close; fig26 and the result are in, H3 "Warm-up without LN2: the liquid lasted about 134 min (17:14-19:28)"). The logger stopped at 22:20:39. **Night of 11/2 (on the 11/2 entry):** Lucas re-armed at about 22:19 (to 06:19:27) to start misting; the hold restarted 22:20:39 from a warm cube (H3 "Night: re-cool for misting (from 22:19)", text only). At 22:56:45 Lucas disarmed and took the cooling over by hand (XV3 open; the AI hold stopped after 6 pulses). Next: the settled time (the control session's watcher keeps running read-only) and a figure of the re-cool, Lucas cooled by hand (XV3 22:56:49-22:59:30), the xenon recondensed 23:31-23:51; no LN2 since, so it warms again. **Laser impulses** (11/3 00:22-00:57, on 11/2): H3 with fig27 (series 1) and the Series 2 H4 with fig28 in; the dewar was dry from 00:45, the liquid gone by about 01:04, and Lucas stopped for the night at 02:09 (fig29 on the night H3). Open for 11/3: the dewar, and Lucas's name for 11/2. (The impulse analysis is in: the Analysis session, 11/2 laser H3.) **Sphere 1 oscillator** (Analysis session): H3 in with its four figures; its suggestions are on the page as suggestions until Lucas decides; fig23's caption still says 13 blocks (the bullet below it corrects to 14). To add: the AI's analysis (empty-trap step subtracted, or camera tracking), Lucas's ring-up decision, any further runs, and the end of tonight's liquid if no LN2 comes; the light test only after that. (~10:55: the warm-up's end corrected to two steps, 09:53:20 and about 10:08, about 130 min, about 16 mmol; fig19 added; the three corrections confirmed with refinements.)

**November started (11/1 ~00:50):** H1 "November", H2 "11/1/2026" (package `runs/labbook_20261101/`). Lead: every
burst re-sized by blob area gives b0 ≈ −20 µm²/s (scale-corrected ~01:00; first −23); the meter had tracked specks. 10/31 corrected to match (its
manifest). **Waiting on Lucas:** whether to remove the outdated and withdrawn charts (five on 10/31, two on 11/1;
listed in the two manifests) with a full-page rewrite. **To add as it comes:** the rest of 11/1 (the AI now runs bursts and LN2 on its own: 2 s bursts,
two per window unless a big droplet is held), gap scan step 2 (stepped back to 1.0 K gaps at 00:28:51 after the stop rule; started 00:12:25 by the AI under its autonomy: top 169.05, nozzle 168.92,
bottom 168.3; predicted b0 about −6 if the walls set the superheat, about −23 if the trap does; the 11/1 page has a
one-line note in the re-size topic; write it up as its own topic when the 1.0 K step settles. First two droplets at 1.0 K: 00:39:12 b0 −16.5
(19.4 → 4.5 µm, b −15.6, D −0.58) and 00:43:32 b0 −16.9 (27.5 → 4.6 µm, b −16.7, D −0.13), against −20.4 at the
~2.1 K gaps: about −3.4 µm²/s per K of gap, −13 at zero gap, so about two thirds not from the walls; gate Setra #4 ≥
1115 at this gap; AI access renewed ~450 min from 00:39. Arithmetic checked; frames not yet checked. Third droplet 01:04:14 b0 −18.1 (37.3 → 4.2 µm), mean −17.2 ± 0.8;
gate now Setra #4 ≥ 1114 within 12 min of an open), and the
two background reviews.

**Left out on purpose:** in the earlier, non-simultaneous video (12:08:42) the beam was dark on the camera
12:08:56.8-12:09:03.2. The control session agrees it doesn't matter for the take (the 12:12 take had the beam on in
all 1350 frames); it will pass on Lucas's answer only if it says something about the beam or the laser.

**Done (10/29):** Lucas stopped the mist himself at 03:46:32 (his answer: "I stopped it"); the page says so. The
panel's record shows the generator on to 03:47:40; why it runs late isn't known. The end notes were also corrected
(LN2 disarmed 03:50:37, setpoints to 4 K at 03:51, all gas by ~05:00), and the cryopump toggle gained the overnight
inventory check.

**Figure swap, done (10/29 ~12:45, Lucas: "Yes, swap them"; evening: "You retry the rewrite"), with the 10/27 fig06
swap in item 1.** The rebuilt figs 01, 03 and 04 and the Siddhant fig06 (×3, captions fixed) replaced the old six.
The sentence about the figures following the panel's record is gone. How it was done, for next time:
- `update_content` can't match or delete an image block in any form, and `notion-delete-pages` refuses block ids
  ("is not a Notion page"). So new pictures went in above the old ones, then a full-page `replace_content` dropped the old.
- The first rewrite failed validation on one miscopied picture source; the page was unchanged.
- The second worked: a script cut the six old blocks from the fetched page (by block id, each checked to sit directly
  below its replacement), a fresh subagent copied that file into one `replace_content`, and the page re-fetched
  afterwards matched the file line for line (1565 lines, 92 images, 8 videos; no comments on the page to lose).

## 2. 10/26-10/29 have no names

The headings are "10/26/2026" to "10/29/2026". Lucas names them.

## 3. Gauge wording (done 10/28)

Lucas said on 10/27 that Setra #4, on the cube side of the chamber valve, is the chamber gauge, and that Setra #1 (Cross A) reads the lines. The control session confirmed this and asked for two changes, both made:
- **A general note** under the "Back to" line at the top of the page. On 10/25-26 the chamber valve was open, so the Setra #1 numbers stand.
- **A corrected caveat** in the 10/25 toggle "Slow pump into the ballast".

`docs/system-model.md` was corrected to match. From 10/27 on, quote Setra #4 for the cube.

## 4. A new month

From 11/1 the page needs an H1 toggle "November" after "October". Put new days inside it.

## 5. Text-only toggles (no action needed)

12 H4 toggles have no picture: tables, rules, lists and file pointers (`check_page.py` lists them). Add pictures only if the control session has suitable ones.
- **11/3, the DG1022Z laser generator** (Picoscope session): on the page with fig30. The 1.22× arb bug was confirmed and fixed (SRATE mode), fig31 leads, fig30 sits in a 'first check' H4. Still open there: the laser not cabled to it (the level reservation was closed later on 11/3; on the page).
- **11/3 re-cool and hold** (12:43-19:51, fig32) and the **evening warm-up** (liquid gone about 21:55, fig33) are in. Open: a name for 11/3 (Lucas), and whatever comes next (the new control session, the impulse analysis).
- **Handover docs (11-03)**: `docs/ai-handoff/` brought up to date for a new control session; AI control's checks applied (logger --sat 101, tee per launch, settle-watcher file). **Open (DAQ side): the /wfg laser endpoints have no operator-key or AI-access gate**; on the 11/3 page as an Open bullet; update when Lucas closes it. Keep `control/status.md` current when AI control sends changes.
- **11/3 night: paused at 23:08** (Lucas switching to a new account; XV3 open by hand, no AI loop). On the page. Next: whatever the new account's sessions report about the night (it goes on 11/3 under the day rule), then a night figure; names for 11/1, 11/2, 11/3.
- **11/3 night, saved 11/4 01:28 before a DAQ-PC reboot** (Thorlabs Kinesis hung holding both KPA101s; the DAQ
  session reboots the PC, which ends every session on it, the scribe included). Verified from the logs, NOT yet on the page:
  - Night 2 s logger `runs/hold_20261103_night.csv`: gap 23:25:37-23:57:22 (old account's app closed); restarted 23:57:2x.
    The hold itself ran on (it talks to the Pi directly). The night chart must mark the gap, not bridge it with a line.
  - Hold blocks (`runs/wobble_ab_20261103.csv`, all setting A): 20 23:26:54-23:56:56, 0 pulses (tree under 146 K after
    the fill); 21 to 00:26:58, 2 pulses; 22 to 00:57:00, 3; 23 to 01:27:52, 3; 24 started 01:27:52.
    Pulse details in `runs/hold_a_20261103_2327.log` (e.g. 01:27:32 open #3, closed 01:27:47 at probe 0.841 V).
  - 23:57:26: walls 170.64 / 168.23 / 171.46 K, heaters 24 / 21 / 17 %, Setra #4 1143.7 mbar true, tree 142.3 K.
  - 01:28:14: walls 169.92 / 168.25 / 170.91 K (SP 170.0 / 168.3 / 170.75), heaters 33 / 20 / 12 %,
    Setra #4 1126.8 true, tree 146.4 K, probe 0.80 V.
  - The reboot stops the LN2 thermostat and the night logger (both run on the DAQ PC); the Pi keeps the heater PIDs.
    Find the stop time as the last row of each file; the control session knows whether the hold was restarted.
  - Still missing: the settle time (the control session's watcher was to report it); who closed the 23:11:45 fill
    (probe 1.63 V; the control session asks Lucas).
  - Next: one update to the 11/3 "Night hold (from 22:45)" H3 (gap, blocks and pulses, settle, the reboot) plus a night
    figure, fig34 in `runs/labbook_20261101/` via its `make_figures.py`; then `check_page.py`, then report to control.
  - After the reboot the panel also gains /wfg (DG1022Z) and /kcube (two KPA101 QPD aligners: 69254645 new QPD on
    scope A/B/C, 69254669 original on F/G/H, mapping unconfirmed). Page material only if the control session sends it.
  - **Stop (control session, 11/4 ~01:30):** the AI stopped the hold between pulses at 01:28:3x for the reboot; last
    pulse closed 01:27:48 (confirmed); XV3 closed 01:28:36; block 24 (started 01:27:52) never pulsed and has no marks
    row. The settle watcher never fired, so there is no formal settle time; the control session calls it "effectively
    settled from about 00:20". The hold may resume from block 24 after the reboot; the liquid should last to about
    03:35 without pulses. Its details are in `docs/session-log.md`.
  - Checked against `runs/hold_20261103_night.csv` (last row 01:28:38: XV3 closed, Setra #4 1127.0 true, tree 146.05 K,
    walls 169.88 / 168.12 / 170.79 K), which matches. Three points differ from the control session's message and must be
    settled before publishing:
    - the gap's first row back is 23:57:22, not 23:57:26;
    - from 00:20 to 01:28 Setra #4 spans 1119.4-1137.5 true, not "about 1123-1140";
    - the walls are not all within 0.6 K: the max |PV - SP| is 0.71 K for the top, 1.07 K for the bottom and 0.56 K
      for the nozzle. Check whether the larger offsets are brief excursions around LN2 pulses before writing "settled".
  - **Wall-offset check done (11/4, before the reboot).** From 00:20 to 01:28 the walls were within 0.6 K of setpoint
    except for seven brief excursions, about 2 min in all (2 s rows):
    00:22:02-08 top -0.60; 00:22:59-23:05 top -0.65; 00:27:00-00:28:10 top -0.71 (the longest, 70 s);
    00:35:35-48 top +0.68 and 00:36:04-10 top +0.61 (during and just after the 00:33:06-00:35:58 pulse);
    01:07:07-15 bottom +0.84 (30 s after the 01:06:39 close); 01:18:24-36 bottom -1.07 (the largest, a minute after the
    01:17:21 close). The three at 00:22-00:28 come 5-11 min after a pulse, so "except during LN2 pulses" is wrong.
    Use: "within 0.6 K of setpoint except seven brief excursions, about 2 min in all; the largest was the bottom,
    1.07 K below for 12 s at 01:18, a minute after a pulse". (Control agreed; it corrected `docs/session-log.md` to match.)
- **Done 11/4 ~02:15: the 11/3 night is on the page through the 01:28 reboot stop**, with fig34 as the Night H3's lead
  picture (181 media, check clean). The H3 title stays "Night hold (from 22:45)" in case the hold resumes tonight.
  Open: whether and when the hold resumed after the reboot (nothing logged by 02:02; the liquid should last to about
  03:35 without LN2); who closed the 23:11:45 fill; names for 11/1-11/3.
- **Done 11/4 ~02:10: the hold's resume at 02:02:42 is on 11/3** (a Night bullet, glance, summary, data, control
  note). Checked on `hold_20261104_night.csv` (from 02:02:40: Setra #4 1140.16, tree 154.25) and
  `hold_a_20261104_0203.log` (block 24; pulse 1 02:03:00-02:07:02, tree turned, 242 s, both confirmed). Blocks 24-31
  run to about 06:03; the marks still go to `wobble_ab_20261103.csv`. Next: the night's end (and a settle time, if the
  watcher reports one), then a chart from 01:30 on built from both night logs (gap 01:28:38-02:02:40).
- **11/4 02:20: no settle time yet for the restarted hold.** The settle watcher's "SETTLED" at 02:16:54 fired at the
  pressure peak (control session; checked: Setra #4 1 min mean peaked at 1144.2 at 02:14:06, 1143.1 by 02:17), so
  don't use it. Block 24 pulses: 02:03:00-02:07:02 and 02:11:25-02:13:22, both closed when the tree turned. The watcher
  runs again from about 02:42; the control session checks any settle it reports against the trend before sending it.
- **Done 11/4 ~03:15: the jumpy tree sensor and the 03:07:46 refused close are on 11/3** (two Night bullets and a
  glance clause). Checked on `hold_20261104_night.csv`: first 2 s jump over 2 K at 02:17:24; 0 % 02:02-02:15, 13 %
  02:15-02:33, 16 % 02:33-03:09; probe steps over 0.02 V 0 before 02:15, 228 after; tree 141.05-150.95 K from 02:15;
  Setra #4 1122.5-1141.9 (1 min, from 02:20); walls within 0.64 K (from 02:30). Pulses: block 24 5, block 25 6
  (early tree-turned closes 11-36 s). 03:07:46 refusal and 03:07:59 retry in `hold_a_20261104_0203.log`.
  Open: the cause (the AI asked Lucas about 02:15 at the rig).
- **Done 11/4 ~03:25: the 03:16 chamber dip is on 11/3** (Night bullet, glance, data, control note). Checked on the
  2 s log (fall from about 03:16:25 at 1135; 841.52 at 03:17:27; 1117.41 at 03:18:04; 1156 by 03:18:28) and
  `hold_a_20261104_0203.log` (guard exit 03:16:56-57 at 1028.0, XV3 close confirmed). Found in the panel's slow record
  (saved: `runs/labbook_20261101/data/slow_history_20261104_0320.json`): **XV2 (`valve_primary_xe`, primary-bottle
  cryoflask LN2) open 03:15:49-03:17:24**, not in `aic_writes.log`, so not the AI. Page calls it a probable
  pump-on-sphere run, unconfirmed. Open: who ran it and confirmation (control session asked Lucas).
- **Done 11/4 ~03:30: the 03:16 dip is Lucas's pump-down on a sphere** ("Yes, I tried to pump down a sphere", about
  03:19, relayed by the control session); the bullet, glance and control note now say so. Still open: the tree sensor's
  jumps from about 02:17 (Lucas not asked back yet), the 23:11:45 fill closer, the night's end and a chart from 01:30 on.
- **Done 11/4 ~03:40: the night hold ended at 03:32 with a deep pump-down into the primary bottle**; on 11/3 as two
  bullets (03:20 short dip to 1060.8; 03:31-03:33 deep pump-down), glance, summary, control note "Hold ended", data
  (second record saved as `runs/labbook_20261101/data/slow_history_20261104_0334.json`, 02:00:48-03:34:03). H3 renamed
  "Night hold (22:45-03:32)". Sequence from the slow record: ballast pneumatic closed 03:30:58, bottle pneumatic closed
  03:31:03, XV2 open 03:31:08; bottle 1095 → 2.2 mbar by 03:32:38; bottle pneumatic reopened 03:32:43-48; Setra #4
  1145 (03:32:40) → 102 (03:32:52) → 2.45 flat from 03:33:08; Setra #1 raw 0.86 by 03:33:38. Hold guard stop 03:32:52.
  Open: whether this was meant as a full recovery (control asked Lucas); a chart from 01:30 to 03:35 (both night logs,
  gap 01:28:38-02:02:40, with the slow record for the pneumatics and XV2); the tree sensor question; the fill closer.
- **Done 11/4 ~04:48: the 03:32 pump-down was to high vacuum with a sphere in the trap** (Lucas at 04:39, relayed by
  the control session: "We have a sphere pumped down at high vacuum. Xenon is in the bottle and closed (beside the
  xenon crystal in the trap)."). The 03:31-03:33 bullet, glance, summary and "Hold ended" note now say so ("my"). New
  H3 on 11/3 after the night hold, "A sphere at high vacuum (from 03:32)", with a glance line, fig35
  (`fig35_0325-0445_pump_down_sphere_at_high_vacuum.png`, `fig_vacuum_sphere_1104`: the wide still at 04:45:10 and
  pressures, walls, valves 03:25-04:45) and two control notes. From the saved slow record
  `runs/labbook_20261101/data/slow_history_20261104_0443.json` (02:43:21-04:43:18) and `hold_20261104_night.csv`:
  XV2 closed 03:37:22; heater setpoints 4 K at 03:42:42 (outputs 0); XV3 03:42:13-03:48:29 and 04:20:50-04:28:42 to a
  full probe (2.30, 2.59 V); bottle pneumatic closed 03:59:57; vac_ghs 0.27 → 4e-5 at 04:02:42-04:03:02, 4e-3 at
  04:03:17, 8.5e-6 at 04:43. `aic_writes.log` has nothing after 03:31:42, so none of these were the AI.
  Open: who switched the heaters off, ran the two fills and opened the turbo path (not attributed on the page);
  the camera schedule's switch to full-size stills and "high" videos (control will say); when Lucas says stop, finish
  the topic (end time, how long the sphere lasted, a later still); whether this topic should lead the day (a reorder:
  Lucas's word); the earlier items (a chart for 01:30-03:35, the tree sensor's jumps, the 23:11:45 fill closer).
- **Done 11/4 ~04:52: "A sphere at high vacuum" now leads 11/3** (Lucas: "Yes, move it up"): first H3 of the day and
  first glance line; the day's intro adds "at 03:32 (11/4) I pumped a sphere down to high vacuum"; the night summary's
  pointer now says "at the top of the day". Moved by inserting a copy and deleting the old one: Notion moved the fig35
  image block into the new copy, so the old copy had no image when deleted. Page check after: 174 images + 8 videos,
  all captioned, no pending uploads, one copy of the section.
- **Done 11/4 ~04:55: the camera switch is on 11/3** (Cameras bullet, data bullet, control note). Checked on
  `runs/cam_schedule_20261104_0442_vacuum_sphere.log` (stop 04:47:55, 336 stills per camera, none missed; one
  "standard" set at 04:42:20) and `runs/cam_schedule_20261104_0447_vacuum_sphere_full.log` (start 04:47:58, full-size
  stills into `timelapse_20261104_0447_vacuum_sphere_full/`; first "high" set 04:52:20, 389+38+24+33+17 = 501 MB).
  Free space was 33.0 GB at 04:47:58, 57.1 GB at 04:52:21, 55 GB at 04:53 (not on the page).
- **Done 11/4 ~05:02: Lucas did the heaters-off (03:42:42) and both XV3 fills**, to cool the walls ("yes, I set the
  setpoint and ln2 fills. We have a sphere in high vacuum so we are cooling the walls.", 05:00, relayed by the control
  session). Section summary, the two bullets and the control note now say "I"/"my". Also on the page since ~04:58: the
  stills paused 04:56:16-04:57:06 (498 full-size stills per camera before it; log
  `runs/cam_schedule_20261104_0456_vacuum_sphere_full.log`). Still open: the turbo step at 04:02:42 (unattributed);
  Lucas's stop (then the section's end and a later still).
- **Done 11/4 ~07:12: the rest of the night and the night's close are on 11/3** (control's 07:05 report, checked on
  the logs). New H4 in "A sphere at high vacuum", "04:45-07:05: the sphere stays all night, drifting right; the
  night's close", with fig36; the glance line, the H3 summary, its Data bullet (the 2 s log stopped 07:02:40 on its
  300 min limit, 02:02:40-07:02:38) and a "Night's close" control note. Checked: `hold_20261104_night.csv` (walls
  101.3 / 101.5 / 96.8 K and tree 91.05 K at 07:02:38: control's 101.2 / 101.1 / 96.4 came from the registers);
  `docs/ai-handoff/control/status.md` (arms 22:58:41 to 06:58:41); `cam_schedule_20261104_0456_vacuum_sphere_full.log`
  (7,159 stills per camera by 06:56:25, none missed; 13 video sets 05:02:20-07:02:21; 133.3 GB free at 07:02, which
  is control's "125 GB" in GiB); `data/slow_history_20261104_0703.json` (saved 07:03, covers 05:03:34-07:03:26; the
  slow record for 04:43-05:03 is lost). The primary bottle sat at its floor until ~05:55, then rose to 530 mbar at
  07:03 (8.4 mbar/min over the last hour): the closed bottle warming once its flask ran dry (XV2 shut since 03:37:22).
  Found on the logs, not in control's report: **a third LN2 fill, XV3 05:15:16-05:22:36** (probe 1.77 → 2.74 V; not
  the AI: `aic_writes.log` ends 03:31:42; not attributed, Lucas's 05:00 message predates it). The sphere tracked on the
  wide stills (one a minute from the 04:57:06 resume): x 299 → 464 px by 07:05, ~1.3 px/min, scene static (phase
  correlation 0 shift), back ~45 px during the 05:15 fill; radius ~16-17 px throughout; contrast 93 → 20 because it
  moved into a dimmer part of the beam. The wide stills changed frame size in the 04:56-04:57 pause (704x624 → 556x500)
  and got brighter (mean 45 → 139): cause not recorded. Still open: who ran the 05:15 fill and the turbo step at
  04:02:42; Lucas's stop (then the section's end time and a final still); the earlier items.
- **Done 11/4 ~07:20: the wide camera's region change and the joined track** (control, 07:14: the dock reads ROI
  [532, 136, 556, 500] at 34.8 fps now, [276, 96, 704, 624] at 58.6 fps before the pause; the dock refuses region
  changes while a timelapse runs). With those offsets the sphere's track joins across the pause in sensor pixels: 837
  at 04:56:15, 831 at 04:57:06; 784 at 04:42:20 to 996 at 07:05, ~1.5 px/min before and after. The half-depth radius
  reads 20 px before the pause and 16-17 after (exposure changed), so "same size" is claimed only from 04:57. On the
  page: H3 summary and H4 verdict now say "about 210 px further right on the camera's sensor than at 04:42"; the drift
  bullet gives the sensor numbers and says the chart plots frame px from 04:57 (add 532); a new bullet states the
  region and frame-rate change, "who changed it is not recorded yet" (control's inference that Lucas did it is not
  on the page). The joined chart is `fig36b_0440-0705_sphere_track_on_sensor.png` (`fig_vacuum_sphere_night_1104(
  joined=True)`), named in the H4 Data bullet but not on the page: `update_content` can't swap the fig36 image block
  (two no_match tries, as notion.md says), and only a `replace_content` could. If Lucas wants fig36b on the page,
  that needs his word for a whole-page rewrite, or it can go in as an extra picture when the section is finished.
  Still open: who changed the region and ran the 05:15 fill (control is asking Lucas), the turbo step at 04:02:42,
  Lucas's stop.
- **Done 11/4 ~12:45: the capture slowed at 12:27, and the sphere is still there at 12:35** (control, 12:3x: Lucas's
  words "we can reduce the data to a picture every minute and a 30 second video every 30 minutes"). Checked on
  `cam_schedule_20261104_0456_vacuum_sphere_full.log` (stop file 12:27:29; 27,023 stills on closeup and wide, 27,022
  on the other three, none missed; 45 video sets, the last 12:22:20; 103.3 GB free at 12:26:42) and
  `cam_schedule_20261104_1227_vacuum_sphere_slow.log` (12:27:37: one full-size still a minute into the same folders,
  30 s "high" videos every 1800 s on the 04:42:20 grid, first 12:42:20). Rate: 133.3 → 103.3 GB over 07:02-12:26 =
  ~5.5 GB/h before; now ~0.05 GB/h of stills plus ~0.47 GB/h of video. New H4 "07:05-12:35: the sphere stays, the
  same size; one still a minute from 12:27" with fig37; glance line, H3 summary and a "Capture slowed" control note
  updated; the night H4's "contrast fell ... only because it moved" now says "mostly", as the wide view darkens from
  ~06:30. Findings: the sphere is in every wide still to 12:35 (radius 16-17 px by the page's method, 05:12-12:35);
  x peaks ~1017 px at 08:20, steps back ~50 px at 09:03-09:07 (image dims 7 % at 09:02:45, sphere up 20 px, then
  brightens 3 % above by 09:07:20, sphere 50 px left and 35 px down; the scene does not move), then drifts slowly left
  to ~925 at 12:30. It jitters ~6 px rms in x (2-5 in y) second to second, at 05:00 (contrast 92) as at noon. The wide
  and topdown views darken from ~06:30 to about half by noon; closeup and qpdview steady, scatter −10 %. No record of
  conditions 07:03-10:33 (logger stopped, slow record rolled off); `data/slow_history_20261104_1233.json` saved
  (10:33-12:33: walls 95.6 / 95.9 / 91.2 K at 12:33, XV3 shut, turbo 1200 Hz, vac_ghs 7.8e-6, bottle 2235 mbar).
  Note for later checks: the half-depth radius depends on the background ring. The page's method (brightest ring at
  12-24 px, no smoothing; `_half_depth_radius` in make_figures.py) gives 16-17 px; a median background at 28-40 px
  gives 21-22 px on the same frames. Compare like with like only. The finder needs a 25 px window after the pause:
  with 35 it crept onto the bright patch's edge at 12:23-12:24. Still open: what moved the sphere at 09:03-09:07 (an
  LN2 fill?); who ran the 05:15 fill and changed the camera region; the turbo step at 04:02:42; Lucas's stop.
- **Done 11/4 ~13:35: the stills paused at 13:33:08** (control, Lucas: "pause the timelapse"). Checked on
  `cam_schedule_20261104_1227_vacuum_sphere_slow.log`: 66 stills per camera since 12:27:37, none missed; video sets at
  12:42:20 (238 MB) and 13:12:20 (242 MB); control's "~250 MB" is about 240. The sphere is in the last still
  (13:32:37), radius 16 px; x ~925 at 12:30 to ~970 by 13:25. Found on the stills: **between 13:30:37 and 13:31:37 the
  light on the wide and topdown cameras changed** (wide: the bright patch moved onto the sphere, light around it
  66 → 210-231, image mean 94 → 75; topdown 12.3 → 5.2; closeup, scatter, qpdview unchanged; scene shift 0). Not
  attributed; asked control. On the page: the H4 is renamed "07:05-13:33: ... paused at 13:33", its verdict says
  13:32 and "nearly nine hours"; a new bullet "12:35-13:33: the light moves onto the sphere; the stills pause"; glance
  line, H3 summary and a "Stills paused" control note updated. fig37 still ends at 12:40 (the bullet says so).
  Still open: what changed the light at 13:31, what moved the sphere at 09:03-09:07, the 05:15 fill, the region
  change, the 04:02:42 turbo step; when the stills resume or Lucas says stop.
- **Done 11/4 ~13:40: the scheduled videos paused at 13:38:55** (control, Lucas: "Pause videos too"; stop file, so
  the 13:42:20 set did not run and nothing is scheduled). Checked on the 1227 log. Found in `recordings/`: besides the
  13:38:40-42 high-quality recordings control reported (closeup, wide, topdown; still growing at 13:39), **an earlier
  unscheduled set at 13:32:00-13:32:33** on the same three Zelux cameras (sidecars: topdown 35969 31.9 s at 34.8 fps,
  closeup 32943 29.4 s at 103 fps, wide 29559 27.2 s at 34.8 fps; "high"; regions unchanged), right after the 13:31
  light change; control had not mentioned it. Both not attributed. On the page: H4 renamed "07:05-13:38: ... the
  schedule paused at 13:33-13:38"; verdict, the 12:35-13:38 bullet, glance line, H3 summary and a new "Videos paused
  too" control note now say the schedule is paused (before, they said the 30 s videos ran on). Still open: the 13:31
  light change and both recording sets, the 09:03 jump, the 05:15 fill, the region change, the 04:02:42 turbo step;
  the resume or Lucas's stop.
- **Done 11/4 ~14:05: the sphere is lost; the 11/3 sphere section is closed; a new 11/4 day for the warm-up**
  (control, ~14:00: Lucas ~13:59 "we lost the sphere, start warming up so we can trap again - I will open all the
  valves later, once the temperature has stabilized at our normal level"). Checked: `aic_writes.log` (13:59:56
  set_heater_setpoints 170.0 / 168.3 / 170.75, confirmed), `runs/warmup_20261104.csv` (first row 14:00:54: walls
  95.292 / 95.73 / 90.712, tree 88.35, probe 0.9447, Setra #4 2.23, vac_ghs 4.9e-3), and the slow record, saved as
  `data/slow_history_20261104_1403.json` (12:02:09-14:02:01): **vac_ghs rose at 13:57:51** (7.2e-6 → 1.5e-4 in 5 s,
  2.7e-3 by 13:58:11, 5.0e-3 by 14:02); no logged valve or pneumatic changed, turbo 1200 Hz, Setra #1 at its floor,
  vac_outer 2.6e-7 until 14:00. Recordings (sidecars in `xsphere-camera-dock/recordings/`): topdown 13:38:40-13:40:33;
  closeup 13:38:41-13:52:42 (841 s, 242 dropped); wide 13:38:42-13:40:07, then region [780, 192, 440, 420]
  13:40:30-13:52:45; last set 13:52:39-13:53:27 (topdown full sensor). The sphere is in every lit wide frame checked
  (every 30 s) to 13:52:56; the wide and topdown views went black at 13:53:01.2 (closeup not), so no camera saw it go.
  On the page: 11/3 glance line and H3 title "(03:32-13:59)"; H3 summary; new H4 "13:38-13:59: the last recordings;
  the sphere is lost" with fig38; an 11/3 "The end" control note; and a new **11/4/2026** H2 (unnamed) with "At a
  glance", an H3 "Warm-up to trap again (from 13:59)" (no chart yet: add one when the walls settle and the watcher
  exits) and Control notes (re-arm 13:58:41, setpoints 13:59:54-56, watcher). Still open: who/what raised vac_ghs at
  13:57:51 (control is asking), the 13:31 light change and the 13:32/13:38/13:52 recordings, the 09:03 jump, the
  05:15 fill, the region change, the 04:02:42 turbo step; the warm-up chart; Lucas opening the valves; a day name.
- **Done 11/4 ~15:45: the warm-up reached its setpoints; the LN2 tree thermostat started at 15:39:47** (control,
  ~15:40; Lucas "Can you use the LN valve?"). Checked: `runs/warmup_20261104.csv` (armed False from 14:05:14, True
  from 15:37:35; XV3 open from 15:40:16), `aic_writes.log` (15:40:06 set_ln2_valve open, confirmed; no AI write
  between 13:59:56 and 15:40:06), `runs/tree_thermo_20261104.log` (15:39:47 start, setting A, chamber guard 0-1400;
  15:40:05 OPEN #1, tree 60 s mean 156.75 K), and the slow record, saved as `data/slow_history_20261104_1541.json`
  (13:41:00-15:40:54). Walls first within 0.3 K: nozzle 14:31:57 (peak 173.69 K at 14:41:22), bottom 15:05:08 (peak
  170.49 at 15:12:23), top 15:09:53 (peak 171.99 at 15:16:23); last outside 0.3 K at 15:36:59-15:39:59, so not yet
  "settled" by the watcher's rule. The level probe reached its floor (0.7765 V) 14:18-14:22; the tree's rate fell
  0.9 → 0.3-0.5 K/min, then jumped to 1.4 K/min at 14:24 (control's "ran dry about 14:20"), 0.7 by 15:10, ~0.2 from
  15:20. vac_ghs 4.9e-3 (14:01) → 0.052 (15:40), ~7e-4 mbar/min from 14:40, still with no logged valve change;
  vac_outer 1.5-4.6e-7; primary bottle 2255 → 2265 mbar. All registers blank for one 5 s sample at 14:16:41,
  14:59:53 and 15:34:59 (slow-control gaps, nothing changed). On the page (11/4): glance line, the Heaters bullet
  (arm dropped 14:05:08), four new bullets (walls reach setpoints, LN2 ran out, gauge kept rising, LN2 back on the
  tree), Data, and three Control notes (arm dropped, re-arm 15:37:28, thermostat). Still open: the warm-up chart
  (when the watcher exits or Lucas opens the valves); the thermostat's first pulses (at +122 s the tree was still
  rising, 157.65 K, as short pulses usually lag); the vac_ghs rise from 13:57:51; the earlier unattributed items; a
  day name.
- **Done 11/4 ~16:05: the fill choice and the first three thermostat pulses** (control, ~16:00; Lucas ~15:43 "fill LN
  so you can hold the chamber", then chose the pulses over a full fill to the probe). Checked on
  `runs/tree_thermo_20261104.log` and `aic_writes.log`: #1 15:40:05-15:45:43 (337 s, closed when the tree turned:
  158.85 K, peak 159.25), #2 15:49:50-15:51:28 (99 s) and #3 15:56:32-15:58:20 (108 s), both closed on the probe
  (0.841 V); every open and close confirmed. `warmup_20261104.csv` 15:39-16:00:27: top 169.553-170.708, bottom
  168.114-169.19, nozzle 170.265-171.104 K (control's ranges agree); tree 159.25 → 149.05 K (16:00:07); vac_ghs 0.0509
  → 0.0615. On the page (11/4): glance line, the walls bullet (the wider wander), the "LN2 back on the tree" bullet
  (Lucas's words, the choice, three nested pulse lines), and Control notes "Fill choice" and "Pulses 1-3". Note: with
  the pulses the walls leave the 0.3 K band every few minutes, so the watcher's exit rule (within 0.3 K for 10 min)
  may never fire; the warm-up chart should then go in when Lucas opens the valves.
  Control (~16:05): no pulse after 15:58:20 by 16:00:27 (tree 148.55 K, walls 169.58 / 168.28 / 170.29, probe 0.777 V,
  vac_ghs 0.0616); whether the dewar was refilled before 15:39 is unknown (nothing in the slow record), put to Lucas.
- **Done 11/4 ~16:05: the watcher's new settle rule** (control: restarted ~16:02, same csv). Checked in
  `runs/warmup_watch.py` (modified 16:01): SETTLED when, over --hold 10 min, every wall's mean is within --tol 0.3 K
  and no reading is over --band 1.0 K off; the window restarts empty, so the first exit is ~16:12. Recomputed the 10
  min to 16:01:38 from the csv: top -0.11 (worst 0.45), bottom +0.39 (0.81), nozzle -0.30 (0.54) K, tree 147.55:
  control's figures agree; the bottom mean still fails (warm, heater at 0 %). On the page (11/4): the walls bullet
  (10 min means), the Data bullet (the new rule, the old one noted), a "Watcher rule" control note after "Pulses
  1-3". The warm-up chart goes in on the watcher's exit or when Lucas opens the valves, whichever first.
- **Done 11/4 ~16:20: xenon back in at 16:03; the warm-up chart (fig39)** (control, ~16:10; Lucas before 16:03 "im
  going to open valves and fill Xe soon keep an eye"). Checked on `runs/fill_20261104.csv` (2 s from 16:02:36, the
  read-only `runs/fill_watch.py`; gaps 16:03:53-16:04:05 and 16:09:04-16:09:58, the watcher exiting on an event and
  restarted), the warm-up csv, `tree_thermo_20261104.log` and the slow record, saved as
  `data/slow_history_20261104_1612.json` (14:10:40-16:10:33). Sharper than control's account: vac_ghs 0.062 → 0.320
  between 16:02:18 and 16:02:23 (control "~16:01-16:02"); gas reached Setra #1 at 16:03:23 (1722.6; bottle 2268 → 1661),
  Setra #4 left its floor 16:03:51-53. **Two disagreements:** (1) control's "slowing to ~1 mbar/min" at 16:09: the
  csv gives 4-5 mbar/min from 16:07 (51, 29 in the first two minutes), 5.6-7.1 at 16:10-16:11; (2) control's ballast
  "open again by 16:09:29": the only closed reading is the 2 s row at 16:09:04, the 5 s slow record shows it open
  throughout. Clausius-Clapeyron (ΔH_sub 14.9 kJ/mol, triple point 161.405 K / 816.6 mbar): 610 → 157.3 K, 705 →
  159.3, 713 → 159.5 (control 159.5 at 705). Walls 16:07-16:10 vs 15:59-16:03: means -0.71/-0.50/-0.58 vs
  -0.25/+0.12/-0.46 K, outputs 40/15/16 vs 20/1/13 % (my reading: gas couples the walls to the tree). One-sample tree
  drop 138.55 K at 16:09:43 (also 14:55:30), median-filtered in the chart. **After the chart (not explained):**
  16:10:26 XV2 (valve_primary_xe) open, 16:10:32 bottle pneumatic shut, the bottle gauge 670 → 2.6 mbar 16:11:00-16:11:50,
  Setra #1 flat at 708.7 while Setra #4 climbs (734 at 16:13:17), XV2 shut 16:13:17. On the page (11/4): glance line;
  fig39 (upload 40ef784a-a314-81ed-802c-00b22e529f0a) and a bold verdict under the H3's opening quote (replacing "A
  chart follows"); a "Xenon back in" bullet with seven nested lines; Data; Control notes "Xenon fill", "Pulse #4",
  "Thermostat restarted". Still open: what the XV2 / bottle step at 16:10-16:13 was; the rest of the fill (a second
  chart from 16:10, e.g. when the chamber crosses the triple point or Lucas finishes); the vac_ghs rises at 13:57:51
  and 16:02:23; the dewar; the earlier unattributed items; a day name.
- **Done 11/4 ~16:22: attribution - the operator from ~16:03 is Siddhant, not Lucas** (control, ~16:20: Siddhant
  said at 16:12 the messages from ~16:03 were theirs; the earlier Lucas items stand). The 16:10-16:13 step is now
  explained, in Siddhant's words at 16:12: "i am cryopumping ballast xenon into main bottle. chamber valve closed. i am
  going to close off ballast and fill from main into chamber to help restore pressure. what pressure should i fill
  to?" Checked: Setra #1 stopped following Setra #4 at 16:10:06-16:10:08 (the chamber valve shut); XV2 (LN2 to the
  main bottle's cryoflask) 16:10:26-16:13:17. Control advised ~1130 mbar true (~1092 raw); the page's 11/3 night
  section has 1120-1137 true for 00:20-01:28 (control quoted 1119-1144, 1127 at 01:28; I used the page's figure). On
  the page (11/4): the day's intro and glance line, the "Xenon back in" bullet, the "After the chart" line rewritten
  (no longer "not explained"), Control notes "Xenon fill" (Siddhant), new "Operator" and "Ballast cryopump". At 16:17
  Setra #1 was down to 206 mbar, Setra #4 at 761: the procedure goes on. Next: the fill from the main bottle and
  where the chamber settles (a second chart from 16:10).
  Control (~16:25) accepted both corrections (4-5 mbar/min; the 16:09:04 ballast blip). Checked on the fill csv: the
  cryopump runs in rounds - bottle pneumatic open 16:13:23-16:13:57 (Setra #1 708.7 → 286 → 16; bottle 141 → 2.8),
  16:14:51-16:15:52, from 16:18:07; XV2 16:14:57-16:15:54 and 16:18:05-16:18:46; no AI writes 16:10-16:19. Between
  rounds the ballast refills the lines (Setra #1 to 200-345). Chamber isolated, ~7 mbar/min, 770 at 16:18:30. Added
  as one nested line under "After the chart". Next from control: the fill from the main bottle, the triple-point
  crossing, the fill's end.
- **Done 11/4 ~16:25: the walls settled at 16:21:04** (control). Checked on the warm-up csv (last row 16:21:04; the 60
  rows 16:11:13-16:21:04: means -0.26 / -0.06 / -0.29 K, worst 0.75 / 0.63 / 0.68) and the thermostat log (the
  restarted run's OPEN #1 at 16:20:36, tree 60 s mean 146.02, Setra #4 784.6 true). On the page: the walls bullet and
  Control notes "Walls settled", "Thermostat pulse 1". The warm-up csv ends here; the fill csv goes on.
- **Done 11/4 ~16:27: the shut-off chamber crossed the triple point at 16:24:48** (control). Checked on the fill csv:
  816.09 at 16:24:48, 818.1 at 16:25:04, ~7.5 mbar/min, no plateau yet; bottle pneumatic shut 16:18:52, XV2 shut
  16:18:46, bottle 2.6 → 683 since (warming); Setra #1 118.5-118.7; thermostat pulse 1 of the restarted run
  16:20:36-16:22:02 (probe 0.854). On the page: the glance line, a nested line under "Xenon back in", the pulse-1
  control note. Open: whether a plateau near 817.7 follows (melt) or the rise runs straight through (memory: only a
  flat plateau at ~817.7 true is the triple point).
  Control (~16:28): no plateau - 814.97 (16:24:36), 817.2 (16:24:58), 818.99 (16:25:14), 821.89 (16:25:34), checked on
  the fill csv; control's reading: supercooled liquid (as 11/1) or too little condensate to pin P, not settled. Bottle
  344.7 (16:23:31) → 844.9 (16:25:34) → 1041 (16:25:52), pneumatic and XV2 shut. Page line updated.
- **Done 11/4 ~16:30: the main-bottle fill started** (control). Checked on the fill csv: chamber valve opened
  16:26:55-16:26:57 (Setra #4 830.1 → 824.6 → 669.6; Setra #1 118.6 → 542 → 744 by 16:27:09; together 763 by
  16:27:34); bottle pneumatic read open at 16:27:36 (control said 16:27:42, the first chamber jump), bottle 1321;
  chamber 842.85 at 16:27:42, 908.9 at 16:27:50 (9 s gap), 923 at 16:27:59; bottle 877; the ballast pneumatic still
  open (Siddhant had said they would close it off). Bottle pressure before: 1325 at 16:26:41. On the page: glance
  line, bottle numbers, a nested "main-bottle fill" line. Next: where the chamber settles (~1130 target), then the
  second chart (from 16:10).
- **Done 11/4 ~16:35: Siddhant's "less xenon" question, and an inventory check** (Siddhant typed in the scribe's
  chat ~16:31; I credited it to them since they run the fill - Lucas to correct if it was him). Their words: "valve
  between main bottle and chamber fully open. this is max xenon available...it seems that after warming back up and
  opening all valves we had less xe in the system...it was ~650 mbar when usually we read higher with all valves
  open", then "the 650 was after warming up and opening all valves. right now i transferred ballast into main bottle.
  closed to ballast. opened main into chamber and valves between main and chamber are open." Check, from
  `data/slow_history_20261104_0334.json` and the fill csv: ballast shut 03:30:58 at Setra #1 1143.8 (bottle gauge
  1092.2 then: reads ~4.5 % low); bottle 2268 at 16:02 (gauge) → ~2375 corrected; total 3412-3519 mbar·L in two 1 L
  vessels at ~295 K = 139-144 mmol, inside the 125-170 estimate (11/1 design study); the cube/lines at ~2 mbar after
  03:33:28. Mixing check: bottle + ballast at 16:03:23 gave Setra #1 1723 / bottle 1661, consistent. The 16:04-16:10
  reading (610-705) was still rising, and the shut-off chamber rose to 830 by 16:27, so it was the condensate's
  temperature (157-159 K by Clausius-Clapeyron, 9-11 K under the coldest wall RTD; usually 5-7), not the inventory.
  Prediction written on the page: the chamber settles near last night's 1120-1137 mbar true as the lagging parts warm.
  At 16:32:59: 1096.45, ~10 mbar/min and slowing. Check the prediction when it settles. Assumptions to confirm: the
  bottle and ballast volumes (1 L each, from memory) and room temperature.
  ~16:38: Siddhant asked whether to open the ballast (a manual valve is shut; the ballast pneumatic reads open); I
  gave no valve advice and explained the liquid amount. Control advised opening it slowly, back to Lucas's
  all-valves-open plan (13:59), keeping Setra #4 > ~1000 mbar while the near-empty ballast (~70 mbar, control's
  estimate) fills; expects 1120-1140 after. Chamber 1117.19 at 16:36:39, ~3 mbar/min (prediction 1120-1137 holding so
  far). On the page: a nested line and a "Ballast advice" control note. Next: the ballast opening and where the
  chamber settles; then the second chart (from 16:10).
- **Done 11/4 ~16:40: ballast opened (Siddhant: "ballast fully open")** - every valve open again. Fill csv: Setra #4
  1120.53 at 16:37:31, falling from 16:37:33, 1049.38 at 16:38:20 (the csv ends there; control's 1050 level). Slow
  record (saved 10 min as `data/slow_history_20261104_1639_10min.json`): Setra #1 bottom 1007.9 at 16:38:59, 1008.4
  at 16:39:24. The test written on the page: back to ~1120-1140 if liquid remains (my accounting 10-20 mmol with
  every valve open), stays ~1010 if the cube ran dry. Check it next; then the second chart from 16:10 (data: fill
  csv to 16:38:20, then the slow record - save a 2 h slow history before 18:10 to cover from 16:10).
  ~16:40, Siddhant: "liquid is boiling" - liquid remains (test answered on the "dry" side: no). Setra #1 bottom
  1006.4 at 16:39:38, 1010.8 at 16:40:13, turning up. On the page (glance + nested line). Still to check: whether it
  climbs back to ~1120-1140; a boiling picture if control captured one.
  Control (~16:41): Setra #4 minimum ~1009.9 at 16:39:39 (Setra #1 1006.4 at 16:39:38), 1013.0 at 16:40:03; walls
  170.30 / 168.58 / 170.87 at 16:40; control dates the ballast opening ~16:37:40 (the fill csv's first drop is at
  16:37:33-35, kept on the page). p_backup_bottle (control calls it the ballast gauge) sat at 71.1 throughout: not on
  this path, or stuck - which gauge it is stays open. Page switched to Setra #4's minimum.
  Control (~16:42): recovery confirmed on the fill csv (restarted ~16:40:10, same file): 1016.38 (16:40:15), 1025.97,
  1036.0 (16:40:52), 1042.47, 1048.27 (16:41:32), 1054.74 (16:42:02); ~30 → ~18 mbar/min. The tree reading now flips
  between ~141 and ~145 K several times (16:40:32-16:42:02), not one sample: like the 11/3 ~02:17 tree jumps; the
  chart's 3-point median won't remove runs of them - check before the second chart. Page line updated.
  Control's top-down quick looks: 16:42:09 "boiling" (78.7/pair, 198 recurring), 16:42:18-38 none. Viewed both
  frames: at 16:42:09 events also fall in the dark below the window (bottom of the frame), so a scene change is
  likely for that look; the 16:42:18 frame shows a calm, dim disc with interference rings. Not put on the page as a
  picture (misleading); one nested line with the caveat and the paths. Boiling stands on Siddhant's sighting (~16:40).
- **Done 11/4 ~16:48: a sphere, recorded from 16:45:27** (Siddhant in the scribe's chat ~16:46: "ive started
  recording a sphere just fyi"). `xsphere-camera-dock/recordings/cs165mu_20261104_164527_107666.mp4`, 608 MB by
  16:46:47 (~7.6 MB/s); sidecar not written yet (camera unknown until it closes). C: 89 GB free (~3 h at that rate).
  No AI burst in aic_writes (thermostat pulses only: 16:20:37-16:22:04, 16:34:32-16:37:18, 16:45:57-16:46:14). Chamber
  1089.09 true at 16:46:48. On the page: glance line, a "A sphere" bullet. Open: when and how the sphere was made
  (burst by hand? time?), which camera, the sphere's size; where the chamber settles; the second chart (from 16:10)
  should now run to the sphere.
  Control (~16:49): the recording is the closeup (zelux-32943), "high", 1.2 GB at 16:48:07 (~7.5 MB/s, ~27 GB/h); C:
  94.9 GB free (my df's 89 is GiB), ~3.3 h before the recorder's 5 GB floor. Glance 16:48:11 (control's tool-results
  `mcp-xsphere-blob-1793828891775-up96ag.jpg`): small dark sphere below the trap's lower edge, right of centre, on the
  closeup strip; wide too dim. Page bullet updated. Picture for the page: take frames from the recording once it
  closes (sidecar), with a size.
  Siddhant (~16:50): "front cam. hand nebulized" - the recording camera is the one they call the front cam (control:
  the closeup, 32943); the sphere came from a hand burst, time not logged. On the page.
  Control (~16:53): `runs/sphere_gone_watch.py` from 16:51:45 (closeup every 2 s, sphere_size.py detector, d >= 5 px,
  q >= 0.4, near last position; gone after 30 s of good frames; then POST record/stop on zelux-32943; pictures and
  log `runs/sphere_gone/watch_20261104_165145.csv`). Sizes: 7.9 px (16:51:35, x 1148 y 204), 9.2 px (16:51:45, x 1068),
  7-9 px after; bigger at 16:48. On the page as a control note. Next: the stop time, the sidecar, frames + size trend
  from the recording (and the watch csv) for a sphere picture.
- **Open 11/4 ~16:58: is the long-lived sphere a core (dust) or xenon in saturated vapour?** (Siddhant asked: "the
  sphere size seems to not have changed in the last few minutes, we expect them to evaporate ... is this indicative
  that this is dust or something else acting as a core"). My answer: the size can't tell - the closeup is 0.79 µm/px
  (sidecar um_per_px, maxzoom), sphere_size.py's floor is ~12 px (~9.5 µm) and a vanishing sphere reads ~7 px; the
  watcher's 9.2 px (16:51:45) → 6-7 px (16:56) is the blur. But a speck lingering minutes is itself notable: heat-
  conduction-limited evaporation t = rho L r^2 / (2 k dT) (rho 2940, L 96 kJ/kg, k 3.2e-3) gives ~1.1/dT s for r 5 µm,
  so pure xenon needs dT of a few mK to last minutes; earlier lifetimes (<1-17 s) fit dT ~1-2 K. Two readings: (a) a
  non-volatile core (the 11/3 sphere survived a pump-down and 10 h at high vacuum unchanged, unlike 10/29's spheres);
  (b) near-saturated vapour at a trap still cold from the morning (it lags on its washers; P still rising). Tests: the
  recording once it closes - d^2 slope while d >= 12 px (16:45-16:51) and the speck's darkness after (darkness tracks
  cross-section when unresolved); and whether it survives as the trap warms. Do the recording analysis when it closes.
  ~17:03 Siddhant: "can you stop the recording and take lower frequency images or video? what do you recommend?"
  Relayed to control to execute (it runs the cameras and the watcher). My recommendation: stop the closeup recording
  (8.1 GB at 17:03) so it can be analysed; then cam_schedule.py stills every 5 s at full resolution + a 20 s video
  every 15 min (~5 GB/h; C: 82 GB free); keep the closeup's exposure, gain and light fixed (darkness test); repoint
  the sphere-gone watcher to touch runs/cam_schedule.stop. Next: analyse the closed recording.
- **Done 11/4 ~17:15: the sphere left a solid core (fig40)** - answers Siddhant's ~16:58 question. Scanned the
  closeup recording (cs165mu_20261104_164527_107666, 103 fps, 0.79 µm/px; camera dropped 105 frames, encoder 0) every
  0.25 s with sphere_size.py's find_band / contrast / blobs / measure (`runs/labbook_20261101/scan_sphere_core_1104.py`;
  outputs in `data/sphere_core_*`). Track 4348/4420 frames. 16:45:27-16:47:56: 25-32 µm, four 1-2 s backlight
  dimmings (band median < 158 vs 163: 39.4-41.2, 83.5-85.9, 88.6-89.6, 149.1-151.1 s) each followed by a size step up
  (merges; likely hand-burst mist), d² slopes between them -2.1/-2.7/-3.1 µm²/s; after the last, -4.4 then -6.5
  µm²/s; d < 12 px at 313.8 s (16:50:41), < 9 px at 339 s. Then a speck: d 6.5-7 px (blur), peak contrast -0.16 to
  -0.20 steady (10 s medians), drift x 1078 → 1012 px. Control's stills watcher found it in 112/112 looks to 17:13:35.
  Same as 11/1 12:39 (solid core, ~8 µm, 12 min) and 10/28 12:33 (particle 20 min). Chamber reached 1129.7 at 17:06
  (my 1120-1137 prediction held). On the page: glance item "A solid core", new H3 "A hand-nebulized sphere left a
  solid core (16:45-17:04)" with fig40 (upload 40ef784a-a314-81fc-b6f1-00b2be068728), verdict, 5 bullets; the warm-up
  H3's sphere bullet points to it; the prediction marked borne out. Open: what the cores are; the fill chart from 16:10
  (fig39 covers to 16:10:20).
- **Done 11/4 ~17:17: settled, no liquid on the bottom, bottom setpoint 167.9 K, stills only** (control ~17:15).
  Checked: fill csv 1128.56 (17:05), 1130.35 (17:07), 1132.13 (17:11), 1133.25 (17:13); aic_writes 17:12:23
  set_heater_setpoints bottom 167.9, reason "Siddhant (operator): drop the bottom slightly...", confirmed (control
  said 17:12:21); cam_schedule 1712 log start 17:12:35, no videos. Siddhant: "i did a test on the nebulizer and there is
  no xe at bottom"; control's accounting ~92 + ~38 = ~130 of ~140 mmol gas, ≤ ~10 liquid (agrees with mine, 10-20).
  Note for Lucas: the heater setpoint was at Siddhant's word (the working agreement says heater setpoints at Lucas's
  word) - recorded as is. On the page: glance, a warm-up bullet, two control notes. Next: where P settles and the 1 s
  burst result.
- **Started 11/4 ~18:05: Siddhant's pump on a large sphere** (control ~18:02: "holding large sphere going to pump on it
  cryopumpin main bottle and then will toggle its pneumatic valve. thepneumatic is closed right now"). Saved the slow
  record 16:01:46-18:01:40 as `data/slow_history_20261104_1802.json` (covers the fill from 16:10 for its chart; Setra
  #4 is only in the fill csv). Found: the speck held to ~17:32 (watcher 170419 d 6.8-9); from 17:32:45 new spheres
  (bursts; d up to 85-93 px); recordings 175400 (63.3 s, closeup) and 175506 (running, 2.9 GB at 18:01); slow record
  ballast pneumatic shut 18:00:25, XV2 open 18:00:30; the fill csv restarted 18:01:28 (gap ~17:35-18:01). Not yet known:
  the 1 s burst after the 17:12 bottom drop and its result; how many bursts 17:32-17:55. On the page: glance item, new
  H3 "Pumping on a large sphere (from 18:00)". Next: the outcome; analyse the recording when it closes (size vs time
  through the pump, as 10/28 and 10/29).
- **Done 11/4 ~18:20: the pump on the large sphere (fig41)** (control ~18:05: "the sphere fell out" at 18:02:10).
  Scanned the closeup recording cs165mu_20261104_175506_145820 (17:55:06-18:02:22, 436 s, 25 camera drops) from 280 s,
  every 5th frame: the sphere 66.3 µm (17:59:46) → 51.6 µm (18:02:08), d² slope ~13 µm²/s. Full-rate frames: the view
  hazes at 18:02:09.43 (band median 168 → ~80 in 0.3 s; second dip 18:02:12.3; clear by ~18:02:14); the sphere still
  in place and ~same size at 18:02:10.95, gone at 18:02:11.64; no sphere to 18:02:22. Control's "18:02:10" was the 2 s
  csv; the haze puts the opening at ~18:02:09. The stills watcher's later 9-12 px blobs at y ~110 are the trap edge.
  Gas (fill csv): bottle 708 (18:01:28) → 2.4 (18:02:06, XV2 open from 18:00:30); pneumatic read open 18:02:10, shut by
  18:02:18; chamber 1106.3 → 720.2 → 573.2 (18:02:18) → 620 (18:02:39) → 692 (18:04:05); XV2 shut 18:02:59. Saved:
  `data/pump_scan_20261104_1755.csv`, `pump_track_20261104_1755.json`, `pump_frame_20261104_1755_*.png`,
  `pump_haze_20261104_1802.csv`. On the page: H3 retitled "Pumping on a large sphere (18:00-18:03): lost when the
  chamber crashed", fig41 (upload 40ef784a-a314-81a7-9bbb-00b287d73981), verdict, 4 new bullets, Data; glance line.
  Open: swept out or evaporated (the haze hides it); the 17:12 test burst; bursts 17:32-17:55; the 17:54:00 recording.
- **Done 11/4 ~18:15: "Pumping on sphere" subsection, at Siddhant's request** (relayed by control: "all of this should
  be in a "pumping on sphere" subsection in notebook"). Renamed the H3 to "Pumping on sphere (17:32-18:10): the large
  sphere lost when the chamber crashed" and the glance item; added Siddhant's answers ("we were able to nebulize
  consistently after the sp drop", "too many bursts didn't count", "yes short was mine") and a "Re-equalized" bullet:
  bottle 2.4 → 1652 (18:04-18:08), chamber 689 → 795 shut off, bottle pneumatic read open 18:08:58 (control ~18:08:50),
  chamber 1177.85 → 1136.15 (18:10:27). The warm-up bullet's "a 1 s burst to follow" now carries the result. Disagreed
  with control's "more liquid will sit in the cube": the ballast was shut at 18:00:25 holding ~1105 mbar (its usual
  share), so about the same liquid as before the pump. Next: where the chamber settles.
  ~18:12: control accepted the ballast correction (and is correcting what it told Siddhant). Siddhant ~18:10: "i am
  recording a sphere but unfortunately we have developed a miniscus"; recording cs165mu_20261104_180953_256715 (from
  18:09:53, 0.70 GB at 18:11); control's glance 18:10:54: bright curved band along the gap's top edge + a sphere near
  the bottom; wide: a large dark disk. Control's reading: condensate on the lagging trap from the 1178 surge; offered a
  bottom drop to 167.6 (Siddhant's call). Chamber 1135.25 (18:10:31) → 1132.58 (18:11:31). On the page as a bullet in
  "Pumping on sphere". Next: whether the meniscus clears, the bottom drop if taken, the recording (picture of the
  meniscus when it closes).
- **Done 11/4 ~18:35: Siddhant's section with Attempt 1 and Attempt 2** (control relayed: "have a section for me that
  does attempt 1, attempt 2 as sub sections. this is all for the siddhant pumping down part"). Restructured in one
  update without touching fig41's block: H3 "Siddhant's pump-downs on spheres (17:32-18:26)" with an intro; H4 "Attempt
  1 (17:32-18:10): a 52 µm sphere, lost when the chamber crashed to 573 mbar" (the old content); H4 "Attempt 2
  (18:11-18:26): a 100 µm sphere, lost in a deeper crash; then a stall below the triple point" with fig42 (upload
  40ef784a-a314-81b1-aaee-00b21647fcd3); section-level "Against 10/28 and 10/29" (10/28: 3.5-6 mbar/s, gone 21/28/28 s)
  and "For next time" (control's suggestion). Glance item and the warm-up pointer renamed. Attempt 2 checks: XV2
  18:11:58-18:13:55 (control listed only 18:15:48-18:17:04) and 18:15:48-18:17:04; haze began 18:17:04.5-05.0 (pneumatic
  read open 18:17:06, shut by 18:17:15); chamber 1131.9 → 645.2 → 384.7 (Setra #4 frozen 384.74 for 10 s, Setra #1
  382-392); sphere faint to 18:17:07, gone by 18:17:09, none to the recording's end 18:17:16.8; the large sphere ~100-104
  µm by its dark silhouette (128-132 px; the band detector missed it at the edge), small droplet ~25 µm; stall 554-558
  (18:22-18:23); reopen 18:23:38 → 1167.8 (18:23:47) → 1126.6 (18:25:44). Before the pump the view hazed and cleared
  every ~10 s (18:16:24-18:16:58), probably bursts. Data: `data/pump2_frame_20261104_*.png`, `data/pump2_haze_20261104_1817.csv`.
  ~18:40 (control, for Siddhant): each attempt now opens with a "Long video:" line (full path, closeup 32943, high,
  ROI [0, 464, 1440, 336], times, frames, size, camera drops, sidecar files): Attempt 1
  cs165mu_20261104_175506_145820.mp4 (+ the short 175400 one), Attempt 2 cs165mu_20261104_180953_256715.mp4. The
  meniscus bullet moved from Attempt 1 to Attempt 2 (it formed after the 18:08:58 refill; control's correction);
  titles now Attempt 1 (17:32-18:09), Attempt 2 (18:09-18:26); Attempt 2's "Before it" renamed "Before the pump".
  Checked sidecars: 175400 63.3 s, 6534 frames, 0.46 GB, cam drop 10; 175506 436.1 s, 3.25 GB, cam drop 25; 180953
  443.5 s, 3.16 GB, cam drop 37; all encoder 0.
  ~18:32 (control): after the 18:23:38 reopen the chamber eased 1167.4 → 1129.0 (18:25:22) → 1120.5 (18:28:04) →
  1117.6 (18:29:25) → 1113.4 (18:30:46, fill csv); the bottle pneumatic shut at 18:27:11 (fill csv; control "~18:28");
  ballast shut. Glance 18:29:35: the closeup gap clear (no meniscus, no sphere), top-down a bright rippled disc. Added
  to Attempt 2's Re-equalized bullet and an "After" bullet. Next: where it settles.
- **Done 11/4 ~19:05: "After the attempts" H4 with fig43** (control ~19:02). Checked on the fill csv and a new 40-min slow
  record (`data/slow_history_20261104_1903_40min.json`): bottle pneumatic 18:32:14, ballast 18:32:47 (all open);
  chamber 1110.5 → 1047.8 (18:35:02) → 894.8 → 815.0 (18:37:01) → 695.9 (18:37:49); csv gap to 18:45:43; chamber flat
  410-413 from ~18:41 to 18:59 with the bottle ~360-379; Setra #1 167 → 155 (18:42) → 1011 (18:45:27) → **1766.0 flat
  18:45:57-18:58:58 = the gauge's ceiling** (control quoted "1128-1766" as readings): the lines + ballast were above
  1766 by an unknown amount - burst-disk ratings still unknown (main bottle 50 psi ≈ 3447 mbar; ballast's smaller).
  No valve change logged 18:32:51-19:03, so the chamber cut-off at ~18:41 and reopening ~18:59:25 were by hand
  (inferred). Re-equalized: chamber 822.3 (18:59:36) → 1127.5 (19:00:26) → 1147.1 (19:00:47) → 1131.7 (19:03:09).
  On the page: new H4 "After the attempts (18:32-19:03)..." with fig43 (upload 40ff784a-a314-81c0-b5be-00b2d5da4d04),
  section and glance ranges to 19:03.
- **Started 11/4 ~19:15: "Fewer drops after the refill; the bottom down to 167.6 K"** (control ~19:14). Siddhant ~19:05:
  "when i nebulize i get a mist but not as many drops in the trap as usual. any idea for why?"; their reading "the trap
  has likely thermalized ... likely the film at the bottom is too thin". Checked: aic_writes 19:13:05
  set_heater_setpoints bottom 167.6 (control said 19:13:03), reason "Siddhant (operator): lets drop slightly...";
  chamber 1147.07 (19:00:47) → 1124.32 (19:05) → 1118.75 (19:11:28); dew points 166.85-167.31 by my liquid C-C.
  Control's superheat comparison quoted as theirs. On the page: new H3 (text only so far, "results to follow") and a
  Control note. Again a heater setpoint at Siddhant's word (Lucas's agreement says his word) - recorded as is. Next:
  where it settles, the bursts' result; a picture when there is one.
  ~19:27 (control): Siddhant's 19:16:10-19:25:39 closeup recording (cs165mu_20261104_191610_112660, 3.65 GB) was moved
  to the Windows Recycle Bin at his word ("delete the last recording i just did it was a waste of time"). Do not
  reference it on the page (it never was).
- **Done 11/4 ~19:32: back to Lucas's standard setpoints** (control). aic_writes: 19:29:11 bottom 167.9 (Siddhant:
  standard conditions), 19:29:41 top 170.0 / bottom 168.3 / nozzle 170.75 ("return to Lucas's established trapping
  setpoints"), both confirmed (control said 19:29:09 / 19:29:39). Chamber 1116.7 (19:20) → 1110.3 (19:25) → 1106.5
  (19:30). On the page: the "Fewer drops" H3 retitled (to 19:30), "Results to follow" dropped, "no result at 167.6 K
  was reported" + a "Back to the standard setpoints" bullet; a Control note. Next: where it settles; Siddhant's bursts
  at 168.3 (no xenon on the bottom at 17:09 at this setting).
  ~19:35 (control): Siddhant's 19:31:09-19:33:35 closeup recording (cs165mu_20261104_193109_814552, 0.95 GB) also moved
  to the Recycle Bin at his word ("delete the last recording i just did again"). Never referenced; don't.
- **Done 11/4 ~19:55: Attempt 3 (fig44)** (control ~19:47: "sphere is gone"). Recording cs165mu_20261104_193721_925423
  (19:37:21.9-19:46:30.1, 548 s, 56,615 frames, cam drop 35, 3.35 GB) covers it. Measured by dark silhouette vs the
  empty end-of-recording background (threshold 0.72, haze-scaled), every 3rd frame, search kept inside the band (a
  first pass jumped to noise at y ~312): ~120 µm 19:45:48-19:46:00 (merge 108 → 120 at 19:45:45-46); 117 (19:46:04),
  101 (19:46:08), then clear view 94 (:10), 83 (:12), 62 (:14), 46 (:15), 20 (:16), gone 19:46:16.5; drift ~190 px
  (~150 µm) left. Band brightness only 104 → ~85. Gas: fill csv to 19:46:04 (duplicate rows from ~19:45, then ends);
  control's Setra #4 readings after (609 at :11 ... 13.8 at :33) quoted as theirs; slow record S1 1163 → 23 by
  19:46:37. XV2 19:39:10-19:40:31 (92 → 2.4); bottle pneumatic read open 19:45:54; hand valve cracked ~19:46:00.
  Thermostat stopped 19:46:22 (108.2 < 150), 30 pulses. On the page: H4 "Attempt 3 (19:37-19:47)..." with a Long
  video line and fig44 (upload 40ff784a-a314-8166-8d51-00b2c1aeb378), after "After the attempts"; section range to
  19:47, intro, comparison and glance updated. Data: `data/pump3_frame_*.png`, `pump3_track_20261104_1945.csv`,
  `pump3_haze_20261104_1946.csv`, `slow_history_20261104_1947_20min.json`.
  ~20:00 Attempt 3 measured further (control asked; Siddhant: "the sphere didnt fall out from being knocked out it just
  shrank to a really small size and fell out"). d² slopes (silhouette width, every 3rd frame): before +30 µm²/s
  (-12..0 s, flat); -165 (0-4 s), -815 (4-8), -1099 (10-12), -1487 (12-14), -1741 µm²/s (14-16) = -264 ... -2785 px²/s;
  10/28 under pumping 81-259 px²/s (page; 51-162 µm²/s, same 0.79 scale); attempt 1 ordinary 13 µm²/s. Full rate
  19:46:15.5-16.7 (0.8 threshold): area 1645 → 232 px² in place (x ~1100, y ~190) by 16.27; then x 1125 → 1142 → 1164
  in 0.1 s (~300 µm/s), w 23 → 19 → 14 px, gone at 16.42. Pressures: fill csv only to 19:46:04 (1034.4), then
  control's readings (609 at :11, 374 at :14, 256 at :18). On the page: a "How it left" bullet, the verdict (gone
  19:46:16.4, left at ~15-18 µm), the sphere bullet, the glance line.
  ~20:02 (control): re-equalized after attempt 3. Fill csv: 19:50:03 chamber 2.45, bottle 2.8 (all in the bottle);
  bottle 617.7 (19:55) → 1764.6 (19:58:10) with Setra #1 at its 1766.03 ceiling (lines ≈ bottle × 1.045 ≈ 1840);
  chamber opened ~19:58:17: 344.6 (19:58:18) → 1200.4 (19:58:36) → 1192.8 (19:59:00) → 1188.1 (19:59:23).
  Thermostat restarted 19:58:32 (setting A, 150-1400, 115 min); pulse 1 19:58:55-19:59:23 (29 s, tree turned 156.45,
  peak 159.35). On the page: a "Re-equalized" bullet in Attempt 3, ranges to 19:59, a Control note. Next: the settle
  toward ~1120-1130.
- **Done 11/4 ~20:30: Siddhant signed off (~20:25); Lucas is the operator again; the night hold.** Siddhant: "I'm going
  to sign off. hold the system at this "trapping condition" for lucas. please make sure to stop listing me as the
  operator after this message for the scribe". Checked: thermostat stopped 19:59:39 ("heaters disarmed"), restarted
  19:59:58 (150 min); pulses 1-5 20:00:16-20:24:37 (tree 159-161 K, cooling after pulse 4 to 153); chamber 1180.8
  (20:05) → 1197 (20:25) → 1194.4 (20:26:37); bottom 169.5-169.65 on 168.3, heater 0 %. The arm renewal (19:59:40-44,
  to 03:59) is not in aic_writes - who renewed it is not recorded (Lucas owns the arms). Keeper: runs/thermo_keeper.py.
  On the page: day intro (Siddhant 16:03-20:25), glance item, new H3 "Holding at my setpoints for the night (from
  20:25)", Control notes (Arms renewed, Operator, the earlier Operator note ends at 20:25). Memory note on Siddhant
  updated. From now on: no Siddhant as operator.
- **Done 11/5 ~02:15 (overnight, on the 11/4 page): the night hold settled; Lucas's hand growth cycles; the AI's
  cycles begun.** Lucas asked the scribe to "watch what me and the ai experimenter are doing and document it".
  Hold: chamber 1194 (20:26) → 1140 (20:40), then 1115-1141 true (median 1128) 20:45-01:53; walls top 169.3-170.8,
  bottom 167.6-169.1, nozzle 170.1-171.4. Thermostat run ended 22:30:00 (16 pulses), keeper relaunched 22:30:18 (310
  min). Pulse 11 (00:54:27-01:00:29) hit the 6 min cap, tree 146.0 → 149.0 (no LN2); pulse 12 (01:04:32, tree 150.1)
  closed on the probe in 247 s; tree 140.9 by 01:55: a fresh dewar ~01:00-01:04? asked control, open.
  Hand cycles (runs/grow/grow_*.csv; journal has no burst entries for them): 74 bursts 01:53:40-02:02:36; droplets
  after 7/9/12 lost; a sphere from burst 25 held through 48 bursts, 60-70 µm from ~01:58 (watcher rim 64-75,
  sphere_size half-contrast 57-62 then 68.6 at 02:02:32); clear 02:02:32.9, gone 02:02:33.9 (~0.4 s into burst 74,
  3.0 s); burst 74 left a 25 µm droplet, d² -12 µm²/s, below resolution 02:03:30. Lucas's method and words relayed by
  control. AI: armed 02:07:39 (60 min, ≤3 s, 300 s, 4 s gap); runs/grow_drive.py 02:08:58 (2.0 s, ~8.7 s cadence);
  a sphere held from AI burst 22 (02:12:07); stop file 02:14:49 after 41 bursts (held 20, ~57 µm); second run
  02:14:55 (drive_20261105_021455.csv), the sphere carried over: why restarted? asked control. Page: fig45 (upload
  40ff784a-a314-8106-add9-00b26a78858c), H3 "Growing a sphere by nebulize-wait cycles (from 01:53)", two hold bullets,
  glance (hold line + growing item), Control notes (thermostat relaunch, stills, growth watcher, AI arming, AI cycles).
  Verified: 184 images, toggles 246/246. Next: the AI run's outcome (fig46), then update "Under way".
- **Done 11/5 ~02:25: the AI's growth cycles (fig46); the hand run corrected.** Runs (control restarted the driver
  to shorten the off time; the panel's 4 s gap counts from the capture's end): run 1 02:08:58-02:14:52, 41 bursts,
  6.6 s off; run 2 02:14:55-02:16:10, 9 bursts, --off 1.5 (no effect); run 3 02:16:14-02:18:15, 16 bursts, --post
  0, 5.4 s off. 66 bursts, 132 s of 300. Sphere grew 34 → 53 µm rim over AI bursts 21-26, held at 47-52 µm
  half-contrast (run 1), 48-50 (run 2), 47-50 (run 3): the shorter gap did not raise it. Clear 02:17:44.9, gone in
  run 3's burst 13 (on 02:17:45.0; watcher frame 02:17:45.6, hazed still 02:17:45.9), a 24 µm droplet left, gone
  after 02:17:52.4; bursts 15-16 left ~25 µm droplets. Hand run corrected: flat 57-59 µm half-contrast 01:58-02:00:30,
  then 61 (02:01:30) and 68.6 (02:02:32), coinciding with the chamber 1127 → 1131 in pulse 16 ("grew no further"
  replaced). Control: the restarts were its own call; the dewar ~01:00-01:04 is inferred, it will ask Lucas.
  Page: AI H4 retitled and filled (fig46), hand verdict and "Flat, then growing again" bullet, glance item, Control
  note. Verified 185 images, toggles 246/246. Open: the dewar; what next (arming to 03:07, 168 s budget left).
  ~02:30 (control): the gap dropped as the explanation; regrowth to be written as coincidence (4 mbar = 0.06 K dew
  point vs ~1.3 K bottom superheat). Rechecked: hand all 74 bursts median 1.8 s on (0.8-3.5) / 4.9 s off; after the
  catch (25-74) 2.0 / 5.1; flat stretch (43-73) 2.1 / 4.9. Sphere x (watcher, full-res px): hand 1094-1138 (median
  1124), AI 1099-1112 (median 1106), not control's ~1070 (only the AI's early droplets): told control. Page: the
  "Against my run" bullet (both counts, untested differences), coincidence sentence in the hand "Flat, then growing
  again" bullet. fig46's legend says "median 5.2 s off" (bursts 27-74 from one file); text says 5.1 (25-74).
- **11/5 02:26-: two-phase AI run (in progress).** Lucas re-armed 02:26:06 (60 min, ≤5 s, 300 s, 2 s gap); his
  pacing words (~02:25) and the re-arm are on the page. runs/grow_drive.py --two-phase from 02:26:38
  (drive_20261105_022638.csv): catch 3 s bursts 1-4 (25 → 49 µm), grow 2 s; that sphere gone after burst 6
  (02:27:19, 2nd grow burst); caught again bursts 7-9, held from burst 10 (02:27:46, 41 µm), 55-60 µm by 14-19.
  Control's 30 s recordings 02:28:08 (closeup 338945, wide 377814) of grow bursts 13-16, to see burst-onset knock-out;
  Lucas ~02:27: "you should continue to improve your modelling ... You should improve on my abilities to form a
  droplet." → runs/grow_model.py. Control notes added. TODO when the run ends: H4 "Two phases, as I pace it" with a
  figure (fig47), the 02:27:19 loss timing checked, Lucas's 02:27 quote, grow_model results if reported.
  02:30:08 stop after two-phase burst 29 (sphere ~60 µm held 20; budget 235). New run 02:30:14
  (drive_20261105_023014.csv): 3.5 s bursts at the held sphere, ~7 s apart: 56.5 → 68.0 µm over bursts 1-6; burst 7
  (watcher 176) ON 02:30:57.4: sphere there in the ON frame (67 µm), gone at 02:30:58.4 (1.0 s in). A new ~37 µm
  droplet after. 4th big sphere lost in a burst's first second (02:02:33, 02:17:45, 02:27:19?, 02:30:58).
  Loss timings checked on the 1 Hz stills: 02:27 (two-phase burst 6, 2.0 s, ON 02:27:14.8): still in place (hazed) at
  02:27:15.9, gone 02:27:16.9 → lost 1.1-2.1 s in, NOT the first second. 02:30:58 (3.5 s run burst 7, ON 02:30:57.4):
  gone in the 02:30:57.9 still (0.5 s in). Runs: two-phase 02:26:38-02:30:10 (29 bursts, watcher 141-169, 2-3 s on,
  off median 5.6); fixed 3.5 s 02:30:14-02:34:03 (32 bursts, 170-201, off ~3.6; sphere 56.5 → 68 over bursts 1-6, lost
  burst 7; then 18-39 µm droplets, none held); two-phase-b 02:34:09-02:35:41 (15 bursts, 202-216, grow off 0.5 s, off
  ~3.6; nothing held ≥40). Recordings 02:31:37.06-02:35:42.0 (closeup 054096, 25,304 fr, 6 dropped, 362 MB; wide
  099113, 8,524 fr, 3 dropped), stopped by hand. Control's runs/track_rec.py (02:36) tracks losses in recordings.
  Budget left 84 s at 02:35:41. STILL TO WRITE: H4 for 02:26-02:36 with a figure. Lucas then asked (02:37) about the
  11/4 afternoon solid-xenon sphere (realigned laser, beam blocking, chopper ring-up, fell out, self ring-up).
  ~02:40 control's model (runs/grow_model.py, 155 bursts with clear stills: 68 Lucas, 87 AI): survival ~95 %/burst
  for ≥25 µm, independent of burst length (0-1.5 s 8/8; 1.5-2.5 s 106/112; 2.5-3.6 s 14/15) and of the off time;
  <35 µm ~86 %. Shrink between bursts d² ~ -16 µm²/s at 12-35, 35-55, 55+ µm, so evaporated volume per cycle ∝ d,
  one 2 s burst adds ~one 22 µm droplet: growth stalls 55-70 µm. 3.5 s grow bursts broke the plateau (57 → 68 µm in
  6), lost at burst 7. Then 3.5 s catching (02:31-02:34) and a size-dependent policy from 02:34:09 (3 s catch, 2 s
  under 50 µm, 3.5 s above): nothing past ~40. Paused 02:35:41, 84 s left. Mechanism (closeup 023137_054096, 36
  bursts, montage runs/grow/onset_loss_133.png): a 39 µm sphere still for 84 ms after ON, from +94 ms accelerates
  along +x (weak axis) to ~5 mm/s by +112 ms, the mist front dims the view +105-122 ms, swept out; the 55-60 µm sphere
  in 022808_338945 got the same +x kick (22-50 px) at +0.1 s each time; track_rec.py: three small-droplet losses at
  +0.08-0.11 s. Ideas: lower/ramped drive amplitude; fewer, longer bursts. NB my still check: the 02:27 loss was
  1.1-2.1 s in (still in place at +1.1 s), not at onset: tell control.
  ~02:48 control: thermostat stop (02:47:16, Setra #4 stale 45 s; XV3 closed) is Lucas's call to restart; second
  slow-control freshness blip tonight (02:18:14 burst refused "no fresh reading of p_xe_cube"). Two loss modes: onset
  kick +0.08-0.11 s (39 µm, 18 µm at 02:33:50/57, 38 µm at 02:35:37) and late swings (22 µm at +2.88 s, 29 µm at +3.71
  s; 02:27 at 1.1-2.1 s; 02:30:58 within 0.5 s). Lucas re-armed 02:42:59 (180 min, ≤10 s, 3000 s, 2 s gap); drive scan
  run_20261105_024654_ffe0 approved 02:47:50: three 2 s shots each at 10, 8, 6, 4 Vpp, back to 10; recordings
  cs165mu_20261105_024750_551688 (closeup) and _598008 (wide). Lucas disarmed the 02:26 arming at 02:42:32 (76 bursts,
  216 s).
  11/4 AFTERNOON (Lucas's request 02:37): QPD recordings picoscope-4824a/recordings/droplet_10_dC_VACUUM_* (Time attr =
  capture END; overnight2 ±1 V full scale, day1 ±2 V, chopper ±5 V; overnight2/day1 have A,B,C,F,G,H only). Findings:
  realignment 13:31:17-45 (QPD) = the page's 13:30:37-13:31:37 light move; beam blocks 13:32:11-16 (short), 13:33:59-
  13:34:06, 13:34:41-~13:37, 13:49:52-13:50:22 (wide, both QPDs dark); 13:44:20-13:46:20 only the F/G/H QPD dark (not a
  beam block); laser brighter in steps 13:51:30, 13:52:00. Chopper: light chopped from 13:53:01.225 at 20-23 Hz; ref E
  stops 13:53:03.20; chop period 50 → 154 ms (coast-down), blade stops in the beam 13:53:04.40. Wide (135246): sphere
  swings ~40 px up-right/back during the coast-down, last seen 13:53:04.12, absent 04.15-04.38 (lit) → fell out before
  the light went off. PAGE CORRECTION NEEDED (11/3 page, "13:38-13:59: the last recordings"): "13:53:01 the light went
  off" was the chopper starting; dark only from 13:53:04.4; the sphere was seen leaving. Wide x motion: 9.84 Hz peak =
  25.0 Hz aliased at 34.84 fps (QPD H 25.02 Hz at 09:45), steady 6-9 px rms 13:40-13:53; no growth found yet.
- **Done 11/5 ~02:56: the 11/4 afternoon solid-xenon sphere on the 11/3 page (fig47) + corrections.** The analysis
  session "Solid xenon laser analysis" (local_25fc9782-8690-4850-9d99-b4b9207c65ae, started by Lucas) does the QPD
  physics (25 Hz line width/Q, self ring-up, block pushes, chopper ring-up) and will send a package to publish in that
  H4 (its "Next" bullet). Open there: whether the 13:48 QPD step is motion out of the camera plane or sensitivity.
  STILL TO WRITE: the 02:26-02:36 AI runs (two-phase, 3.5 s, size policy) with control's model and two loss modes; the
  02:42:59 arming (≤10 s, 3000 s) and drive scan (02:47:50, run_20261105_024654_ffe0, 10/8/6/4 Vpp) and what follows;
  the thermostat stop (02:47:16, Lucas's call to restart).
  ~03:08 control: drive scan. Lucas: "Set 8 Vpp", "I want you to run your experiment", "you can add more voltages to
  the runs tab. Why not check a few voltages." Part 1 run_20261105_024654_ffe0 (approved 02:47:50): 10 Vpp ×3, 8 ×1;
  failed step 6 (02:48:39) "no fresh reading (≤15 s) of p_xe_cube", left at 8 Vpp. Part 2 run_20261105_024913_a655
  (approved ~02:49:49, done ~02:51:46): 8×3, 6×3, 4×3, back to 10; 2 s shots, pre 1, post 5. Mist (haze contrast)
  ~same 4-10 Vpp (closeup 25-28/25-26/23/27-28; qpdview 23-26/23-25/23-25/30-32). Droplets ~3 s after: 10 Vpp 16, 14, 8
  µm then empty; 8 Vpp_1 a 38 µm gone by next; 8 ×3 empty; 6 Vpp 25, 21, 30; 4 Vpp held 33, 31, 33 through all three.
  Onset kick inconclusive (small droplets; one ~10 µm loss at 10 Vpp +0.13 s). 4 Vpp: control proposed; Lucas approved
  run list run_20261105_025434_a7fe (10→8→6→4) on the Runs tab, applied by 03:03:08; offset -5 V, 113 kHz unchanged.
  Run 03:03:53: grow_drive.py --two-phase --catch-neb 3.0 --neb 2.0 --off 0.5 --grow-off 5.0 --measure 2.5 --post 0
  --max-bursts 60 at 4 Vpp (same policy as 02:26:38 at 10 Vpp); closeup recording cs165mu_20261105_030351_880808 (max
  480 s). LN2 hold restarted 02:49:20 at Lucas's word ("restart the hold", ~02:49), same settings, --minutes 50, to
  ~03:39. ~03:05 Lucas wants to go to bed; may hand over "if you think you have a clear plan", "to learn how to make big
  droplets with high success rate"; control proposed a plan to 06:00, asked him to re-arm heaters/LN2 (expire 03:59)
  and turn hand-over on; no answer yet.
  ~03:10 control: 4 Vpp = "no mist reached the trap" (open why; candidate: bottom colder after the hold restart,
  chamber 1137 at 02:51 → 1118 at 03:07, pool past a threshold for the weak drive). Lucas re-armed heaters and LN2
  from the Control page at 03:05:46 (to 11:05); bench re-armed 03:06:36 (600 min, ≤5 s, 3000 s, 3 s gap); hand-over
  on until 07:06. His words ~03:05: "I want to go to bed. I can hand over to you for some time, if you think you
  have a clear plan. I want to have you learn how to make big droplets with high success rate. Do you think you can
  do that? How much time do you need controls for?" After control's plan: "lets do it". Plan to 06:00 (no phone
  pushes): phase 1 is 10 Vpp catching normally; phase 2 grow-burst length and gap past the 60-70 µm stall; phase 3
  repeated trials (catch, grow to ≥80 µm, stop, let it evaporate, count success). Rules: LN2 hold restarts itself
  after a time-limit or stale-reading stop once Setra #4 is fresh 60 s (runs/ln2_keeper.sh, to 10:50); any other stop
  ends the experiment (nebulizer off, drive 10 Vpp); no setpoints, pneumatics or hand valves. At 06:00 bursts stop,
  drive stays 10 Vpp, LN2 hold continues. 03:07:37 run_20261105_030737_c9b4 drive 4 → 10 Vpp (auto-approved, hand-over).
- **Done 11/5 ~03:12: 02:26-03:06 written (fig48), the night hand-over H3 opened.** Run lists: 024654/024913/025434
  approved_by operator; 030737 "hand-over (operator)". NEXT: follow the night run (phases 1-3, to 06:00); fill "The AI
  runs the night" (under way) with results, a figure at the end; the solid-xenon analysis package when it arrives.
  03:10-03:15: mist probes (runs/mist_probe.py, 1 s bursts): 03:10:31 and 03:10:55 closeup no mist (2.5); 03:12:51 (filmed:
  closeup 279381 116 fps, two full-frame Zelux 277779/280583; note "Lucas: no mist means check the nebulizer for drum
  modes (too much xenon) vs none (too little). Full-rate topdown during a 1 s burst.") closeup diffuse mist 21.6, seen.
  Lucas ~03:14: cameras moved; the IDS cameras are now topdown (ids-4103060588, panel role "scatter") and side
  wide-field (ids-4103060615, panel role "qpdview"): the panel's role labels are stale. 03:14:57 1 s burst filmed on all
  five (c1285r12m_20261105_031457_529380/531138, cs165mu_..._524909/526719/528138, 5 s): closeup diffuse 21; side view
  hazes over the nebulizer 03:14:58.75-59.95, clear 03:15:00.96. Mist back between 03:10:55 and 03:12:51. Lucas still up
  at 03:14. TODO: control's verdict on drum modes; camera-role change in the night H3 + Control notes.
  ~03:18 control: Lucas to bed ~03:16; his words 03:12 (too much liquid, drum-mode check), 03:14 (cameras changed), 03:16
  (setpoints 160-180 K for tests; "make sure the scribe is documenting things"). Control: the panel's "topdown"/"wide"
  are beam images; its "pool"/"dry nebulizer"/"drum modes" remarks tonight were about a beam image: not carried. Policy A
  from 03:15:27 (catch 3 s; grow 3 s <45 µm, 5 s ≥45; shortest gap; ride stale 180 s). Plan: lower top/nozzle toward
  the bottom in steps (bottom coldest, nothing <163 K), measure shrink/growth per step, then trials; at the end Lucas's
  setpoints back, 10 Vpp, LN2 hold on (ln2_keeper.sh to 10:50). Page: night H3 updated (no-mist spell, cameras, bed,
  phase 2, plan). Memory: camera-roles-changed-1105.md.
  ~03:28 control: policy A (drive_20261105_031527.csv) trials: 1 caught burst 2, 34 → 62 µm, lost 03:16:53 on a 5 s
  burst; 2 up to ~70, lost 03:17:59; 3 caught 03:18:22 at 28 µm, held 42 bursts of 5 s (~10 s/cycle): 65 (03:19:15),
  81 (03:21:07), 89 (03:24:58), "97" at 03:25:39 is two touching spheres (b061.png 03:25:18: ~85 µm + ~32 µm) → call it
  ≈85-90 µm; lost 03:25:50, a 45 µm left, gone 03:26:08. Chamber 1132 → 1152 during policy A (~45 % duty); walls held.
  Stale blip 03:18:31 ridden (--ride-stale). Next: policy A for a success rate (survivors reaching ≥80 µm), then one
  setpoint test (top and nozzle closer to the bottom) vs this baseline.
- **11/5 ~03:25 Lucas asked: document the 11/3-11/4 night with the vacuum sphere** — his words: "there was also data
  from overnight, but the laser was partially blockedf, so there is less light. Look at that data too from the QPD. The
  first three channels of the scope are the QPD out of loop, so you can see common noise. There is a video wwhere I grow
  and grow the sphere and then cryopump out the xenon. There is a puff of the mist and then the droplet is there, adn
  starts evaporating. It evaporates and pops out of the trap for a minute then comes back in. It looks different than
  other trapped droplets of the same size. Then, we take data and I open the valve to the turbo and we pump to high
  vacuum (although at the sphere it is more like 10^-3 - this is the pressure this afternoon after we closed the valve
  to the turbo). We pump on the sphere overnight and in the morning do the realignment and a few measurements blocking
  the beam, then the chopper." Findings so far (closeup 032306): ~100 µm sphere at x≈1270 03:31:30-03:32:38 + small
  droplet x≈1065 (32 µm); puff 03:32:41.4-43.2 (band 107 → 86); chamber 1145 (03:32:40) → 797 (03:32:42) → 618 → 332 →
  248 (03:32:48) → 138 → 102 (03:32:52) → 2.45 (03:33:08) (hold_20261104_night.csv); sphere 78.5 µm 03:32:44.9 → 37.4 at
  03:32:47.7 (d² ~1700 µm²/s) drifting ~110 px left; 6-10 µm at 03:32:48.2; out of view 03:32:48.5-51.9 (3.5 s, not a
  minute); a ~10 µm speck enters from the right 03:32:52, settles x≈990 by 03:32:55 (dark speck with a bright centre),
  98 % present to 03:35:48, 97 % 03:36-03:40; 04:05-04:38 at x 1008-1019 (drifting right), detection falling 0.9 → 0.23
  by 04:37. QPD night light per file: data/qpd_droplet10_night_per_file.csv. Analysis session: 25 Hz = lab vibration
  (24.83/24.98 Hz); closeup ring-up ~22 Hz → 15.5 Hz; B/C dead. Page corrected (25 Hz bullet, ring-up, file length).
- **Done 11/5 ~03:32: the vacuum night documented (fig49) and corrected.** Closeup gap after the pump: 03:32:48.5-51.9
  only (Lucas remembers "a minute"); 03:46-04:02 the speck is blurred, not gone (in every frame checked); after the
  turbo it is a small sharp point. STILL OPEN: the analysis session's package (afternoon + overnight QPD physics:
  closeup ring-up numbers, block pushes, chopper ring-up, overnight lines/coherence with A) → into the 11/3
  "13:30-13:53" H4 and "The QPDs overnight" bullet; fig47's middle panel is flagged as a G operating-point step.
  NIGHT RUN: policy A trials continue (control); write the results into "The AI runs the night" when it reports.
- **Done 11/5 ~03:40: the analysis session's package is on the 11/3 page** (fig50-53, the physics H4, corrections).
  Open from it: the pump test for the 25 Hz lines (switch pumps off one at a time); the 22.3 Hz overnight line; the
  25 ± 0-3 Hz sidebands 09:00-11:00; K-Cube 69254645 X/Y not reaching the scope. NIGHT RUN: policy A stopped after 108
  bursts (03:31:42); no setpoint writes yet as of ~03:35; await control's report.
- **Done 11/5 ~03:42: Lucas's chopper runs and baselines (03:24-03:37) and policy A's trials** in the 11/4 night H3.
  Lucas ~03:31 "when the two spheres join and we have one big sphere I want to do some measurements, so stop
  nebulizing"; ~03:37 "okay, I'm done and going to bed. Goodnight - remmeber to tell the scribe about the chopper ruins
  and then the baseline runs fter (now)". From the scope captures (data/scope_20261105_0324_per_capture.csv): chopper
  run 1 03:25:30-03:26:13 (~20 Hz; blade parked 03:25:48-52, 03:25:57) during which the AI's ~85-90 µm pair was lost
  (03:25:50) - cause unclear (chopper or bursts); no chopper 03:26:13-03:34:37; chopper run 2 (empty trap) 03:34:38.8-
  03:36:31.5 at 20.0 Hz; unchopped baseline 03:36:33-03:37:29. Laser via D: 1.2 A (03:24:25-28), 2.0 A to 03:26:59,
  1.9 A from 03:27:00, sine 03:31:04-35, 2.0 A from 03:34:57. AI resumed 03:39:01 (drive_20261105_033901.csv).
  ~03:45 DAQ session's chopper timeline published (from E edges ±0.1 s): run 1 = five short runs 03:25:30.3-33.6,
  37.8-46.0, 53.8-55.1, 59.1-03:26:01.0, 03:26:11.0-12.4; no chopper 03:26:12-03:34:39 (laser 2.0 → 1.9 A ~03:27:00,
  Lucas); 03:31:05-35 = the DAQ session's MOD IN cabling test (0.5 Hz sine 1.8-2.0 A), exclude from baselines; run 2
  03:34:39.7-03:36:32.8 (113 s, 19.995 Hz; laser 1.9 → 2.0 A ~03:34:56); baseline 03:36:33-03:37:29 (56 s). Caveat: D on
  ±10 V → all files ±10 V, ~9 bits lost on A-C/F-H; D clips at 10.00 V at 2.0 A (169 files). My "1.2 A first two
  captures" was a clipped D: fixed. Also on the page: LN2 keeper relaunch 03:39:28 (431 min), refused close 03:39:54,
  retry 03:40:07; policy A resumed 03:39:01 (scope-aware pause); setpoint step 1 planned ~03:55 (top 169.5, nozzle 170.25).
  Open: blade position in the beam (ask Lucas if needed).
  ~03:50 setpoint step 1 (run_20261105_034745_d320, hand-over approved, 03:47:47-48): top 169.5, bottom 168.3, nozzle
  170.25; its settle step blocked bursts → control aborted the run after the set steps (setpoints stay); policy A
  restarted 03:48:30 (drive_20261105_034830.csv) = step-1 dataset, first ~15 min a thermal transient. Baseline at
  Lucas's setpoints 03:15-03:48: 7 trials, 2 reached ≥80 µm (≈85-90 and 83 µm, each held 43 bursts); the chopper-run
  loss counted apart. The 03:39 survivor reached 83 µm (control), lost 03:46:23 after 43 bursts. Control is writing
  runs/shrink_by_window.py (shrink rate by window). On the page (night H3).
  ~04:05 LN2 hold changed by the AI (control's own call at 03:59, no word from Lucas; to be put to him in the morning):
  tree reading = square wave locked to the bursts (pickup from the 113 kHz drive; ~153.9 K ~2 s after each 5 s burst,
  148-150 ~3 s into the next); setting A's 0.4 K drop fired on it → pulses 19/19/44 (probe)/23/19 s (03:39:48, 03:44:13,
  03:48:34, 03:53:23, 03:57:51; three first closes refused at ~6 s by the 10 s rule); tree 60 s mean ~147 → 151 K.
  Stopped 03:59:59 (XV3 shut), restarted 04:00:16 `ln2_keeper.sh none 1050 6`: only --drop 0.4 → 6 (close on probe or 6
  min cap); first pulse 04:00:42. Watch: tree well below 144 K or chamber falling → revert to 0.4 and lower burst duty.
  Logs: runs/ln2_pulses.csv, aic_writes.log, ln2_keeper_run1.log (03:39-04:00 console log overwritten). Step 1: sphere
  from 03:55:35 (46 µm) → 79 (04:00:10) → 81 µm at 04:00:38 (held 33). All on the page (night H3 + Control notes).
  FOR LUCAS'S MORNING: the AI changed his LN2 setting A (drop) overnight; ask him to review.
  ~04:16 STEP-1 BIG SPHERE (true history from snapshots, not the driver's log): caught 03:55:35 (46 µm); 79 µm 04:00:10,
  81 µm 04:00:38, 87 µm 04:01:45 (b095.png, a 26 µm neighbour), ~96-99 µm rim-to-rim 04:03-04:11; the driver's sizer
  logged false losses at bursts 118 (04:05:24, back at 119), 151 (04:11:03) and 184 (04:15:45) - the lost_b151.png
  picture and my snapshots at 04:11:30, 04:12:35, 04:14:25 and 04:15:52 show it still there, ~100-105 µm (~130-135 px)
  at x ≈ 1250-1305, with a neighbour growing 25 → 55 µm at x ≈ 1090-1125. After 151 the driver went back to 3 s
  catching bursts. Told control three times (no reply yet). Snapshots in the scratchpad (closeup_now*.png) - copy to
  data/ for the page.
  ~04:20 control confirmed: never lost; cause = grow_watch.find dropped blobs starting in the band's top 10 px; fix 04:17
  (drop only thin blobs <30 px tall at the top); driver + logger restarted (grow_20261105_041651.csv,
  drive_20261105_041811.csv), policy A resumed ~04:18 on the same sphere (101 µm at 04:18:17). Evaporation test at
  step 1 (04:17:5x-04:18:5x, no bursts 60 s): 110 → 104 µm, d² -13.0 µm²/s vs ~-16 baseline; chamber 1142-1152;
  runs/grow/evap_test_step1_0418.json. Reading: ~20 % less undersaturation; stall ∝ 1/K fits ~100+ vs 85-90 µm; n = 1.
  grow_trials/grow_model before 04:17 under-count big spheres (to be re-scored). ON THE PAGE (night H3). TODO at the
  night's end: glance line headline + a figure of the night run (trials, step 1, evaporation test).
  ~04:40 control: its 04:00 LN2 change (drop 6) more than step 2 caused the flood: probe-closed pulses 04:05:09-04:08:10
  (3.0 min), 04:12:15-04:14:40 (2.4), 04:32:15-04:34:16 (2.0); no pulse 04:14:40-04:32:15 (17.6 min); chamber 1146 →
  1106 (04:14-04:32); walls undershot (bottom 167.7-168.0, top 168.5); pool deepened → no mist from ~04:32. Second AI
  change to setting A at 04:36:05: max open 1.5 min (drop 6 kept); first pulse 04:36:25. Revert run 04:34:56: top
  169.5, bottom 168.6, nozzle 170.25. Drum-mode check 04:36:21 (filmed): IDS 0615 side view shows local ringing at the
  port while driven, nothing reaches the trap → flooded (control's reading). Budget 1088 s at 04:36. All on the page.
  FOR LUCAS'S MORNING: two AI changes to his LN2 setting A (04:00 drop 0.4 → 6; 04:36 max open 6 → 1.5 min), the
  first judged by control to have flooded the nebulizer; bottom now 168.6 (his 168.3), top 169.5, nozzle 170.25.
  ~04:58 step 1b (04:45-04:52, top 169.5 / bottom 168.6 / nozzle 170.25): survivor ~04:48 → ~98 µm by 04:52:50 (35
  held); driver crashed 04:52:55 on a panel timeout (now retries). Evap test 04:53:5x-04:54:5x (chamber 1149): single
  sphere 86 → 77 µm; my single-branch fit -20.8, control's end points -26 (all-reading fit -46 is inflated by a merged
  pair alternating until ~45 s) → "about 21-26 µm²/s" vs step 1's -13. Back to step 1 (bottom 168.3) at 04:55:37
  (run_20261105_045537_c840); policy A ~04:56 (drive_20261105_045548.csv), budget 891 s; repeat evap test at step 1.
  Files: evap_test_step1_0417.json (page fixed from _0418), evap_test_step1b_0455.json. On the page.
- **Done 11/5 ~05:45: the AI's night is written up (fig54).** End: budget spent 05:27:56; Lucas's setpoints 05:28:16;
  LN2 back on setting A 05:28:42 (to 10:50); stills stopped 05:28:20 (13,046 per camera, none missed); a ~57 µm sphere
  left to evaporate. Summary on the page: policy A grew 84-110 µm spheres (vs 70-75 by hand, ≤66 with 2 s AI bursts);
  ~half of survivors reaching 50 µm passed 80; step 1 held one ~35 min at 100-110 µm, d² -13; bottom +0.3 K ~doubled
  evaporation; colder walls + long LN2 pulses flooded the nebulizer twice. FOR LUCAS'S MORNING (also on the page): the
  setpoint steps; the LN2 workaround (04:00 drop 6, 04:36 cap 1.5 min; reverted 05:28:42); the sizer fix (04:17). Still
  open from earlier: the 11/4 day name; the analysis session's open points (25 Hz pump test, 22.3 Hz line, sidebands,
  K-Cube 69254645 X/Y); blade position for the chopper runs (ask Lucas if needed).
- **11/5 ~05:55 GHS pressure message dropouts** (on the page): Setra #4 stale stops of the LN2 thermostat at 05:35:22
  and 05:46:57 (XV3 already shut; keeper restarts 05:37:03 run2, 05:48:04 run3); control's 05:48-05:53 sampling: age
  median 0.4 s, p95 18.9 s, max 30.1 s, >15 s in 8 %; same cause as the p_xe_cube refusals 02:18:14, 02:48:39, 03:05:43
  and 4 driver waits. FOR LUCAS: find the delay (ESP32 or MQTT path). Added to the night H3's "For me to review".

## 11/5 day (added 12:25)
- Attempt 4 written (11/5 h2). Open: how the main bottle was cut off from the cube after 12:01:41 (pneumatic_bottle still read open; a hand valve?) - control asked Siddhant.
- The 0.4 s swing at ~8-10 Hz before the loss: compare with 11/2's 9 Hz mode along the slot if the analysis session wants it.
- The 11/5 day has no name yet (Lucas names the days).
- For Lucas (not to be asked again in chat; the person at the bench said at ~14:47 to leave it for Lucas): swap figs 50-53 on the 11/3 day ("The physics" H4) for the analysis session's relabeled figures or its walkthrough's wt_B3a / wt_B4 / wt_B6? The old ones still show 4.4 um, Q 1250 and the 22.3 Hz label; the text and a "Revised 11/5" note are already corrected. Captions drafted in the scratchpad (fig50-53_new_captions.md).
- Attempts 4-6 losses at the cube ~770/805/820 mbar (5 s interpolation): an observation, test with runs/pressure_1s_20261105.csv on later pumps (control's caution: timing vs freezing).
- Sphere sizes on 11/5 attempts 4-7 come from the rim-extent sizer (grow_watch.find), ~5-8 % high against a circle fit (attempt 7: 126-128 vs 119 +/- 1 um, the control session). A circle fit of 4-6's "before" sizes is on offer to whoever returns (control session). fig58's title/labels still say 128/126 um (replacing the image = a deletion: Lucas's word).
- For Lucas (with the fig50-53 swap): the analysis session's 11/4 walkthrough also has seven short clips and four still panels (runs/labbook_20261104/walkthrough/clips/, notion copies <5 MiB in clips/notion/, wt_S*.png); wt_B3a now has the corrected 13:43:50 jump (+-25 -> +-85 um). The lab book does not quote that jump.

## 11/9 01:40 - the Scribe on this account caught up
- Read: memory index and the new notes (11-04 → 11-09), `docs/session-log.md` to 11-08, this file, the
  `runs/labbook_20261101/manifest.md` tail (to 11/8 16:55), and the page outline (fetched 11-09 01:3x: H2s 11/1-11/8,
  all unnamed after 10/25; 207 images, 8 videos; one subpage "Data: what we have and where it lives").
- Rig (Pi + aicontrol, 01:32): warm and empty (~242 K, Setra #4 2.7 mbar), nothing armed, no AI loop; paused until BD3
  is replaced. `control/status.md` now opens with this (AI control's request).
- Not on the lab book yet: the per-sphere pipeline and Xenia (S-20261104-0323, 11/8, `runs/spheres/`), and the 11/9
  verdict that attempt 7's core and the 11/4 speck are not plain xenon in a purely magnetic trap
  (`runs/analysis_20261109_xenon_test/xenon_test.png`; it withdraws the 11-07 "most likely frozen xenon", which the
  page's 11/6 text does not state as a verdict). The xenon test is now on the page (Lucas, 11/9: "Write up 11/9 verdict"): 11/8 h3 + glance, an 11/6 update line, fig69. The 11/6 Analysis page now carries an 'Update 11/9' bullet and callout (Lucas, 11/14: "Yes, add the note"). Xenia's pipeline: write only when asked.
- Still with Lucas: day names (11/1-11/8); delete the old fig66 image on 11/7 by hand; the fig50-53 swap on 11/3.

## 11/14 09:40 - krypton (11/13 day, overnight included): material in hand, not yet written
- Waiting on Lucas's go ("Write the 11/13 krypton night into the lab book now?"). Sources: AI control's eight messages
  (11/13 16:37 → 11/14 05:43) and docs/session-log.md "2026-11-13 — Krypton" / "2026-11-14".
- Files (AI control's correction, 09:37): runs/hold_20261113.csv covers 11/13 to 01:44; runs/hold_20261114.csv from
  01:44 on (continued into the same file from 10:04). Same columns as before.
- After 05:43 nothing to write: no bursts or setpoint changes to 09:30 (setpoints 122.5/121.5/122.5, P4 1114-1117,
  ~15 mmol; LN2 loop runs/fill_cycle_20261114_0542.log, fill #1 closed 05:53).
- Pending: run_20261114_093745_184b (nebulizer 5 → 7 → 9 → 10 Vpp, output off) awaits Lucas on the Runs tab; the drive
  has been 5 Vpp since 11-07 (xenon ran 10 Vpp to 11-05). AI control reports what 10 Vpp does.
- (11/14 10:50, AI control) The 10 Vpp run is done, which is 11/14-day material: Lucas approved it at 09:38:24, and the
  readbacks were 7/9/10 Vpp (run.json). Frequency 113 kHz and offset −5 V are unchanged; the output is off. No burst at
  10 Vpp yet. Don't quote the run.json saturation block: it still computes for xenon (gas: xenon, Tsat 166 K).
  LN2: the 05:42 loop ended at 10:42 after 3 fills (05:43, 07:43, 09:42). Lucas re-armed the heaters and LN2 at 09:32,
  and both expire at 17:32. A new loop started at 10:43 (runs/fill_cycle_20261114_1045.log, 400 min). At 10:45:
  setpoints 122.5/121.5/122.5, P4 ~1115 true, probe 1.55 V.
- (11/14 16:35, AI control) At 16:30:31 all three setpoints went 0.3 K lower, from 122.5/121.5/122.5 to 122.2/121.2/122.2.
  This was Lucas's request, quoted: "I may need a bit more krypton in the pool - only a little bit more. I am having
  trouble growing large spheres, and I think I could grow them larger if the puddle was a little larger."
  - Checked: the write is in runs/aic_writes.log, and runs/hold_20261114.csv shows the new setpoints from 16:30:48.
  - Before the change: P4 1105.6 true (5-min mean 1105.4), ~15.8 mmol by (1298 − P4)/12.2.
  - Expected: ~+2 mmol, with P4 settling near ~1080 over 10-20 min. AI control will send the settled value.
  - Why all three zones: lowering the bottom alone would add ~0.3 K of superheat to a trapped droplet.
  - Since 12:39 Lucas does the nebulizing; the AI's access has lapsed. LN2 fills from the 10:43 loop: 11:40, 13:40, 15:38.

## 11/14 16:45 - evening: Lucas hands the AI control to make krypton spheres last longer and grow big ones (11/14 day)
- At ~16:40 Lucas handed control to AI control. His words: "You goal is to make the krypton spheres last longer. I want
  to grow them to around 100 um ... even when I get a large one ... it eventually doesnt grow a few shots in a row and
  shrinks to the point where it is knowcked out of the trap ... A simple objective is to make them evaporate less
  quickly. I more advanced objective is to grow them to be as large as possible. If you do manage to get a large
  sphere while I am away, take measurements of it." On the laser: "you can turn down the laser if you would like,
  although I dont think that is the issue".
- Access until ~00:33:
  - AI bursts ≤10 s each, with a 3 s minimum gap (was 15 s) and a 1000 s budget.
  - Heaters and LN2 are armed.
- Done so far:
  - The −0.3 K step took P4 from 1107 to 1075 true by 16:42; the hold log reads 1074.8 at 16:42:31. That is ~15.8 → 18.4 mmol.
  - Lucas's own acquisitions krypton/1-12 (16:22-16:32) are in D:\xsphere-data\acquisitions\11-14-2026\krypton\ (1-12 present).
  - At 16:42:36 the laser went from 2.0 to 1.0 A, nearly dark, to test whether the beam heats the trap.
  - The close-up's brightness did not change: mean 37.4 at 2.0, 1.5 and 1.0 A. The close-up is lit separately, so
    sizing is unaffected; the scatter and wide views dim.
  - A 1 Hz close-up sizer started at 16:42:50: runs/grow/grow_20261114_164250.csv (ROI 1020×228). The new driver is
    runs/kr_grow.py.
- AI control's reasoning:
  - Growth law: d* = 2·gain/(3·K·τ).
  - Last night: gain ~35-40k µm³ per 10 s burst; K ~75 µm²/s steady, ~20 during a 0.04 K/min warm-up; τ ~27 s with
    the 15 s gap. That gives d* ≈ 13 µm steady and ≈ 50 µm in a warm-up, which matches what was seen.
  - The 3 s gap halves τ. A ≥0.08 K/min warm-up should push the trap's superheat to ≤0.
- Plan:
  - ~17:02: K at steady state with the laser dark (4 × 10 s bursts, 30 s apart), then again at 2.0 A for an A/B.
  - Then 0.08 K/min warm-ups, growing at the 3 s gap and 10 Vpp, aiming at 70/90/110 µm.
  - Each target reached gets an acquisition under base "krypton_ai" (all cameras + scope), with the laser at 2.0 A.
- Check d* against its own inputs when writing: 2·37.5k/(3·75·27) = 12.3 µm (stated ≈13). The warm-up value,
  2·37.5k/(3·20·27) = 46 µm (stated ≈50), is consistent.
- (11/14 17:25, AI control) Cycle 1, 17:02-17:23. All files named below exist. The 1 Hz sizer agrees with the story:
  30 → 53 µm by 17:17:26, then 45-46, then 18 at 17:19:15 (the knock-out), and the acquisition leftover went 24 → 12 by 17:20:28.
  - K test, 17:02-17:05 (laser 1.0 A, steady 122.2/121.2/122.2, P4 1077): 4/4 mist, and the droplets of 10-16 µm were gone in 3-5 s
    (~60-70 µm²/s). That is the same as last night with the laser on, so dimming the laser does nothing visible, as Lucas said.
    Logs: runs/grow_drive_kr_Ktest_1703.log, runs/grow/drive_20261114_170223.csv.
  - Cycle 1: a ramp of +1.2 K at 0.06 K/min from 17:05:21 (runs/kr_grow.py, log runs/kr_grow_20261114_1707.log).
    5 s grow bursts held a ~32-40 µm survivor (from 17:12:34). Then 10 s bursts at the 3 s gap from 17:15:33
    (runs/grow_drive_kr_10s_1715.log, runs/grow/drive_20261114_171533.csv) grew it 30 → ~50 µm by 17:17:30
    (warm-up minute 12, P4 1123). It stalled at 41-47 and was knocked out at a burst's onset at 17:19:14.
  - Size bug: grow_drive's printed sizes are 1.41× too big for the new 1020 px crop. This is the 11-05 pitfall again;
    it is now fixed with --scale. Quote sizes from grow_20261114_164250.csv (always right) or the corrected values only.
  - KEY RESULT (from the 1 Hz data):
    - Between bursts the sphere barely evaporates during the warm-up: K ≈ 10-20 µm²/s, against 64-82 at steady setpoints.
    - It grows by discrete merges (+20-95k µm³ each, 2-6 s into a burst).
    - It shrinks at ~100 µm²/s in the second half of a 10 s burst (59 → 53, 52 → 47).
    - So the ~45-50 µm stall is captures balanced by in-burst loss, plus onset kicks.
  - Acquisition krypton_ai-1 (D:\xsphere-data\acquisitions\11-14-2026\krypton_ai\1, 17:20:15-17:20:39; acquisition.json,
    cameras, scope): the unfed 27-28 µm leftover with the laser back at 2.0 A, decaying 28 → 10 µm in ~21 s
    (K ≈ 33-45, P4 1138). It mainly proves the acquisition path (runs/kr_acq.py).
  - 17:21: ramp stopped at 123.15/122.15/123.15. Re-flood to 122.2/121.2/122.2, then at 17:23 to 121.9/120.9/121.9
    (~20 mmol, P4 ~1050).
  - LN2: AI control replaced the 10:43 loop with runs/fill_cycle_20261114_1722.log, which refills at 1.2 V (was 0.82 V).
    Fill #1 opened 17:21:50, inside the re-flood and so outside a warm-up window.
  - Cycle 2 plan (~17:55): a 0.10 K/min ramp, catch with 10 s bursts, grow with 7 s bursts. 625 of the 1000 s budget is left.
- (11/14 18:15, AI control) Cycle 2 grew a krypton sphere to ~81-84 µm by the old 1 Hz sizer [SUPERSEDED 21:05: 68 µm by the
  Analysis rim fit; see the 21:05 entry]. It was out of focus, so the size is approximate.
  - Checked against grow_20261114_164250.csv:
    - 38 → 51 → 62 → 68-73 → 81.4 µm from 18:07:30 to 18:08:57, with P4 1137 → 1152;
    - unfed, 81 → ~66, then a merge at 18:09:37 (2 → 1 objects, reads 70);
    - then a clean d² decay, 57.3 µm at 18:10:03 → 14.2 µm at 18:11:34. That is K ≈ 31-35 µm²/s, rising slightly as P4 went 1157 → 1165.
    - The four acquisition folders exist (109/123/224/357 MB on disk).
  - UNITS: AI control's "gain" and "capture" numbers (35-40k, +20-95k, +164k µm³) are Δ(d³), not volume. Check:
    62³ − 42³ = 164k, and the growth law d* = 2G/(3Kτ) needs G in d³. The real volume is π/6 of that (+164k d³ = +86k µm³).
    Label them "d³" in the lab book, or convert.
  - Timeline:
    - LN2 fill #1 ran 17:21:50 → 17:30:33 (0.997 → 2.278 V).
    - P4 settled at 1052 (~20 mmol) on 121.9/120.9/121.9 at 17:52.
    - Ramp +1.5 K at 0.10 K/min from 17:52:28 (runs/kr_grow_20261114_1752.log).
    - 17:56-17:58 at P4 1055-1070: 9 catch bursts gave only two 10-11 µm specks. The cell was too deep; the walls lagged
      after the fill's over-cool, so P rose ~3 mbar/min instead of ~9.
    - Resumed 18:02:36 at P4 ≥ 1088 (kr_grow_20261114_c2b.log, 10 s catch / 6 s grow). Survivor 28 µm at 18:03:48,
      grew to 57, then stalled at 52-54 (P4 1110-1122).
    - krypton_ai-2, 18:05:58-18:06:28: ~52 µm unfed, shrinking to 44 µm (K ≈ 25).
    - Resumed 18:06:41 (kr_grow_20261114_c2c.log). A 40 µm survivor at 18:07:24 grew to 81 µm at 18:08:58 (burst 12).
      The 42 → 62 jump was one capture. The ramp ended at 18:07:28 at 123.4/122.4/123.4.
    - krypton_ai-3, 18:09:02-18:10:02: the 84 µm sphere unfed, 84 → 66. A 21-27 µm droplet merged at ~18:09:35
      (reads 73), then 73 → 57. K ≈ 60-80 µm²/s, because the ramp had ended and the trap was catching up.
    - krypton_ai-4, 18:10:23-18:11:47: the same sphere from 57 µm to gone at ~18:11:43 (K ≈ 34). It shows rest position
      and motion vs size.
  - All krypton_ai 1-4 have 5 cameras plus scope F/G/H, with no warnings. The laser was at 2.0 A during each acquisition
    and 1.0 A between them.
  - LESSON (AI control):
    - Growth happens at P4 ~1130-1155 while the cell is still warming, matching last night's 1135-1155 hold band.
    - Below ~1100 at 20 mmol there are no catches.
    - 6 s grow bursts beat 10 s.
  - Next:
    - 18:12: setpoints 122.4/121.4/122.4 (~1095, ~17 mmol) for cycle 3.
    - An early LN2 fill opened at 18:12:55 from 1.58 V (fill_cycle_20261114_1812.log). After it, a loop refilling at
      1.0 V (fill_cycle_20261114_1820.log).
    - Budget left: 329 of 1000 s.
  - For the lab book: this is the 11/14 headline so far (a 68 µm krypton sphere by the rim fit, not 84; three acquisitions). A good figure is
    sizer d vs time with P4 and the bursts marked, plus krypton_ai-4's clean d² decay.
- (11/14 19:10, AI control) Cycle 3 repeated cycle 2 and grew a 76 µm sphere by the old sizer [SUPERSEDED: 67 µm by the rim fit]
  (log runs/kr_grow_20261114_c3.log).
  - Checked: the sizer reads 20.6 µm at 18:59:41 (P4 1114) and 79.5 / 73.5 µm at 19:02:16-24 (P4 1141-1142).
    After the 19:04:44 stop, a clean decay: 62 µm at 19:04:50 → 8 µm at 19:06:36 (K ≈ 36).
    The folders krypton_ai/5 (113 MB) and /6 (478 MB) exist.
  - LN2: the 18:12:55 early fill at 1.58 V was refused by the PLC. The valve was "not confirmed", reading desired 0
    (fill_cycle_20261114_1812.log), and it read closed by 18:13:22. So fills only start from ~1.0 V or below.
    The loop went back to the 0.82 V default (fill_cycle_20261114_1815.log).
  - Timeline:
    - 18:13: flood at 121.9/120.9/121.9.
    - 18:46:17: ramp +1.5 K at 0.10 K/min from P4 1052.7. Bursts only from P4 ≥ 1105 (new kr_grow --p-start).
    - 18:58:59: first burst. A 19 µm survivor at 18:59:43 grew in 6 s bursts to 76 µm by 19:02:30 (P4 1142).
      The ramp hit its target at 19:01:17.
    - krypton_ai-5, 19:02:33-19:03:04: 76 → 64 µm unfed (~56 µm²/s).
    - Resumed, but the sphere stalled at 65-69 µm (P4 1149-1160, past the band). Stopped at 19:04:44 to save budget.
    - krypton_ai-6, 19:04:48-19:06:44: the same sphere, 65 µm → gone in ~116 s (K ≈ 36). This matches krypton_ai-4.
  - REPRODUCIBLE (cycles 2 and 3) — the recipe:
    - flood to ~20 mmol, then ramp at 0.10 K/min;
    - catches start from P4 ~1105;
    - growth happens while P4 rises through ~1130-1155, only ~3 min at 0.10 K/min;
    - both times the ramp ended inside that band;
    - results: 84 and 76 µm by the old sizer = 68 and 67 µm by the rim fit.
    The krypton-sphere skill now has "3. Growing big".
  - Cycle 4 (queued, the last the budget allows; 153 of 1000 s left):
    - 19:07: setpoints set to 121.9/120.9/121.9.
    - It waits for the ~19:25 LN2 fill to close, then 20-30 min of settling.
    - Then a ramp at 0.10 K/min that slows to 0.04 K/min at P4 1120 (new --slow-at/--slow-rate), rising +2.0 K, to stretch the band.
    - Targets 85/100/115 µm, with 20 s acquisitions.
    - Its log, runs/kr_grow_20261114_c4.log, doesn't exist yet.
- (11/14 20:10, AI control) Cycle 4: Lucas came back to the rig and ran it himself; the AI fired no bursts.
  - LN2: fill #1 ran ~19:19 → 19:28:37 (2.252 V, 535 s; fill_cycle_20261114_1815.log).
  - 19:48:47: ramp +2.0 K at 0.10 K/min from P4 1051 (runs/kr_grow_20261114_c4.log).
  - At ~20:01 Lucas turned AI access off and nebulized by hand, with 2-3 s bursts from 20:01:04.
    The c4 log reads "the scope is recording", then "the arming has ended", then "done: 0 bursts" at 20:01:19.
  - Lucas's acquisitions (acquisition.json start times): krypton-13 19:58:57, krypton-14 20:00:20, krypton-15 20:01:35.
    krypton-16 also exists now.
  - 20:02:56: the ramp slowed to 0.04 K/min at P4 1120.5 (to 123.9/122.9/123.9, ~16 min), as planned, to stretch the band he was in.
  - LASER (corrected 20:15; checked in each acquisition.json, laser current_a at start and stop):
    - The panel restarted at 19:56:43 (Lucas, for the timestamp-overlay fix). That brought the laser back locked at 1.0 A.
    - krypton-13: 1.0 A, laser not enabled, scope channel A only, so a nearly dark QPD.
    - krypton-14, 15, 16: 2.0 A, enabled by Lucas, scope F/G/H. AI control's 20:03:05 "back to 2.0 A" was a no-op.
    - The AI's 1.0 A turn-down (16:42:36 until the restart) touched none of Lucas's recordings; krypton-1..12 were at 2.0 A.
  - Session-log entries for the write-up (docs/session-log.md):
    - "2026-11-14 (evening, 16:40-20:05) — Krypton spheres to 84 µm in a warm-up window (AI control)";
    - "2026-11-14 (evening) — The first record-all krypton acquisitions, camera and QPD together (analysis session)",
      which analyses krypton/1-12 (runs/krypton_20261114/, README + 4 figures). Its headlines: lone drops evaporate at
      K 41 ± 3.5; krypton rests at the xenon point; free-Brownian z spectra for 5-10 µm drops; the QPD sum dip is
      δF/F = 3.3e-4 d², a size meter.
- (11/14 20:15, AI control) Lucas's sphere and cycle 5.
  - krypton-13..16 (19:58:57-20:03:58; krypton-16 started 20:02:39) follow one sphere on the zoomed close-up:
    - 13-14: 200×108 px at ~270 fps; 15-16: 144×120 px at ~235 fps; 0.79 µm/px, field only ~114×95 µm.
    - The sphere grew to ~50-55 µm in 13-14 with Lucas's 2-4 s hand bursts, was held in 15, and shrank unfed in 16:
      48 → 37 → 14 µm. These sizes are from the AI sizer on the frames.
    - At Lucas's request, AI control passed 13-16 to the Analysis session to find the trap resonance.
      krypton-16 is a 79 s quiet, unfed clip.
  - Sizer: grow_watch's band finder latched onto the timestamp rows of the zoomed view and missed a 47 µm sphere.
    The new find_zoom fixes this (whole-frame backlight, timestamp box masked; checked on 13-16).
    New 1 Hz log from 20:12:34: runs/grow/grow_20261114_201234.csv.
  - Access, re-armed by Lucas: AI bursts ≤15 s, 3 s gap, a fresh 1000 s budget, until ~02:45.
  - Cycle 5:
    - 20:14: the warm-up stopped at 123.6/122.6/123.6, then a re-flood to 121.9/120.9/121.9.
    - From ~20:38-20:50, a two-stage ramp: 0.10 K/min, then 0.04 K/min at P4 1120. Bursts from P4 1105.
    - Targets 80/95/110 µm. Acquisitions krypton_ai-7… run 20 s at ~240 fps, laser at 2.0 A throughout.
    - Spheres above ~90 µm will touch the zoomed field's edges.
- (11/14 21:05, AI control) Three items: the resonance, a size correction, and a sphere held at ~0 evaporation.
  - RESONANCE (Analysis session): runs/krypton_20261114/ring/README.md + fig_r1_spectra / fig_r2_vs_size / fig_r3_kicks.
    Checked against the README.
    - z (along the slot): f0 = 11.8 Hz (11-12.4 over 31-68 µm, a little higher for bigger spheres), the same as xenon's
      quiet peaks; xenon's ring-downs ran 1-2 Hz lower. Damping = gas drag × 1.13 ± 0.07, so Q ≈ 2.1 at 50 µm, 3.0 at 60,
      3.9 at 68. Overdamped below ~25 µm.
    - y (height): ~20 Hz, tentative (Q ~6-7; a sharp 20.0 Hz line sits on top).
    - x: not seen. QPD G has no size-dependent peak from 2 Hz to 1 kHz.
    - 24.99 Hz is the pole pieces shaking, a structural line, not a sphere mode.
    - Burst onset: a +12 µm z push, back in 80 ms. The mist then drives z at 7-10 Hz for the whole burst, so there are
      no clean ring-downs.
  - SIZE CORRECTION — use the Analysis sizes in the lab book (rim circle fit, 0.7908 µm/px):
    - ai3 68 → 55 µm, ai4 49 → 7, ai5 67 → 61, ai6 60 → 6.
    - Lucas's sphere: krypton-13 29.5 → 55; krypton-14 47-55; krypton-15 50; krypton-16 50 → 9 unfed.
    - The 84 / 76 µm were the old 1 Hz sizer on the 1020 px crop, which measured the blurred contrast extent.
      Its offset is not one ratio: 84/68, 76/67, 57/49, 65/60, so +5 to +16 µm.
    - So every size AND every K from grow_20261114_164250.csv (cycles 1-3: 30 → 53, K 31-36, 60-80, 25, ...) is suspect.
      Recompute K from the Analysis tracks (ring/trk*.npz) or drops.csv before quoting.
      The krypton-1..12 lone-drop K = 41 ± 3.5 (runs/krypton_20261114/README) is from the Analysis pipeline and stands.
    - The new zoomed-crop detector (grow_20261114_201234.csv) agreed with Analysis on krypton-14/15.
  - CYCLE 5 (runs/kr_grow_20261114_c5.log):
    - Ramp from 20:43:32, bursts from 20:56:49, slowed to 0.04 K/min at P4 1120.8 (20:57:57).
    - The sphere held at ~50-55 µm through P4 1125-1158, with a swarm of small droplets in the field. Bursts stopped at 21:02.
  - krypton_ai-7 (21:02:19-21:03:50, 91 s, unfed, 241 fps; folder exists):
    - With no bursts, the sphere GREW from 37 to ~61 µm by swallowing the small trapped droplets (objects 3-4 → 1).
    - It then read 58-61 µm at P4 1160-1166 [CORRECTED 21:10: not a hold. After the recording it shrank 61 → 39 µm in ~60 s
      (K ≈ 37, find_zoom) and was gone at ~21:05:30. The plateau was merges with small trapped droplets balancing evaporation].
    - These sizes are from the new detector; check them against Analysis when it has run on ai-7.
  - [Stopped 21:05: it did not hold the sphere.] 21:04:12: the warm-up was extended at 0.03 K/min, from 123.5/122.5/123.5 to 124.9/123.9/124.9 (~47 min), to keep the sphere.
  - LN2: the fill loop was paused at 21:04 (vessel 0.97 V; empty at 0.82 V expected ~21:20), because a fill's over-cool
    would reverse the warming. Refill by ~21:40 or when the sphere is gone.
  - AI control is watching the sphere every 30 s and taking more acquisitions while it lasts.
- (11/14 21:10, AI control) Agreed: use the Analysis sizes; the old-sizer K values and growth steps are rough; G is in d³.
  - The krypton-sphere SKILL.md and the memory are fixed (68/67 µm by the rim fit, the old-sizer bias stated).
  - krypton_ai-7 correction: there was no hold (see the 21:05 entry).
    - The unfed growth from 37 to ~60 µm by merging (objects 3-4 → 1) is real per AI control, which asked for a check on
      the 241 fps close-up.
    - The 0.03 K/min extension stopped at 21:05. The LN2 loop was paused 21:04-21:05 and restarted at 21:05:29
      (fill_cycle_20261114_2106.log).
  - Cycle 6 plan:
    - Reasoning: unfed K ≈ 25 at 0.10 K/min means the trap is still ~0.2 K above T_sat. Getting to ≤0 needs ~0.15-0.2 K/min.
    - 21:05: setpoints 121.9/120.9/121.9.
    - After the ~21:20 LN2 fill settles: one warm-up at 0.20 K/min, bursts from P4 ~1100. The warming continues past the
      mist band (~11 min, down to ~4-5 mmol), to test whether a sphere grows on its own once the trap is below T_sat.
- (11/14 21:30, Scribe) [PARTLY SUPERSEDED 21:40: no unfed growth stands; the sizes, K ≈ 43 throughout and ~89 µm are wrong,
  see the 21:40 entry] krypton_ai-7 checked on the 241 fps close-up (runs/labbook_20261101/checks/krypton_ai7/,
  README + ai7_check.png). There was NO unfed growth: the big sphere slid into the zoomed field from the right edge
  while it evaporated, and find_zoom measured only the visible part.
  - Circle fit to its visible arc: ~87 → 64 µm over the recording. A d² law through that and find_zoom gives
    K ≈ 43 µm²/s, ~89 µm at 21:02:19, gone ~21:05:23.
  - The second object was one ~32 µm drop, evaporating at K ≈ 20 by width.
  - Probable implication: the cycle-5 sphere was ~85-90 µm, not 50-55, because it sat at the field's edge. This is
    unconfirmed; it needs the Analysis rim fit.
  - Sent to AI control 21:30, which may pass it to the Analysis session.
- (11/14 21:15, AI control) [SUPERSEDED 21:40: 80 ± 3 µm by the Analysis rim fit] Cycle 5 re-sized: the sphere grew to ~90 µm by the arc fit at ~21:02:15. That is the night's
  largest IF the Analysis rim fit confirms it. AI control withdraws "two-stage did not beat 55 µm"; its memory and skill
  are corrected.
  - find_zoom (runs/grow_watch.py) now fits a circle to the outer arc of an edge-clipped object, with a 9 px closing kernel.
    On krypton_ai-7 it agrees with the Scribe's d30 within 1-5 µm (88/93 at 5 s, 81/82 at 30 s, 76/76 at 48 s, 67/69 at 75 s).
    New 1 Hz log: runs/grow/grow_20261114_211205.csv.
  - Cycle 5 from the archived close-up stills (D:\xsphere-data\camera\archive\2026-11-14\zelux-32943\20, \21; every 5th
    still; f = arc fit at the right edge):
    - 20:58:10-20:59:00: 45-51 µm, whole, mid-field.
    - 20:59:45 46f → 20:59:55 62f → 21:00:05 64f → 21:00:30 73f → 21:01:10 76f → 21:01:55 80f → 21:02:05 88f
      → 21:02:15 92f → 21:02:20 90f. Then 88-78 by 21:02:55, evaporating.
    - P4 went 1141 → 1160. The slow stage (0.04 K/min) began at 20:57:57 (P4 1120.8).
    - The alternate stills read low (rim split, or mid-burst mist).
  - Checked: a strip of 8 stills (runs/labbook_20261101/checks/krypton_ai7/c5_stills.png) shows a whole ~45 µm
    sphere mid-field at 20:58:30. From 20:59:55 a bigger sphere sits at the right edge, clipped, through 21:02:55.
    Separate small drops come and go on the left.
  - krypton_ai-7 (21:02:19) caught it at the peak. The driver's 80 µm target never fired because it saw only the visible slice.
  - For the lab book: the headline may become "~90 µm (arc fit), pending the rim fit". Until then, quote 68 µm
    (rim fit) as the confirmed largest.
  - Cycle 6 is now a REPEAT of cycle 5 (0.10 → 0.04 K/min at P4 1120, +2.0 K), not the 0.20 K/min test. It uses the
    fixed sizer, targets 80/95/110 µm with 20 s acquisitions, and starts 20-30 min after the LN2 fill that is due now
    (vessel 0.88 V at 21:10).
- (11/14 21:40, AI control relaying Analysis) THE NIGHT'S LARGEST KRYPTON SPHERE: 80 ± 3 µm. Cycle 5, two-stage warm-up
  (0.10 → 0.04 K/min at P4 1120), at ~21:02:00. After the last burst it held ~35 s unfed at K ≈ 0.
  - Checked against runs/krypton_20261114/ring/README.md "Cycle 5 and krypton_ai-7" (fig_r4_clipped.png;
    arc_c5_stills_corr.csv, column dc; arc_ai7_corr.csv; arc_bias_calib.csv; r10_arc.py, r11_ai7_edge.py, ai7_edge_fits.csv).
  - Why ~90 was too big: a circle fitted to a short arc reads high, and the bias is calibrated on the same sphere cut at
    known places: +0.8 % at 180-210°, +2.2 % at 135-150°, +4.9 % at 105-120°, +7.0 % at 90-105°, +10.3 % at 75-90°,
    +13.7 % at 60-75°, and erratic below 60°.
    - The raw 88-93 readings (the AI's and the Scribe's) came from 64-81° arcs.
    - The 81 → 90 "jump" at 21:02:02 was the arc shortening as the sphere slid out of view.
    - The d² extrapolation fails because K ≈ 0 for ~35 s and reached ~43 only by 21:03:30.
  - Growth (corrected stills, 10 s medians):

    | time | d (µm) | note |
    |---|---|---|
    | 20:58-20:59:15 | 46-52 | whole, mid-field |
    | 20:59:20 | 54.8 | |
    | 20:59:30 | 64.4 | a step, like a ~47 µm drop merging |
    | to 21:00:10 | 65-67 | |
    | 21:00:20 | 71.7 | a step |
    | 21:00:30-50 | 74 | |
    | 21:01:00-30 | 75 | |
    | 21:01:40 | 76.8 | |
    | 21:01:50 | 78.4 | |
    | 21:02:00-10 | 79.8 | |
    | 21:02:30-40 | ~80 | |
    | 21:02:50 | 77.4 | |
    | 21:03:10 | 73.3 | |
    | 21:03:30 | 67.1 | |

  - krypton_ai-7: ~80 µm at the start; the first ~15 s can't be fitted (arc < 64°). Then 78.5 (21:02:52), 75.2 (21:03:07),
    71.4 (21:03:22), 66.7 (21:03:37), 62.4 whole (21:03:52), and < 40 by 21:04:50.
  - z mode from the left rim at 241 fps: 13.1 Hz at 79 µm (Q 7.0 ± 2.4), 12.9 at 75, 12.7 at 70, 12.5 at 65. Gas drag
    × 1.13 predicts Q 5.9 at 79. The frequency rises slowly with size, as xenon's does.
  - The AI sizer (find_zoom) now applies the same span correction and takes no size from arcs < 60°. It is within ~1-2 µm
    of the Analysis track on krypton_ai-7. Restarted 21:28.
  - The skill and memory now say 80 µm.
  - LN2 fill #1 ran 21:16:36-21:25:40 (2.291 V). Cycle 6 (a repeat of cycle 5) starts ~21:46.
  - For the lab book:
    - headline "80 ± 3 µm krypton sphere (rim fit), held ~35 s at K ≈ 0";
    - figure: fig_r4_clipped.png from Analysis, not my ai7_check.png (its K/d0 line is wrong);
    - the sizing pitfall (clipped arcs) is worth one line.
- (11/14 22:08, AI control) Cycle 6 repeated cycle 5's recipe and peaked at ~64 µm (zoom sizer, arc-corrected; NOT rim-fit
  checked). Log runs/kr_grow_20261114_c6.log; 1 Hz sizes runs/grow/grow_20261114_212740.csv.
  - Checked: the sizer reads 28 µm at 21:59:17, 41-52 by 22:00:30-22:01:30, and 60-63 from 22:01:41 to 22:04:31
    (P4 1142-1162). It then decays 63.7 → 44.7 by 22:05:07.
    krypton_ai-8 exists: 181 MB, close-up 208×132 at ~224 fps, 60.7 s.
  - Timeline:
    - LN2 fill #1 21:16:36-21:25:40 (2.291 V).
    - Ramp 0.10 K/min from 21:45:46 at 121.9/120.9/121.9 (P4 1052). Bursts from 21:58:33 (P4 1105).
    - Survivor 28 µm at 21:59:17. Slowed to 0.04 K/min at 21:59:37 (P4 1120.3).
    - 38 → 50 → 60 → 64 µm by 22:02:01 (P4 1144), then a stall at 60-63 to 22:03:51 (P4 1159).
    - 27 bursts; 646 s of the budget left.
  - CAMERA CHANGE BY LUCAS mid-cycle:
    - ~22:00:30 the close-up went full-frame 1440×1080 briefly. Bursts 10-12 were sized by the old band sizer
      (~52-61, rough).
    - Then a new crop, 208×132 at ~228 fps, ROI [284,500,…], camera rotated 180°. The sphere sat at x 138-154 of 208,
      so it stays whole in view.
  - krypton_ai-8, 22:04:05-22:05:06 (61 s, unfed, laser 2.0 A, P4 ~1160-1164, the 0.04 ramp still running):
    63 → 59 µm in ~25 s (K ≈ 20), then a merge (2 → 1 objects, reads 67-68), then 64 → 46 µm in ~35 s (K ≈ 57).
  - AI control's reading: the same recipe gave 80 (c5) and ~64 (c6). Growth is mostly discrete merges, so the final
    size varies from run to run: the two-stage warm-up gives ~65-80 µm.
  - Cycle 7 (queued, untested):
    - 22:05: re-flood at 121.9/120.9/121.9.
    - After 22:33: one warm-up at 0.20 K/min (+2.2 K), bursts from P4 1100, targets 70/85/100.
    - Hypothesis: at 0.20 K/min the trap falls below T_sat (unfed K ≤ 0), so a sphere grows on its own after the mist band.
    - The heater and LN2 arms expire at 00:33; AI burst access at ~02:45.
- (11/14 23:00, AI control) Cycle 7, the 0.20 K/min test, grew a ~74 µm sphere (zoom sizer, arc-corrected; NOT rim-fit
  checked). Log runs/kr_grow_20261114_c7.log; 1 Hz sizes in runs/grow/grow_20261114_212740.csv (still the live file).
  - Checked:
    - the sizer reads ~42 at 22:48:58, then 43-47 while P4 went 1114 → 1139;
    - 54 → 62 → 68 → 72.8 µm by 22:52:37 (P4 1168), then ~69-71 to 22:53:51;
    - then 67 → 47.4 by 22:55:30.
    - krypton_ai-9 (72 MB) and -10 (357 MB) exist.
  - Timeline:
    - 22:39:04: ramp +2.2 K from 121.9/120.9/121.9 (P4 ~1056), ending ~22:50. Bursts from 22:48:28 (P4 1100).
    - Survivor 42 µm at 22:48:58. It held at 43-47 with a gap loss of ~1 µm per 4 s (K ~10-20, not ≤0).
    - It grew 49 → 73 µm from 22:51:07 to 22:52:35 (P4 1142-1158). The 70 µm target was reached at 22:52:35, after 22 bursts.
    - It held at ~72-74 µm unfed for ~30 s, and was still ~70 µm about 3 min after the ramp ended.
    - krypton_ai-9, 22:52:33-22:52:56 (23 s): cut short because kr_grow's target routine stopped the acquisition.
      Fixed: scripts now stop only recordings they started.
    - krypton_ai-10, 22:53:54-22:55:25 (91 s, unfed): 70 → 49 µm (K ≈ 27) at P4 1176-1199.
  - Reading: 0.20 K/min did NOT make the trap sub-saturated (K > 0 between bursts). The peak, ~74 µm, is in the same
    65-80 range as the two-stage cycles; the hold after the ramp was a little longer.
  - Lucas, in AI control's chat at ~22:51: "why dont you record data while you nebulize? Couldnt there by a signal in
    between nebulizing worthi looking for?"
    - Bursts had been paused during scope recordings on purpose, to keep the trap quiet.
    - New: kr_grow --record-through. One acquisition runs from the first burst to the end; at each target the sphere is
      left unfed for 15 s inside it.
    - Cycle 8 (~23:40, after LN2 fill #2 ~23:12) repeats cycle 7 with record-through.
  - Laser-drive x/y-mode run (the Analysis session's plan): runs/kr_drive.py.
    - The sequence: a sine sweep (±0.1 A about 1.9 A, 9 s per frequency, 16-210 Hz), then a square wave, then an
      empty-trap reference.
    - The Analysis session relayed Lucas's OK ("can you do the recomendation?"). AI control asked him to confirm in its
      chat before it drives MOD IN. Not yet run.
  - About 465 s of the burst budget is left. Heater/LN2 arms expire at 00:33.
- (11/14 23:05, AI control relaying Analysis) Cycle 7 RIM FIT: the peak is ~74 µm, confirmed. Checked in
  runs/krypton_20261114/ring/README.md, paragraph "krypton_ai-9/10 ... and the rest-position law" (ai9_10_fits.csv).
  - krypton_ai-9: 73.9 → 70.4 µm. krypton_ai-10: 67.0 → 48.3 µm. The AI sizer reads ~3 µm high at 70 µm.
  - z mode: 12.2-12.8 Hz at 71-73 µm and 11.0-12.1 Hz at 50-66 µm, rising slowly with size.
  - Rest position vs size, from five recordings in the 22:00+ crop (runs 14, 16, krypton_ai-7..10):
    z_display = 1026.9 + 0.339·(d − 27)^1.5 px (rms 2.9 px), the same shape as xenon's law.
    - The 208×132 crop clips the sphere from ~65 µm; an 80 µm sphere has its centre outside.
    - Suggested crop for spheres up to 105 µm: ROI [100, 480, 340, 160], ~190 fps. Passed to Lucas.
  - The same README has more for the lab book:
    - "Controls ... x/y modes" (fig_r5_controls.png): the 12 Hz is the sphere's (no peak in the slot edge or the QPD).
      The QPD sum F falls from 0.97 V empty to 0.55 V at 43 µm and 0.32 V at 50 µm. The beam cameras show the same.
      The section also contains the lock-in plan for the drive run.
    - A RE-TIMING FIX: ffmpeg had snapped 241.06 fps to 240 and dropped the excess frames. Runs 15, 16 and krypton_ai-7
      are re-timed, the 25 Hz line now reads 24.986 Hz, and krypton_ai-7's z mode is 13.0 Hz at 79 µm (was 13.1).
      Quote 13.0.
    - Companion movies in media/: run15_burst.mp4 and ai5_quiet.mp4. They are candidates for the lab book's
      short-video-next-to-plot rule.
  - CYCLE 8, changed at Lucas's word (~22:58): "before, we do laser drive, get another big sphere and I will zoom a bit
    and we can look more closely at the front camera".
    - Grow one sphere to 75 µm, recording through the bursts.
    - Then stop bursting and leave it unfed for up to 5 min in the same recording, while Lucas zooms and looks.
    - The laser drive comes after that. Start ~23:40, after LN2 fill #2 (~23:12).
- (11/15 ~02:05, AI control) THE NIGHT, 22:00-02:00. By the day rule it all belongs to the 11/14 entry. Checked against
  the acquisition.json files, runs/kr_drive_*.csv, runs/kr_chop_*.csv, runs/grow/drive_*.csv and
  runs/krypton_20261114/ring/README.md (paragraphs "Part 2 of the sweep", "The laser sine sweep on a sphere",
  "krypton_ai-11", "Chopper drive, prepared", "Deep-drive empty-trap reference"). Acquisitions after midnight are under
  D:\xsphere-data\acquisitions\11-15-2026\krypton_ai\N.
  - LASER-DRIVE x/y TEST (the Analysis session's plan). Lucas OK'd it in AI control's chat at ~23:21: "so you can do your
    tests".
    - 11-14 krypton_ai-11 (23:22:34-23:26:17): ±0.1 A about 1.9 A, 31 frequencies 16-210 Hz, 7 s each. The trap was EMPTY
      (Lucas's hand-grown sphere was gone, after the over-cool of LN2 fill #2). It is the empty-trap reference.
      CAUTION: its acquisition.json note still says "held krypton sphere ... not in the close-up crop". It is wrong.
    - Cycle 8 (23:50:14-23:55:49, 31 bursts, P4 1101 → 1193) grew the sphere for the sweep.
      - Rim fit: 73.1 µm whole at 23:55:52, evaporating to 50 µm by 23:57:57 (K ≈ 22 µm²/s). The close-up was full-frame
        (1440×1080 at 35 fps) for Lucas's look. The AI band sizer read 88-89 µm then; it was rebuilt after this cycle.
      - The rest position matches the law to 1 px.
    - The sphere sweep (23:55-23:59): 19 of 31 frequencies, 30-113 Hz, each at a different size. It is split across
      krypton_ai-12 (23:55:51-23:56:26) and Lucas's own krypton-18/19/20 (23:56:30-23:57:57).
    - 11-15 krypton_ai-1 (00:41:07-00:42:37), part 2: cycle 9's sphere, 63 → 44 µm (rim fit). The other 12 frequencies
      plus a 64/87 Hz overlap with part 1. Close-up 148×132 at 222 fps.
    - RESULT (Analysis, fig_r6_drive.png):
      - The laser pushes z. Close-up z at the drive: 0.153, 0.123, 0.089 µm at 16, 18, 20 Hz (5-9× noise), 0.008 µm at
        56 Hz, then noise. It is a damped oscillator above the 11.8 Hz z mode.
      - Force 2.2·10⁻¹³ N per ±12 % power (≈ 0.5 mW intercepted if radiation pressure).
      - x/y: the QPD stays on the empty-trap curves from 16 to 210 Hz (phases −0.3 to −10°). That includes 130-210 Hz
        (the FEA vertical) and 16-22 Hz (the tentative ~20 Hz height hump). The beam pushes along z, so x/y aren't
        driven. The null says nothing about where x/y are: it needs a transverse kick.
      - Lucas: "go throughout the night. See what you can do. It looks like we got z but not x/y."
    - 11-15 krypton_ai-2 (00:47:00-00:50:13): DEEP current drive, ±0.5 A about 1.5 A (1.0-2.0 A), empty trap. A
      reference only; not analysed.
    - Lucas then asked: "is what youre doing safe for the laser crystal?" AI control couldn't confirm it, so all current
      modulation stopped. Laser steady at 2.0 A since 00:50:13.
  - CHOPPER. Lucas: "we have a chopper. If you want to push on its and sweep frequencies use the chopper. One thing to
    note is when the chopper goes off sometimes it blocks the laser, so you have to nudge it."
    - runs/kr_chop.py: the MC2000B inner ring (10 slots, 20-1000 Hz) chops the beam fully on/off; the laser current is
      untouched. At the stop it checks the wide camera (zelux-29559, which images the beam) and nudges the blade until
      the beam is clear.
    - Analysis: the force is a 0/1 square wave, ~5× the ±0.1 A sine at the fundamental. The QPD route is marginal for
      x/y (open windows 8-24 ms); the close-up z/y lock-in is the main sensor.
    - 11-15 krypton_ai-3 (00:54:01-00:58:22): empty-trap reference, 30 frequencies 20-210 Hz, 7 s each. The blade stopped
      across the beam (level 2); 4 nudges cleared it (level 251).
    - 11-15 krypton_ai-4 (01:48:03-01:54:57), CYCLE 10, one record-through acquisition:
      - 0.20 K/min warm-up from 01:38:43. 17 bursts from 01:48:17 to 01:51:24 (10 s, then 6 s at ~5 s gaps),
        P4 1100 → 1153.
      - AI sizer: survivor 43 µm at burst 2, 66 µm after burst 17.
      - Then the chopper sweep (01:51:35-01:54:52) on the unfed sphere, 66 → 33 µm by the AI sizer. Beam clear at the stop
        (0 nudges).
      - The chopper's REF OUT read 10 Hz at the 20 Hz step and 25 Hz at the 22 Hz step. Analysis reads the real chop
        frequency from F.
      - Analysis is processing it. drive/chop_11-15-2026_krypton_ai_4_qpd.csv and _onphase.png exist (01:56). No README
        paragraph yet, and no rim-fit sizes.
  - Cycle 9 (00:35:37-00:40:52, 29 bursts) reached ~61 µm by the AI sizer. The sizer lost its object at burst 27 (00:40:22)
    and had ~62 µm again after burst 28; not checked whether that is the same sphere. The rim fit at 00:41 is 63 µm.
  - AI sizer rebuilt (two-level threshold plus arc fit). AI control says it is within ~1-3 µm of the rim fits, and it now
    takes µm/px from the dock's live calibration.
  - Lucas: "I do periodically change the zoom ... make sure [analysis] knows to always check the pixels and apply the
    calibration." Passed on. Every close-up file so far is 0.790755 µm/px "maxzoom", 180°. The crops vary:
    - krypton_ai-12 full frame;
    - krypton-18 128×132;
    - 11-15 krypton_ai-1 148×132;
    - 11-15 krypton_ai-2..4 204×112 at ~254 fps.
    - The suggested 340×160 crop was not used.
  - Access: heaters/LN2 re-armed to 08:01. AI access to ~10:00, 700 s burst budget.
  - Next: cycle 11 (queued ~02:20) grows as big as possible, recorded through, with unfed holds at 70/80/90 µm.
  - For the lab book (11/14 entry):
    - a "laser pushes z, x/y silent" paragraph with fig_r6_drive.png;
    - the chopper switch, with Lucas's crystal question as the reason;
    - cycle 8's 73 µm sphere seen whole full-frame;
    - cycle 10's chopper result once Analysis writes it up.
- (11/15 02:18, AI control) THE SUNDAY 02:00 PI BACKUP FROZE THE KRYPTON. This is the weekly IOTstack backup (memory
  "Sunday 02:00 backup parks the PIDs"). By the day rule it goes in the 11/14 entry. Checked in runs/hold_20261114.csv and
  runs/fill_cycle_20261114_2106.log.
  - Before (01:55-02:00): setpoints 121.9/120.9/121.9 (re-flood for cycle 11), P4 true ~1188-1190.
  - 02:00:03: the slow-control snapshot froze. The logger shows P4 stuck at 1188.11 and every PV, SP and output stuck,
    with the snapshot age rising 1 → 52 s.
  - The AI heater and LN2 arms auto-disarmed (snapshot > 30 s old).
  - 02:00:24: the LN2 fill loop stopped ("readings stale for 20 s"; 3 fills since 21:06).
  - 02:01: the 2 s logger stopped. AI control cancelled cycle 11.
  - ~02:17: slow control came back (MQTT fresh 02:17:32). Lucas re-armed heaters and LN2 until 10:17.
  - The heater PIDs came back PARKED: SP 3 K, output 0 % on all three zones, empty pv_expr. The logged pid PVs
    (123.40/122.53/122.68) are frozen restart values, not the walls.
  - 02:18: cube cal RTDs 115.80 (top) / 115.98 (bottom) / 115.67 (nozzle) K; Setra #1 712 mbar; Setra #4 raw 693.8.
    - Logger P4 true: 713 at 02:18:20, still falling, 703 at 02:18:46. About 480 mbar lost in 18 min.
    - Both gauges are below krypton's 735 mbar triple point, so the krypton is solid.
    - LN2 vessel 1.49 V, tree 92.75 K, still cooling.
  - Next: AI control asked Lucas to press defaults. Once the PIDs have a PV source again, it re-writes
    121.9/120.9/121.9 and the cube warms back through the triple point.
  - The logger restarted at 02:18, into hold_20261114.csv.
  - For the lab book: one line in the 11/14 entry, "the Sunday 02:00 Pi backup stopped slow control 02:00-02:17 and
    froze the krypton (P4 1188 → ~700 mbar, walls ~115.8 K)". Add the recovery once it is known.

## 11/15 ~10:30 - the krypton days are on the page (11/13 and 11/14)
- Lucas, 09:47 (relayed by AI control): "Tell the scribe to document everything from the past two days." Written: H2
  11/13/2026 (cooldown, mist recipe, RTD tests, catch-and-hold) and H2 11/14/2026 (10 Vpp, krypton-1..12, growth cycles 1-10
  and the night's N1-N5, trap modes, laser/chopper, the 02:00 backup freeze, control notes). Both unnamed. Manifest:
  runs/labbook_20261101/manifest.md (fig70-fig96).
- The night 02:00-09:47 was checked by a helper against hold_20261114.csv, aic_writes.log, the fill/kr_night logs, the 1 Hz
  archive and the Analysis README. Differences from AI control's 09:47 summary (sent to it):
  - freeze: walls/PIDs 113.9-114.8 K at 02:25, not 115.8 (krypton's triple-point T); Setra #4 lowest 562.5 mbar at 02:25:02,
    not ~700 (713 was the first reading back); defaults ~02:23:45 (inferred: PVs live), 115/114/115 at 02:24:35, ramp 02:24:50,
    735 crossed 02:38:42, flood 02:44:47.
  - 11-15 rim fits: ai-7 53→16 (sweep), ai-8 69→48, ai-9 79.1→53.9, ai-10 76→61 (arc peak 79.5), ai-11 59→13; "73-79" is not right.
  - 141 Hz: the Analysis verdict is "not a sphere mode; something at ~141 Hz drives the sphere"; "external shaking" is untested.
  - ports: errors from 02:27 on (~49k by 09:00), not one event; "16k TIME_WAIT, mostly Chrome" not checked (no saved netstat; a
    ~09:55 snapshot: 12,163 TIME_WAIT to :8000, client unidentified).
  - cycle 8 was not recorded through (kr_chain_c8 went to the sine sweep at its target).
  - kr_chop's 01:54:54 "level 131 after 0 nudges" was read while the blade still turned; it settled across the beam at 01:55.
- Not yet on the page: night cycle 6 (09:38-09:56, ai-12) and everything after 09:47 (11/15 day). Cycle 10's rim fit is pending.
- Still with Lucas: day names (11/1-11/14); delete the old fig66 image on 11/7 by hand; the fig50-53 swap on 11/3; no entries for
  11/9-11/12; 11/7 and 11/8 sit outside the November H1 toggle (the new days were appended after them, at the same level).
- (11/15 ~10:40, AI control) It accepted all seven corrections; the session log is fixed. It is leaving krypton_ai-11's
  acquisition.json note as raw data and asked that the book mark it empty-trap. Already done: the 11/14 laser-sweep H4 says
  the trap was empty and that the file note is wrong.
  - Also fixed on its side: kr_chop now waits 6 s and needs two settled readings (by QPD F while recording); grow_watch polls
    every 1 s (was 0.3 s).
- 11/15 DAY MATERIAL (after 09:47), not written yet:
  - Night cycle 6: 11-15 krypton_ai-12, 09:48:30-09:55:50 (checked). A-spread on a 78 µm sphere, a 40 s B3 hold, then a 94 s tail
    until it was gone. No rim fit yet.
  - Lucas's pole-piece recording 11-15 krypton/1, 10:06:52-10:08:08, empty trap (checked).
    - Close-up [356,604,100,72] at 339.8 fps (AI control said 337) on the front pole-piece edge.
    - Side camera [1164,640,80,60] at 383.6 fps (AI control said 386).
    - Analysis (ring/README "The 141 Hz source: the pole pieces don't shake"; night/edge_vs_sphere.png, edge141.png):
      - The edge shakes 234/226 nm rms (z/y) at 25 Hz, but < 3.6/< 2.3 nm at 141 Hz (2σ).
      - The empty-trap QPD limits pole motion against the beam to < 5-6 nm.
      - So the trap moving against the camera can't make the line. What's left: a 141 Hz force on the sphere (e.g. an AC
        field through the trap gradient) or the whole apparatus shaking (8 nm ≈ 0.6 mg).
      - Caveat: no sphere in krypton/1. Proposed tests: an accelerometer at ≥ 300 Hz, devices on/off with a sphere held, a
        pickup coil.
    - For the book: add a pointer line to the 11/14 "141 Hz line" toggle when 11/15 is written.
  - Lucas (10:1x, relayed): "You should resume your testing including cropping the camera frame to increase the frame rate."
    The AI now sets crops and fps itself:
    - from ~10:16, close-up [248,504,208,148] at 205.6 fps (sphere plus front pole-piece edge);
    - side camera [1164,640,80,60] at 383 fps, 65 µs exposure.
  - Next (AI control's plan): cycle 7 chopper test ~10:33, then undriven holds at 75/60/70/55/65 µm until ~17:30.
- (11/15 ~11:00, AI control relaying Analysis) NIGHT CYCLE 6 analysed (11/15-day material). Checked against
  runs/krypton_20261114/ring/README.md "Night cycle 6" (zfit_9_11_12.json, arc_d15ai12.csv, night/tail_c6clean.png,
  night/lineamp_c6.png); all numbers match.
  - Sizes (rim arcs): hold 77 → 72 µm (clipped, 172-186° arcs corrected); sweep 23 steps 71.4 → 47.9; undriven tail 47 µm →
    gone at 09:55:22, then ~28 s of empty trap. The AI sizer read 68 → 51 over the sweep.
  - z mode: cycle 6 alone 11.20 ± 0.08 Hz at 60 µm, 0.048 ± 0.007 Hz/µm, 1.40 ± 0.04 × Stokes, χ²_red 0.95 (the cleanest fit).
    Cycles 3+5+6: 11.27 ± 0.05 Hz, 0.047 ± 0.004 Hz/µm, 1.39 ± 0.04 × Stokes (no size slope, 0.0015 ± 0.0016 /µm), χ²_red 1.74.
    Linear in drive (0.93). Force constant: cycles 3 and 6 agree to 1 %; cycle 5's is 15-17 % higher.
    - The 11/14 entry quotes cycles 3+5 (11.27 ± 0.08, 1.36 ± 0.07). When 11/15 is written, give the 3+5+6 numbers there and
      add a one-line update to the 11/14 night cycle 5 toggle.
  - 141 Hz line, camera y: 7.6 nm (60-72 µm, 11σ), 7.4 nm (47-60 µm, 12σ); undriven tail < 3.8 nm (35-46) and < 5.2 nm (15-35).
    About 8 nm down to ~47 µm across three spheres, smaller below. Above ~70 µm the QPD loses it (the sphere blocks 95-98 % of
    the light).
  - New 133.4 Hz line: strong for ~7 s in the 73 µm hold (84-256× background, 0.4-0.5 Hz wide), weaker nearby, barely in cycle
    3's hold, absent with the trap empty, fixed in frequency. "Probably another intermittent outside source" is AI control's
    reading; the README only says it is a separate fixed line.
  - Next: cycle 7 chopper test = 11-15 krypton_ai-13.
- (11/15 ~11:10, AI control) Late morning, 11/15-day material. Checked: acquisition.json and sidecars, runs/aic_writes.log,
  runs/grow/drive_20261115_104319.csv, runs/kr_chop_20261115_104703.csv and _105035.csv, runs/grow/grow_20261115_101617.csv.
  - Crops from ~10:16 (Lucas: "You should resume your testing including cropping the camera frame to increase the frame
    rate"):
    - close-up [248,504,208,148] at 205.4 fps (sphere rest spot plus the front pole-piece edge), still 0.790755 µm/px;
    - side [1164,640,80,60] at 383.7 fps, 65 µs exposure (exposure not in the sidecar; AI control's figure).
    - A new 1 Hz sizer file from 10:16:17.
  - Cycle 7, the chopper test: 11-15 krypton_ai-13, 10:43:19-10:51:55.
    - Ramp 0.20 K/min from 10:33:14. 16 bursts; 74.3 µm after burst 16 at 10:46:18. That is the AI sizer (drive CSV); AI control
      called it a rim fit, but the Analysis session hasn't sized it yet.
    - Chopper at 20 Hz on the sphere 10:47:14-10:48:45 (laser steady 2.0 A), 67.6 → 54.2 µm by the AI sizer.
    - Unfed tail: 21 µm at 10:50:12, gone at 10:50:26.
    - Empty-trap chopper reference at 20 Hz 10:50:46-10:51:46, inside the same acquisition.
    - Blade clear at both stops (level 250, 0 nudges).
    - Verdict pending from the Analysis session.
  - ~10:52 Lucas changed the LN2 dewar ("you have all you need for refills"), per AI control; not in the fill log.
  - Cycle 8 from 10:51:56 (flood setpoints written): an undriven hold. 60 s of empty trap, then grow to 75 µm and watch it
    evaporate untouched.
- (11/15 ~11:30, AI control relaying Analysis) Checked against ring/README.md "Cycle 7, the 20 Hz chopper test" and
  "Exposure correction"; everything matches.
  - EXPOSURE CORRECTION. The close-up is global-shutter; its exposure (from the archive's frames.csv, not the sidecar) averages
    fast motion as sinc(fT). At 141.3 Hz:
    - cycles 3/5/6: 3368 µs, ×1.50;
    - cycle 7: 2805 µs, ×1.31;
    - krypton/1 edge: 2856 µs, ×1.33.
    - Corrected: the sphere's line is ~12 nm rms at 47-72 µm (was ~8), ~5-6 nm at 30-45 µm; Lucas's edge < 3.0 nm (y),
      < 4.8 nm (z).
    - QPD, 25 Hz and z-mode numbers are unaffected.
    - DONE ON THE PAGE (11/14), at ~11:40, by update_content:
      - the 141 Hz toggle's verdict now has 12 / 5-6 nm, with a "(Corrected 11/15 ...)" note giving the old 8 / 3-5 nm;
      - an "(Update 11/15 ...)" line there: the edge null, cycle 7's boosted vertical response, structure not ruled out, see 11/15;
      - N4 toggle "about 0.01 µm rms as read (about 0.015 after the exposure correction)";
      - chopper toggle: the 140-147 Hz ring is not electronic (an update line).
  - CYCLE 7 RESULT (krypton_ai-13):
    - Rim fits: hold 73.6 → 68.6 µm (so AI control's "74 µm rim fit" stands); chop 66.7 → 50.6; tail 48.6 µm → gone ~10:50:25.
    - Camera at the chop harmonics: z 454 nm at 20 Hz; at 140 Hz (the 7th harmonic) z 2.4 nm, y 2.3 nm raw (3.0 corrected).
      Free-mass scaling predicts 0.9 (z) and 0.06 nm (y), so y is ~40× and z ~2.5×.
    - QPD H/F: a phase-locked ~140 Hz oscillation, ~10 nm (3.3× the noise), none on the empty trap; damped-cosine fit 140.5 Hz,
      Q 16 (unstable per third). It repeats ai-4's 140-147 Hz ring.
    - Edge: nothing at the chop harmonics (≤ 1-2 nm); the chopper doesn't shake the structure.
    - The 141.3 Hz line persisted while the blade spun (sphere y 8.4 nm raw, 11.0 corrected): the chopper isn't its source.
    - x: no evidence either way.
    - Revised reading (Analysis): a vertical sphere mode near 140 Hz (FEA: 155 Hz) would amplify a 141.3 Hz excitation by up
      to ~Q (15-40). Then a structure motion of ~0.3-1 nm, below the edge limit, gives the sphere's ~12 nm. Q ∝ d² also predicts
      the line's fall from 57 to 40 µm (×0.49, measured ~×0.5). The line itself is still not a free mode. Analysis is telling
      Lucas.
  - NEXT:
    - cycle 8: an undriven 75 µm hold (warm-up ~11:36);
    - cycle 9: maps the mode with the chop's 3rd harmonic. A 75 µm sphere, 15 s at each of 47, 43, 51, 35, 45, 49, 20, 46, 53,
      48, 47 Hz (3f = 129-159 Hz; 35 Hz the control), then the same list on the empty trap at 8 s each.
- (11/15 ~12:50, AI control: cycle 8, the iris, cycle 9) Checked against ring/README.md "Cycle 8, undriven hold" and
  "QPD calibration break", and the files under ring/night (arc_d15ai14/15.csv, chopmap_c9qpd.csv,
  resonance_c9qpd.json/png). Also checked runs/kr_chop_20261115_123220/123658.csv, aic_writes.log, and the scope files of
  krypton_ai-14/15. The README had no cycle 9 section yet at 12:43; the cycle 9 numbers below come from the night/ files.
  - CYCLE 8 = krypton_ai-14, 11:46:41-11:54:26 (ramp 11:36:36 → stopped 11:54:26), an undriven hold.
    - 60 s of empty trap, then growth.
    - Rim fit 78.3 µm at 11:50:22. AI control's "79" is the raw arc, before the short-arc correction.
    - Shrinking, by rim fit: 73.0 at 11:50:59, 49.9 at 11:53:04, ~30 µm at ~11:54:00 (33.5 at 11:53:54, 28.1 at 11:54:07).
      README: 30.4 at 11:53:52. AI control: 11:54:06. Use "about 11:54".
    - Last arc 16.7 µm at 11:54:26, so gone ~11:54:30.
    - Which line the sphere shows depends on its size. QPD, pooled over cycles 3, 5, 6 and 8, fits with Δχ² > 10:
      - ≥ 72 µm: 133.4 ± 0.3 Hz (18 fits);
      - 68-72 µm: mixed, 133-141.5 Hz;
      - ≤ 68 µm: 140.5-142 Hz.
    - Each line stays fixed in frequency. At 75 µm the raw H (3.1e-3 V over a 1.8e-3 floor) and the raw F both show it, so it
      is not an F-normalisation artefact.
    - Empty trap: nothing at either frequency.
    - Camera (exposure-corrected): 141.3 Hz in y at 13-15 nm for 56-67 µm, ~9 nm at 45-54 µm. Absent at 69-77 µm (limits
      8-13 nm) and below ~40 µm. The camera can't confirm 133.4 Hz on the big sphere (limits 8-38 nm).
    - Edge in this crop: limits of only 9-15 nm.
    - Not established: a broad passive hump at 128-148 Hz (the empty trap's 125/150 Hz lines frame it; similar humps
      elsewhere).
  - IRIS, ~12:28: Lucas opened the QPD iris "so now the qpd and camera that looks at the qpd wont be clipped when we have a
    large sphere" (his words, relayed by AI control).
    - QPD on the empty trap, beam on (scope files):
      - F 1.00 → 1.69 V (AI control said ~1.5);
      - G 1.64 V → the +5 V rail (93 % of beam-on samples). The scope flagged a G overflow in 298 of 301 files of
        krypton_ai-15, against 18 of 275 in -14;
      - H −3.75 → −2.71 V, still in range.
    - So x is clipped from cycle 9 on until G is re-centred. AI control asked Lucas to re-centre between cycles.
    - The README treats this as a QPD calibration break: compare QPD amplitudes only on one side of it. The close-up camera is
      unaffected.
  - CYCLE 9 = krypton_ai-15, 12:30:10-12:38:48 (ramp 12:20:35 → stopped 12:38:48), the "chase".
    - The step list was changed at 12:00 from the interleaved one (in my ~11:30 NEXT) to an ascending one. Steps 43, 44, 45,
      46, 47, 48, 49, 51, 53 Hz, ~15 s each, 12:32:27-12:34:47. 3f = 129, 132, 135, 138, 141, 144, 147, 153, 159 Hz.
    - Then 35 Hz (3f 105) and 20 Hz (3f 60) as controls, to 12:35:18.
    - Laser steady (no current modulation). The acquisition note's "card sine peak 2.0 A" is template text.
    - Sizes (rim fit): 77.1 µm at the first arc, 12:32:15 (AI control's "78"). Step means 75.0 → 56.8 µm over the sweep, 53.1
      at 35 Hz, 49.9 at 20 Hz. Gone ~12:36:50.
    - Empty trap: the same list at 12:37:05-12:38:40, 6-13 s per step (not 15 s, nor the 8 s first planned).
    - Blade clear at both stops (level 250, 0 nudges).
    - RESULT, QPD H/F at the 3rd harmonic, sphere minus empty. Matches AI control:
      - 0.035 at 129 Hz (75 µm), 0.047 at 132 (73), peak 0.049 at 135 (71), 0.046 at 138 (69), 0.032 at 141 (67), 0.019 at
        144 (65), 0.011 at 147 (62), 0.008 at 153 (60), 0.004 at 159 (57);
      - phase 132° → −2°.
      - Fit: f0 135.6 ± 0.6 Hz, Q 16.7 ± 2.4 (FWHM 8.1 Hz), χ²_red 1.23, over 57-75 µm. Figure night/resonance_c9qpd.png.
      - Controls: 0.0004 at 105 Hz and 0.0015 at 60 Hz, 25-140× below the peak.
    - Reading (Analysis via AI control): the first measured vertical (y) mode, ~135 Hz at ~70 µm (FEA 155 Hz). The ~20 Hz
      height hump was only ever tentative.
    - The width is 2-3× gas drag alone.
    - Open: whether f0 moves with size. Every chase point is also a different size, so this fit assumes a fixed mode. Cycle 10
      runs the same steps downward to decide.
    - My note on "why big spheres show 133.4": at ~70 µm, 133.4 Hz sits 0.3 FWHM from f0 and 141.3 sits 0.7 FWHM. For smaller
      spheres to favour 141.3, the mode has to move up as they shrink, which is what cycle 10 tests.
    - TO RECONCILE (asked AI control). Earlier laser-modulation sweeps found no x/y resonance:
      - part 2 at 00:41: 130-210 Hz;
      - night cycle 2, 04:15: 122-172 Hz at 69 → 48 µm, H limit ~1.5 %.
      - The README says those drives push only along z, so the nulls say nothing about x/y. The 11/14 page's N2 toggle may
        need an update line once the Analysis says how cycle 9 squares with them.
  - (~13:00, AI control's reply; checked against runs/grow/grow_20261115_101617.csv)
    - Cycle 9 size: the live sizer read 78.3 µm at 12:32:14-15, right after the last burst at 12:32:11.8; 76.4 at the first chop
      step, 12:32:27. Write it as "77 µm (78 on the live sizer)". The Analysis arc tracker is the record. Cycle 8: "about 11:54".
    - Accepted by AI control: F 1.00 → 1.69 V, G at the rail on 93 % of beam-on samples (298/301 files), H −3.75 → −2.71 V,
      and the 6-13 s empty-trap steps.
      - Why the steps varied: the 8 s dwell counted from the set command, and big steps slewed.
      - From cycle 10 on, kr_chop waits up to 8 s for the lock and counts the dwell from it.
    - The nulls question went to Analysis, which will answer me directly in its own words and add the cycle 9 section to the
      README. Don't word it for them.
    - Cycle 10 (anti-chase) is waiting for the flood.
- (11/15 ~13:15, Analysis's answer about the earlier nulls, forwarded verbatim by AI control) Checked against ring/README.md
  "Cycle 9, the chase chop map". That section is now written (README 13:02), with the subsection "The earlier nulls,
  re-analysed with the camera"; the cycle 2 and 4 sections are marked superseded.
  - The "no x/y resonance" nulls were QPD-only. Re-analysed, the camera shows the vertical resonance (exposure-corrected):
    - cycle 4: 19-23 nm at 134-137 Hz (69-75 µm), ~10 nm at 138-147 Hz, at the noise at 148-156 Hz; 110 Hz references
      1-7 nm;
    - cycle 2: 13-77 nm at 129-145 Hz on the ≥ 50 µm sphere (33 nm at 139 Hz, 9σ); at the noise at A = 0.1;
    - part 2 (00:41): too few steps to say.
  - Why the QPD missed it: before the iris change, a 70 µm sphere blocked ~97 % of the QPD light (F 0.02-0.06 V). The
    part-B statistic had a ~4 % limit (the old "~1.5 %" for cycle 2 is withdrawn), most likely too insensitive. Analysis
    hasn't put a number on that.
  - WITHDRAWN: "the laser pushes only along z". The card sine at A = 0.2 modulates 0.215 of full power and the chop's 3rd
    harmonic 0.212, the same force, and both drive the vertical mode. The chopper drives it ~2.5× harder (55 vs ~22 nm), for
    reasons still open; the blade wiping across the beam at each edge is one candidate.
  - Cycle 9 camera y at 3f: 32, 47, 55, 46, 38, 30, 17, 7, 4 nm at 129-159 Hz. z only 4-10 nm; the edge at the noise. The
    camera agrees with the QPD.
  - Gas drag alone would give a FWHM of 2.5-3.5 Hz at 70 µm. A moving f0 is fully degenerate with the rising scan
    (correlation −1.00); cycle 10 separates them.
  - DONE ON THE PAGE (11/14), ~13:15, one update_content, no warnings. Additive update lines, nothing removed:
    - at-a-glance trap-modes bullet: "; revised 11/15: the camera shows a vertical mode near 135 Hz in these runs, which the
      QPD alone missed";
    - at-a-glance laser-drive bullet: "pushes only along z" → "pushes along z ... (Revised 11/15: not only along z; it also
      drives the vertical mode near 135 Hz.)";
    - the trap-modes H3 title gets "; y revised 11/15", and its intro a "(Revised 11/15: ...)" sentence giving cycle 9's
      135.6 Hz, Q about 17;
    - the laser sine toggle: title "(revised 11/15)"; an update after "It needs a sideways kick" (withdrawn; part 2 had too
      few steps);
    - N2 and N4: titles "(revised 11/15)", plus an update bullet with the camera numbers.
  - ASKED Analysis (via AI control): does the 11/14 chopper toggle's "y shows no resonance from 20 to 200 Hz" (krypton_ai-4,
    01:51, 66 → 45 µm, fig_r8; README "Close-up y: at 1-2× noise everywhere") still stand? Left unchanged until they say.
  - FOR 11/15: cycle 9 has both QPD and camera tables; the figure is night/resonance_c9qpd.png.
  - (~13:25, AI control) Passed the krypton_ai-4 question to Analysis, with runs/kr_chop_20261115_015125.csv. Checked against
    that table (sizes from the live sizer):
    - 01:51:35-01:53:15: steps 53 → 113 Hz at 66 → 55 µm. The 3rd harmonics at 60-65 µm were 159-189 Hz (53, 56, 58, 63 Hz).
    - Near 130-145 Hz only late:
      - 28 Hz (5th harmonic 140) at 53 µm;
      - 20 Hz (7th harmonic 140, the cycle 7 setting) at 54 µm, not in AI control's list;
      - 44 and 47 Hz (3f 132, 141) at ~47 µm;
      - the 130 and 140 Hz fundamentals at 44-43 µm.
    - Steps were only 4-10 s.
    - Likely reading: the sweep missed the mode at the sizes where it is strong. The update wording is Analysis's; the chopper
      toggle stays unchanged until it arrives.
  - (~13:40) Analysis's krypton_ai-4 answer came in two messages; the second replaced the first.
    - The first gave the 130/140 Hz steps at 23-26 µm and the sphere ending near 21 µm, from its track. Its track sizing failed
      at 01:54:03-01:54:17: 44 → 25 µm in 14 s, which evaporation can't do. The track log (trkd15ai4) jumps from 54.8 to
      30.5 px between 363 and 373 s.
    - The live sizer (grow_20261115_004628.csv) shrinks smoothly instead: 46.7 µm at 01:54:06, 43.1 at 01:54:18, 30.8 at
      01:54:54.
    - Corrected (README line ~624 now matches): the drive reached 130-145 Hz only at ≤ 53 µm (AI rim sizer, reads ~3 µm high):
      - the 5th of 28 Hz at ~53 µm;
      - the 3rd of 44/47 Hz at ~47 µm;
      - the 130/140 Hz fundamentals at 43-44 µm;
      - at 60-65 µm the 3rd harmonics were at 159-189 Hz.
    - There the camera y is 6-12 nm, exposure-corrected, at 1-4σ. That doesn't bound the 135.6 Hz mode.
    - DONE ON THE PAGE (11/14), ~13:40: the chopper toggle "00:54-01:55 The chopper as a pusher" now has a "(Revised 11/15:
      ...)" sentence after its bold verdict, in Analysis's corrected wording. No warnings.
    - Note: that toggle and the README still give the run as "about 66 → 45 µm". The live sizer reads 66 → ~31 µm at the
      01:54:52 stop. Left as is.
- (11/15 ~14:00, AI control: QPD range, cycle 10, cycle 11) Checked against krypton_ai-16's acquisition.json and scope
  files, runs/kr_chop_20261115_134753/135231.csv, grow/grow_20261115_101617.csv and kr_night_20261115m.log.
  - QPD RANGE, ~13:12. Lucas: "I cant recenter so increase the range if the signal is clipped".
    - Scope G and H set to ±10 V; F stays ±5 V (krypton_ai-16 ranges F 5, G 10, H 10; no overflow files).
    - The h5 files carry one window (voltage_max 10), so read volts from each file's attrs.
    - G still flat-tops at 7.07 V in every sampled file (60 of 60), with no overflow flag: the ceiling is upstream, at the
      QPD/K-Cube output. So x is still clipped.
    - Lucas: "or, we reduce the laser power" / "Recall, if the signal is too large we can also turn down the laser".
    - The laser goes to 1.65 A for the remaining undriven holds (driver log 13:55:14: "restarted from cycle 11 (undriven
      holds) with the laser at 1.65 A"). That is ≈ 0.54 of 2.0 A's power, by Analysis's threshold estimate of ~1.23 A.
      2.0 A is restored at day's end.
  - CYCLE 10 = krypton_ai-16, 13:44:50-13:55:04, the ANTI-CHASE.
    - Laser steady 2.0 A, so the drive matches cycle 9. Bursts from 13:45:04.
    - Chop DOWN 53, 51, 49, 48, 47, 46, 45, 44, 43 Hz (3f 159 → 129), then 35 and 20 Hz, 13:48:01-13:51:31. Dwell 15 s from
      lock (the new kr_chop rule); steps 15-24 s apart.
    - Live sizer at the steps: 74.3 µm at 53 Hz, 66.0 at 47, 60.5 at 45, 52.6 at 43; 49.4 at 35, 41.5 at 20, 36 at the
      stop. Gone ~13:52:10 (14.6 µm at 13:52:08, nothing at 13:52:14). AI control said ~13:52:20.
    - Empty trap: the same list, 13:52:42-13:54:55.
    - Blade clear at both stops (level 250, 0 nudges).
    - Test: a mode moving with size should peak near 47 Hz (3f 141 at 66 µm); a fixed 135.6 Hz mode near 45 Hz (3f 135 at
      60 µm). Both match the step table. Analysis is fitting it jointly with cycle 9.
    - Rim fits still to come from Analysis.
  - CYCLE 11 (undriven hold, 55 µm target, laser 1.65 A) started 13:55:14.
- (11/15 ~14:15, AI control relaying Analysis ~14:00) CYCLE 10 SETTLES IT: the vertical mode MOVES with size. Checked
  against the README section "Cycle 10, the anti-chase chop map" (README 14:09), night/chopmap_c10qpd.csv, mode_joint.json
  and mode_joint.png.
  - Cycle 10, QPD H/F at 3f, sphere minus empty. H inside ±7 V in every step; G unusable (flat-tops at ~7.05 V):
    - 3f 159/153/147/144/141/138/135/132/129 Hz at 74/71/69/67/64/61/58/54/50 µm;
    - amplitude 0.011/0.009/0.012/0.016/0.030/0.016/0.009/0.003/0.003;
    - phase 20/4/6/16/65/119/131/146/142°.
    - The peak is at 141 Hz on the 64 µm sphere, as the moving-mode model predicted. A fixed 135.6 Hz mode would peak at
      135 Hz (58 µm), which reads 0.009.
    - Controls: 0.0002 at 105 Hz, 0.0014 at 60 Hz.
    - Sizes are Analysis's (track/rim arcs). The live sizer reads ~2-3 µm higher (66.0 at 47 Hz, 60.5 at 45).
  - JOINT FIT, cycles 9 + 10 (r42_joint_mode.py; f0(d) = a + b(d − 65)):
    - Q ∝ d² (gas) model: f0 139.7 ± 0.5 Hz at 65 µm, df0/dd −0.64 ± 0.09 Hz/µm, Q 23 ± 3 at 65 µm, χ²_red 1.15.
    - Q-constant model: 139.6 ± 0.4, −0.65 ± 0.08, Q 26 ± 4, χ²_red 1.31.
    - AI control's message mixed the two (139.6 ± 0.4 and 0.65 ± 0.08 from Q-constant; Q 23 ± 3 and χ² 1.15 from gas). The
      page uses the gas model throughout. Told AI control.
    - f0 ≈ 132 Hz at 76 µm, 140 at 64, 149 at 50, 156 at 40 (FEA vertical 155 Hz).
    - Stokes alone would give Q ≈ 48 at 65 µm, so the damping is ~2.1× gas drag (z: 1.4×).
    - Cycle 9's single-mode 135.6 Hz / Q ≈ 17 is SUPERSEDED.
  - What it explains: the mode crosses 133.4 Hz at ~75 µm and 141.3 Hz at ~62 µm, where each passive line shows on undriven
    spheres. The lines are narrow outside excitations, amplified by a size-tuned vertical mode. They are not sphere modes,
    and not pole-piece motion we can see (the edge < 3 nm, the sphere ~12 nm).
  - Camera confirmation to follow (~14:10).
  - DONE ON THE PAGE (11/14), ~14:15, one update_content, no warnings. Every "135.6 Hz, Q about 17" / "near 135 Hz"
    reference I had added this afternoon now reads:
    - "139.7 Hz at 65 µm, rising 0.64 Hz per µm as the sphere shrinks, Q about 23" (H3 intro and N2), or "near 140 Hz";
    - the chopper toggle: "which at 44-53 µm sits at about 147-153 Hz" (my numbers from the gas-model fit);
    - the 141 Hz toggle: an "(Update 11/15, afternoon: ...)" line on the two crossings;
    - N4: "See 11/15, cycles 9 and 10".
  - FOR 11/15: the lead figure for the mode is night/mode_joint.png (amplitude, phase, and where each step sat against the
    fitted f0(d)).
- (11/15 ~14:25, Analysis via AI control) CYCLE 10 CAMERA. Checked against night/chopmap_c10.csv (14:15). Its y3/z3 columns
  are already exposure-corrected: r40_chopmap.py applies exp_gain, so don't correct again.
  - Close-up y at 3f, nm (noise): 159 7.4 (1.5), 153 11.5 (3.9), 147 14.8 (2.5), 144 24.2 (7.1), 141 49.6 (1.8),
    138 24.0 (2.2), 135 12.9 (0.7), 132 7.2 (1.2), 129 4.4 (4.6). Control at 105 Hz: 1.1.
  - The peak is at 141 Hz on the 64 µm sphere, as on the QPD. z at 3f is ≤ 6 nm (6.2 at 141 Hz); the edge stays at the
    noise (0.3-9.6 nm).
  - Both sensors confirm the moving vertical mode. Cycle 9's camera peak was 55 nm at 135 Hz (71 µm).
  - Analysis confirms the gas model throughout: f0 139.7 ± 0.5 Hz at 65 µm, −0.64 ± 0.09 Hz/µm, Q 23 ± 3 at 65 µm (∝ d²),
    χ²_red 1.15. The README lists both rows; the session log quotes the gas row.
  - DONE ON THE PAGE (11/14), ~14:25: the chopper toggle's line now says it's an extrapolation, in Analysis's wording: "below
    its 50-75 µm range ... 147-153 Hz at 44-53 µm ... 6-20 Hz below it, about 0.7-1.5 linewidths (Q about 10-15) ... a weak
    response is what the mode predicts". I checked the arithmetic: Q(53) 15.3, Q(44) 10.5; linewidths at 53/47/44 µm about
    9.6/12.6/14.6 Hz.
  - CYCLE 11 (undriven hold, 55 µm target, laser 1.65 A): ramp from 14:15:23, recording ~14:25.
- (11/15 ~14:50, AI control: cycle 11, the QPD at 1.65 A, the SRS amplifiers) Checked against krypton_ai-17's
  acquisition.json and scope files, and grow/grow_20261115_101617.csv. Everything matches.
  - CYCLE 11 = krypton_ai-17, 14:24:42-14:30:48. The first undriven HOLD at 1.65 A (note: "laser steady 1.65 A").
    - 60 s of empty trap first.
    - Live sizer: 38 µm at 14:25:55, 66.4 µm at 14:26:31-14:26:43 (target 55, overshot), 53 at 14:28:21, 33.6 at 14:29:35,
      15.4 at 14:30:11, gone by 14:30:23.
    - ~20 s of empty trap after.
    - No rim fit from Analysis yet.
  - QPD AT 1.65 A (median volts from the file attrs; scope F ±5, G/H ±10 V, no overflow):
    - empty trap: F 0.935, G +3.28, H −0.93 V. At 2.0 A, F was 1.64-1.69 V (my 12:37 check: 1.69), so the power ratio is
      0.55-0.57;
    - with the 60-66 µm sphere: F 0.55, G +3.6 (max 4.4), H −0.47 V;
    - G peaks at 4.4-5.1 V, well under the 7.05 V ceiling. So x (G) is unclipped and usable from cycle 11 on.
  - Lucas: "we are also using an amplifier - we are using an srs variable gain amplifier for both x and y. We can adjust the
    gain if we want to use full power for the laser." So the 7.05 V ceiling is most likely the SRS output, not the K-Cube.
  - Lucas's decision: "Let's keep using lower power for now - I can adjust gains and recenter the beam tomorrow if we need
    it". The laser stays at 1.65 A for all remaining holds today.
  - HINT, NOT A RESULT: d0²/lifetime after the growth stop ~20 µm²/s at 1.65 A (66.4² / ~215 s = 20.5, checked), against
    22-25 at 2.0 A (cycles 7, 8, 10). Within the scatter; Analysis will look across the holds.
  - CYCLE 12 (HOLD, 65 µm target, 1.65 A) is waiting for the flood.
- (11/15 ~16:00, AI control: the X MODE, cycle 12; plan for cycles 13-14) Checked against krypton_ai-18's acquisition.json,
  the README (Cycle 12 section, line ~235), night/chopmap_c12qpd.csv, resonance_c12qpd_G.json / resonance_c12qpd.json,
  arc_d15ai18.csv, kr_chop_20261115_154313.csv / _154802.csv and kr_night_20261115m.log. It matches.
  - LUCAS'S GOAL (~14:45, relayed): "What I really need from the krypton runs is being able to measure z resonance and if
    possible in X and Y also ... show that we have resonances in X Y and Z and then we're done". Log 14:47:51: cycles 12-14
    restarted as an X SEARCH; Analysis's final lists set 14:48:47 (chop 3rd harmonic, 1 Hz fundamental steps, 7 s each).
  - CYCLE 12 = krypton_ai-18, 15:40:00-15:50:06, laser 1.65 A (acquisition note "laser steady 1.65 A").
    - Grown with 6 s bursts to 77 µm (live sizer) at 15:43:07.
    - Chop 34-49 Hz (skipping 40 and 47), 3f = 102-147 Hz, 15:43:24-15:45:51. Live sizer 76.6 → 55.4 µm; rim fit 75.2 → 54.8
      (AI control said 76 → 58; the README says 75 → 56).
    - Passive tail: last rim fit 9.3 µm at 15:47:51, gone ~15:47:55. Then the same list on the empty trap, 4 s each,
      15:48:02-15:50:06.
    - Log label slip: line 129 says "on a 66 um sphere (laser steady 2.0 A)". Stale text in the driver; the sphere was 75 µm
      and the laser 1.65 A.
  - RESULT (Analysis, G/F at 3f, sphere minus empty): x = 127.39 ± 0.48 Hz at d ≈ 66 µm, Q 14.9 ± 1.7 (apparent),
    χ²_red 0.35, fit over 55.8-75.0 µm (resonance_c12qpd_G.json).
    - Map (chopmap_c12qpd.csv, G3): 0.0017-0.0050 at 102-117 Hz (75-69 µm); 0.0142 / 0.0195 / 0.0176 at 123 / 126 / 129 Hz
      (67.3 / 66.1 / 64.8 µm); 0.0128 at 132; 0.0078-0.0079 at 135-138; 0.0050-0.0051 at 144-147. So "0.014-0.018" is
      really 0.014-0.019; the peak step is 126 Hz at 66 µm.
    - Phase 128 / 112 / 97 / 115° at 108-117 Hz, 96 / 54 / 26 / 9° at 123-132, −14 / 1 / −4 / −35° at 135-147. The swing
      matches.
    - Empty trap: G3 ≤ 0.003, random phase (README).
    - H in the same run: one-f0 fit 143.1 ± 3.0 Hz, Q 7.3 ± 2.2, χ²_red 1.73 (resonance_c12qpd.json). That is the known y
      mode (y model 138-144 Hz at 58-66 µm).
    - NOTE: H3 has its biggest point, 0.0247, at the same 126 Hz step as G's peak (4 files; the rest of H is 0.004-0.012).
      The README mentions it without comment. It could be x leaking into H (QPD axes not exactly the trap's) or chance.
      Not asked yet; worth one line in the entry's caveats.
  - WHY x: the FEA as drawn has z/x/y = 10/77/86 Hz; measured y 139.7 at 65 µm (×1.62), x 127.4 at 66 µm (×1.65),
    z 11.3 (×1.13). x/y 0.91 measured, 0.90 FEA. Checked.
  - CAVEATS (README): QPD only (the close-up looks along x; top and side cameras at 30 fps); one sweep with the frequency
    rising while the sphere shrank, so f0 is the crossing value at ~66 µm; if x moves with size like y, the true Q is ~20.
  - G's turn-on overshoot: G clips at 7.06 V for 1-2 samples after every chopper opening edge (lit plateau 4.2-4.7 V).
    Analysis's unclipped test now looks only inside the averaging window; cycle 10's map is unchanged.
  - THE THREE MODES for the at-a-glance: z 11.3 Hz (at 60 µm, gas-damped, Q 2-4); y 139.7 Hz at 65 µm (+0.64 Hz per µm of
    shrinkage, Q ≈ 23); x 127.4 Hz at 66 µm (Q ≈ 15, to be confirmed).
  - NEXT (log 15:56:13): cycle 13 = x anti-chase (chop 45 → 34 Hz from ~77 µm, crossing at ~71-74 µm); cycle 14 =
    small-size chase (hold to ~62 µm, then chop 42 → 51 Hz, crossing ~134 Hz near 55 µm if x moves like y). Laser 1.65 A;
    the run ends ~17:20.
  - ALSO IN THE README, NOT YET RELAYED (Cycle 11 section, line ~269), for the 11/15 entry:
    - cycle 11 rim fit 64.7 → 12 µm, gone ~14:30:18;
    - the 141.3 Hz line at 1.65 A is the same as cycle 8 at 2.0 A on the camera (12-15 nm at 59-65 µm), so the laser
      doesn't drive the line;
    - evaporation K = −d(d²)/dt: 24.3-27.2 µm²/s (mean ~25.3) at 2.0 A, cycles 6-10; 19.0-20.9 (~20.2) at 1.65 A,
      cycle 11. If the laser part scales with power, it is ~12 of the 25 at 2.0 A; one sphere only. A hold with the beam
      blocked would measure the no-laser rate directly;
    - r43_line_gain.py: the line's amplitude is nearly flat in size (mode × d^−2 fits best, log rms 0.21-0.24; flat 0.29;
      plain mode response 0.60-0.64). The forcing mechanism stays open.
  - DONE ON THE PAGE (11/14), ~16:05, additive: at-a-glance trap-modes bullet "(Update 11/15, afternoon: the x mode was
    found too, on the QPD: 127 Hz at 66 µm.)"; Trap modes H3 title + ", x found 11/15"; its intro "(Update 11/15,
    afternoon: cycle 12 found the x mode, driven with the chopper and read on the QPD's x channel: 127.4 Hz at 66 µm,
    Q about 15. See 11/15.)". No warnings. I did not say whether the 11/14 x nulls were limited by G clipping (unknown).
- (11/15 ~16:15, AI control: Analysis's camera cross-check for cycle 12) Checked against night/chopmap_c12.csv (16:11) and
  the README (Cycle 12 section, "Camera cross-check", line ~250). It matches.
  - Close-up y at 3f (exposure-corrected, nm): 3.6 / 5.7 / 6.7 / 7.4 / 4.3 / 7.8 at 102-117 Hz; 8.2 / 10.2 / 8.2 at
    123 / 126 / 129 Hz (67-65 µm); 8.9 at 132; 13.0 at 135; 17.6 at 138; 28.8 at 144 Hz (57.8 µm); 13.0 at 147.
    AI control's "10 nm at 126-129" is 10.2 at 126 and 8.2 at 129 (the README says 126 only).
  - y model at 57.8 µm: 139.7 + 0.64 × 7.2 = 144.3 Hz. Checked. So the camera finds y where the model puts it, with no
    peak at x's 127 Hz.
  - Noise (y3_noise): 0.9-3.6 nm at most steps, but 6.8 at 123 Hz and 6.6 at 132 Hz. "1-4 nm" holds except those two.
  - Close-up z at 3f: 1.5-6.1 nm, no feature. Edge 3 nm at 144 Hz (README; not in the csv).
  - The camera's 5f points at 205 Hz (64.6 nm) and 230 Hz (29.6 nm) alias to ~0.5 and ~24.4 Hz at 205.5-205.6 fps (the
    pole shake). Ignore them, as Analysis says.
  - VERDICT for the entry: the 127 Hz peak is on the QPD's x channel only. The close-up, which looks along x and sees y
    and z, shows no peak there, and its y peak sits at the y mode's predicted frequency. That is what an x mode should
    look like.
  - Small note, not raised: the step where H/F has its one 0.024 point (126 Hz) is also the step with the camera's
    10.2 nm y bump. Together they may mean a little vertical motion in the x mode (axes slightly tilted), or chance.
    It is a ~1σ camera excess, so not worth a line on the page unless Analysis takes it up.
- (11/15 ~16:50, AI control: X CONFIRMED, cycle 13 and the joint x fit) Checked against krypton_ai-19's acquisition.json,
  night/chopmap_c13qpd.csv, night/x_joint.json (16:43), arc_d15ai19.csv, kr_chop_20261115_162916.csv and
  kr_night_20261115m.log. It matches. The README has no Cycle 13 section yet.
  - CYCLE 13 = krypton_ai-19, 16:27:18-16:38:41, laser 1.65 A (note "laser steady 1.65 A"). The x ANTI-CHASE.
    - Grown with 6 s bursts to 80 µm (live sizer) at 16:29:10.
    - Chop 45 → 34 Hz (3f 135 → 102 Hz), 16:29:23-16:31:24. Live sizer 79 → 67 µm; rim fit 78.8 → 64.4 µm (map d 78.0 →
      65.2). "79 → 67" is the live sizer.
    - Sphere gone ~16:34:41 (last rim fit 9.2 µm at 16:34:40). Empty-trap list 16:36:32-16:38:41.
  - CYCLE 13 ALONE (G/F at 3f): G3 0.017 / 0.030 / 0.025 / 0.020 / 0.035 / 0.017 / 0.009 at 135 / 132 / 129 / 126 / 123 /
    120 / 117 Hz (78.0-71.5 µm), then 0.002-0.005 at 102-114. The biggest point is 0.035 at 123 Hz on the 73.5 µm sphere.
    Checked.
    - The second bump at 132 Hz is where H3 is 0.093 (132-135 Hz, 77-78 µm): the vertical mode leaking into G, about
      0.19 × 0.093 ≈ 0.018. That is why the joint fit needs the leakage term.
    - Phase: +104° at 117 Hz, +69 at 120, +1 at 123, −42 / −48 at 126-129, −79 at 132, −116 at 135. "+100° → −115°" holds.
    - The crossing moved to a bigger sphere and lower frequency (123 Hz at 73.5 µm against 127.4 at 66 µm in cycle 12), as
      expected for a mode that rises as the sphere shrinks.
    - H: 0.09 at 132-135 Hz on 77-78 µm; y model at 77.6 µm = 131.6 Hz. Checked. Keep quoting cycles 9-10 for y.
  - JOINT x FIT, cycles 12 + 13 (r44_joint_x.py; x_joint.json / .png), 26 steps, amplitude and phase:
    - gas model (Q ∝ d²): f0 127.50 ± 0.42 Hz at 65 µm, −0.599 ± 0.069 Hz/µm, Q65 23.3 ± 2.8, χ²_red 1.28 (dof 43);
      leakage κ = 0.186 ± 0.025 of the H response (phase −152°), i.e. "19 ± 2 %" is 18.6 ± 2.5 %;
    - constant-Q: 127.39 ± 0.40, −0.591 ± 0.076, Q 26.2 ± 3.4, χ²_red 1.43;
    - without the leakage term: χ²_red 2.80 (gas) / 2.92 (const). So the term is needed.
    - Quote the gas row, as for y.
  - COMPARE y (cycles 9-10): 139.7 ± 0.5, −0.64 ± 0.09, Q 23 ± 3. Fractional slopes −0.470 %/µm (x) and −0.458 %/µm (y).
    x/y = 0.913 (FEA as drawn 77/86 = 0.895). Stiffer than drawn: x ×1.656, y ×1.624. Checked.
  - INCIDENT: after the chop stopped at 16:31:24 the blade parked across the beam (F 0.0018 / 0.0014 V at nudges 1-2,
    16:31:42 and 16:31:52; 0.27 V after nudge 3 at 16:32:02). It drifted back and blocked the beam through the passive tail
    (the tail ended at its 270 s limit, 16:36:32, with F 0.0015 V). No QPD and no side camera from ~16:32:06 to 16:36:32; the
    close-up was fine. Every chop step was lit, so the result stands. AI control: kr_chop now re-checks 12 s after any nudge
    (not checked in the code).
  - THE THREE MODES (Analysis's lines): z 11.3 Hz at 60 µm; y 139.7 Hz at 65 µm (−0.64 Hz/µm, Q 23); x 127.5 Hz at 65 µm
    (−0.60 Hz/µm, Q 23). x is seen on the QPD only, chased and anti-chased; the close-up sees y but not x, as it looks
    along x.
  - NEXT: cycle 14 (a third x crossing near 55 µm), ~17:05-17:20.
  - DONE ON THE PAGE (11/14), ~16:50: my two x notes from ~16:05 now carry the joint fit. At-a-glance: "the x mode was
    found too, on the QPD: 127.5 Hz at 65 µm, and it also rises as the sphere shrinks." Trap modes intro: "cycles 12 and
    13 found the x mode ... 127.5 Hz at 65 µm, rising 0.60 Hz per µm as the sphere shrinks, Q about 23. The close-up looks
    along x and does not see it. See 11/15." No warnings. (Edited in place: they were my own notes of an hour before.)
- (11/15 ~17:00, AI control: Analysis's camera check for cycle 13) Checked against night/chopmap_c13.csv (16:48). It matches,
  with one small difference.
  - Close-up y at 3f (exposure-corrected): 65.2 ± 2.5 nm at 135 Hz (78.0 µm), 76.3 ± 4.8 at 132 Hz (77.2 µm), then 37.1 /
    31.9 / 12.3 ± 4.2 / 5.9 nm at 129 / 126 / 123 / 120 Hz; 2-9 nm at 102-117 Hz.
  - y model at 77.2 µm: 139.7 − 0.64 × 12.2 = 131.9 Hz. Checked. The camera peak is the vertical mode.
  - At x's 123 Hz (73.5 µm) the camera reads 12 ± 4 nm on y's falling tail, no bump of its own.
  - Camera z at 3f: 1.1-11.2 nm (11.2 at 132 Hz). "≤ 11 nm" holds.
  - DIFFERENCE: the pole-piece edge is ≤ 8.3 nm in y, but up to 12.6 nm in z (at 129 Hz) and 10.3 at 123 Hz. AI control's
    "edge ≤ 8 nm" is the y edge only. It doesn't change the reading.
  - VERDICT for the entry: in both x sweeps (cycles 12 and 13) the close-up finds y where the model puts it and doesn't see
    the x peak the QPD's x channel shows, as expected from its view along x.
- (11/15 ~17:20, AI control: the day's runs ended) Checked against kr_night_20261115m.log, fill_cycle_20261115_day.log,
  aic_writes.log and the session log.
  - 17:20:23 "stopping before cycle 14: time up". Cycle 14 (the small-size x chase) never started: LN2 fill #4 ran
    16:54:16-17:02:28 (492 s, probe 0.815 → 2.304 V), and the settle after it ran past the 17:20 end.
  - LN2 fills today (fill log): #3 15:01:57-15:10:03, #4 16:54-17:02. (Lucas changed the dewar ~10:52.)
  - End state (AI control / session log): laser back to 2.0 A, steady; chopper stopped; not recording; heaters at the flood
    setpoints 121.9/120.9/121.9 (last write 16:38:44, checked); P4 ~1040 (fill log: 1038.2 at 17:16); the close-up crop
    [248,504,208,148] @ 205.6 fps, the side crop [1164,640,80,60] @ ~383 fps and the scope's ±10 V on G/H left as set.
    The laser write isn't in aic_writes.log (not checked).
  - Today's recordings: krypton_ai-12 (night cycle 6, 09:48, belongs to 11/15 by time but is the night's last cycle),
    krypton/1 (Lucas's pole-piece recording), krypton_ai-13 (cycle 7, 20 Hz chop), -14 (cycle 8 hold), -15/-16 (cycles
    9/10, y chase/anti-chase), -17 (cycle 11 hold at 1.65 A), -18/-19 (cycles 12/13, x chase/anti-chase).
  - Session log: "2026-11-15 (10:10-17:20) — Krypton trap resonances in x, y and z" (AI control), with the three-mode table.
  - NOW: write the 11/15 entry.
- (11/15 ~17:35, Scribe) THE 11/15 ENTRY IS PUBLISHED: H2 "11/15/2026" appended at the end of the page (after 11/14, at
  the top level like 11/13 and 11/14). At a glance (7 bullets) + fig97; H3 "Trap modes in x, y and z" (fig98; H4s night
  cycle 6, cycles 9, 10, 12, 13); H3 "The 133.4 and 141.3 Hz lines" (c8_map; H4s krypton/1, cycles 7, 8, 11); H3 "The QPD"
  (fig99; one list toggle); Control notes. 14 pictures, all captioned; check_page: 275 media, no placeholders or pending
  uploads. Figures: runs/labbook_20261101/make_figures_krypton_1115.py; manifest.md updated.
  - 11/14: the night cycle 5 toggle got "(Update 11/15: with cycle 6 added, the joint fit is 11.27 ± 0.05 Hz at 60 µm,
    +0.047 ± 0.004 Hz/µm, damping 1.39 ± 0.04 × Stokes. See 11/15.)".
  - Not in the entry: the small coincidence at 126 Hz (H/F and camera y) in cycle 12 (~1σ); the AI's 12:00 step-list
    change detail; AI control's minor number slips (all recorded above).
  - STILL WITH LUCAS: where 11/7, 11/8, 11/13, 11/14 and now 11/15 sit (outside the November H1 toggle); day names; the
    old fig66 on 11/7; the fig50-53 swap on 11/3; no entries for 11/9-11/12.
- (11/16 ~09:00, AI control: the overnight run ended 08:30) Checked against the session log (top entry), ring/README.md
  (cycles 15-26), night/twomode_c9to26_bg_pn.json, z_crossover.json, z_morning_c25.json, the acquisition.json files,
  the kr_chop / kr_chirp tables and hold_20261114.csv. It goes on 11/15 (day rule: the night belongs to the day before).
  - Lucas's ask (~17:4x, relayed): "can we get better data? More data points for the lorentzian fit? More clear resonance
    turning on as the sphere gets bigger, transitioning from over damped to underdamped with size?"
  - 13 cycles, 15-27 = 11-15 krypton_ai-20..25 (c15-c20) + 11-16 krypton_ai-1..7 (c21-c27). Checked against the
    acquisition notes. Tracking: c15, 17, 19, 22, 23, 24, 26, 27. z steps: c16, 18, 20 (2.0 A), 25 (dawn). Chirp: c21.
  - Rim size at the first drive step (from the tables): c15 78, c16 88, c17 94, c18 97, c19 89, c20 86, c21 81, c22 86,
    c23 92, c24 89, c25 87, c26 86, c27 86 µm. AI control's "85-99" leaves out c15 (78) and c21 (81); "99 live / ~96 rim"
    for c18 matches (97 at the drive start, README "96-99, clipped").
  - SMALL DIFFERENCE: AI control quotes x 128.6 / y 140.7 Hz, Q ~20. That is the fit through cycle 22. The latest fit
    (c9-c26, 11 cycles, 07:55) is x 128.3 ± 0.3 Hz, Q 18 ± 1; y 140.7 ± 0.4 Hz, Q 22 ± 3 at 65 µm; χ²_red 1.89; 265 y and
    248 x steps, 36-94 µm. The entry uses the latest. Q's size power is flat-ish (x 1.0 ± 0.3, y 0.4 ± 0.8), most likely
    extra width from size drift during each step (Analysis), not damping.
  - z (stops, c16-19, 41 stops): 12.91 ± 0.16 Hz at 65 µm, +0.039 Hz/µm; Q = 2.38·(d/65)^2.37, critical at 33.6 µm;
    1.86 × Stokes. 2.0 A (c20) 13.00 ± 0.23; chirp (c21) 13.16 ± 0.17; dawn (c25) 12.65 ± 0.22. The laser-drive fit
    (c3/5/6) gives 11.50 at 65 µm: 1.1-1.4 Hz low at every size, most likely its method. So the published 11.27 Hz at
    60 µm (11/14 and 11/15 entries) is superseded: add update notes.
  - Chopper stop commands: cycle 16 had 20 of 36 ignored (found after, from F); from cycle 18 kr_chop checks F and
    resends: re-stops c18 10/27, c20 9/22, c25 10/26 (37-41 %). "~40 %" holds from c18 on.
  - Chirp (c21, 01:19-01:25, Lucas "Yes, run the chirp"): ±0.15 A about 1.65 A; 111 segments; z works (13.16 Hz), x/y
    fail (probe-power background ~10× the sphere).
  - Second QPD (K-Cube 69254645, scope A/B/C) from c23: A = beam power, B/C no coherence with G/H; the main QPD's
    off-centre spot (G/F ≈ 8) makes the junk. Recentre it.
  - LN2 fills (hold csv): 18:52, 20:45, 22:38, 00:35, 02:28, 04:23, 06:14, 08:06, each 8.1-8.2 min.
  - Crop: [196,504,260,148] for c18, [156,504,300,148] from c19 (README). Port exhaustion: grow_watch paced from 19:16
    (new grow file grow_20261115_191620.csv).
  - c27 (11-16 krypton_ai-7, 07:39-07:57, tracking, 86 µm) is not in the README yet: text only.
  - NOW: add the evening and night to the 11/15 entry (fig100 overview; Analysis's figures), with update notes on the
    earlier z/x/y numbers on 11/15 and 11/14.
- (11/16 ~08:45, Scribe) THE 11/15 EVENING AND NIGHT ARE PUBLISHED inside the 11/15 entry: fig100 + two at-a-glance
  bullets; H3s "Evening and night: x and y, every step on one resonance" (twomode c9-26; H4s cycles 15, 17, 19, 22, 23,
  24, 26, 27), "Evening and night: z through critical damping" (z_crossover; H4s 16, 18, 20, 25), "The laser chirp and the
  second QPD" (chirp_report_c21; H4s 21, 23), "Control notes, evening and night". 15 pictures; check_page 290 media, all
  captioned. Update notes (additive): 11/15 at-a-glance three-modes bullet, trap-modes intro, night cycle 6 toggle; 11/14
  at-a-glance trap-modes bullet and night cycle 5 toggle (z = 12.9 Hz at 65 µm from the stops; laser-drive fit 1.1-1.4 Hz
  low, its method).
  - OPEN: cycle 27 (11-16 krypton_ai-7) is text only until Analysis reports it; add its result to that toggle.
  - STILL WITH LUCAS: as before (placement of 11/7, 11/8, 11/13-11/15; day names; old fig66 on 11/7; fig50-53 on 11/3;
    no entries for 11/9-11/12).
- (11/17 ~01:40, AI control, new session local_882cbd74: facts for the 11/16 entry, night of 11/16-17) Checked against the
  acquisition notes, runs/kr_push_check_20261117.log, kr_push_cycle_20261117_night.log and the session log (Analysis
  entries 11-16 14:15 / 17:45 / 18:55 / 19:45).
  - Run 15 (11-16 krypton_ai/15, 19:07-19:20, 74 µm at 19:15:59, gone 19:17:46): the IR didn't move the sphere, and F/G/H
    didn't see the IR (Analysis: z < 0.15-0.2 µm static-equivalent, y < 14-30 nm; F unchanged at 0.2612 V). Lucas: "If we
    are not moving the sphere then we are not hitting it or we are using almost no power". He then realigned.
  - New layout (Lucas, ~01:00 11/17): the IR pushes, chopped, along the green imaging beam; the chopper is only in the IR
    path; ~30 mW at 1.5 A, enough to move a sphere 10-20 µm visibly; IR pick-off QPD A/B/C before the trap; green QPD
    F/G/H = readout; Zelux topdown now shows the IR after the trap.
  - ~01:25: IR-blocking filter before the readout QPD, chopper tilted. The IR chop still moves the green readout (F about
    −0.6 %, H most), following the IR's edges, not the chopper reference: most likely the IR heating a shared optic.
  - Leak test (checked, log): 11-17 krypton_ai/1 open 01:33:53-01:34:23 (A = 0.950 V), /2 blocked 01:34:46-01:35:16
    (A = 0.003 V), /3 chop 30/130/180 Hz 01:35:34-01:37:16. Table runs/kr_push_check_20261117_013346.csv.
  - Lucas left ~01:35. From 01:37:50 kr_push_cycle runs up to 5 cycles, target 85 µm, until 08:49 (log checked). Each:
    grow on the slow ramp with the IR blocked; IR on 10 s, then 3 block/unblock (Lucas's test); then fundamental x/y
    tracking, coast stops from 180 Hz, z steps below 40 µm, empty-trap reference. LN2 loop to 09:00; arms expire 09:07.
  - Day rule: 11/16 daytime and this night go in ONE 11/16 entry. The 11/16 00:00-08:30 cycles (21-27) are already on 11/15.
  - NOW: draft the 11/16 entry (afternoon push arm, IR push runs 14-15, the realignment and leak test); add the night's
    results when AI control sends them.
- (11/17 ~02:00, AI control: answers on the 11/16 daytime; Lucas's words verbatim from its chat) Checked what the logs hold:
  hold csv, aic_writes, acquisition notes.
  - 10:27 "I rearmed the heaters. Keep the cell cold while I work on the system." 14:03 "push arm is installed, start the
    krypton check. Chopper ref is in E and laser ref is in D. Most of the power is in the chopper arm. I have an amplifier
    on the signal readout. ..." 14:03-17:49 the push = the GREEN laser, one arm of the counter-propagating beam, the other
    arm the probe. Cross polarisation was PLANNED, not confirmed: write it so.
  - 15:42 "I am going to make sure the laser is on the sphere"; 16:51 "I've realigned things - can you grow a sphere and
    check whether we can push on it?" (cycle 2 = ai/12); ~17:10-17:20 "if I block the beam then unblock it and I dont see z
    move then something isnt quite right"; "I was setting the gains on the amplifier"; 17:24 "which qpd is nearly dark".
  - 17:49 the IR: "I chnged things so now you can push with the IR beam and it is much more powerful and still image with
    the green ... chopper still chops the IR and the a,b,c qpd is measuring it". 18:48 "IR is right to left on front camera".
    Runs 14, 15 on this layout.
  - 21:46 "you are over thinking things. ... we used teh green laser and moved the sphere 10 um or more, and even longer ago
    we could knock sphere out of the trap with the IR laser. If we are not moving the sphere then we are not hitting it or
    we are using almost no power."
  - Overnight warm-up (hold csv checked): fill loop stopped 22:30, arms expired 22:42; probe < 0.8 V from 23:33 (vessel
    dry); P4 997 at 23:37, then up; NO LOGGER DATA 23:38-01:07 and 08:58-10:27 (hold csv gaps); walls 123.8-124.4 K at 01:08 (AI control's 123.8-124.6 at 01:09 matches), PEAK
    125.6-125.8 K at 01:19-01:22 (after the fill opened at 01:09); P4 peak 1234.3 at 01:17:04. Back to flood ~01:35
    (pv 121.0-121.2, P4 1027). Lucas re-armed 01:07 (valid to 09:07); fill 01:09:03-01:19:21.
  - 01:11 Lucas: "Presently, the laser power is at 1.5 A and that is enough to give ~ 30 mW in the IR beam which can
    visibly move the sphere by ~ 10-20 um and enough green light that it has a large signal on the QPD." His figure, not
    an 11/16 measurement: write it as his expectation; the night's first cycle tests it.
  - AI control's scope-only tests 01:12-01:31 (empty trap, not in acquisitions): blade toggles show the Zelux topdown is
    now the IR after the trap (mean 21 on / 0.3 blocked); 37 Hz leak lock-ins before/after the filter (01:25) and the tilt.
  - LN2 fills 11/16 (hold csv): 10:28, 11:53, 13:51+13:56, 15:50, 17:48, 19:39, 21:34; then 01:09 (10.3 min).
- (11/17 ~02:30, Scribe) THE 11/16 ENTRY IS PUBLISHED (H2 "11/16/2026" at the end of the page, top level): 7 at-a-glance
  bullets + fig101 (08:30 → 01:45); H3s green push arm (p10; H4s refs 8-10 / cycle 1 / cycle 2), IR push (j9; H4s run 14
  i8 / run 15 text), IR along the green imaging beam (H4 leak tests, text), Control notes. 7 pictures; check_page 297
  media, all captioned. Lucas's words as relayed verbatim by AI control (typos kept: "chnged", "teh").
  - Written as: cross polarisation PLANNED, not confirmed; "10-20 um" = Lucas's figure, tested tonight; no logger data
    08:58-10:27 and 23:38-01:07.
  - OPEN: the night of 11/16-17 (from 01:38, up to 5 IR push cycles to 08:49) goes in this entry as a new H3 before the
    Control notes, plus an at-a-glance update ("Night (from 01:38): ... results to follow" bullet) and fig101 re-run to
    09:00. Wait for AI control's per-cycle results.
- (11/17 ~02:15, AI control: night cycle 1) Checked against the acquisition notes (11-17 krypton_ai/4 01:55:16-02:02:56,
  /5 02:03:29-02:06:29), kr_push_cycle_20261117_night.log and night2.log, and Analysis's runs/pusharm_20261117/out/
  k6_sphere1_ir.png (k-scripts).
  - Growth with the IR blocked; two spheres, the big one ~87-95 µm, the small (~40) evaporated; the grow driver couldn't
    size the big one (clipped at the top). NOTE: the cycle log says the crop was "left as set: roi [0,0,1440,1080],
    34.8 fps" at 01:42:58, so "clipped" must be a later crop or the display; not checked. Crop moved to sensor
    [160,496,480,144] ~210 fps at 02:02-02:03 (Lucas asked for the resize too).
  - krypton_ai/5: k6 shows dark-disc 57 µm at 02:03:29 (×~1/0.85 → ~67 µm true; AI control "~65"), shrinking −0.3 µm/s
    with the IR blocked. A ~2 s blade nudge (k6: 31-33 s → 02:04:00-02:04:02) moved z by about −5 µm. IR fully on at
    02:04:13-15 (A 1.058 V), when the dark disc was ~44 µm (~52 µm true): shrank −1.5 to −5 µm/s, drifting −z, gone at
    ~02:04:24 (stills: small at 02:04:24.0, gone by 02:04:25.5); F back to the empty 0.2155 V. "65 µm sphere evaporates
    in ~10 s" → write "about 50 µm when the IR came on".
  - Cycles 2-5 from 02:11:30 (night2.log: 4 cycles until 08:41): single short nudges (0.15 s, ~3 s of chopping through
    the z resonance) + one coast from 180 Hz; no steady IR.
  - x/y tracking would need the IR at 1/5-1/10 power: Lucas's call (AI control's suggestion).
  - Stills: AI control's contact sheet c1_ir_on.png copied to runs/labbook_20261101/krypton/fig102_1116_c1_ir_on_stills.png.
- (11/17 ~02:25, Scribe) NIGHT CYCLE 1 ADDED to 11/16: new H3 "The night: the IR pushes, and evaporates the sphere (from
  01:38)" before Control notes (lead k6; H4 cycle 1 with fig102 stills). At-a-glance "Night" bullet rewritten (my own
  note of an hour before, edited in place); "(my figure, to be tested tonight)" → "the first sphere of the night moved
  about 5 µm in a 2 s chop"; the IR-layout H3 text got "(It moved about 5 µm in a 2 s chop: see the night topic.)".
  - OPEN: cycles 2-5 (from 02:11, nudges + one 180 Hz coast) → H4s in the night H3; fig101 re-run to 09:00 at the end.

### 11/17 ~04:05 — AI control's night update (cycles 1-2, the chop/chirp plan), verified

- **Second droplet, cycle 1 (Lucas's question):** checked on the close-up (11-17 krypton_ai/4, sidecar
  start_unix + timestamps). A small droplet (~35 µm) sat to the display left of the big one, already there at
  02:01:30 (AI control said from 02:01:50), shrank in place and was gone by 02:02:45-02:02:55 without merging. New
  figure fig103 (`make_figures_krypton_1116.py fig103`).
- **Push, cycle 1 (k7_sweeps_5.csv):** sweep1 at 02:04:00, IR on 1.0 s: s = −2.41 ± 0.10 µm, f0 10.29 ± 0.21 Hz,
  Q 2.53 ± 0.22. Sweep2 (02:04:08) fit is unphysical (Q pinned 0.3, f0 26 Hz): ignore. The "about 5 µm in a 2 s
  chop" on the page and AI control's earlier "~10 µm" both included the drift of a shrinking sphere (2.5-2.8 µm of
  z per µm of diameter). Page corrected with an Update note.
- **Evaporation (k9_evap_5/7.csv):**
  - cycle 1: blocked −2,480 / −2,273 µm³/s around 65 µm (K = d·dd/dt −24); excess at full IR 7,037 (1 s nudge) and
    7,088 (steady, 8.5 full-IR-s), ratio 2.96 and 3.12;
  - cycle 2 (ai/7): blocked −1,990 at 68.5 µm (K −18.5); one episode of 21.9 s with 14.7 full-IR-s (the chopper
    stopped with the blade open after the first nudge, so the IR stayed on ~12 s): excess 6,620, ratio 3.33.
  - The plot puts the sphere at the 20 µm floor (gone) at ~03:47:23; AI control's "gone at 03:47:33" is the start
    of the next IR episode on the empty trap. I use 03:47:23.
  - 1.8 µW: AI control's number (latent heat × excess rate), not recomputed.
- **Cycle 2 timeline (hold csv, sizer):** walls back to the parking setpoints 121.9/120.9/121.9 at 02:07 (P4 ~1015
  by 02:45); warming ramp from 03:27 (0.2 K/min to 124.1 at 03:39, then 0.036 K/min); 40 bursts 03:39:17-03:46:34
  (3 × 10 s catch, then mostly 6 s); sizer max ~90 µm; drive from 03:46:34; parking setpoints again at 03:49.
  Nothing ran 02:16-03:27 (no reason given; not written).
- **Dry runs:** ai/8 03:49:53-03:52:20 = the CHOP at 136 Hz, then a first CHIRP (AI control called it "chop");
  ai/9 03:52:38-03:56:17 = the CHIRP alone. Empty trap; k5_live_8 is tracker noise only (no picture).
- **Plan:** runs/pusharm_20261117/run_plan_1117_night.md (Analysis, 02:55). Lucas's words, relayed through
  Analysis ~03:00: "I want to see chirps and chops", "Go until 1030 if you can. I'm going to bed." The ±0.15 A sine
  is within his 11-15 23:42 limit ("mod A < 0.2 A is fine"). Arms expire 09:07.
- OPEN: cycles 3+ (from ~04:10), fig101 to 09:00 at the end of the night.
- 11/17 ~04:25: AI control agreed on all four points: the IR adds 3× the blocked rate (about 4× in total), the end
  at 03:47:23, the droplet times, and ai/8. It said to leave the cycle-2 k7 fit (−4.4 µm) off: Analysis calls it not clean.
  Checked on the scope (row 3 = D, ±10 V): in ai/8 D is flat at 4.99 V, so the chop alone ran. In ai/9 D is
  modulated (3.5-6.5 V, a 17.7 Hz peak in the z sweep) only at 03:55:00-03:55:13, so one z + x/y pass ran and the
  "d 65 after 20 s" pass didn't. Page corrected. I told AI control, since the chirp spheres depend on the repeats.
- 11/17 ~04:35: AI control says the ai/9 single pass is not a bug. Its stand-in "sphere" lasted 20 s, and the blade
  park ran to 03:54:57, so the chirp ran only its empty reference (03:55:00-03:55:13). This fits the scope's A: the
  blade moves 03:53:09-03:54:30 and is open from 03:54:33. The loop was checked offline on a simulated shrinking
  sphere: x/y up/down repeats retuned to d, a second z sweep below 60 µm, then a 60 s empty reference. The park now
  takes ~12 s. Page reworded: ai/9 = the chirp's empty-trap reference, one pass.

### 11/17 ~04:45 — cycle 3 (the first chop sphere) and the redone evaporation, verified

- **Evaporation redone** (k9_evap_5/7.csv rewritten 04:31; the sizer = dark disc + 14.6-15.4 µm):
  - cycle 1: blocked −1,946 / −1,877 µm³/s (K −18.1/−19.7, d ≈ 61-68); nudge excess 5,600 (2.93×, two-sided);
    steady 7,323 (3.90×, one-sided);
  - cycle 2: blocked −1,528 (K −14.3, d ≈ 68); excess 6,707 (4.39×, one-sided). 1.5-1.9 µW (5,600-7,300 µm³/s).
  - AI control's first "~25 % high" note is superseded. Its headline "raises evaporation 3-4×" is the excess/blocked
    ratio again; the total under the full IR is 4-5× blocked. The page says "adds 3-4× the blocked rate".
  - Page: numbers corrected with update notes. The first-version plots stay, re-captioned "First version", and the
    redone plots sit beside them (update_content can edit caption text but can't swap an image tag).
- **Cycle 3** (11-17 krypton_ai/10, 04:21:53-04:28:39; kr_push_20261117_042538.csv): warm-up from ~04:10; 20 bursts
  04:21:54-04:25:2x; sizer max 90.9 (AI control said 92; the plan row says 90.1); gate80 04:26:04 at 79.5 after
  17 s; chop lock 04:26:09 (3.58 s); gone 04:27:11; empty to 04:28:11; parked blocked 04:28:39. The acquisition note
  is a stale copy of cycle 2's (kr_push --evap): flagged to AI control.
- **k11_chop_10:** the y fit f0(65) 146.0 Hz Q 21 (legend). On the page: H/F 0.045 → <0.01 from 78 to 52 µm, the
  phase turning ~45-55°. NOT on the page: AI control's "25× the empty-trap leak at 78 µm". In k11_chop_10.csv the
  subtracted leak is Hn − Hn_net = −0.0037 + 0.0541j (|0.054|), against |Hn_net| = 0.045 at 78 µm. Asked AI control
  what the 25× compares.
- OPEN: the 25× question; cycles 4+ (cycle 4 ~04:50, the first chirp); fig101 to 09:00 at the end of the night.
- 11/17 ~04:50: AI control says the "25×" is Analysis's figure, relayed unchecked; Analysis will answer me directly,
  and it stays off the page until then. Wording agreed (the IR adds 3-4×; total ~4-5×). The ai/7 and ai/10 notes
  carry stale push args; the tables are authoritative. Checked ai/7 against kr_push_20261117_034642.csv: an evap
  drive (rest 03:46:59, nudge 03:47:05, blade stopped open 03:47:19, re-roll 03:47:32, empty coast from 180 and
  y locks 118-143 Hz to 03:48:38). The page now names the table. From cycle 4 (restarted 04:38,
  kr_push_cycle_20261117_night4.log) the notes state the drive actually used.
- 11/17 ~05:00: Analysis (relayed): the "25×" was net signal / the leak's window-to-window scatter (0.0015-0.0018), a
  significance. The leak is 0.054 @ 94°, the same size as the sphere's part (0.035-0.045 at 76-78 µm). Raw H/F 0.062
  @ 128° → 0.059 @ 99°. Fits to 98 numbers: resonance + const (6 par) χ² 192, quadratic (6) 337, cubic (8) 188, so
  y is favoured, not proven. x: no model fits. Page softened: the heading, at-a-glance, caption, and the verdict
  with an update note; a leak bullet added. Test: cycle 5's 144 Hz chop (a mid-run peak and a ~180° phase turn).
  Matches my csv check (leak −0.0037 + 0.0541j).
- 11/17 ~05:55: **cycle 4**, the first chirp sphere (11-17 krypton_ai/11, 05:41:07-05:50:57; table
  runs/kr_chirp_20261117_054716.csv; runner log kr_push_cycle_20261117_night4.log). Checked against the table, the
  drive log runs/grow/drive_20261117_054107.csv and hold_20261114.csv:
  - the cell back at the flood by ~04:50 (P4 1021), LN2 fill ~04:58-05:05, warm-up 05:28:42 (P4 1018.6) to 124.1/
    123.1/124.1 K at ~05:41, then 0.04 K/min; P4 1190 at 05:47; flood setpoints again 05:51;
  - 33 bursts 05:41:21-05:47:11, stopped at 85 um twice (90 on burst 32); budget 386 s;
  - gate80 05:47:25 (79.5, at once); fast park open 05:47:30 (1 nudge); sine on 05:47:31, ±0.15 A about 1.5 A, 0.1 s
    retunes; z log sweeps 6→22 Hz in 3 s at 77.9 and 57.3 um; x-y passes of 4 s retuned at 77.9, 67.6, 57.3 and
    26.1 um (AI control named the first three; the table has a fourth at 26.1 um, 05:48:01);
  - sizer 77.9 → 57.3 in 20 s, 9.9 at 05:48:03, gone 05:48:05 (34 s after the sine started); empty-trap passes at
    d = 65 to 05:49:12; fast park to blocked failed 05:50:02 (partial 7.5), parked blocked 05:50:57;
  - passed 60 um, so the plan's drop to 1.4 A isn't needed (run_plan_1117_night.md line 76);
  - the acquisition note says "cycle 1" (the runner restarted at 04:38; alternation counter 1 = chirp).
  - Analysis: out/k12_chirp_11.png exists (05:50) and k13_zchirp.py (z sweep fits) was just written; no verdict
    relayed. Not on the page until AI control relays it.
  - Page: fig104 (make_figures_krypton_1116.py fig104: sizer, drive frequency vs the 11/15 mode laws, A pick-off);
    an H4 toggle; a sentence on the at-a-glance Night bullet; an update note on cycle 3's "cycle 4 at about 04:50".
- 11/17 ~06:10: Analysis's verdict on cycle 4 (relayed). Checked against out/k13_zchirp_11.csv (06:01): 05:47:31
  d 75.7 s −2.979 ± 0.091 f0 9.64 ± 0.25 Q 0.67 ± 0.06; 05:47:50 d 55.3 s −2.583 ± 0.056 f0 9.24 ± 0.10 Q 1.25 ±
  0.07 (s = µm per full IR = per 1.06 V of A). k12_chirp_11.pkl (05:57): A1 median 0.204 V on the x-y passes; within
  each size bin the readout's phase is steady (Hn sd 1-2°, Gn 2-6° above 50 µm), and the magnitude falls with size:
  the flat "shadow" term. The resonant upper limit (~0.03-0.05 per V) is Analysis's, not rechecked. Size offset this
  sphere: sizer = dark disc + 17.3 µm. Plan change: from cycle 6 a z sweep before every x-y pass.
- 11/17 ~06:40: **cycle 5**, the second chop sphere (11-17 krypton_ai/12; kr_push_20261117_062953.csv; night4 log,
  "cycle 2" in the runner's count). Checked: warm-up 06:13:32 (P4 1023.3); 23 bursts 06:25:52-06:29:47 to 85 twice,
  budget 240 s; gate80 06:30:04 (79.9, after 5 s); chop lock 144 Hz 06:30:13 (7.7 s spin-up, sizer 76.3); sizer 19.8
  at 06:31:10; gone 06:31:11; empty to 06:32:11; parked blocked 06:32:40 (2 nudges). Override now has
  "chirp_z_every": true (for cycle 6). Sizer = dark disc + 16.2 (Analysis).
  - Verdict (Analysis, relayed): the y test failed; cycle 3's y tail is WITHDRAWN. I reran k14_joint.py 10:136
    12:143.92 (it only prints): R1 separate f65 146.0 Q 21.1 (χ² 191) and 141.0 Q 12.2 (155), together 346 for 12
    params; RJ shared 142.8 ± 0.5, Q 9.9 (683, 8 params); RJs slope free 144.0, slope 0.76 (650, 9); P2 624 (12); P3
    391 (16). NB the separate resonances beat the cubic on χ² and AIC (370 vs 423); the withdrawal rests on their
    disagreeing (5 Hz at 65 µm ≈ 8 µm of size, against per-sphere offsets of 16.2-17.3 µm; Q 21 vs 12) and on the
    ~75° phase turn. My bins of k11_chop_12.pkl: leak 0.0524 @ 93°; net |H/F| 0.020 (72-80), 0.024 (66-72), 0.020
    (60-66), 0.016, 0.011, 0.0075, 0.0067 (30-40); phase 164 → 179 → 205 → 223 → 232°.
  - Page: fig105 (make_figures_krypton_1116.py fig105, both chop spheres, shared-mode fit and per-sphere cubics,
    redone from the k11 pickles as in k14), Analysis's k11_chop_12.png; cycle 5 toggle; cycle 3's heading, caption
    and verdict carry an update note; at-a-glance Night bullet rewritten.
- 11/17 ~06:55: Analysis's answer (relayed) on the size offset: ruled out. Sizer − disc medians 45-80 µm: ai/10 15.9
  (sd 0.7, n 11), ai/12 16.1 (0.6, 10), ai/11 17.1 (0.5, 14), not rechecked. Reran the updated k14_joint.py (06:38):
  RJo shared Q, c, own offset χ² 650 / 9 params, relative offset −1.9 ± 1.2 µm (confirmed). "Shared Q only" χ² 370 /
  11, responses 0.0028 @ −95° vs 0.0013 @ −16°, leak phase 94°/93°: Analysis's, not in the script's printout.
  Agreed: each sphere's H/F is resonance-like (AIC 370 vs 423); withdrawn: "y crossed 136 Hz at ~80 µm, f0_y(65) =
  146". Cycle 6 is now a CHOP at 140 Hz (kr_push_override.json chop_hz 140, checked), the decider.
  - Page: cycle 5 heading and verdict softened ("but smoothly" → the two readings, with an update note), a bullet on
    the offset test, a "Next" bullet; cycle 4's "Next" bullet and the at-a-glance carry the cycle 6 change.
- 11/17 ~07:00: cycle 6's chop is 148 Hz, not 140 (override chop_hz 148, file time 06:39:41, checked). Reasons
  (Analysis): at 140 a y mode puts the hump at ~75 µm, inside the spin-up (ai/12 locked at 76.3); 140 is 1.3 Hz from
  the 141.3 Hz lab line, 148 is 2.8 Hz from 150.8. Predictions: y mode → hump and phase turn at ~63 µm; readout →
  stays at ~69 µm (0.64 Hz/µm: 69 ∓ 6.25). Page: the cycle 5 "Next" bullet has an update note; the cycle 4 note
  and the at-a-glance say 148 (they were written at 06:55, minutes before).
- 11/17 ~07:10: Analysis (relayed): the y withdrawal went too far; y is OPEN again. Checked: k16_collapse.py (06:40;
  I recomputed its score in a scratch run, not rerunning the script, which rewrites out/k16_collapse.png): against
  detuning χ² 365/40, 195/36 (d<76), 153/32 (d<73); against size 843/56, 706/56, 421/52, all as relayed. k15_hump.py
  12:143.92: peak 77.6 (bootstrap median 73.7, 16-84 % 70.0-80.1, sigma 18.7 µm), i.e. "anywhere in 70-80". k15 fails
  on ai/10 (no peak inside its range; curve_fit maxfev). Pre-registered for ai/13 (148 Hz, detuning ~155 → 132 Hz):
  y mode → line-up against detuning, hump at 145-147 Hz (d 62-64), same ~50° phase fall; readout → line-up against
  size, hump at cycle 5's size. Status: "favoured by the collapse, disputed by the amplitude/Q mismatch; ai/13 decides".
  - Page: k16_collapse.png in cycle 5; update notes on cycle 5's verdict and on cycle 3 (heading, caption, verdict);
    the at-a-glance Night sentence rewritten to the current state ("withdrawn at 06:40, reopened at 07:10").
  - Note for myself: the y claim has flipped three times tonight (04:30 shown, 05:00 favoured, 06:40 withdrawn, 07:10
    open). Keep the at-a-glance to the current state only; the history lives in the toggles' update notes.
- 11/17 ~07:15: AI control agreed to pass on one settled Analysis verdict for cycle 6 (both χ², the figure, judged
  by the pre-registered test). LN2 refill first (probe 0.96 V at 06:43); cycle 6 ramps ~07:20-07:30, drives ~07:40.
  OPEN: cycle 6 (ai/13, chop 148 Hz); the night's end (arms 09:07, LN2 loop to 09:00, last state); then fig101
  --end 09:00 and the at-a-glance Night bullet.
- 11/17 ~07:20: the pre-registered rule for ai/13, from AI control, checked in k16_collapse.py (modified 06:43, before
  cycle 6's data): `k16_collapse.py 10:136 12:143.92 13:148 --target 13`, target sphere only, d > 36, own leak;
  ratio = (χ²/n against size) / (χ²/n against detuning): ≥ 2 y mode, ≤ 0.5 readout, else undecided. Calibration
  recomputed: ai/12 against ai/10, size 421/28, detuning 157/20, ratio 1.92 (undecided), as relayed. On the page as a
  bullet under cycle 5's "Fixed before cycle 6's data".
- 11/17 ~07:55: **cycle 6** (11-17 krypton_ai/13, 07:33:36-07:42:54; kr_push_20261117_074021.csv; runner's "cycle
  3"), checked: warm-up 07:21:20 (P4 1012.6), after LN2 fill 06:54:47-07:03:07; 37 bursts 07:33:50-07:40:16; sizer
  max 84.2 at 07:37:53 (burst 24), 71.6 at the last burst; budget 2 s left → driven at 72 ("target not reached but
  ... driving it anyway"); gate80 07:40:31 (69.2, at once); chop lock 148 Hz 07:40:36 (3.6 s, 67.6); 25.7 at
  07:41:10; gone 07:41:14; empty to 07:42:14; parked blocked after 4 nudges 07:42:54.
  - FINAL y verdict (Analysis, by the pre-registered rule): READOUT. Recomputed from k11_chop_10/12/13.pkl, ai/13 as
    target: size 192/44 (4.37), detuning 399/38 (10.5), ratio 0.42 (≤ 0.5), as relayed. I count 26 sphere windows
    (d > 36) and 50 empty; Analysis says 28 and 48 (counting difference, immaterial). ai/13 bins: |net| 0.021 (64-68)
    → 0.018-0.020 (55-61) → 0.006 (49.5); phase −176 → −139, wrapping at ~50 µm, on top of ai/12 against size.
    Caveat for the page: ai/10 lies on neither above ~60 µm against size (its first windows ×2).
  - Night's end (07:44), checked in hold_20261114.csv: fills 01:09:03-01:19:19, 02:59:10-03:07:30, 04:57:28-05:05:55,
    06:54:47-07:03:07; 07:43:30 P4 1207.1, walls 124.6/123.2/124.6, setpoints 121.9/120.9/121.9, probe 1.58 V.
    Budget spent; runner ends 08:40; LN2 loop to 09:00; arms expire 09:07.
  - Page: fig106 (night overview, make_figures_krypton_1116.py fig106) at the top of the night H3 with a short
    summary; cycle 6 toggle with the final k16_collapse.png; notes on cycles 3 and 5; at-a-glance; control notes
    "Night's end". Instead of re-running fig101 to 09:00 (its picture can't be swapped), the night has its own
    overview (fig106); fig101 stays as the day to 01:45.
- 11/17 ~09:05, from AI control, the last facts of the night; checked in the logs:
  - `runs/kr_push_cycle_20261117_night4.log`: 07:42:55 cycle done (ai/13); 08:05:19 waiting for the operator's AI
    access (bench armed, ≥ 60 s budget) before the warm-up; 08:40:57 "stopping before cycle 4: time up". No
    acquisition after ai/13.
  - `runs/fill_cycle_20261117_night.log`: fill #5 opened 08:47:58 (probe 0.815 V), closed 08:56:17 full (2.252 V,
    open 501 s); loop stopped 08:59:58, 472 min, 5 fills. `fill_supervise_20261117.log`: supervisor end 09:00:17.
  - `runs/hold_watch_20261117.log` 09:00:04: probe 2.03 V, walls 122.07/121.17/122.01 K at the setpoints
    121.9/120.9/121.9, P4 1025.7 mbar. Fill #4 (07:03 full) boiled off by 08:48, so a full vessel lasts ~1 h 45 min;
    AI control's "~2 h" is consistent. hold_watch logs to ~09:38 (as relayed).
  - Page: update note on the "Night's end (07:44)" control note; at-a-glance end-of-night sentence updated.
  - 09:15, wording fixed with AI control: 08:48 was the refill trigger (probe ≤ 0.82 V for 60 s, per the fill-loop
    header), not a measured dry vessel. Page now says: reads empty ~10:40; the cell starts to warm (P4 rising)
    ~15-20 min after, unless refilled; heater setpoints stay live after the arms expire, PIDs hold until 0 % output.

## 11/18 — the 11/17 entry (Lucas: "Have you noted the commissioning of the piezo mirror and IR camera")

- Not noted before: the page stopped at the 11/16 entry. Wrote the 11/17 H2 (date only, not named), placed after
  11/16 at the end of the page: z chirps (day), the IR's cost + r59 z spectrum, green only, the tip-tilt mirror
  (with the first tip-tilt sphere of 11/18 03:29 as an H4, per the day rule), the IR camera, control notes.
  320 media, all captioned.
- Sources: `docs/session-log.md` (11-17 entries, Analysis's numbers), `thorlabs-mdt693a/docs/session-log.md`,
  `D:/xsphere-data/tiptilt/2026-11-1[78].jsonl`, `runs/kr_tt_cycle_20261118.log`, AI control's 11/18 message
  (IR camera = Zelux 35969 "topdown", not 39311; the tt verdict is AI control's, Analysis offline).
  Spot checks: k17_zsize.csv F_pN (ai/17 6-9 pN with outliers 11.6/16.1 at 61/60 µm; ai/18 8.1 at 65 µm);
  acquisition times from acquisition.json.
- New figure fig107 (`runs/labbook_20261101/make_figures_krypton_1117.py`): every tip-tilt write, read back.
- Unconfirmed, left neutral on the page: who ran the 03:38-03:39 full-range walk and why; how
  `ir_sphere_shadow_diff_0329.png` was made (captioned "a difference image made by the AI"); the evening/night
  re-arms (only the 10:39 arm is stated).
- Schematic: Lucas points at `eldarro/optics-suite` (opticnet), `projects/cpt_2color` ("most up to date, but still
  behind"). No other optical schematic exists in Notion (Optics page has a placeholder) or this repo. A draft
  update is being made in a scratch clone (not pushed).
- 11/18 ~12:10, from AI control: the 03:38 walk was AI control's (2.4-72.9 V, x/y/z, IR open; IR-camera spot
  < 0.3 px on every axis); the shadow image is sphere minus empty trap (IR open). Correction relayed from Lucas
  (12:0x): the mirror clearly moves the beam on the pick-off QPD (Kinesis). Scope B/C held +3.5/−1.6 mV through
  the 03:29 steps and blocked→open IR: the KPA101 69254645 X/Y outputs act as in Open Loop mode (fixed);
  Monitor mode would carry position. Lucas re-trimmed the mirror 11:57-11:59 to 32.0 V each (reads 32.4/34.4/32.2).
  Page: tip-tilt H3 (walk, B/C, "what stands"), at-a-glance, alignment update, shadow caption; update notes
  where older entries leaned on B/C: 11/4 ("check output mode"), 11/15 cycle 23 verdict, 11/16 "not the
  laser's pointing". The wrong "B/C don't see the tip-tilt, that QPD is upstream" line was never on the page.
  For the 11/18 entry: the 11:57 re-trim.
- 11/18, AI control: keep the frozen-B/C finding to 11/18 03:29 only. On 11/17 ~23:30 the same QPD gave live
  position (the lock-in), so the mode changed before the 02:30 realignment. Notes on 11/4, 11/15 cycle 23 and
  11/16 reworded to "held fixed on 11/18 03:29; not checked for this run; live if B/C move when the blade or a
  laser step changes the sum". The 11/17 tip-tilt bullet now says the mode changed between 23:30 and 02:30.
  Open (Analysis, if wanted): run that test on 11/4, 11/15 cycle 23 and 11/16. The 11/4 line itself already
  says B/C stayed constant "even when A goes dark".

## 11/18 — the 11/18 entry started (date only, "In progress")

- From AI control: K-Cubes to Monitor ~12:05; swing 12:08:33-12:10:35 (`11-18-2026/tiptilt_qpd/1`), each axis
  2↔70 V serial, 3 s holds, empty trap, IR open, 1.5 A; B/C over A (~0.315 V) move 0.27-0.31 (x→C, y→B, z both,
  ~0.004/V); IR-camera spot ≤0.45 px; y/z tilt dims the IR 5-6 %; AI control's verdict "tilts the beam at the
  trap instead of moving it". KPA101 can't drive the piezo (no generator; Open Loop fixed, Closed Loop PID).
- My check of AI control's hold frames (`runs/tiptilt_20261118/out/t3_swing_20261118_120833/*.npy`):
  cross-correlation 0.18/0.18/0.21 px (agrees), but intensity centroid 24/41/42 px (~21/37/38 µm); brightest
  region 35-125 px; the means agree (y 4.98→4.70, z 4.66→4.91). fig108 (`make_figures_krypton_1118.py`).
  Page states both measures and marks the verdict open. Sent to AI control and Analysis.
- Could not verify the B/C numbers: the acquisition's scope folder has only `tiptilt_qpd-1_0.h5` (3.3 s from
  12:08:33) though acquisition.json says 37 files; no other .h5 on D: written 12:08-12:12. Asked AI control.
- Acquisition note says "Lucas 11-18 ~12:30" for the Monitor switch; AI control's message says ~12:05 and the
  acquisition started 12:08. Page says "about 12:05".
- 11/18 12:20, AI control agrees: its centroids 22/39/42 px (~20/35/38 µm, ~0.3-0.55 µm/V); its <0.3 px numbers
  (12:08 swing and the 03:38 walk) were phase correlation locked on the fixed fringes. Withdrawn: "the mirror is
  near a plane imaged onto the trap". Stands: the 03:29 sphere moved ≤12 nm/V while the light moved ~10-17 µm.
  Page: 11/18 at-a-glance, H3 title and settled update note; 11/17 walk, "what stands", at-a-glance and the
  02:38 bullet carry update notes.
- My error: the "only one scope file" claim came from a listing cut by `head -40`; all 37 files are there.
  Recomputed B/A, C/A per hold from them (x: C/A −0.166→+0.109; y: B/A +0.152→−0.154; z both); page updated.
  AI control's frame figure: runs/tiptilt_20261118/out/t3_swing_20261118_120833/swing_frames.png (not used;
  fig108 on the page).
- 11/18 12:40, Analysis via AI control (`runs/tiptilt_20261118/t4_swing_qpd.py`, out/t4_swing_qpd.png/.csv),
  checked against the csv: centroids x 27.7/29.4 px, y 35.6/33.9, z ~42 diag; dsum y +3.4→−7.3 %, z −9.0→+2.3 %
  (10-12 %); dA 0.5-2.5 %; slopes C ≈ −3.0/−3.3 mV/px, B ≈ −3.1/−2.4 mV/px (fit −3.13/−2.87). Camera sidecar
  um_per_px 0.7818 (Analysis 0.78 "not checked"; the shadow gave ~0.9): page gives both.
  Page: 11/18 H4 "Analysis (12:23)" with t4_swing_qpd.png; at-a-glance; 11/17 tt-sphere verdict, "what stands"
  and at-a-glance carry "the 03:30 null tests nothing" notes. Next (Lucas ~12:20): a sphere with tip-tilt
  modulation (2.3 Hz full-range sines, then 2↔70 V steps), waiting on his word.
- Schematic draft done (subagent): clone `scratchpad/optics-suite`, branch `bench-1118`, commit 9d7e935, not
  pushed; PNG `scratchpad/schematic_1118/cpt_2color_2026-11-18.png`; 23 `# ?` in the project README. Not on the
  lab book yet: waits for Lucas's corrections. The 12:08 swing answers its Q3: the pick-off is after the tip-tilt.
- 11/18 13:10, Analysis directly (Lucas OK'd): ai/1 of 11/18 ~76→45 µm; IR on z −1.4, y +0.4 µm (t1_tt_1.json:
  dz −1.43, dy +0.37 at d 75.4; checked); close-up disc = outer edge − ~27 µm that night; sines no resonance (one 3σ
  y point 136 Hz, 29 nm); verdict open, not "no push". Page: 11/17 tt-sphere H4 retitled "the IR pushed it; the
  tip-tilt is untested", Analysis block + t1_tt_1.png, verdict note; night at-a-glance updated. 323 media, clean.
  Beam-path list from Analysis: nothing new beyond AI control's, confirms the pick-off is after the mirror.
  Its 11/17 figure list matches what's on the page (k17_zsize and k18_spectrum_26 not used).

## 11/18 — the tip-tilt sphere test (tt2), from AI control 14:05

- Empty trap `11-18-2026/tiptilt_qpd/2` 12:37:02-12:39:06 (table `runs/kr_chirp_20261118_123702_EMPTYREF.csv`);
  sphere `11-18-2026/krypton_ai/2`, catch from 13:47:38, 16 bursts, 83 µm at 13:50:33 (`runs/kr_tt2_cycle_20261118.log`),
  IR on 13:50:58 (75.5 µm), round 1 done 13:53:04 (41.9), sizer 7.1 µm 13:53:51, gone 13:53:53 (`kr_chirp_20261118_135039.csv`).
  ir_scale 0.28 as at 03:29. Operating point x 6.5 / y 21.5 / z 32.0 V (reads 6.7/23.8/32.2). Checked.
- Scope rows B..H are all zero in both acquisitions (only A recorded): checked. Pick-off QPD over USB
  (`runs/tiptilt_20261118/qpd_log_20261118.csv`, 5 Hz, from 12:46, so the sphere run only): steps move x/sum or
  y/sum by 0.24-0.28 (y steps → x; z steps → both), sines visible: the beam did move this time (AI control didn't say).
- Light at the trap, my re-run of t5's centroid in fig109: empty ±9.7-11.8 µm (sines), steps 21.6/21.7 µm, total ≤2 %;
  sphere run ±10.3-12.6 µm, steps 22.4/22.7 µm, total ≤4 %. Matches AI control (10-12, ~21, 1-4 %).
- Sphere (Analysis track `runs/pusharm_20261117/out/k5_live_2.npz`, `runs/tiptilt_20261118/out/t4_tt2_2.csv`, checked):
  z lock-in 108±79 / 160±128 / 119±157 nm (y/z/x sines), y 11-34 ± 15-21 nm; steps z −0.35 (y) / −0.20 µm (z).
  The close-up track ends 13:53:08 (~41 µm): round 2 has no sphere data (AI control's "most of a second round" ran on
  the drive only). y track jumps ~10 µm from 13:52:20: masked (>3 µm off the running median) in fig109.
- IR spot width, empty base hold 12:37:06-09 (my check): rms 134/133 µm, x-projection FWHM 183 µm. AI control: ~150-200 µm.
- Collision: AI control's `out/t5_2.png/.csv` were rewritten at 14:02 by the krypton_ai/2 re-run (both acquisitions are
  number 2): the empty-trap figure is gone; its title still says "empty trap". fig109 recomputes both. Told AI control.
- Page: 11/18 intro, at-a-glance, Analysis H4 "Next" update note, new H3 with fig109. Next: Lucas offered to focus the IR.
- 11/18 14:25, AI control + Analysis corrections (checked): flood = setpoints top/bottom/nozzle 121.9/120.9/121.9 K,
  ~1025 mbar at 14:03. t5 outputs renamed `out/t5_tiptilt_qpd_2.*` (empty, matches fig109: 11.1/11.8/9.7 µm, steps
  21.4/21.5) and `out/t5_krypton_ai_2.*`; `pusharm_20261117/out/k5_live_1117_backup/` holds all 17 tracks. Blade spun
  until 13:51:03.5 (scope A mean 0.071 in 0.5 s bins, then 0.139: checked); camera "open" ~9.5 vs 4.9 this morning,
  threshold 2.2 → 7.2. Pick-off A open 0.140 V vs 0.321-0.324 at 03:29:31-03:30:01 (checked). `t6_tt2_scale.py` (re-run
  from a scratchpad copy, no write): IR-on push z +0.50 ± 0.64 µm, y +0.06 ± 0.64; sine limits z < 0.35-0.36 µm (2σ,
  f or 2f), y max 74 nm. Page: at-a-glance rewritten (null expected, not a failure), update notes on the intro power,
  the verdict (withdraws the "20-30 % of the push" comparison), the IR-on line, round 2, files; fig109 caption notes
  the blade spikes. Open with Analysis: "round 2 on an empty trap" vs the sizer reading 39 → 7 µm to 13:53:51.
- 11/18 ~14:30 renames (AI control, Analysis): `runs/tiptilt_20261118/out/t4_tt2_2.*` → `t4_tt2_1118_2.*` (same content,
  checked); close-up tracks now `pusharm_20261117/out/k5_live_<MMDD>_<N>.npz`; `k5_live_1118_2.npz` is a hard link of the
  frozen `k5_live_2.npz` (fsutil, md5 equal to the backup copy). The paths in the tt2 entry above are the old names.
  fig109 script and the 11/18 page now use the new names.
- 11/18 14:40, Analysis settles round 2: the sphere was there (k5_live drops discs < 300 px², ~42 µm). Checked on the
  close-up frames: shrinking at :05-:40, speck :45, faint dot :48, nothing :52 (fig110, new). t7 re-track (6 px² cut,
  `runs/tiptilt_20261118/t7_tt2_round2.py`, `out/t7_tt2_round2_1118_2.csv`, checked): y sine z 0.25 ± 0.38 µm, y 6 ± 17 nm;
  z sine cover 20 %; x sine no sphere. Page: round-2 bullet rewritten with a 14:40 settled note + fig110; sphere bullet
  note (speck 13:53:45, gone by :52); fig109 re-uploaded with the track-end label fixed ("tracker drops small discs").

## 11/18 — tt3 on a sphere (krypton_ai/3, 18:34-18:38), from Analysis 19:10

- Context (files): Lucas refocused the IR ~17:45, ~5 mW (t8_tt3.py docstring). Empty-trap tt3 17:56-18:01
  (`runs/kr_chirp_20261118_175633_EMPTYREF3.csv`, acq tiptilt_qpd/3; AI control's `out/t8_tiptilt_qpd_3.csv`: IR-camera
  centroid per 70-2 V square z +22.5/−15.5, y −9.4/+13.3, x −3.5/+12.4 µm). Sphere cycle 18:17:58: ramp, 15 bursts
  18:31:23-18:34:08 to 83 µm (sizer); tt3 18:34:16: blade blocked/on nudges to 18:36:19, z squares 18:36:28-18:37:18
  (sizer 59 → 42), y squares 18:37:25-:53 (35 → 8), trap empty 18:37:48; x and sines never ran.
- Analysis (`runs/tiptilt_20261118/t9_tt3.py`, `out/t9_tt3_1118_3.csv`, checked): z squares z +1.11 ± 0.36 µm (3.1σ),
  y −0.05 ± 0.05, d ≈ 53; IR at the sphere (annulus 22-40 px at (447,483) on topdown 35969) 194.9 → 153.8 = ×0.79;
  blade push z +0.21 ± 0.09 (2.2σ), y +0.04 ± 0.03, d ≈ 69; y squares unusable (re-track jumps). AI control's t8 c1
  +1.06 ± 0.25 (`out/t8_krypton_ai_3.csv`, checked). Rim/pole-piece/onset checks are Analysis's inline numbers
  (session-log 19:10), not in a file.
- My fig111 (`make_figures_krypton_1118.py fig111`, from t9's cached tracks + B/A switch times): refit z +1.11, y −0.05;
  per-switch z steps −0.01, 0.48, 0.78, 0.35, 0.41, 0.59, 1.17, 2.78, 3.00, 1.75 (mean 1.13 ± 0.33): larger in the
  second half as the sphere shrank (~58 → ~46 µm, 2r+27); IR ratio steady 0.80-0.85 per switch. Asked Analysis.
- Running at 19:02: cycle 2 (target 85 µm), override tt3b = blade-blocked z squares x5, then z, x, y, z with the blade on.
- Page 19:15: intro sentence (evening refocus), at-a-glance tt3 bullet + "Now (19:02)" replacing "Now (14:03)", new H3
  "The tip-tilt with the IR refocused…" with fig111, verdict, bullets, H4 Numbers and files. check_page: 326 media, OK.
  Asked Analysis about the per-switch growth; asked AI control for 14:03-17:56 events and the tt3b result.
- 11/18 19:30, AI control's afternoon facts (checked): 14:03-17:45 nothing ran, flood 121.9/120.9/121.9 K; LN2 #3 closed
  16:06:21, #4 17:53:31-18:02:13 (`fill_cycle_20261118_noon.log`). Lucas ~17:45: realigned + focused IR (spot still >
  trap), IR:visible ~10:1, ~5 mW; scope all 8 channels: ranges 2/1/1/10/10/0.2/5/5 V (h5 `channel_ranges_volts`), stored
  ±10 V (attrs). A open/blocked 1.41/0.003 (holds csv 1.408-1.423/0.0034); pick-off 0.44/0.42/0.24 (t8_tiptilt_qpd_3);
  green leak empty trap F 13 → 21 mV, H 0.61 → 1.19-1.27 V; G/H steps H 0.159 (x), G 0.086 (z). Cycle 2: acquisition
  krypton_ai/4 from 19:12:34.
- MY ERROR: the 11/18 "135 µm rms" IR spot (12:37 empty base hold) counted the camera clock overlay (box [968,1048,472,32]):
  re-run gives 134/133 as before, 72/64 µm rms with the box masked; FWHM 183 × 95 unchanged. Evening (17:57:33-40) by the
  same method 67 × 54 µm rms, FWHM 145 × 96. AI control's "65-78, down from ~135" compared against my wrong number.
  Page 19:45: at-a-glance tt2 bullet now "about 70 µm wide (rms) … about 15 % or less"; update note on the tt2 "Why"
  bullet; tt3 intro (Lucas's changes), empty-trap bullet (pick-off, green leak), per-switch update note (Analysis: no size
  trend from one run; noise 0.5 early / 1 µm late), H4 bullets: afternoon, scope, IR spot, mirror base.

## 11/18 — tt3b, the IR-blocked control (krypton_ai/4, 19:17-19:20), from AI control 19:35 and Analysis 19:45

- Files (checked): table `runs/kr_chirp_20261118_191705.csv` (sqB z blocked 19:17:14-:54, blade on 19:18:12, z 19:18:21-
  19:19:01, x 19:19:08-:48, y 19:19:55-19:20:14, gone 19:20:16); cycle `runs/kr_tt3_cycle2_20261118.log` (acq 19:12:34;
  81 µm lost at burst 21, 83 µm at burst 23, 19:17:00; done 19:20:25); top-up `runs/fill_cycle_20261118_topup.log`
  (opened 19:22:11, refill <= 1.25 V). AI control's `out/t8_krypton_ai_4.*` (hold method: c1 +0.14/−0.33/+1.54) differs
  from its message table (+0.20 ± 0.07, −0.49 ± 0.08, +1.01 ± 0.39; run 3 +1.08 ± 0.28): those come from a cubic +
  square fit on k5_live_1118_<N>.npz, which my refit reproduces (+0.20 ± 0.10, −0.51 ± 0.15, +0.96 ± 0.33, +1.12 ± 0.37;
  switch = row − 0.326 s). Green with IR blocked: G −0.005, H −0.019 (holds csv), at the noise.
- Analysis `out/t9_tt3_1118_4.csv` (19:26, checked; its 19:23 version had failed tracking): blocked +0.17 ± 0.13 (d 75),
  z on −0.51 ± 0.20 (d 63, I ×0.78), x +0.82 ± 0.33 (d 51, I ×0.63); rims agree, pole piece null. Same z(d) law in runs
  3 and 4 (k5_live, d = 2r+27: 908/907 at 75, 870/872 at 65, 839/840 at 55, 821/821 at 45): position = size here.
  Control at d 75, not matched. Next tests (Analysis → AI control): alternate blocked/open on one sphere; 2↔36 vs 36↔70 V.
- My fig112 (`make_figures_krypton_1118.py fig112`). Page 19:40/19:50: intro, at-a-glance control bullet + "Now (19:23)",
  tt3 "Open" update note, new H3 "The IR-blocked control…" with fig112, H4; Analysis update notes at 19:50.

## 11/18 — the chopper no longer disturbs the green readout (20:49 vs 22:52-22:55), from AI control 23:00

- Raw scope DAQ (10 kHz) was in AI control's scratchpad (`leak2045/leak_*.h5`, `chop2252/chop_*.h5`, events.json, its
  chop_test.py / chop_ana.py); copied to `runs/labbook_20261101/krypton/_cache/chop_1118/{before_2049,after_2252}`.
  Re-ran its chop_ana.py on a copy: numbers reproduce. 20:49: F base 0.1019 V, max |dev| 59 mV (90th pct 42), G 4.20 V,
  H 5.09 V; 471 edges F −0.06 ± 0.09 mV (no instant step even then → motor, not the IR). 22:52: F base 0.0608, max 2 mV;
  G 271 mV, H 205 mV (own wander); 368 edges F +0.03 ± 0.03, G +0.44 ± 2.60, H −3.36 ± 2.90 mV; 148 Hz lock-in F 0.003
  (noise 0.003), G 0.256 (noise 0.129: 2× noise, tiny), H 0.074 (0.094). Parks: 20:49 blocked 3 nudges 33 s, open 4 nudges
  30 s (IR cam 0.7/5.4; DAQ ended at 56 s); 22:52 blocked 1 nudge 8 s, open 1 nudge 11 s, after spin 0 nudges 3 s (0.9/4.5).
- New levels (AI control): laser 2.0 A (D = 10 V, Lucas put D on ±20 V); A 0.25 V open (was 2.86; "the waveplate" — who
  turned it not stated); F 0.061, G/H ~0.3/0.65 V. Ranges 22:58: A ±500 mV, B/C ±200 mV, F ±200 mV, G/H ±2 V, D ±20, E ±10.
- LN2 (checked logs): `fill_cycle_20261118_night.log` 22:56:21 probe 0.751 V (empty), walls 124.38/124.34/123.27, SP
  121.9/120.9, chamber 1204.2; FILL #1 open 22:57:27. `hold_watch_20261118_night.log` from 22:56:21. "Dry since ~20:20" is
  AI control's (the top-up loop stopped 19:49 after 1 fill; hold_watch_pm stopped 20:19 with the probe flat at 1.566).
- OPEN: what Lucas's fix was (asked AI control). Page wording says only "my fix".
- My fig113 (`make_figures_krypton_1118.py fig113`). Page 23:10: intro sentence, at-a-glance chopper bullet, "Now (22:58)"
  replaces "Now (19:23)", new H3 "The chopper no longer disturbs the green readout" with fig113, H4.
- 23:15, AI control: it doesn't know what Lucas changed for the fix or the IR level; "the waveplate" was its guess (Lucas
  at ~17:45: "we can remove more of it using a waveplate"). Lucas's only words: "I rearmed and got rid of the leakage -
  now the chopper should not have an effect on the imaging measurement". Levels 20:49 → 22:52 checked (pre-move means):
  A 2.855 → 0.251, D 6.995 → 9.984 (1.70 → 2.00 A, ×1.6 output with Analysis's ~1.23 A threshold), F 0.1019 → 0.0607,
  G −0.80 → 0.33, H 0.76 → 0.64, E −0.01 → 4.96; IR cam 5.4 → 4.5. Page reworded directly (posted 10 min earlier, an
  unconfirmed guess of mine): intro / at-a-glance / H3 intro / caption now use Lucas's "got rid of the leakage"; "Now"
  says "I raised the laser to 2.0 A and changed the IR and readout optics"; verdict softened (no instant step at edges →
  not direct IR on the green detector; "followed the motor" = the AI's reading); H4 "What I changed … not written down
  yet" + the levels table. fig113 re-rendered ("after an IR optics change") and re-uploaded. OPEN with Lucas: what he
  changed (fix and IR level).

## 11/18 — tt4, the matched-size test (empty-trap reference 23:06-23:08; sphere cycles queued), from AI control 23:15

- AI control: E is the chopper's REF OUT (0/5 V TTL; parked level = where the blade stopped), not a change. ~23:05 Lucas:
  "put D on ±10 V then run the tip tilt test" → D ±10 V (clips at 10.0 V at 2.0 A DC), files on one ±10 V scale
  (0.31 mV/count); another session is making the writer keep per-channel ranges.
- tt4 (kr_plan._tt4_test): sets alternate blade B/O on one sphere; z staircase 2/36/70/36 V ×2 (generator DC), 3 s/level.
- Files (checked): `runs/kr_chirp_20261118_230601_EMPTYREF4.csv` (B 23:06:24-:07:03, O 23:07:36-:08:14, B cut at
  23:08:31 by "sphere_gone" on the empty trap); `out/t10_tiptilt_qpd_4.csv`: open per half c1 +20.28 ± 0.29 / +20.09 ±
  0.26, c2 −19.08 ± 0.15 / −15.48 ± 0.34; full +40.4 / −34.6 → 53.3 µm; B/A +0.264/+0.231, C/A −0.198/−0.182 (full
  +0.496/−0.380). 17:56 z (t8_tiptilt_qpd_3.csv): c1 +22.5, c2 −15.5 → 27.2 µm, B/A +0.443 → pick-off ~same, trap ×2
  (my inference: optics after the pick-off). Holds: 36 V up (+17.7, −17.4), down (+22.8, −21.3) → 6.4 µm hysteresis (12 %).
  The y halves' difference (−19.1 vs −15.5) is within that hysteresis picture; AI control said "the two halves are equal".
  Blocked-set centroids are meaningless (no beam). Cycle log `runs/kr_tt4_cycle_20261118.log`: 23:12:35, 2 cycles,
  target 85 µm, until 02:12.
- My fig114 (`make_figures_krypton_1118.py fig114`). Page 23:20: intro, at-a-glance tt4 bullet, "Now (23:15)", D-range
  update note in the chopper H4, new H3 "tt4, the matched-size test…" with fig114 and H4.
- 23:25, AI control on my notes (checked `out/t10_tiptilt_qpd_4_levels.csv`, 23:18): per-set drift fit, open set x
  18.1 / 40.3 / 22.4, y −17.1 / −34.8 / −21.5 µm at 36↑ / 70 / 36↓ (±0.6-0.8) → hysteresis 4.2 x, 4.4 y. Its halves split
  at mean(36↑, 36↓), so y −19.1 vs −15.5 is a real nonlinearity, not mispairing (my open-items line above was wrong on
  that). For the sphere it will quote the response at the four light positions, not volts. Agrees the doubling is after
  the pick-off; caveat: topdown 0.78 µm/px assumed unchanged. Page 23:30: update note on the tt4 verdict.

## 11/18 night — tt4 cycle 1, Lucas's switch to x/y (tt5), faster evaporation, from AI control ~01:20 and 01:24

- Goes in the 11/18 entry: Lucas's day rule puts the overnight runs into the day before. AI control called it "the 11/19
  page" and has now noted the rule.
- **tt4 cycle 1** (11-18 krypton_ai/5, 23:55-23:57, `runs/kr_chirp_20261118_235540.csv`, checked):
  - The sphere peaked at 72 µm (burst 14).
  - The blocked set's holds ran 61.3 → 49.4 µm (62.1 at the park) and the open set's 39.1 → 15.4 µm, so there was no
    overlap.
  - `out/t10_krypton_ai_5_levels.csv`: the blocked set has ±23 µm SEMs, and the open set's 0.1-0.5 µm is a fixed object
    at z ≈ 750 (the k5 track drops discs below ~42 µm). No usable comparison.
- **x/y:** at ~00:30 Lucas asked whether we know if the IR can move the sphere in x/y; at ~00:40 he said "Yes, x/y next".
  - tt5 (kr_plan._tt5_test): a z-piezo sine, 40 Vpp centred on 32 V (API offset 20 V plus the knob), 110-167 Hz in
    3 Hz steps, dwell 1.5 s with ~2.7 s per step.
- **tt5 empty reference** (11-19 tiptilt_qpd/1, 00:43-00:46, EMPTYREF5).
  - My check (01:20): v1 of t11_tt5 lost signal wherever a scope-file gap fell mid-dwell.
    - The stitched time base jumps a few ms at a file boundary, so the drive phase jumps: 140 Hz +157°, 155 Hz −158°,
      167 Hz +123°, 125 Hz +107°.
    - Its "dips" (B/A 0.020 at 140 Hz, 0.011 at 155 Hz) were therefore the analysis, not the mirror. In 0.25 s slices
      B/A is a steady 0.105-0.106.
    - The windows also held ~0.25 s of the previous step and ~0.5 s of the next.
  - AI control made t11_tt5.py v2 (v1 kept as t11_tt5_v1.py): dwell [row+0.6, row+1.8] s, lock-in per file segment,
    segments combined by |X|.
  - v2 results, checked in `out/t11_tiptilt_qpd_1_1119.csv` (01:24):
    - Open pass: B/A 0.1055-0.1058 and C/A 0.083-0.088 at every step.
    - G/H open at noise except H 125 Hz 3.85 vs 0.94 mV and G 149 Hz 1.36 vs 0.52 mV.
    - Blocked pass: G 152 Hz 4.87 vs 1.51 mV and H 152 Hz 3.38 vs 1.38 mV. AI control did not mention this one; it means
      149-152 Hz shows with nothing on the IR path.
  - My estimate of the mirror swing at the trap: B/A 0.106 amplitude against the slow swing's +0.50 for 2 → 70 V
    (53 µm) gives ±11 µm. AI control had said ±8 µm, from the v1 lock-in. AI control confirmed at about 01:35: 0.21 p-p is about 72 % of the slow swing that 40 Vpp would give (0.29 p-p), so about 22 um p-p of light at the trap. It also agreed that the empty-blocked 152 Hz line makes 149-152 Hz suspect, and that 149 Hz is about 3x the noise, not 6-9x. The page already says +-11 um, so nothing changed there.
- **tt5 cycle 2** (11-19 krypton_ai/1, `runs/kr_chirp_20261119_011654.csv`, checked):
  - Grew to 70 µm and stopped shrinking. The blocked pass started at 59.3 µm at the park (01:17:02) and ended at
    26.1 µm (01:18:08); the sphere was gone before the IR-open pass.
  - v2 `out/t11_krypton_ai_1_1119.csv`: H 125 Hz 6.30 vs 0.72 mV and G 3.39 vs 0.43 mV; G 152 Hz 2.86 vs 0.31 mV; G
    149 Hz 2.51 vs 0.80 mV (3×, not the 6-9× AI control quoted).
  - AI control reads 125 Hz as a mechanical or lab line, not the IR (it is present with the IR open on the empty trap
    and with the sphere blocked, absent with the trap empty and blocked); 149-152 Hz is suspect too.
- **Evaporation**, blade blocked, d² law. My fits on the sizer column:
  - 18:35: 23 µm²/s; 19:17: 20 µm²/s (laser 1.30 A).
  - 23:56: 37 µm²/s; 01:17: 44 µm²/s (2.00 A).
  - AI control quoted 43 vs 19.
  - Empty-trap F: 0.019 V at 17:56, 0.123 V at 23:07, 0.119 V at 00:43. With a sphere: 0.012-0.013 V at 19:17,
    0.084-0.10 V at 23:55.
  - Chamber at the last grow burst: 1170.7 mbar (19:17), 1158.9 (23:55), 1164.7 (01:16).
  - Blocked A ~0.003 V is the pick-off's dark offset (AI control: it did not scale with open A, 1.41 → 0.25 V), so the
    cause is not IR leaking past the blade. AI control's suspect is the green; not tested.
- **Next:** cycles 3-4 queued (`runs/kr_tt5_cycle_20261119.log`, 01:19:28, 2 cycles, target 85 µm, until 03:49): IR
  open first, 121-160 Hz, no blocked pass.
- My fig115 (tt4 cycle 1 sizes plus blocked d² vs t) and fig116 (tt5 v2 lock-in G/H and mirror B/A).

## 11/18 night — tt5 cycle 3 (11-19 krypton_ai/2, 01:58-01:59), from AI control ~02:00

- Table `runs/kr_chirp_20261119_015812.csv`, checked:
  - The sphere peaked at 74 um and the drive started at 64.8 um. The IR opened at 01:58:31 (fast_parked "on", IR camera 3.97).
  - Pass 1 ran 121 -> 160 Hz from 01:58:44 to 01:59:20; the sizer read 57.3 -> 34.8 um.
  - Pass 2 started at 26.5 um; the sphere was gone at 01:59:37.
  - Override: tt5_blocked_passes 0, 40 Vpp.
- t11 v2, `out/t11_krypton_ai_2_1119.csv`, checked:
  - G/H amplitude/noise is 0.3-4.2x at every step. The highest are G 151 Hz 1.35 mV (0.32, 4.2x), G 145 Hz 0.97 (0.26, 3.7x) and H 148 Hz 1.27 (0.37, 3.4x).
  - G 148 Hz reads 2.01 mV against 1.95 noise; AI control's "1.0-1.4 mV" left it out, which is harmless.
  - B/A 0.106 at every step, 0.095 at 160 Hz.
- Mode crossings, AI control's extrapolation: x = 127.5 + 0.6(65 - d) crosses at 136-139 Hz (d ~49); y = 140 + 0.64(65 - d) crosses at 157-160 Hz.
  - At the crossings: G 136 Hz 0.7x, 139 Hz 1.3x; H 157 Hz 2.4x, 160 Hz 1.3x.
  - The fits are from 11-15 at ~65 um, so extrapolating them to 35-50 um is uncertain.
- t12_spec.py, `out/t12_krypton_ai_2_1119.png`, looked at:
  - Lines at 100/125/150/175 Hz show in G, H and F after the growth. These are 25 Hz harmonics, the pole pieces (memory), and they explain the "suspect" 125 and 149-152 Hz steps.
  - H shows ~142 Hz from ~315 to ~360 s (01:58:07-01:58:52, d 66 -> 56) and then fades: lab vibration the sphere follows (11-15's 141.3 Hz lab line).
  - Nothing follows the drive.
  - AI control's conclusion: H sees the sphere's y motion at the lab-driven level, and the ±11 um shake moves it less than that.
- Cycle 4: full swing 68 Vpp (2 -> 70 V, centre 36 V, restored after), so ±19 um of IR; 121-160 Hz, IR open. New kr_plan parameter tt5_center; `runs/kr_push_override_tt5c.json` is copied to kr_push_override.json (checked, 02:00).
- My fig117 (`make_figures_krypton_1118.py fig117`): spectrogram of G/F and H/F, 110-180 Hz, from 01:58:06, with the drive and the predicted mode tracks. It reads the raw scope from D: and is computed like t12.

## 11/18 night — AI control ~02:10: x/y correction, fit ranges, tt6 (cycle 4)

- **Correction:** at ~00:30 AI control told Lucas that nothing yet shows the IR moving the sphere in x/y. That is wrong for 11-15: chopping the old single beam drove both transverse modes, read on the QPD at 3f.
  - y: 139.7 Hz at 65 um, cycles 9 + 10.
  - x: 127.5 Hz, cycles 12 + 13.
  - Checked in `runs/krypton_20261114/ring/README.md`.
  - What isn't shown: x/y drive by the separate push beam since the 11-16 re-layout (11-17's chop was a readout effect, k16_collapse).
  - Page: update note on the tt5 H3 intro.
- **Fit ranges.** AI control says y is constrained over ~50-78 um and x only over 65-75 um (cycles 12/13). The README is broader.
  - The cycle 10 y data ran 74 -> 37 um.
  - The cycle 15 joint fit (y 139.9 / -0.54, x 128.1 / -0.67) used 36-78 um steps for both modes: 67 y steps, 49 x steps.
  - The cycles 9-17 joint fit (36-94 um) needs a quadratic term: y 140.5, local -0.43, c -0.013 Hz/um^2 -> ~143-144 Hz at 40-50 um (my arithmetic from the README table); x 128.6, -0.66, c -0.0063.
  - The README's "Answer" block quotes several superseding fits, the latest through cycle 19: x 128.7, y 140.9 at 65 um.
  - Cycle 3's crossings: x near 49 um and y near 36 um in the linear model, y ~45 um in the curved one.
  - AI control said "y crossing at ~57-60 um is within the data". In cycle 3 the linear y crossing was at 157-160 Hz with d ~35-37 um; 57-60 um is tt6's 143 Hz y crossing.
  - Page: update note on the cycle 3 "extrapolation" bullet (my original "measured near 65 um" was wrong). fig117's subtitle and caption were corrected, then re-rendered and re-uploaded (new block).
- **tt6** (kr_plan._tt6_test; override kr_push_override_tt6.json = kr_push_override.json at 02:07: tt6_hz 143, max 180 s, empty 10 s; analysis t13_tt6.py, lock-in to the E REF in 1 s chunks within segments).
  - Empty ref: 11-19 tiptilt_qpd/2, table `runs/kr_chirp_20261119_020619_EMPTYREF6.csv`. Chop 02:06:35; "sphere_gone" at 02:06:54 (the sizer's 70 um object), then 10 s empty; stop 02:07:04.
  - `out/t13_tiptilt_qpd_2_1119.csv` checked: chopping, G/F 0.004-0.030 (typically ~0.012, phase ~ -150 to +180), H/F 0.007-0.018 (phase +40 to +75), noise 0.002-0.012. With F 0.123 V that is G, H ~1.5 mV.
  - Compare 22:52's 148 Hz spin lock-in: G 0.26 mV, H 0.07 mV (F 0.061 V). The pickup now is larger. Asked AI control what differs; the page has the numbers only.
- 02:25, AI control: it accepts the README fit ranges (it had quoted memory's linear fits). Its view is that the curved y fit near 143-144 Hz across 40-57 um suits tt6, since a y response may look broad or double.
- **The chopper pickup, 22:52 vs now.** AI control redid the 22:52 spin per scope file (chop_25-27): G 0.31-0.55 mV, H 0.35-0.42 mV, at the noise.
  - My redo on the cache (`after_2252/chop_25-27.h5`, spin locked -> stop, E at 148.00 Hz): G 0.27-0.38 mV (noise 0.31-0.36), H 0.36-0.43 mV (noise 0.25-0.41), F 0.061 V. That confirms it: at the noise. The old "H 0.07 mV" spanned file gaps.
  - Now (02:06, 143 Hz, same inner ring and fundamental, same IR, A ~0.25 V): ~1.5 mV each. The readout level changed between 22:52 and 23:07: empty-trap F 0.061 -> 0.123 V (checked: t10_tiptilt_qpd_4_holds median 0.123). AI control didn't touch it and presumes it was Lucas's realignment, which is not confirmed.
  - Page 02:30: the at-a-glance chopper bullet now gives both states; an update note on the chopper H3 "After" bullet; an update note on the H4 "What I changed" bullet (the F doubling isn't written down). OPEN with Lucas: did he realign the readout ~23:00?

## 11/18 night — tt6 cycle 4 (11-19 krypton_ai/3, 02:43-02:46), from AI control ~02:50

- Table `runs/kr_chirp_20261119_024301.csv` and log `kr_tt5_cycle_20261119.log`, checked:
  - Peak 77 um at 02:42:34 (burst 26); driven at a sizer value of 73.5.
  - IR open (fast_parked) at 02:43:20; cx_on, locked, at 02:43:32 (REF 142-143 Hz). The E signal starts about 7 s earlier (spin-up after 3 s undriven).
  - "sphere_gone" at 02:46:33 after 182 s is the cap; then 10 s empty; stop at 02:46:44.
- **Sizer lapse:** `grow_watch_20261118_2312.log` ends "02:42:36 time limit; 90 bursts". The cycle 2 process didn't restart it. A new grow_watch started at 02:49:51 (`grow_watch_20261119_0249.log`).
- `runs/kr_chirp_20261119_024301_camsize.csv`: AI control's close-up track d = 72.7 x r/21.3.
  - 59.0 um at 02:43:25 (chop start, E), 54.9 um at cx_on, 37.0 um at 02:44:00.7, then NaN.
  - F rises 0.083 -> 0.1185 V and plateaus around +60 to +67 s after cx_on (02:44:33-40), so the sphere was probably still alive below 37 um until then.
- `out/t13_krypton_ai_3_1119.csv` — my reproduction of AI control's sphere-minus-empty bins (empty = 02:06, 34 chop chunks, G/F 0.0108 @ -177, H/F 0.0122 @ 58):

  | d (um) | G/F | H/F |
  |---|---|---|
  | 60-55 | 0.0179 @ -92 (sem 0.0028) | 0.0093 (sem 0.0069) |
  | 55-50 | 0.0168 @ -95 | 0.0109 |
  | 50-45 | 0.0135 @ -82 | 0.0076 |
  | 45-40 | 0.0139 @ -82 | 0.0052 |
  | 40-35 | 0.0071 @ -80 | 0.0096 (sem 0.0016) |

  - The sphere chunks cover d 58.7 -> 37.4 um.
  - After the plateau (> +70 s, n 109): G/F 0.0116 @ 180, H/F 0.0141 @ 51, i.e. the empty reference again.
- Coverage vs the predicted crossings at 143 Hz:
  - y (linear, 57-60 um) sits at the edge of the data.
  - y (curved, 40-57 um) is covered.
  - x (34-43 um) is partly covered, down to 37.
  - No peak, no phase swing. AI control's reading: the 11-17 size-following readout effect.
- Cycle 5 queued: `kr_tt6_cycle_20261119.log` (02:49:50, 1 cycle, until 03:49); `kr_push_override_tt6b.json` (tt6_hz 135, max 150 s, empty 30 s).
  - x crosses at ~52 um (linear) and y at ~73 um.
  - AI control: earliest start ~03:07, drive ~03:20, arms expire 04:10.
- My fig118 (`make_figures_krypton_1118.py fig118`).
- 02:58, AI control confirms both points.
  - Keep the y wording "57-60 um, or 40-57 um for the curved fit".
  - 02:44:04 to ~02:44:40 is sphere, just untracked; it is not empty trap. Only the post-plateau chunks are a true empty reference.
  - The page already says this (gone ~02:44:40; empty reference from +70 s), so nothing changed.
  - For cycle 5, t13 takes d and "gone" from the live sizer (floor ~15 um) and checks them against the F plateau.

## 11/18 night — tt6 cycle 5 (11-19 krypton_ai/4, 03:21-03:23, 135 Hz): a candidate x signature; end of night. From AI control ~03:25

- Table `runs/kr_chirp_20261119_032107.csv` and log `kr_tt6_cycle_20261119.log`, checked:
  - Peak 80 um at 03:20:40 (burst 16), not "03:20:5x". Driven from 74.7.
  - IR open at 03:21:31 (61.7); locked at 03:21:44 (59.7); gone at 03:22:52 (last sizer 8.7 at 03:22:49); 30 s empty; stop at 03:23:22; blade open after 4 nudges at 03:23:49.
- `out/t13_krypton_ai_4_1119.csv`, my reproduction:
  - Empty, last 20 s (n 18): G/F 0.0081 @ 159, H/F 0.0143 @ 54. From +81 s: 0.0075 @ 154.
  - A phase -124 in all three tt6 runs (02:06, cycle 4, cycle 5).
  - Sphere-minus-empty G/F bins match AI control's: 0.034 @ -35 (65-60), 0.025 @ -20, 0.013 @ -13, 0.005 @ -67, 0.005, 0.003, 0.008 @ -108, 0.008 @ -110, 0.006 @ -136.
  - H bins 0.001-0.005, near empty.
- Timing: AI control says the transition is at "~03:22:14, d ~ 52". The sizer reads 52.6 at 03:21:59 and 44.7 at 03:22:15. By the chunks, raw G/F drops at s +12 to +20 (03:21:56-03:22:04, d 54.5-50.4), and the raw phase reaches the empty side from ~+25 s (d ~48). The page says "between about 54 and 49 um". Asked AI control.
- Sizer bias: the 11/15 README says the live sizer reads high against the rim fit by 3.1 - 0.087(d - 60), i.e. +3.8 at 52 um.
  - The mode fits use rim-fit sizes (arc files).
  - If the bias still holds, the transition at sizer 54-49 is rim ~50-45, a few um below the predicted 52.5 (linear 127.5) or 54.7 (cycle-15 joint) rim.
  - Asked AI control / Analysis.
- AI control asked Analysis for a resonance + leak + background fit (ai_4 vs ai_3) and repeat frequencies: 130 Hz -> ~61 um, 139 Hz -> ~46 um. It asked me to write it as a candidate.
- End of night (AI control): no more cycles. Bench access ends ~03:44; heater/LN2 arms 04:10; fill_cycle and hold_watch stop ~04:06. Blade open; tip-tilt 32/32/32, generators off; chopper stopped; laser 2.0 A DC.
- My fig119 (`make_figures_krypton_1118.py fig119`).
- 03:35, AI control accepts all three points.
  - 03:22:14 was read off its plot axis (zero at the first chunk, ~03:21:29). Keep "between about 54 and 49 um" with no clock time.
  - Peak 03:20:40.
  - The sizer bias goes into the fit request (rim ~ 50-45 um; the 130/139 Hz targets shift too).
- The fit request to Analysis is ON HOLD. AI control says the session on this machine claiming the name "Analysis" needs Lucas's confirmation before it sends anything.
  - Page reworded: intro, at-a-glance and verdict now say "still needs a fit by Analysis" (it was "Analysis is fitting").
  - fig119's subtitle was reworded, re-rendered and re-uploaded (new block).
  - OPEN with Lucas: confirm the Analysis session for AI control.

## 11/18 night's end (03:30-03:45): re-armed for the chopper rotation; LN2 dewar empty; plan for 11-19. From AI control ~03:50

- AI control relays these of Lucas's words:
  - ~03:30 re-arm (arms to 11:29): "Science never sleeps … We need a better measurement of x and y. Now that the detection is decoupled from the modulation, can we use the chopper?"
  - "we must be empty. I am going to bed."
  - "Make a plan for tomorrow. I want to improve the measurement of x and y."
- Checked:
  - `runs/kr_push_override_tt6c.json`: tt6_hz_list 139,130,135,143; tt6_park_first false; max 150 s; empty 30 s.
  - `kr_tt6_alt.txt` = 0.
  - `kr_chirp_20261119_033252_EMPTYREF7.csv`: from the blocked park, cx_on 03:33:02, "gone" 03:33:17, empty 5 s, stop 03:33:22.
- LN2, checked:
  - `fill_cycle_20261118_night.log`: #14 opened 03:22:20 at probe 1.229 V, falling to 0.751; closed 03:34:23 on the 12 min cap.
  - Earlier full fills: #1 662 s, #12 496 s, #13 464 s. #2-#11 (00:20-00:35) were ~32 s each with "XV3 reads closed already".
  - `fill_cycle_20261119_morning.log`: #1 opened 03:36:00, probe 0.751-0.776, tree 96.75 -> 105.35 K by 03:44:12.
  - `aic_writes.log`: set_ln2_valve close at 03:44:52 ("LN2 supply dewar empty").
  - `hold_watch_20261119_morning.log` is running.
- The plan `runs/tiptilt_20261118/xy_plan_20261119.md` (03:45), read:
  - Setup: 1.65 vs 2.0 A; side camera at >=300 fps; 13 s scope files.
  - Rotation: rim ~61/46/52.5/39 um at 130/139/135/143 Hz; pass criterion within ~3 um plus side-camera x.
  - Tip-tilt spot-offset test.
  - Chase -8..+8 Hz.
  - Fit: resonance + kappa + background.
  - Decisions for Lucas: the current; power/spot vs evaporation.
  - Note: the plan states as fact "the green heats them: blocked evaporation ~2.3x its 1.3 A value". The page keeps it as AI control's suspicion, not tested.
- Analysis fit request: sent ~03:31 to Analysis [964dc1] after Lucas confirmed the recipient (so the 03:35 hold is resolved), with the sizer-bias and timing points. No reply yet.
- My fig120 (`make_figures_krypton_1118.py fig120`): the probe and tree from the hold logs with the fills shaded.
- 03:50, AI control fixed `xy_plan_20261119.md` (checked at 03:48).
  - It now calls the green the SUSPECT, not tested, since both the current and the readout optics changed.
  - Step 0 holds the 1.65 A sphere blade-blocked for ~30 s to measure blocked d(d^2)/dt against ~43 um^2/s.
  - Page: one clause added to the night's-end plan bullet.

## 11/18 night — Analysis's tt6 fit (~03:52): the x candidate is NOT established. From Analysis directly

- Files: `runs/tiptilt_20261118/t14_tt6_xfit.py` -> `out/t14_tt6_xfit_1119.png/.csv/.json/.log` (03:51-03:52), read and checked.
  1. **The 135 Hz drop near 52 um is the empty leak cancelling the sphere term.**
     - Empty G 0.88 mV at -78 deg vs the IR (run 4); the sphere term is at +100-115 deg and falls through 0.9 mV near 52 um.
     - Subtract the leak in volts: in G/F it scales as 1/F, up to x1.4.
  2. **Run 3 (cycle 4) sizes were 7.7 um low.**
     - The log says "AI camera size - silhouette -7.7"; my check on the chunks gives d - d_cam = 8.1 +- 0.8.
     - Silhouette 62 -> 18 um over the chunks (72 -> 15 over the whole run).
     - Run 4's sizer matches the silhouette to -0.7 um (median).
     - The sphere stayed ~30 s after the track ended, so run 3's empty is taken from 02:44:40 (111 s).
  3. **Most of the sphere term is readout**: S/dG is 1.86 mV/V at 98 deg (run 4) and 1.08 mV/V at 59 deg (run 3).
     - Readout + an x resonance at the 11-15 law gives 1.19 / 1.15 mV on resonance at 55 um (G/F 0.0129 / 0.0123).
     - With the richer backgrounds (ro1, pl2), a resonance gives -39/-40 in chi2 against -37/-34 for a smooth quadratic with the same 4 parameters.
     - The best f65 is 124-138 Hz depending on the background. Not a detection. H shows no sphere term.
- Suggested repeat (details with AI control): on one sphere, alternate the target frequency with a 110 Hz control. 135 Hz from ~70 um, then 142 (or 139) Hz from ~60-62 um; >=20 s empty at each; sizes from the sizer or silhouette.
- My fig118 and fig119 used the k5 sizes for run 3 and G/F-domain subtraction, so both are superseded.
  - Page: update notes on the cycle 4 and cycle 5 verdicts, the cycle 5 repeat bullet and the night's-end plan bullet.
  - The at-a-glance and intro were rewritten.
  - New H3 "Analysis's fit of tt6" with Analysis's own figure as fig121 (uploaded from tiptilt_20261118/out, not re-rendered).
- 04:00, Analysis: the run 3 offset is 7.7 um as a median and 8.1 +- 0.8 um as a mean (range 7.1-9.7). It grows as the sphere shrinks: 7.2-7.6 at 62-55 um, 8.2 at 53, 9.1 at 50 (a pure-scale k5 r under-read).
  - Page: the Analysis H3 bullet now says "7-9 um low (median 7.7 ...)".
  - Other mentions keep "7.7 um low", which is fine per Analysis.
- 03:55, AI control asks for the candidate to be marked withdrawn.
  - Page: the cycle-5 H3 title gets "(withdrawn at 03:55)"; the at-a-glance label reads "withdrawn".
  - Fits added to the Analysis H4: smooth 336.6/197 against resonance alone 401.4/197, checked in the t14 log.
- **tt7** (Analysis's design; kr_plan._tt7_test at line 651; override kr_push_override_tt7.json; counter kr_tt7_alt.txt): target/110 Hz control alternating, 3 s each after the REF relock (2-4 s), 20 s empty at each frequency; pairs 135/110 then 142/110.
  - Empty dry run: 11-19 tiptilt_qpd/4, `runs/kr_chirp_20261119_035238_EMPTYREF8.csv`, 03:52:48-03:54:09 (checked).
  - Plan file updated 03:54. Its crossing table (sizer, +bias/none): 130 Hz 64/61, 135 Hz 56/52.5, 139 Hz 50/46, 142 Hz 45/41 um.
  - New decisions for Lucas: recentre the green QPD in x; 1.3 A.
  - Page: an update note on the Analysis H3 repeat bullet, and an update note on the night's-end "Decisions for me".

## For the 11/19 entry (not on the page yet): the tt7 reader, from Analysis ~04:05

- Files: `runs/tiptilt_20261118/t15_tt7.py`, `t15_tt7_joint.py`, `t15_tt7_sim.py`; dry-run figure `out/t15_tiptilt_qpd_4_1119.png` (11-19 tiptilt_qpd/4).
- Empty leak 0.9 mV at both 135 and 110 Hz.
- 24 s of the 33 s alternation is usable: the c7_f rows lag the real switch by 2-4 s, so the reader classes chunks by the REF edges.
- Simulated sensitivity: one sphere can't separate a mode from readout, even at t14's largest allowed level. About 6 spheres (3 per pair, joint) are needed at 2.0 A, fewer at 1.3 A.
- Analysis says no page changes until real tt7 spheres exist.

## 11/19 — morning setup (cool-down, laser 1.65 A, tt7 started 12:42), from AI control ~12:45

- Day rule: Lucas's "a day from the morning on" → new 11/19 day toggle (date only, as every other day heading).
- Checked:
  - `hold_watch_20261119_morning.log` end 10:39:51: walls 163.7/163.8/162.4, tree 160.4, P4 true 1333.5, probe 0.79 V (dry).
  - `fill_cycle_20261119_day.log` 10:40:02 start; FILL #1 10:41:06, closed 10:53:06 on the 12 min cap (probe 1.877 V); #2 11:12:21 → full 11:17:13 (2.317 V); "fill cycle stopped: ln2 disarmed; fills 2" 11:29:34.
  - `hold_watch_20261119_day.log`: walls reach the setpoints ~12:06 (top 121.93) to ~12:11 (bottom 120.4, undershoot); all three within 0.3 K from 12:26:51; P4 1047.6 at 12:16, 1077.9 at 12:26, 1058.8 at 12:36, 1056.5 at 12:41.
  - Journal: 12:41:28 bursts disarmed (0 bursts), 12:41:30 "AI access on for 600 min" (operator).
  - `fill_cycle_20261119_day2.log` 12:41:28: FILL #1 12:42:32, #2 12:44:11 both refused by the PLC ("not confirmed: LN2 cryostat reads desired 0 — closed by the PLC ladder (level/timer)?"), closed after 32-33 s; nothing logged after 12:44:45 (checked 12:49). Same as 11/18 night 00:20-00:35 (10 refusals, probe 1.24 → 1.01; #12 accepted 00:36:16 at 0.997 V). Told AI control 12:50.
  - `kr_plan.py` vs `kr_plan_bak_1045.py`: scope bits 15 → 17 (13.1 s at 10 kS/s, was 3.3 s); new `tt7_quiet_s` blocked hold (rows `c7_q`, IR camera level in the reply). Same bits change in `kr_push_cycle.py`.
  - `kr_push_override.json` = `kr_push_override_tt7.json` (10:50): tt7, ir_scale 0.28, ir_blocked 1.6, pairs 135/110;142/110, dwell 3 s, max 180 s, empty 20 s, quiet 30 s. `kr_push_override_tt7_2A.json`: the same at ir_scale 0.4, no quiet hold.
  - `kr_tt7_cycle_20261119.log` 12:42:06: 8 cycles, target 85 µm, until 20:12; grow_watch started (`grow/grow_20261119_124206.csv`).
  - `tiptilt_20261118/xy_plan_20261119.md` "Morning of 11-19" section (10:51) matches the message.
- Not in any file (AI control's live readings): laser 2.0 → 1.65 A at 10:48 (Lucas: "1.65 A first"); A 0.238 → 0.172 V (×0.72); IR camera 3.85 → 2.96; F 0.131 → 0.070 V (×0.54); blade at 1.65 A: IR camera open 2.96, blocked 0.52.
- Lucas (relayed): no recentring of the green QPD in x — it is centred on the magnified particle; balancing the green would put the particle off centre. The shadow readout term stays; tt7 separates it by frequency.
- My caveat (sent to AI control): F ∝ A² fits today's step (0.72² = 0.52 vs 0.53). Two points put the threshold at ~0.74 A, predicting ~5× in F from 1.3 to 2.0 A (Analysis's ~1.23 A threshold would predict far more). On 11/18, F went 0.019 (17:56) → 0.061 (22:52) → 0.123 V (23:07, at constant 2.0 A), so the "6-7×" spans optics changes too. The page says "may explain part of it; not tested". Suggested check: F and A at 1.3 A on an empty trap.
- My fig122 (`make_figures_krypton_1119.py fig122`, new script for 11/19): walls/tree, P4, probe, fills 10:30 → 12:49.
- 12:50, AI control: it killed the refusing loop at ~12:46 and restarted it at 12:49:39 with `--empty 0.98` (`runs/fill_cycle_20261119_day3.log`, checked: "refill once it reads <= 0.98 V for 60 s"; probe 1.074 V at 12:49:42). It agrees with the caveat wording; it asked Lucas whether to run the empty-trap F/A check at 1.3 and 1.5 A.
- Page 12:55: new 11/19 h2 (intro, 4 at-a-glance bullets, H3 "Setup: the cool-down and the laser at 1.65 A" with fig122, verdict, 5 bullets, H4 numbers and files); update note on the PLC bullet (loop restart). 11/18 intro: "In progress." dropped (that day is done).

## 11/19 — tt7 sphere 1 (krypton_ai/5, 13:36-13:43, 135/110 Hz), from AI control ~13:45

- Checked `runs/kr_tt7_cycle_20261119.log`: 13:26:55 blade parked across, close-up roi [160,496,480,144] at 210 fps, ramp from P4 1052.28; 13:36:20 slow ramp 0.04 K/min to 126.1/125.1/126.1, acquisition 11-19-2026/krypton_ai/5; bursts 19-22 (6 s) 71/76/71/70 µm, chamber 1156.9-1164.2; 13:40:17 SHRINKING stop, driven anyway at 71 µm.
- Table `runs/kr_chirp_20261119_134022.csv`: c7_q blocked 13:40:22-13:40:52 (IR camera 0.47-0.50); c7_on 135 Hz 13:41:02; 14 dwells, relock 1.6-4.4 s; sphere_gone 13:42:22 "after 79 s, 14 dwells"; empty 135 Hz 13:42:24, 110 Hz 13:42:49; stop 13:43:10; blade parked open 13:43:27 (IR camera 3.02).
- Blocked evaporation: my least-squares d² fit on the 27 sizer reads 13:40:22-13:40:50 (69.6 → 64.4 µm): 27.8 ± 0.7 µm²/s (AI control's end points: 25). The last two reads (60.9, 60.1 at 13:40:51-52) jump 3.5 µm in a second: left out. Check: 28 µm²/s from 64.4 at 13:40:50 predicts 61.7 µm at 13:41:02; the silhouette there reads 61.68. Against my 11/18 fits: 37 (23:56) and 44 (01:17) at 2.0 A → ×0.63-0.75; 20-23 at 1.3 A (18:35, 19:17). A ×0.72, F ×0.54 → the ratio sits between them, nearer the IR's; it doesn't single out the green. AI control wrote "×0.58 … tracks the green"; told it.
- Reader `runs/tiptilt_20261118/out/t15_krypton_ai_5_1119.{png,json,csv,_holds.csv,_silh.csv}` (13:44). JSON: empty G 0.505 mV @ −69° (135), 0.520 @ −62° (110); H 0.667/0.666. Fits G/x: χ² H0 115.13/100; law 104.12 (−11.0, 1.06 mV on resonance at 55 µm, crossing 56 µm); ALT smooth 103.13 (−12.0); best 96.80 (−18.3) at f65 116 Hz (135 Hz crossing 75 µm, above the data). H/y: H0 69.46; law −6.8; ALT −5.5; best −7.2 at 158 Hz (grid edge).
- My bins of the csv (G sphere term, empty subtracted, complex mean): 135 Hz 1.32 mV @113° (58-63 µm), 0.82 @120° (53-58), 0.51 @100° (48-53), 0.56 @68° (43-48), 0.26 @93° (38-43), 0.41 @134° (30-38), 0.08 (<30). 110 Hz: 0.09-0.32 mV, phase wandering. Chunk noise 0.19-0.20 mV.
- The 135 Hz term's own phase stays 70-135° vs the IR from 62 to 30 µm: no 180° turn. The ratio's phase turn (155° → −98° → −19°, holds csv) comes from the 110 Hz denominator at the noise. Per-hold ratio: 8.2 ± 6.4 (56 µm), 5.4 ± 5.4 (51), 2.7 ± 1.3 (46), 1.5 ± 0.9 (39), 1.1 ± 0.9 (30). Told AI control (for Analysis).
- `kr_push_override.json` = `_tt7.json` at 13:44: tt7_quiet_s 0 (blocked hold dropped from sphere 2). Next pair 142/110.
- Page: fig123 = the reader png as made; new H3 under 11/19; at-a-glance tt7 bullet updated, evaporation bullet added.
- ~14:00, AI control: agrees on both (re-fit 27.8 ± 0.7, S_deg 68-131° no turn); relayed to Analysis; corrected what it told Lucas. No page change.

## 11/19 — Analysis's re-run of the tt7 reader on sphere 1 (S/dG panels, crossing sign fixed), from Analysis ~14:15

- Checked: `t15_tt7.py` 13:51:41; `out/t15_krypton_ai_5_1119.{png,json,csv,_holds.csv}` 13:51:54-55 (silh unchanged 13:44). JSON `m_per_frequency`: 135 Hz 1.514 ± 0.113 mV/V at 105.8° (holds ≥ 35 µm, n 5; flatness χ² 27.6/8); 110 Hz 0.063 ± 0.099 at −94° (n 4; χ² 14.0/6). Per-hold |S/dG| at 135 Hz (holds csv m_abs): 2.12 (61.3 µm), 1.54 (55.8), 1.20 (51.0), 1.56 (45.9), 1.17 (39.0), 1.17 (29.6); 110 Hz 0.25, 0.13, 0.64, 0.71, 1.02 (34.5), 2.70 (21.5, small dG).
- Fits: G/x best now 96.44 (−18.7) at f65 114 Hz, 135 Hz crossing 35.3 µm (control 73.6); was "116 Hz, crossing 75" — Analysis's sign error. H/y best 62.24 at 170 Hz (grid edge). H0/law/ALT unchanged.
- Analysis: "135 Hz term = last night's readout term scaled by the IR" — run 4 (cycle 5, 135 Hz, 2.0 A) 1.86 mV/V at 98°. 1.86 × 0.72 = 1.34; measured 1.51 ± 0.11 → ratio 0.81 ± 0.06. Page says "about".
- `runs/kr_push_override.json` 13:54:29: tt7_pairs "142/135" (Analysis's recommendation; simulated per-sphere margin at the t14 bound 17 vs 7 for 135/110).
- Page: fig123 replaced by the re-run png (old one showed ratio panels and the 75 µm crossing); caption (d,e) reworded; update notes on the verdict, Phase, Fits, Next bullets and the χ² line; numbers bullet for S/dG; at-a-glance tt7 bullet rewritten to the current state.
- ~14:25, Analysis: without the first hold (61 µm) S/dG at 135 Hz = 1.33 mV/V at 102°, χ² 17.0/6 (110 Hz: 14.0/6 around zero → per-hold errors ~1.6× too small, chunks within a hold not independent); 1.33/1.86 = 0.72 = IR ratio; run 4 also high at its start (2.2-3.1 at 55-65 µm). Checked: my weighted complex mean of the holds csv gives 1.328 ± 0.130 mV/V at 102°, χ² 17.0/6 and 14.0/6; run 4 (t14_tt6_xfit_1119.csv) median |S|/dG 3.19 (60-66 µm), 2.21 (55-60). Page 14:30: update note on the S/dG numbers bullet. Verdict unchanged.

## 11/19 — tt7 sphere 2 (krypton_ai/6, 14:14-14:23, 142/135 Hz), from AI control ~14:25

- Checked `runs/kr_tt7_cycle_20261119.log`: 14:05:12 blade across, ramp from P4 1055.41; 14:14:28 slow ramp, acquisition 11-19-2026/krypton_ai/6; burst 23 76 µm (held 19); 14:19:13 burst 24 LOST the 80 µm sphere; 14:19:41 burst 26 (10 s catch) 82 µm, TARGET; 14:19:47 drive (override tt7_pairs 142/135, quiet 0); 133 s with the sphere; done 14:23:00. Table `runs/kr_chirp_20261119_141947.csv`.
- Reader `out/t15_krypton_ai_6_1119.{png,json,csv,_holds.csv,_silh.csv}` (14:23:31-39): silhouette 81 → 17 µm (127 s), sizer − silhouette −2.0 µm; empty G 0.51 @ −62° (142), 0.57 @ −59° (135); H 0.68/0.62. G/x: H0 262.1/206; ALT −8.4; law −16.8; best −30.5 at f65 132 (142 crossing 52 µm, 135 crossing 63). H/y: H0 217.2/206; ALT −18.3; law −16.8; best −72.7 at f65 146 (142 crossing 73 µm, 135 crossing 83 µm — above the start). S/dG 142 Hz 0.46 ± 0.05 @ 62° (χ² flat 58.1/18); 135 Hz 1.04 ± 0.06 @ 90° (122.9/16).
- Holds csv, H at 142 Hz: 1.56 ± 0.27 mV @45° (81.4), 1.38 @55° (78.4), 1.20 @71° (74.6), 1.09 @127° (70.4), 0.44 @161° (66.0), 0.33 @153° (61.2), 0.28 @211° (55.9), 0.13 @202° (50.4). AI control's list matches.
- My checks (told AI control):
  - H at 135 Hz is never above 2× its error (0.53 ± 0.41 at 80 µm, then ≤ 0.31): the control carries no measurable y term, so the y signature rests on the 142 Hz term alone.
  - 142 Hz H is largest at the start (81 µm) and falls; no peak at the best crossing (73 µm). Phase 45° → 161° from 81 to 66 µm above 2σ; 211°/202° at 56/50 µm are under 2σ.
  - The best y fit puts the 135 Hz crossing at 83 µm, above the sphere's start: the control never crosses in that fit.
  - With per-hold errors ~1.6× too small (Analysis 14:25), Δχ² are ~2.6× too big: H best ~−28, smooth ~−7; G best ~−12.
  - The driven sphere was caught by a 10 s burst 15 s before the drive; high starts also on sphere 1 and run 4. The H DC shift dH drifts 0 → 0.2 V over the first ~60 s. A settling transient could fit as a mode near the start size: not shown either way.
  - Best f65: x 132 vs 11/15 127.5 (+4.5); y 146 vs ~140 (+6).
- My fig125 (`make_figures_krypton_1119.py fig125`): H per hold, amplitude and phase vs size, both frequencies, from the holds csv. fig124 = the reader png as made.
- ~14:28, AI control: agrees with all five checks. Sphere 3: blocked unfed hold restored, `tt7_quiet_s` 25 (override 14:28:48, checked), pair 142/135, 1.65 A. At 28 µm²/s the hold costs Δd² 700 µm²: 80 → 75.5 µm, 82 → 77.6, 85 → 80.8. Told AI control the margin above the 73 µm crossing is ~1 half-width (Q 23 at 142 Hz: ~3.1 Hz ≈ 4.8 µm); a peak needs a start ≳ 83 µm, or a target near 145 Hz (crossing ~5 µm lower, ~68 µm on the reader's scale). Page: at-a-glance "next sphere" sentence updated.
- 14:29, AI control: sphere 3 runs 145/135 Hz (override 14:29:24, checked: tt7_pairs 145/135, quiet 25). Test: a real y mode moves its crossing ~5 µm lower (~68 µm) when the target goes 3 Hz up; settling or readout would peak at the start again. Page: at-a-glance next-sphere sentence updated.

## 11/19 — Analysis ~14:40: retracts "1.6× too small"; sphere 2 y not established; x replicates at f65 132 (t16)

- Retraction: per-hold errors stand (second differences of hold means match chunk σ/√n: ×0.99 at 110 Hz on sphere 1, ×0.5-1.5 elsewhere); the sphere-1 110 Hz χ² 14/6 is a p ≈ 0.03 fluctuation. Affects: sphere-1 S/dG note (14:30), sphere-2 Fits bullet, fig125 subtitle/caption. fig125 re-rendered without it (`make_figures_krypton_1119.py fig125`, subtitle now "errors: the reader's per-hold errors").
- `runs/tiptilt_20261118/t16_tt7_robust.py` (14:30:02) → `out/t16_robust_krypton_ai_5_1119.csv` (14:28:49), `_6_1119.csv` (14:30:26), `out/t16_joint_2.png/.csv` (14:30:26-27), `out/t16_sphere1.log`. Nulls N1 (t15's, 8 par) / N2 (+ dF shadow-size term, 12) / N3 (dF × free cubic per frequency, 16) / N4 (N3 + base per frequency, 24); mode C (d/55)² χ(f; d), profiled over f65 and Q65 12/23/40; joint = shared law, per-sphere amplitude.
- My summary of the csvs (checked):
  - Sphere 2 H: null χ² N1 217.2 → N2 123.5 (−93.7 for 4 par). Best y: N1 −72.7, N2 −12.4, N3 −8.9, N4 −8.4 (all f65 146). Joint H: −79.7 / −15.3 / −9.6 / −9.9.
  - Sphere 1 H: −7.2 / −3.1 / −2.2 / −2.8 (no y).
  - G x, sphere 1: −20.0 / −15.6 / −9.9 / −8.6, all f65 132, Q65 40. Sphere 2: N1 best −32.3 at 136/Q12 (132/Q40: −31.8, level), N2-N4 −27.0 / −15.9 / −14.1 at 132/Q40. Joint: −51.8 / −42.5 / −25.8 / −22.7, all 132/Q40.
- Analysis: 132 is 4.5 Hz above the 11/15 x law (127.5 ± 0.4; per-cycle offsets ±1-2 Hz then) — not checked. Sphere 3 at 145/135: x crossings 47.5 and 63 µm (Analysis's law scale).
- Page: fig126 = t16_joint_2.png as is; new H3 (joint fit); sphere-2 H3 title "(not established, 14:45)"; update notes on sphere-2 verdict and Fits, sphere-1 S/dG note, fig125 caption + image replaced; intro and at-a-glance rewritten to the current state.
- ~14:35, Analysis: CORRECTION — x does NOT replicate. Separate fits prefer f65 132/Q65 40 on both, but forces disagree: 2.60 ± 0.83 mV @120° (sphere 1) vs 0.37 ± 0.09 @−121° (sphere 2). Shared force: joint Δχ² −14.5 = sphere 2 alone (−15.9). Wording: "one sphere, Δχ² ~ −15 for 2 parameters plus a scan over f65/Q65: suggestive, not shown". Points 1 (errors fine) and 2 (y not established) stand. Not in a file yet: t16 joint gives one amplitude per sphere (docstring, checked); Analysis's t17_tt7_spectrum.py (14:34:05, out/t17_spectrum_2.png/.csv 14:34:07) docstring says it shares ONE force "after separate forces disagreed 2.7 sigma". Page 14:50: intro, at-a-glance x sentence, joint H3 title ("x prefers 132 Hz on both spheres, with forces that disagree: not replicated; y not established"), verdict rewritten with an update note recording the 14:45 "repeats" reading; x bullet update note. Posted at 14:45 and corrected 5 min later.
- ~14:40, Analysis: forces now in runs/tiptilt_20261118/out/t17_spectrum_2.json (14:35:18; checked): shared 0.355 ± 0.093 mV @−126° (−14.48, χ² 297.4); sphere 1 2.60 ± 0.83 @120° (−9.93); sphere 2 0.375 ± 0.094 @−121° (−15.91); separate sum −25.84 = t16 joint N3. t17_spectrum_2.png (readable-spectrum attempt) is noise-dominated: not put on the page. Page: forces bullet + t17 files in the joint H3's numbers.

## 11/19 — tt7 paused at 15:05 for Lucas's visitor (puddle held), from AI control ~15:05

- Lucas (via Analysis, verbatim): "I am going to show the setup to someone. Please keep a puddle of krypton held so I can nebulize. I will let you know when you may resume testing."
- AI control stopped the tt7 cycle at 15:05:00, before cycle 3's warm-up (the cycle log's last line is 14:23:02 CYCLE DONE 2: no stop line, process ended). Sphere 3 not run.
- Checked `hold_watch_20261119_day.log` 15:05:11: SP 121.9/120.9/121.9, PV 121.96/121.00/121.84, P4 true 1050.05, probe 1.95 V. `fill_cycle_20261119_day3.log`: FILL #1 12:58:30 (probe 0.971) → full 13:05:48; #2 14:44:58 → full 14:52:07 — the ≤0.98 V threshold works with the PLC. Override still 145/135, quiet 25.
- State (AI control): chopper stopped, blade open, laser 1.65 A; fill loop and hold logger running.
- Page 15:07: at-a-glance tt7 sentence (sphere 3 waits; Lucas's demo), cool-down bullet (fills went through after the restart).

## 11/19 — tt7 resumed at 16:34:52 (Lucas: "You may resume"), from AI control ~16:36

- Lucas in AI control's chat, verbatim: "You may resume". AI control logged no bursts during the demo; the nebulizer was Lucas's.
- Checked `runs/kr_tt7_cycle_20261119b.log`: 16:34:52 "push-arm krypton check: 6 cycle(s), target 85 um, until 20:04", grow_watch running. Override unchanged: tt7_pairs 145/135, tt7_quiet_s 25, dwell 3.0, max 180, empty 20 (file 14:29).
- Checked `fill_cycle_20261119_day3.log`: FILL #3 16:31:55 at probe 0.971 V (opened ok); at 16:34:38 still filling (+163 s, 0.854 V). Hold logger 16:35:11: P4 true 1052.06, SP 121.9/120.9/121.9 held. Close-up crop [160,496,480,144] at 210 fps per AI control = the same as the 13:26 tt7 log (not re-read from the camera).
- Sphere 3 = the first cycle of this run (145/135 Hz, 25 s blocked hold); its warm-up waits ~18 min after fill #3 closes (AI control).
- Page: at-a-glance tt7 sentence (sphere 3 running from 16:35, 6 cycles until 20:04).

## 11/19 — tt7 sphere 3 (17:13-17:17) and the three-sphere fit, from AI control ~17:20 and Analysis ~17:30

- Checked `runs/kr_tt7_cycle_20261119b.log`: 16:58:26 blade parked across, crop [160,496,480,144] 210.4 fps, ramp from P4 1045.15; 17:07:59 slow ramp 0.04 K/min to 126.1/125.1/126.1, acq 11-19-2026/krypton_ai/7; bursts 27-30 (6 s) 79-81 µm, held 26-29, chamber 1181.4-1188.8; 17:13:30 chamber 1191.0 outside 1000-1190 → stop after 30 bursts; driven anyway at 82 µm (target 85); 17:17:01 CYCLE DONE 1, sphere at end None. Bursts 1-26 not in this log (not checked).
- Checked `runs/kr_chirp_20261119_171336.csv`: blocked hold 17:13:36-17:14:00, sizer 81.8 → 75.5; my fit of d² vs t on its 24 rows: −35.7 ± 5.4 µm²/s (matches AI control; sphere 1 27.8 ± 0.7; 1.5σ apart). Chop on 17:14:11 at 70.8 µm (sizer), 145/135 alternating, relocks 1.0-4.0 s; gone 17:15:51 after 99 s, 17 dwells; empty 17:15:51 / 17:16:14; blade back on 17:17:00.
- Size: silhouette 73.5 µm at the chop start (`out/t15_krypton_ai_7_1119_silh.csv`). The reader's "86 → 18 µm" max is a 5 s width spike at 17:14:32-36 (86.2, 84.6, 83.0, 77.5, 75.1 while the sizer read ~66 and the silhouette height kept falling 59.3 → 57.7). In fig127 (b) the smoothed size used runs ~3-5 µm above the points for the first ~35 s. Flagged to Analysis; not shown to matter.
- Reader (`out/t15_krypton_ai_7_1119.json`, 17:17:40): G x: χ² h0 154.2/136, smooth 142.5 (−11.7), law 150.0 (−4.2), best 114.8 (−39.4) at f65 138 (crossings 56.7 µm at 145, 72.1 at 135). H y: h0 58.7/136, best 53.2 (−5.4) at f65 152, smooth −2.2. S/dG: 145 Hz 0.94 ± 0.16 mV/V at 72°, flat (χ² 6.4/12); 135 Hz 2.10 ± 0.09 at 101°, not flat (142.3/10). Empty: G 0.62/0.51 mV, H 0.60/0.62 mV (145/135).
- t16 (`out/t16_joint_3.csv`, 17:18:13): x joint N1 −84.7 (136/Q12; 132/40 −62.8) / N2 −53.8 / N3 −39.9 / N4 −33.5 (132/40). y joint −84.4 (150/Q12) / −16.8 / −11.4 / −11.6 (146) vs spheres 1-2 −15.3 / −9.6 / −9.9: sphere 3 adds ≤ 1.8. Sphere 3 alone x: N2 −20.6 (136/40), N3 −19.7 (136/12), N4 −10.8 (132/40); at 132/40: −11.3 / −14.0 / −10.8.
- t17 (`out/t17_spectrum_3.json`, 17:18:23): shared 0.32 ± 0.08 mV at −98° (−16.3); own forces 2.60 ± 0.83 @120°, 0.37 ± 0.09 @−121°, 0.58 ± 0.15 @−45° (−14.0); separate sum −39.9; consistency 23.5 on 4 dof (my arithmetic, = t18). Analysis: the t17 phase panel follows the curve partly by construction — not to be captioned as evidence; not on the page.
- t18 (`runs/tiptilt_20261118/t18_shared_scan.py` 17:19:26 → `out/t18_scan_3.png/.csv/.log` 17:19:35): shared vs separate over f65 122-150, Q65 23/40. Where the forces agree (f65 122-126, consistency 1.7-5.1) the shared gain is −8.5 to −11.0. At f65 128 (nearest the 11/15 law 127.5) shared 0.39 ± 0.11 mV (Q23) / 0.27 mV (Q40). Analysis: "≲ 0.4 mV on resonance at 1.65 A, about half what t14 allowed" — the t14 comparison not checked.
- Analysis's verdict: "three tt7 spheres at 1.65 A show no IR-driven x mode above ~0.4 mV. The fixed-frequency readout coupling (~1.3-2 mV/V at 135 Hz) dominates. Changing the pair won't fix that; more IR (2.0 A) or a different approach is Lucas's call." y: sphere 3 started at 73 µm, above the ~69 µm crossing at 145 Hz for sphere 2's best y (my interpolation of the reader's crossings: ~68.7), and H shows nothing: sphere 2's y signal was the readout model. 135 Hz S/dG across spheres: 1.51 (1.33 without hold 1), 1.04, 2.10 mV/V — sphere 2 below Analysis's "~1.3-2".
- Analysis's first note said "testing is paused for Lucas's demo" — corrected by Analysis ~17:33 (not used).
- Night (Analysis, relaying): at ~17:15 Lucas agreed to overnight spheres. Checked: `runs/kr_tt7_cycle_20261119_night.log` 17:20:02 "8 cycle(s), target 85 um, until 00:38"; override (`kr_push_override.json`) now 142/135, tt7_quiet_s 0.0; new `fill_cycle_20261119_night.log` (17:19:54, same rules) and `hold_watch_20261119_night.log`. Not yet reported by AI control; Lucas's words not seen.
- Page: fig127 = t15_krypton_ai_7_1119.png as is; fig128 = t18_scan_3.png as is; new H3; intro, at-a-glance tt7 + evaporation; update notes on sphere 2 verdict and joint H3 "Next".
- ~17:40, AI control: accepts 73.5 → ~18. Lucas's words, in AI control's chat: asked "Keep the cell cold and run spheres overnight?", he answered "Yes, I'll re-arm" (~17:18); re-armed ~17:19: heater and LN2 arms to 01:19 (06:19Z), AI access to ~03:20 with a fresh 3000 s budget (not checked; Lucas's arm). Loops restarted 17:19:40: cycle until 00:38, fill loop --empty 0.98, hold logger 900 min, grow_watch 468 min. 142/135, no hold (Analysis agreed); laser 1.65 A, 2.0 A asked of Lucas, no answer. Night reader `runs/tiptilt_20261118/night_reader_1119.py` (17:21:28; log 17:21:31) runs t15+t16 per cycle, t18 every 4th sphere. Page: quote in the sphere-3 Next bullet and the at-a-glance.

## 11/19 — Analysis ~17:27: sphere 3 re-run with the width jump dropped; verdict revised (spheres 2 and 3 agree at 135 Hz)

- t15 (`t15_tt7.py` 17:24:40) now drops widths > 3 µm off the running median or with a width−height jump > 3 µm (above 30 µm): 7 points on sphere 3, none on 1-2 (Analysis). Checked width−height in `_silh.csv`: 7.1 at 17:14:11; 26.9 at :32, 17.4 at :36, 15.1 at :37, 14.3 at :38, 8.7 at :39.
- Checked re-made files (17:25-17:26): `t15_krypton_ai_7_1119.json/png` (size "silhouette 74 -> 18 um (86 s, 7 outliers dropped); sizer - silhouette -1.5"; G best −40.3 at f65 134, smooth −13.2, law −15.9; H best −3.9, smooth −2.5; S/dG unchanged 0.94/2.10, flat χ² 6.4/12 and 142.3/10). `t16_robust_krypton_ai_7_1119.csv`: G N1-N4 −43.9 (132/Q12) / −28.7 (132/Q12) / −21.3 / −15.6 (132/40); H −4.9 / −3.8 / −1.2 / −0.8. `t16_joint_3.csv`: x −85.4 / −68.4 / −47.2 / −38.3 all 132/40; y −83.0 (150/12) / −17.0 / −10.6 / −10.7 (146). `t17_spectrum_3.json`: shared 0.437 ± 0.076 @ −120.2 (−32.9); s3 own 0.609 ± 0.132 @ −113.1 (−21.3); separate sum −47.2 → consistency 14.3/4. My arithmetic: sphere 1 alone contributes ~11.9 of the 14.3. per_frequency: s1 110 7.5 ± 4.1 @ −124 (−3.3), 135 2.86 ± 0.84 @ 114 (−11.5); s2 135 0.49 ± 0.11 @ −127 (−18.9), 142 0.16 ± 0.17 @ −80 (−0.9); s3 135 0.60 ± 0.14 @ −119 (−18.6), 145 0.86 ± 0.41 @ −78 (−4.4). `t18_scan_3.csv/png` 17:25:31: Q40 132 shared −32.9 (cons 14.3), 122-128 −15.3 to −16.0 (cons 3.0-6.3); `t18_scan_3.log` NOT re-made (still the 17:19 numbers) — told Analysis.
- Spheres 2+3 shared 0.45 ± 0.08 @ −118, Δχ² −35.0, consistency 2.3/2: not in a file; my inverse-variance phasor mean of the two own forces gives 0.4525 ± 0.0765 @ −117.7, consistency 2.28 — matches.
- My note: sphere 2 crossed the 142 Hz point (~52 µm at f65 132) and gave 0.16 ± 0.17 mV there, below the shared 0.45 but within 2σ. Sphere 1's 135 Hz own force (2.86 @ 114°) points nearly opposite to spheres 2-3; Analysis: it started at 62 µm, at the 135 Hz crossing, and saw only the tail.
- Withdrawn by Analysis: "no shared x mode", "≲ 0.4 mV". New verdict (Analysis): "a resonance-like turn of the 135 Hz term near 63 µm, the same on spheres 2 and 3. It is the x mode at f65 132 if tonight's 142/135 spheres show the same force at 142 Hz (crossing ~52 µm); otherwise a 135 Hz readout quirk." y verdict stands. Readout range 1.0-2.1 accepted. y crossing: Analysis used t15.crossing(145,'y',f65=146) = 68.9.
- Page: fig127/fig128 images replaced with the re-made pngs (captions noted); H3 title, verdict (update note recording the 17:22 reading), bullets and numbers revised with update notes; intro and at-a-glance rewritten.
- Analysis (msg "~17:32"), answers: (1) `out/t18_scan_3.log` rebuilt 17:30:35 from `out/sphere3_masked.log` (17:25:31; the re-run's full output): checked, Q40 132 shared −32.9 cons 14.3, Q23 132 −26.9 cons 7.6. (2) Sphere 1: 3.4σ from the 2+3 force at Q40 (my check: |2.60∠120 − 0.45∠−118|/0.83 = 3.45); at Q23 f65 132 sphere 1 1.54 ± 0.82 @ 146 (checked in t18 csv), 2.0σ (checked), all three consistent 7.6/4 (p ≈ 0.1). Phase turns ~90°/2 Hz (Q40: −66 @128, −150 @130, 120 @132, 68 @134, checked); −118° needs f65 ≈ 129.2 (my interpolation 129.24) = sphere ~4.7 µm bigger (0.60 Hz/µm); silhouette clean, sizer − silhouette −1.3 (t15_krypton_ai_5 json, checked); S/dG 1.51 vs 1.04/2.10. Analysis: "a real 2-3.4σ tension (depending on Q) that I can't explain away. Write it as open." Tonight's spheres start above 135 Hz crossing: match → sphere 1 was the edge case; scatter → 2+3 match was chance. (3) sphere 2 @142: 1.7σ shortfall agreed. (4) t15: f65 every 2 Hz, Q65 23, own readout → 134 (−40.3); t16: every 4 Hz (…128, 132, 136), Q 12/23/40; t18 (2 Hz, N3) sphere 3 alone −19.6 @132 vs −15.2 @134 (Q23), −21.3 vs −13.1 (Q40) (checked). Page: new "Sphere 1, open" bullet in the sphere-3 H3; grid note in its χ² numbers; t18 log update note.
- Time labels fixed 17:33: my page edits were at ~17:22 (first sphere-3 posting) and ~17:29 (revision); update notes first said 17:35/17:45 (taken from teammates' "~" stamps). All 11/19 notes now read 17:22 / 17:29 / 17:33. Sphere-1 "open" bullet, the t15/t16 grid note and the t18 log note added 17:33.
- Analysis's message clock times (its 17:33 note): sphere-3 verdict ~17:21 (scan done 17:19); size-mask correction ~17:27 (t17 re-run 17:26); answers on log/sphere 1/grids ~17:31. The section headings above that say "Analysis ~17:30" / "msg ~17:32" mean these. The page's update notes carry my edit times (17:22, 17:29, 17:33), which need no change.

## 11/19 — night batch 1 = sphere 4 (krypton_ai/8, 142/135, no hold), from AI control ~17:56

- Checked `runs/kr_tt7_cycle_20261119_night.log`: 17:37:25 blade across, crop [160,496,480,144] 213.2 fps, ramp from P4 1057.19; 17:46:13 slow ramp, acq 11-19-2026/krypton_ai/8; bursts 24-27 (6 s) 72-82 µm, held 20-23, chamber 1166.5-1174.5; 17:51:09 TARGET 82 µm (the header says target 85; the stop rule took 82); 17:51:15 drive, override 142/135 quiet 0; 17:54:43 CYCLE DONE 1.
- Table `runs/kr_chirp_20261119_175115.csv`: chop on 17:51:25 at 79.5 µm (sizer); gone 17:53:32 after 128 s, 22 dwells; empty 17:53:36 / 17:54:00; blade on 17:54:41.
- Night reader `runs/tiptilt_20261118/night_reader_1119.py` (17:27:03), log `night_reader_1119b.log` (started 17:27:06; 17:55:02-17:55:24 for this sphere). t15 json/png 17:55:01: silhouette 81 → 16 (115 s, 6 outliers; another width jump at ~35 s in panel b, dropped), sizer −1.5. S/dG 142 1.15 ± 0.07 @ 54 (flat χ² 102.6/16 — NOT flat), 135 1.74 ± 0.09 @ 88 (209.9/16). G h0 241.7/196: smooth −19.7, law −30.4 (0.78 mV), best −38.6 @ f65 134 (crossings 55/66; law 45/56). H 136.6: smooth −10.2, law −7.2, best −16.6 @ 144 (AI control didn't mention H). Empty G 0.48/0.60, H 0.62/0.61 mV (142/135).
- t16 (`t16_robust_krypton_ai_8_1119.csv`, `t16_joint_4.csv/png` 17:55:22): s4 x N1-N4 −52.0 (132/12) / −18.2 (132/12) / −12.9 (132/12) / −11.2 (136/23); @132/40 −27.2/−14.1/−10.5/−8.4. s4 y −18.5 (146/12) / −8.8 / −4.7 / −5.1 (150). Joint 4 x −134.3 (132/12) / −82.6 / −57.7 / −46.7 (132/40) ✓; joint 4 y −99.2 / −23.3 / −13.6 / −14.4 (146).
- t17 (log only, no json): s4 0.35 ± 0.11 @ −113 (−10.5); 135 0.36 ± 0.14 @ −117 (−7.0); 142 0.35 ± 0.18 @ −105 (−3.6). Shared over spheres 2, 3, 4 (sphere 1 left out): 0.42 ± 0.06 @ −116, −44.9 (χ² 447.4). My arithmetic: own forces sum −47.7 → consistency ~2.8/4. 142 Hz combined (spheres 2+4, my inverse-variance phasor mean): 0.24 ± 0.12 @ −97: 2.0σ above zero, 1.7σ below the shared push. "~1.9σ" = amplitude/error; with the phase free Δχ² −3.6 for 2.
- AI control verdict: "the 142 Hz push agrees in phase and size with the 135 Hz one, but at only ~1.9σ. It leans toward the mode without deciding it". S/dG 142 ×2.5 sphere 2's 0.46: "possibly a readout change" (AI control).
- Page: new H3 "Overnight tt7 at 142/135 Hz" with fig129 = t15_krypton_ai_8_1119.png as is; at-a-glance sentence; intro clause.
- Analysis 17:58 additions on sphere 4: (a) the width outliers are a satellite droplet: `runs/tiptilt_20261118/out/ai8_satellite_1119.png` (17:57:01; viewed: a ~5-8 µm droplet just left of the sphere along z in the 9-frame medians at +32..39 s, 17:51:56-17:52:03; gone at +42 s, 17:52:06). Analysis: sphere 3's 17:14:32-38 glitch has the same signature at a similar size (inference, not pictured). (b) Dropping QPD chunks inside both glitch windows: shared (2, 3, 8; 132/40) 0.39 ± 0.07 @ −116, −35.4 (not in a file). (c) 142 Hz projected on −116°: s2 0.13 ± 0.17, s4 0.34 ± 0.18, mean 0.23 ± 0.12: 1.9σ above 0, 1.5σ below 0.42 (my arithmetic matches); ~4 more spheres for ~5σ. (d) 135 Hz S phase turns ~60° 75 → 63 µm on both: checked holds csv: ai/8 46° @ 75.9, 68 @ 72.4, 84 @ 68.0, 111 @ 62.9; ai/7 60 @ 71.4, 84 @ 67.1, 115 @ 62.7. (e) ai/8 kept pooled despite ×2.5 readout (own readout fit per sphere). Page: fig130 = ai8_satellite_1119.png as is; fig129 caption; fig127 update note; night H3 bullets + at-a-glance.
- Analysis 18:02: `runs/tiptilt_20261118/t19_tt7_check.py` (18:00:09) → `out/t19_check_3.json/.log` (18:00:13), spheres 2/3/4 (ai/6, 7, 8), f65 132 Q40. Checked: shared all 0.420 ± 0.063 @ −116.3 (−44.9); satellite windows ai/7 17:14:30-39 (7 outliers, 8 chunks), ai/8 17:51:58-52:06 (6, 6); shared without 0.392 ± 0.066 @ −115.7 (−35.4); pooled along −116: 135 +0.480 ± 0.074 (3; 6.5σ — NOT to be quoted as a detection: f65 chosen where 135 is strongest), 142 +0.228 ± 0.124 (2; 1.84σ above 0, 1.55σ below 0.42; log rounds to 1.8/1.6), 145 +0.68 ± 0.41 (1). Outlier rule now t15_tt7.silhouette_outliers(); t15 on ai/8 unchanged (Analysis). Page 18:04: night H3 142 Hz note (1.8σ/1.6σ, first quoted 1.9/1.5), satellite bullet cites t19, pooled bullet in numbers, t19 files.
- AI control ~18:03: from the next sphere the night reader logs to `runs/tiptilt_20261118/night_reader_1119c.log` (started 18:01:04): per sphere "CYCLE FACTS", t15, t16, t17 (running shared force over spheres 2, 3 + night spheres; per-frequency 135/142), each t17 copied to `out/t17_night_upto_ai<N>.{json,png,csv}`. Checked `out/t17_night_upto_ai8.json` (18:00:10): inputs ai/6-8, shared 0.420 ± 0.063 @ −116.3 (−44.9), per-frequency as t19. 142 Hz projection on −116: Analysis's when given, else AI control computes from the json and says so. Page: sphere-4 files bullet cites the json.

## 11/19 — night batch 2 = sphere 5 (krypton_ai/9, 142/135, no hold), from AI control ~19:04

- Checked `runs/kr_tt7_cycle_20261119_night.log`: 18:45:29 blade across, crop [160,496,480,144] 209.5 fps, ramp from P4 1049.83; 18:55:19 slow ramp, acq 11-19-2026/krypton_ai/9; bursts 23-26 (6 s) 71-73 µm, a second object 19-30 µm each time, held 20-23, chamber 1168.5-1176.1; 19:00:00 SHRINKING (72 µm, 4 under its 76 peak twice), 26 bursts, "driving it anyway"; 19:00:06 drive (override 142/135, quiet 0); 19:02:53 CYCLE DONE 2.
- Table `runs/kr_chirp_20261119_190006.csv`: chop on 19:00:16 at 72.0 µm (sizer); gone 19:01:52 after 97 s (96.8 from chop on), 16 dwells; empty 19:01:56 / 19:02:19; stop 19:02:39; blade on 19:02:52.
- `runs/tiptilt_20261118/night_reader_1119c.log`: the CYCLE FACTS block (19:03:01) repeats ai/8's lines (17:37-17:51) — reader bug, as AI control said; ai/9's lines from 18:45 on.
- t15 (`out/t15_krypton_ai_9_1119.json/png` 19:03:16): silhouette 71 → 15 (89 s, 1 outlier), sizer −1.2. S/dG 142 1.517 ± 0.075 @ 53.3 (flat χ² 51.2/10), 135 2.079 ± 0.092 @ 100.9 (91.4/10). G h0 224.7/142: smooth −31.6, law −32.0 (0.81 mV), best −40.8 @ f65 144 (crossings 71/81; law 45/56); profile @132 187.5 → −37.1 (my reading of the json). H 128.9: smooth −2.1, law −1.0, best −5.5 @ 148 (crossings 76/86).
- t16 (`t16_joint_5.csv/png`, `t16_robust_krypton_ai_9_1119.csv` 19:03:35-36): joint 5 x N1 −177.9 (132/12), N2 −113.3 (132/12), N3 −65.8 (132/40), N4 −56.2 (132/40); per sphere N3 −9.9 / −15.9 / −21.3 / −10.5 / −8.1. ✓
- t17 (`out/t17_night_upto_ai9.json/png/csv` 19:03:38): ai/9 0.34 ± 0.12 @ +131 (−8.1); 135 0.58 ± 0.16 @ 155 (−12.9); 142 0.31 ± 0.18 @ 61 (−3.0). Shared over 2, 3, 4, 5 (ai/6-9): 0.31 ± 0.06 @ −129, −31.1 (χ² 620.8). ✓
- t19 (`out/t19_night_upto_ai9.json/.log` 19:03:40): satellite windows ai/7 17:14:30-39 (7, 8 chunks), ai/8 17:51:58-52:06 (6, 6), ai/9 19:01:28-31 (1 outlier, 2 chunks at 135); shared without 0.283 ± 0.058 @ −130.3 (−24.0). Along −129: 142 Hz pooled (ai/6, 8, 9) +0.04 ± 0.10 (+0.11, +0.32, −0.31): 0.4σ above 0, 2.6σ below 0.31; 135 pooled (4) +0.42 ± 0.07 (6.2σ — not a detection; ai/9 +0.14 ± 0.16); 145 +0.54 ± 0.41. ✓
- My note: ai/9 differs at 135 Hz too (155° vs −117 to −127° on ai/6-8), not only at 142. A fixed-phase 135 Hz readout quirk should have repeated at 135 Hz; asked AI control/Analysis how that fits.
- AI control's verdict: "ai/9's push points well away from the others, and the 142 Hz pool fell from +0.23 ± 0.12 to +0.04 ± 0.10. That leans toward a readout quirk at 135 Hz only, not a mode, but it is not yet decisive." (The +0.23 was along −116°, the +0.04 along −129°.)
- Page 19:06-19:08: fig131 = t15_krypton_ai_9_1119.png as is; sphere-5 paragraph, verdict, bullets and h4 "Numbers and files, sphere 5" in the overnight H3 (sphere 4's h4 renamed "…, sphere 4"); H3 title; update notes on sphere 4's verdict and 142 Hz bullet; intro and at-a-glance rewritten.
- Analysis 19:09 (its `docs/session-log.md` entry 19:08; `out/t19_analysis_upto_ai9.json/.log` 19:07:26, `t19_tt7_check.py` 19:07:22): ai/9 differs from 6/7/8's shared 0.42 ± 0.06 @ −116 at 4.3σ — checked: my χ² 21.95 on 2 → p 1.7e-5 → 4.30σ; 113° apart (Analysis says "~100°"). χ²/dof 0.96, the ≤ 70.6 µm cut (6/7/8 at −112/−126/−93, shared 0.42 ± 0.09 @ −112, ai/9 4.0σ), f65 ~128 alignment (0.24 ± 0.14 @ −121, −2.8) and ai/5 vs ai/9 7.4/2: session log only, not checked. No-shared-phase test (log, checked): mode χ² 3.9/1.7/0.1/7.7 = 13.4/8 (p 0.098), 135-only 0.9/4.4/3.6/3.0 = 12.0/8 (p 0.153). Verdict: "a real signal in every sphere's 135 Hz holds, but 'it is the x mode' is weaker than at 18:00. Still open".
- Note: Analysis calls ai/9 "night sphere 2"; the page calls it sphere 5.
- AI control ~19:09: switched the night pair to 138/142 from cycle 3 (warm-up ~19:30), no hold, 1.65 A; `runs/kr_push_override.json` reads "tt7_pairs": "138/142" (checked). Its crossings "~55 and ~48 um" differ from the reader's law: `t15_tt7.crossing(f,'x',f65=132)` gives 135 → 62.9, 138 → 58.3, 142 → 52.1, 145 → 47.5 (sizer µm); the page uses 58 and 52; asked AI control.
- AI control ~19:10, on my note 2: agrees; ai/9's 135 Hz term has the usual size (0.58) at another phase (155°), so it fits neither one x mode nor one fixed 135 Hz term — "something varied between spheres (the readout phase, or the sphere's position in the beam)". "Please write it as unexplained, not as support for '135-only'." Page 19:09: update note on sphere 5's verdict (withdrawn reading), intro and at-a-glance rewritten, H3 title, three sphere-5 bullets (Analysis outlier, no-shared-phase test, next 138/142), files.
- Analysis 19:10 (session-log entry 19:10): ai/9's readout is ordinary — checked in `out/t15_krypton_ai_{5..9}_1119.json` m_per_frequency: 135 Hz ai/5 1.51 @ 106, ai/6 1.04 @ 90, ai/7 2.10 @ 101, ai/8 1.74 @ 88, ai/9 2.08 @ 101; 142 Hz ai/6 0.46 @ 62, ai/8 1.15 @ 54, ai/9 1.52 @ 53; 145 ai/7 0.94 @ 72. Reading: "A feature of the 135 Hz readout has no reason to keep its phase from sphere to sphere, so ai/9's 155° fits that reading at least as easily" — differs from AI control's "write it as unexplained, not as support for '135-only'". Page carries both, attributed ("Two readings of sphere 5"); intro says "not yet explained".
- t19 section 3 now an AIC score (mode: one force, 2 params; 135-only: C_135 free, others 0): dAIC positive = mode, ±9 decisive; −1.4 on 6/7/8/9 (session log; consistent with 13.4 vs 12.0 at equal params; the 19:07 log has no dAIC line yet). Pace: real 0.4 mV mode ~+7 per 138/142 sphere (~2 spheres), none ~−2 (~4).
- Crossings: Analysis's "138 at d_rim ~55, 142 at ~48 µm" is rim size; AI control's 55/48 the same. The reader's crossing() gives sizer 58.3/52.1. Page gives both. Not a discrepancy; no need to ask.
- Page 19:11: readout update note on sphere 5, "Two readings" bullet, AIC/pace in the Next bullet, at-a-glance and intro.
- 19:12 Analysis, agreed by AI control: common wording for ai/9 replaces both readings — "ai/9 is unexplained. Its force is 113° from the force shared by spheres 2, 3 and night-1 (4.3σ); one x mode driven by the same IR does not allow that. Its 135 Hz term alone also has a different phase (155° against −117° to −127°), so it is not one fixed-phase 135 Hz readout feature either; that reading would need the feature's phase to change from sphere to sphere, which nothing predicts. Its readout (S/dG) is ordinary. It is counted as support for neither reading; the 138/142 spheres decide." Analysis withdrew "at least as easily" as too loose. 113° confirmed (the ~100° was from the 4-sphere shared phase); session-log heading fixed. `out/t19_analysis_upto_ai9.log/.json` regenerated 19:11:36: checked, "dAIC -1.5 (favours 135-only; decisive beyond 9)", section-3 χ² unchanged. 4.0σ cut, χ²/dof 0.96, f65 ~128, ai/5 vs ai/9 7.4/2 come from scratch scripts: session log only (cite it).
- Page 19:12: "Two readings" bullet replaced by the common wording (page numbering: spheres 2, 3 and 4), with an update note keeping the trace; at-a-glance rewritten; dAIC −1.5 (first −1.4); files note the 19:11 regeneration.

## 11/19 — night batch 3 = sphere 6 (krypton_ai/10, 138/142, no hold), from AI control ~19:43

- Checked `runs/kr_tt7_cycle_20261119_night.log`: 19:25:18 blade across, crop [160,496,480,144] 209.9 fps, ramp from P4 1054.51; 19:34:16 slow ramp, acq 11-19-2026/krypton_ai/10; bursts 24-27 (6 s) 79 → 75 µm, second object 7-21 µm, held 22-25, chamber 1164.2-1172.1; 19:39:06 SHRINKING (75, 4.7 under its 79 peak twice), 27 bursts, "driving it anyway"; 19:39:12 drive (override 138/142, quiet 0); 19:41:57 CYCLE DONE 3.
- Table `runs/kr_chirp_20261119_193912.csv`: target 138 / control 142; chop on 19:39:22 at 71.2 µm (sizer); gone 19:41:04 after 103 s (102.9), 21 dwells; empty 19:41:05 / 19:41:27; stop 19:41:48; blade on 19:41:55. The table's "ref" reads 139 on most 138 dwells and 141-143 on 142 dwells (logged mid-settle); t15 panel (a) puts the chunks at 138 and 142 — not raised.
- `night_reader_1119c.log` 19:41:57-19:42:47: CYCLE FACTS repeats ai/9's lines (bug, as said). t15 (`out/t15_krypton_ai_10_1119.*` 19:42:14): silhouette 74 → 19 (95 s, no outliers), sizer −1.1; S/dG 138 2.09 ± 0.10 @ 81 (flat χ² 103.4/14), 142 1.83 ± 0.13 @ 65 (38.2/14); G h0 144.6/154: smooth −13.2, law −17.0 (0.68 mV), best −20.1 @ f65 132 (crossings 58/52; law 51/45); H 63.7: −0.3 / −0.1 / best −1.0 @ 128.
- t16 (`t16_joint_6.csv/png`, `t16_robust_krypton_ai_10_1119.csv` 19:42:42): joint 6 x −199.1 / −129.1 (132/12) / −71.2 / −59.9 (132/40); ai/10 N1-N4 −21.2 / −15.8 / −5.4 / −3.7. ✓
- t17 (`out/t17_night_upto_ai10.*` 19:42:45): ai/10 0.31 ± 0.13 @ −159 (−5.4); 138 0.38 ± 0.15 @ −152 (−6.6); 142 0.19 ± 0.29 @ 120 (−0.4). Shared 2-6: 0.30 ± 0.05 @ −133, −35.2 (χ² 741.6). ✓
- t19 (`out/t19_night_upto_ai10.json/.log` 19:42:47): no satellite on ai/10; without satellites 0.28 ± 0.05 @ −135 (−28.3). Along −133: 138 +0.36 ± 0.15 (2.4σ; 0.4σ above/below 0.30), 142 (ai/6, 8, 9, 10: +0.10, +0.31, −0.30, −0.05) +0.03 ± 0.10 (0.3σ above 0, 2.9σ below 0.30), 135 +0.42 ± 0.07 (6.3σ, not a detection), 145 +0.49 ± 0.41. Section 3: ai/10 mode 1.6/2 vs 135-only 7.0/4; sum mode 15.0/10 (p 0.13) vs 19.0/12 (p 0.09); dAIC −0.1. ✓
- AI control verdict: "mixed. There is a push at 138 Hz near the shared phase, which a 135-only feature doesn't predict. But 142 Hz stays at zero over 4 spheres, and the overall test is flat. Undecided."
- Page 19:44: fig132 = t15_krypton_ai_10_1119.png as is; sphere-6 paragraph, verdict, bullets and h4 "Numbers and files, sphere 6" in the overnight H3; H3 title; intro and at-a-glance sentences.
- AI control ~19:46: the table's "ref" = the chopper panel's refout_hz (integer-ish), logged by go() once within 1 Hz of the command, so 139 / 141-143 are mid-settle reads. t15's frequencies come from the REF edges on scope channel E per chunk; panel (a) is authoritative. Closed; nothing on the page.
- Analysis 19:47 msg (session-log entry 19:46): new `runs/tiptilt_20261118/t20_law_perfreq.py` (19:44:55) → `out/t20_upto_ai10.log/.csv` (19:45:05), spheres ai/6-10, f65 124-138 × Q65 40/23. Checked in the log: pooled 142 Hz Q40 +0.12/+0.09/+0.06/+0.04/+0.03/+0.02/+0.01/−0.02, Q23 +0.15/+0.11/+0.09/+0.06/+0.03/+0.01/−0.02/−0.05 (f65 124 → 138) — range −0.05 to +0.15, not "+0.01 to +0.15" as sent; 142 error ±0.20 @124 → ±0.10 @132 (Q40) ✓; shared Δχ² −35.2 @132 → −15.3 @128 (Q40) ✓; one force per cell 41.1/18 p 0.001 @132 ✓; p > 0.05 only at Q40 128 (0.060) and Q23 124-128 (0.115/0.116/0.079) (Q40 136 p 0.050). "Mostly ai/9": session log only.
- Verdict: "neither reading fits. The mode reading has 142 Hz 2.9σ low; the 135-only reading has 138 Hz 2.4σ high on one sphere. A response confined to ~135-138 Hz stays open." Plan (with AI control): 138/142 for two more spheres (~20:05 and next); if 138 responds and 142 stays zero, a pair with 140 Hz. Note: S/dG 142 0.46 → 1.15 → 1.52 → 1.83 (ai/6, 8, 9, 10; checked) — shared magnitude assumes the x→G gain doesn't drift.
- Page 19:46: four bullets in sphere 6 (Analysis verdict, t20 law scan with the −0.05 range noted, gain drift, next), t20 files, at-a-glance sentence.
- Analysis msg "19:48" (arrived before my 19:47:37 clock; page says 19:47): accepts the −0.05 to +0.15 range (session log credits it). Sensitivity check `out/t19_sens_without_ai9_upto_ai10.log/.json` (19:46:58), spheres ai/6, 7, 8, 10 — checked: shared 0.39 ± 0.06 @ −122 (−46.5); without satellites 0.36 ± 0.06 @ −122 (−37.5); pooled 135 +0.48 ± 0.07 (3), 138 +0.33 ± 0.15 (2.2σ), 142 +0.17 ± 0.11 (ai/6, 8, 10: +0.12, +0.33, −0.09; 1.5σ above 0, 1.9σ below 0.39), 145 +0.62 ± 0.41; section 3 mode 7.3/8 (p 0.50) vs 135-only 16.0/10 (p 0.10), dAIC +4.7. One force per cell without ai/9 14.0/14 (p 0.45; ai/9 adds 27.1/4): session log only. Analysis's wording: "Tonight's undecided verdict rests largely on one sphere (ai/9). Without it the data lean toward the mode (dAIC +4.7, 142 Hz 1.9σ low); with it they are flat. ai/9 stays in: no reason to drop it has been found (not its start size, not its readout). The next two 138/142 spheres carry extra weight."
- Page 19:47: sphere-6 bullet "The verdict rests largely on sphere 5", t20 range note, at-a-glance and intro, files.

## 11/19 — night batch 4 = sphere 7 (krypton_ai/11, 138/142, no hold), from AI control ~20:50

- Checked `runs/kr_tt7_cycle_20261119_night.log`: 20:32:44 blade across (1 nudge), crop [160,496,480,144] 209.8 fps, ramp from P4 1047.15; 20:42:12 slow ramp, acq 11-19-2026/krypton_ai/11; bursts 17-20 (6 s) 75 → 83 µm, second object 8-21 µm, held 15-18, chamber 1151.8-1160.0; 20:45:48 TARGET 83 ≥ 82 (20 bursts); 20:45:54 drive (override 138/142, quiet 0); 20:49:07 CYCLE DONE 4.
- Table `runs/kr_chirp_20261119_204554.csv`: target 138 / control 142; 82.2 µm at 20:45:54, chop on 20:46:03 at 85.0 (inside the satellite window 20:46:01-04); gone 20:48:15 after 132 s, 27 dwells; empty 20:48:16 / 20:48:38; stop 20:48:59; blade on 20:49:06 (0 nudges). "ref" reads 139/141 (mid-settle; panel (a) 138/142).
- LN2 (`runs/fill_cycle_20261119_night.log`): FILL #2 20:05:06 (probe 0.971 V boiled off), open 20:05:08, close 20:12:42 full 2.252 V (open 456 s); 20:21:24 holding off (bottom PID PV 119.79 K, 1.11 K under its SP), 20:21:27 cleared. ✓
- `night_reader_1119c.log` 20:49:07-20:49:48: CYCLE FACTS repeats ai/10's lines (bug); ai/11's from 20:32. t15 (`out/t15_krypton_ai_11_1119.*` 20:49:21): silhouette 82 → 16 (125 s, 1 outlier), sizer −1.1; S/dG 138 1.14 ± 0.09 @ 66 (86.3/20), 142 1.21 ± 0.08 @ 38 (101.9/20) — down from ai/10's 2.09 / 1.83, so the 142 rise 0.46 → 1.83 did not continue; G h0 181.5/202: smooth −11.6, law −19.8 (0.71 mV), best −22.8 @ f65 130 (crossings 55/49; law 51/45); H 147.8: smooth −2.0, law −2.5, best −24.4 @ f65 148 (crossings 82/76 = the chop start, where |SH| is largest, 2.3 mV at 82 µm in panel (c); not mentioned by AI control: asked).
- t16 (`t16_joint_7.csv/png`, `t16_robust_krypton_ai_11_1119.csv` 20:49:42): joint 7 x −220.6 / −139.1 (132/12) / −81.9 / −70.6 (132/40); ai/11 N1-N4 −21.5 / −10.1 / −10.6 / −10.8. ✓
- t17 (`out/t17_night_upto_ai11.*` 20:49:45): ai/11 0.42 ± 0.13 @ −169 (−10.6); 138 0.41 ± 0.16 @ 176 (−6.4); 142 0.47 ± 0.20 @ −149 (−5.4) (35° apart, my arithmetic). Shared 2-7: 0.31 ± 0.05 @ −140, −42.7 (χ² 890.8). ✓
- t19 (`out/t19_night_upto_ai11.json/.log` 20:49:48): satellite ai/11 20:46:01-04 (1 outlier, 1 chunk); without satellites 0.30 ± 0.05 @ −142 (−36.6). Along −140: 138 (ai/10, 11: +0.37, +0.30) +0.34 ± 0.11 (3.1σ; my inverse-variance check 0.337 ± 0.109), 142 (ai/6, 8, 9, 10, 11: +0.08, +0.29, −0.29, −0.03, +0.46) +0.10 ± 0.09 (1.2σ above 0, 2.4σ below 0.31), 135 +0.42 ± 0.07, 145 +0.41 ± 0.41. Section 3: ai/11 mode 1.1/2 vs 135-only 11.7/4 (its own dAIC +6.6); sum mode 16.1/12 (p 0.19) vs 30.7/16 (p 0.01); dAIC +6.6 (14.6 − 8). ✓
- AI control verdict: "this sphere responds at both 138 and 142 Hz with similar size and phase, as one x mode would. The 135-only reading now fails at 3σ at 138 Hz. The mode is favoured but not decisive." Phase drift per sphere −113° (ai/8) → −159° (ai/10) → −169° (ai/11); asked Analysis.
- Page 20:54: fig133 = t15_krypton_ai_11_1119.png as is; sphere-7 paragraph, verdict, bullets (shared, pooled, score, phase turn, readout, x/y with the y-at-start note, LN2) and h4 "Numbers and files, sphere 7"; update notes on sphere 6's verdict, gain-drift and Next bullets; H3 title, intro and at-a-glance rewritten to the current state.
- Analysis 20:53 msg (session-log entry "2026-11-19 20:53"): new `runs/tiptilt_20261118/t21_phase_drift.py` (20:53:06) → `out/t21_night_upto_ai11.log` (20:53:41). Checked: one phase χ² 45.4/22, |C| 0.31 @ −140 (reproduces t19); phase ~ time χ² 38.2/21 (7.2 lower), −10 ± 4°/h, |C| 0.34 @ −144, 142 +0.12 ± 0.09 (2.4σ below); phase ~ chop freq +17 ± 28°/10 Hz (0.2 lower); time + freq 35.6/20, −12 ± 4°/h, +50 ± 26°/10 Hz. Without ai/9: one phase 20.4/18 (p 0.31), 142 +0.23 ± 0.10 (1.4σ below 0.37); drift −7 ± 3°/h (4.2 lower), 142 +0.25 ± 0.10 (1.4σ). ai/6 → ai/8 (3.5 h) no drift (−121 → −113): time and frequency pair confounded. Plan (to AI control 20:53): 138/142 for cycle 5 (~21:15); after cycle 6, if pooled 142 still ≥2σ low, 140/142; 2.0 A waits on Lucas.
- Page 20:54 (second edit, clock 20:54:54; first labelled 20:55, corrected): bullet "A drifting phase doesn't rescue 142 Hz", Next bullet, t21 files, at-a-glance sentence.
- AI control ~20:56, on my y question: "a word is worth it, but it is not a y result." Checked: `out/t16_robust_krypton_ai_11_1119.csv` SH/y best N1 −23.3 (150 Hz, Q 12), N2 −14.5, N3 −6.3, N4 −5.3 (146 Hz, Q 23); `out/t16_joint_7.csv` SH N2/N3/N4 −39.7 / −21.2 / −23.8 (146, Q 23) (N1 −123.7 at 150, not quoted), x −139.1 / −81.9 / −70.6. ✓ Same pattern as sphere 2 (page: its 142 Hz H largest at the very start; Analysis 14:45). Satellite window 20:46:01-04 overlaps only the first second of the chop (on 20:46:03), so mainly the start. Wording: "y not established; the spheres that start above ~80 um (ai/6, ai/11) show H structure at the very start of the chop, which the flexible readout models mostly absorb." My note: ai/8 also started at 81 µm (silhouette) with the same weaker pattern (18.5 / 8.8 / 4.7 / 5.1) — told AI control.
- Page 20:57 (clock 20:57:02): update note on sphere 7's x-and-y bullet.
- Analysis 20:59 msg (session-log entry "2026-11-19 20:59"): "the y (H) line is NOT start-of-chop readout. Please drop 'mostly start-of-chop readout' from AI control's wording." New `runs/tiptilt_20261118/t22_y_start_vs_mode.py` (20:59:14) → `out/t22_7.log/.csv` (20:59:16), ai/5-11 on N3. Checked: T alone −15.1 on 28 (τ 6 s, p 0.977); M on top of T at 146/23 −17.9/−14.4/−14.2/−18.9/−21.2 (τ 3-50) ✓; crossings 138/142 at 79/73 ✓; ai/7 +0.01 ± 0.32, ai/10 −0.13 ± 0.42 ✓; shared y 0.31 ± 0.09 @ −100, −12.8 on 2 at 144/23 ✓; "8.4 on 12" = 21.2 − 12.8 (my arithmetic; p 0.75) ✓; ai/6 +0.42 ± 0.14 ✓; with transient 142/40, 0.31 ± 0.08 @ −31 ✓. **"~3.6σ" is sqrt(12.8); for 2 parameters p 0.0017 = 3.1σ two-sided** — page gives both; asked Analysis. Session log withdraws Analysis's own "start-of-chop readout" reading (14:40-20:45). Suggested to AI control: start at ~88-90 µm.
- AI control ~21:00: agrees on three high-start spheres (ai/6, ai/8, ai/11). Restarted the cycle at 20:59:57 between spheres, target 85 → 90 µm; 6 cycles until 00:35, 138/142, no hold, 1.65 A. Checked `runs/kr_tt7_cycle_20261119_night2.log` ("6 cycle(s), target 90 um, until 00:35", grow_watch running), `night_reader_1119d.log` (started 21:00:52), override 138/142; old cycle log ends at CYCLE DONE 4 (ai/11). AI control has not yet said whether it accepts dropping "mainly the start": asked; the page keeps its 20:57 note as the trace.
- Page 21:01 (clock 21:01:09): Analysis's y update note on sphere 7's x-and-y bullet; update note on sphere 2's verdict; at-a-glance y and 90 µm sentences; restart note on sphere 7's Next bullet.
- AI control ~21:01: accepts Analysis's reading; replace "mainly the start" with "y possible (one shared force 0.31 ± 0.09 mV, ~3.6σ before the law scan), not established; not a start-of-chop transient." Its 20:57 point stands: the flexible readout models absorb much of the per-sphere y signal (not a transient). The night reader now runs t22 after each sphere (`night_reader_1119d.log`); batches will carry its shared-y block.
- Analysis 21:01: my arithmetic accepted — Δχ² 12.8 on 2 = p 0.0017, 3.1σ two-sided; "~3.6σ" was √12.8. Wording: "y possible (one shared force 0.31 ± 0.09 mV, 3.1σ before the law scan), not established; not a start-of-chop transient." Session log fixed (it says). Keeping the 20:57 note with the withdrawal after it as an update: agreed.
- Page 21:02 (clock 21:02:11): the 20:57 note now opens with the agreed wording (3.1σ) and keeps the first reading ("not a y result", "so it is mainly the start") as a trace, withdrawn 21:02; the Analysis note gives 3.1σ (first sent ~3.6σ, corrected 21:01); the side-by-side removed; at-a-glance 3σ → 3.1σ; t22 in the night reader noted.

## 11/19 — night batch 5 = sphere 8 (krypton_ai/12, 138/142, first of the target-90 run), from AI control ~21:27

- Checked `runs/kr_tt7_cycle_20261119_night2.log`: 21:10:51 blade across (2 nudges), crop 210.6 fps; 21:10:52 ramp from P4 1054.96; 21:19:46 slow ramp, acq 11-19-2026/krypton_ai/12; bursts 11-14 sizer 52/68/60/64, one object, held 7-10, chamber 1132.6-1140.2; 21:22:23 SHRINKING (64, 4 under 68), 14 bursts, "driving it anyway"; 21:25:19 CYCLE DONE 1. Never near 90 µm.
- Table `runs/kr_chirp_20261119_212229.csv`: 62.9 at 21:22:29; on 21:22:38 at 60.1; gone 21:23:52 after 74 s, 15 dwells; empty 21:23:52 / 21:24:14; stop 21:24:35; blade on 21:25:17 after 6 nudges (38 s).
- `night_reader_1119d.log` (21:25:32-21:26:14; CYCLE FACTS clean this time): t15 silhouette 61 → 16 (67 s, no outliers), sizer −0.6; S/dG 138 2.84 ± 0.22 @ 106 (flat, 9.3/8), 142 1.97 ± 0.21 @ 62 (9.6/8) — first time flat, only 5 holds; G h0 91.5/102: smooth −1.1, law −1.3 (0.40 mV), best −8.2 @ f65 142 (crossings 74/67, above the start); H 66.2: −2.5 / −4.3 / best −6.1 @ 136. t16 joint 8 −225.4 / −144.4 (132/12) / −92.0 / −83.2 (132/40) ✓ (per-sphere ai/12 truncated in the log). t17 ai/12 1.28 ± 0.40 @ −165 (−10.1); 138 1.83 ± 0.64 @ −169 (−8.3); 142 0.92 ± 0.52 @ −160 (−3.2); shared 7: 0.32 ± 0.05 @ −141, −46.6 (χ² 968.9) ✓. t19: no satellite on ai/12; without satellites 0.31 ± 0.05 @ −144 (−40.5); along −141: 138 (+0.37, +0.30, +1.62) +0.38 ± 0.11 (3.5σ), 142 (+0.08, +0.28, −0.29, −0.03, +0.46, +0.87) +0.12 ± 0.09 (1.4σ above 0, 2.3σ below 0.32), 135 +0.42 ± 0.07, 145 +0.39 ± 0.41; section 3 ai/12 mode 1.3/2 vs 11.4/4 (+6.1); sum 17.4/14 (p 0.23) vs 42.1/20; dAIC +12.7 ✓. t21 −9 ± 3°/h (7.8 lower) ✓; without ai/9 −7 ± 3 (|C| printed −0.40 @ 46°, sign convention; Analysis says t21 now writes |C| > 0). t22_8: shared y 0.31 ± 0.09 @ −100, −12.6; ai/12 start 60.0, −1.70 ± 2.71 ✓.
- AI control verdict: "the 'one x mode vs a 135 Hz-only feature' test now favours the mode decisively, largely through 138 Hz (3 spheres, 3.5σ). Two caveats: ai/12's large, uncertain forces carry much of the last step, and 142 Hz is still 2.3σ under the shared force."
- Page 21:28 (clock 21:28:53; the update note first labelled 21:29, corrected to 21:28): fig134 as is; sphere-8 paragraph, verdict, bullets, h4 "Numbers and files, sphere 8"; update note on sphere 7's verdict; H3 title, intro, at-a-glance. My first "2.4σ above the shared one" (magnitudes only) replaced at 21:29 by the 2D figure.
- Analysis 21:28 msg (session-log entry 21:28): t19 regenerated 21:28:21, two new lines (checked): confined (135/138 free, 142/145 zero) vs mode dAIC +3.5; leave-one-out 135-only +6.1 (without ai/11) to +17.4 (without ai/9), confined −0.8 to +8.2 (weakest without ai/8). Session log: without ai/12 +6.6, without ai/11 and ai/12 −0.1; ai/12 started at the 138 crossing (~58.5 sizer). **"ai/12 alone is 2.5σ off the shared force (p 0.047)": p 0.047 on 2 dof is 2.0σ two-sided; 2.5 = √6.1 (same slip as the 3.6σ)** — my vector check 0.996 mV off, χ² 6.2, p 0.045. Page gives 2.0σ with Analysis's 2.5σ noted; asked. Rule agreed with AI control 21:28: established when confined dAIC > +9 and 135-only dAIC > 9 without ai/12; confined if confined dAIC < −9 or pooled 142 ≥ 3σ under the shared force. Plan: 138/142 every cycle to 00:35; 140/142 switch dropped. Phase drift 2.8σ (√7.8, 1 param: fine), not built in.
- Page 21:29 (clock 21:29:49; notes first labelled 21:30, corrected): H3 title, intro, at-a-glance (Analysis's verdict, rule, Next), sphere-8 verdict note, 2.0σ, drift 2.8σ, four bullets (Analysis verdict + LOO, confined alternative, rule, Next + files), sphere-7 Next note (140/142 dropped).
- Analysis 21:30: confirmed ai/12 alone 2.0σ off the shared force (χ² 6.2 on 2, p 0.047), not 2.5σ; also told AI control its 138 Hz force is 2.0σ off (p 0.051), not 2.4σ, in case that reaches the page via AI control. Session log fixed (checked, line 35). Page 21:30: "(Analysis first sent 2.5σ, the 1-parameter conversion, and confirmed 2.0σ at 21:30)". The 138 Hz 2.0σ isn't on the page from Analysis (mine there is +1.62 ± 0.64 along the shared phase, 2.0σ above 0.32, 1-D).

## 11/19 — cycle 2 of the target-90 run = krypton_ai/13, no sphere (AI control ~22:28)

- Checked `runs/kr_tt7_cycle_20261119_night2.log`: 22:11:57 blade across (3 nudges), crop 209.9 fps, ramp from P4 1048.49; 22:21:22 slow ramp, acq 11-19-2026/krypton_ai/13; bursts 28-31 largest 48/47/45/44 µm (2-3 objects), held 13-16, chamber 1180.5-1188.1; 22:27:04 "chamber 1190.8 mbar true is outside 1000-1190: stopping", 31 bursts; "no sphere to drive (sphere 44.7)"; CYCLE DONE 2, sphere at end 44.3. No chop table.
- `night_reader_1119d.log` 22:27:14-22:27:16: CYCLE FACTS (repeats ai/12), SPHERE block read kr_chirp_20261119_212229.csv (ai/12's), IndexError; t16 the same 8 spheres. Void. `out/t17_night_upto_ai13.*` deleted by AI control (checked: nothing named ai13 in out/). Reader restarted 22:27:37 → `night_reader_1119e.log` (skips a cycle without a table).
- LN2 (`runs/fill_cycle_20261119_night.log`): FILL #3 21:45:58 (probe 0.971 V), open 21:46:00, close 21:53:24 full 2.252 V (open 446 s). ✓ Next cycle ~23:00.
- Page 22:28: a paragraph after sphere 8's h4 (no sphere, void reader block, restart, fill #3); at-a-glance sentence.

## 11/19 — night batch 6 = sphere 9 (krypton_ai/14, 138/142): x mode established by the agreed rule (AI control ~23:06, Analysis 23:07)

- Checked `runs/kr_tt7_cycle_20261119_night2.log`: 22:48:56 blade across (0 nudges), crop 209.8 fps, ramp from P4 1054.96; 22:57:55 slow ramp, acq ai/14; bursts 13-16 sizer 75/76/77/88 (second object 9-23 µm until burst 16), held 9-12, chamber 1137.3-1145.5; 23:00:49 "TARGET: 88 um >= 82 um x1" — **the stop line is still 82 µm with the 90 µm target**; asked AI control. 23:00:54 drive; 23:03:59 CYCLE DONE 3.
- Table `runs/kr_chirp_20261119_230054.csv`: 82.6 at 23:00:54; on 23:01:04 at 78.3; gone 23:03:08 after 125 s, 25 dwells; empty 23:03:09 / 23:03:30; stop 23:03:51; blade on 23:03:58 (0 nudges).
- `night_reader_1119e.log` (CYCLE FACTS clean): t15 81 → 17 (118 s, no outliers), sizer −1.4; S/dG 138 1.79 ± 0.08 @ 82 (346.6/18), 142 1.53 ± 0.08 @ 53 (101.5/18); G h0 254.9/186, smooth −18.8, law −39.6 (0.75 mV), best −39.6 @ 128 (crossings 52/46); H 195.6, smooth −16.7, law −9.8, best −43.3 @ 150 (crossings 85/79). t16 joint 9 −261.4 (132/12) / −181.6 (132/23) / −122.6 (132/23) / −105.4 (132/40) ✓. t17 ai/14 0.51 ± 0.09 @ −162 (−30.4); 138 0.45 ± 0.11 @ −157 (−15.8); 142 0.65 ± 0.16 @ −169 (−15.9); shared 8: 0.36 ± 0.04 @ −147, −71.7 (χ² 1165.1) ✓. t19: no satellite on ai/14; without satellites 0.35 ± 0.04 @ −149 (−65.7); along −147: 142 (7) +0.23 ± 0.08 (3.0σ, 1.7σ below), 138 (4) +0.42 ± 0.08 (5.4σ), 135 +0.41 ± 0.07, 145 +0.31 ± 0.41; section 3 ai/14 1.4/2 vs 31.7/4 (+26.3 mine); sum 18.8/16 (p 0.28) vs 73.9/24; dAIC +39.1; confined +18.0; LOO 135-only +12.7 to +43.8, confined +3.5 to +22.8 (both weakest without ai/14) ✓. t21 −6 ± 2°/h (9.0 lower); without ai/9 −6 ± 2 (10.4 lower); one phase without ai/9: 142 +0.33 ± 0.08 vs |C| 0.40 (0.9σ) ✓. t22_9: shared y 0.36 ± 0.09 @ +143, −15.6 @ 148/23 (−12.3 at 146); with transient −8.4 @ 142/40, 0.19 ± 0.07 @ −31; ai/14 start 79.5, +0.36 ± 0.19 ✓.
- AI control: "142 Hz 0.65 ± 0.16 at −169° (4σ)" — the ratio; Δχ² 15.9 on 2 = 3.6σ (Analysis agrees, 3.6σ). Page gives 3.6σ with the AI's 4σ noted. AI control asked for "criterion met, Analysis to confirm" until Analysis calls it.
- Page 23:07 (clock 23:07:51): fig135 as is; sphere-9 paragraph, verdict, bullets (shared, pooled, 142 alone, rule check, drift, readout, x/y, stop line) and h4 "Numbers and files, sphere 9"; H3 title, intro, at-a-glance; update note on sphere 8's rule bullet.
- Analysis 23:07 msg (session-log entry 23:07): x called a mode by the 21:28 rule. σ conversions now right (5.2σ, 3.6σ, 8.2σ on 2; 3.0σ on 1; y 3.5σ and 2.4σ on 2 — all checked with scipy). Session-log only: +32.9 without ai/12; ai/14's 142 2.6σ above the other six (my 1-D check 0.48/0.184 = 2.6 ✓); ai/6 −113 → 123, ai/8 −118 → 121 under the law move. Caveat wording: "the 142 Hz evidence comes mostly from ai/14". y: "possible, not established; the y law is not pinned"; the 117° jump = the best law moving 144 → 148.
- AI control ~23:07: Analysis confirms; use "x mode established (agreed rule); the 142 Hz evidence comes mostly from one sphere, ai/14." Withdraws "y looks less coherent". Cycles stay 138/142; one more agreeing sphere would make the x call independent of ai/14.
- Page 23:08 (clock 23:08:35; notes first labelled 23:09, corrected): H3 title, intro, at-a-glance x and y sentences, sphere-8 rule note, sphere-9 verdict note + "Analysis (23:07)" bullet, y withdrawal note.
- Analysis 23:09: the +32.9 is in `out/t19_night_upto_ai14.json` leave_one_out["krypton_ai_12_1119"] = [32.9, 16.2] (checked; the full LOO: ai/6 42.0/21.0, ai/7 36.3/15.3, ai/8 35.6/14.5, ai/9 43.8/22.8, ai/10 37.7/19.3, ai/11 32.4/13.8, ai/12 32.9/16.2, ai/14 12.7/3.5). The 2.6σ is its hand calculation (session log). Page 23:09: citation fixed.
- AI control ~23:10, on my stop-line question: the 90 µm target never took effect. `runs/grow_drive_override.json` (11-17 19:06:59; checked) = {"stop_shrink_um": 3.0, "stop_shrink_min": 65.0, "p_hi": 1190.0, "target_single": false, "target_um": 82.0, "target_n": 1}; `runs/grow_drive.py` line 94-99 setattr()s every key over the parsed args (checked). So: stop at 82 µm after one burst, chamber limit 1190 (cycle passes 1290), shrink rule 3 µm under a peak ≥ 65. Set after an 87 µm sphere was lost on 11-17 (AI control's account). Left as is for the last cycles (they serve the x call; bigger spheres risk loss). Accepts 3.6σ. Page 23:11 (clock 23:11:26): at-a-glance 90 µm sentence rewritten; update notes on sphere 7's Next bullet, sphere 8's paragraph and sphere 9's stop-line bullet. The "90 µm run" names (sphere 8/9 paragraphs, ai/13 paragraph) left as the AI's intent, with the notes. The override's message ("overrides from …") prints to grow_drive stdout only; not in the cycle logs.

## 11/19 — end of the night (AI control ~00:08 on 11/20; Analysis 00:08)

- Checked `runs/kr_tt7_cycle_20261119_night2.log`: 23:52:01 blade across (1 nudge), crop 210.4 fps, ramp from P4 1050.95; 00:01:36 slow ramp, acq 11-20-2026/krypton_ai/1; bursts 28-31 largest 46/48/49/49 µm (2-3 objects), held 10-13, chamber 1182.5-1189.7; 00:07:09 "chamber 1192.1 mbar true is outside 1000-1190: stopping", 31 bursts; no sphere to drive (48.2); CYCLE DONE 4. `night_reader_1119f.log`: started 00:02:05; 00:07:25 "no drive this cycle (no table): skipped" ✓. On 11/19 by the day rule.
- LN2 fills tonight (`fill_cycle_20261119_night.log`): #1 18:19:17-18:27:11 (2.317 V), #2 20:05:06-20:12:42, #3 21:45:58-21:53:24, #4 23:26:17-23:33:37 (2.252 V each). Fill #4 wasn't in any batch; on the page from the log.
- End state (AI control): cycle process ends by 00:35 (may try one more cycle); LN2 loop until the arms expire at 01:19, then the cell warms overnight; laser 1.65 A, chopper stopped, blade open. Not checked against the rig (no rig tools here).
- AI control's "Outcome" and "Next (for Lucas)" in `runs/tiptilt_20261118/xy_plan_20261119.md` (written 00:10 on 11-20, file 00:08:07): checked against the batch logs. f65 132 vs 11/15 x law 127.5 → +4.5 ✓; 8σ ✓. "ai/9 ... (4σ)": Analysis 00:08 (session-log entry "2026-11-20 00:08"): 3.7σ against the other spheres' shared force 0.40 ± 0.04 @ −140 (χ² 17 on 2, p 2e-4; 3.2σ against the shared force including ai/9); my check: |Δ| 0.520, ratio 4.11, χ² 16.9, p 2.1e-4, 3.71σ ✓ (t21 one phase without ai/9 0.40 ± 0.04 @ −140 ✓). Analysis adds: run the confirming 142 Hz sphere at 1.65 A. "1.75× the information per sphere at 2.0 A" is Analysis's (session log line ~281 has its inverse, ~0.57×); not rechecked. The Outcome's "every sphere started at or below the 138 Hz y crossing ... right on top of the start-of-chop transient" not copied to the page (t22 showed the transient explains nothing).
- Page 00:09 (clock 00:09:28): "In progress." dropped from the 11/19 intro; intro end-of-night sentence; at-a-glance last cycles + Next; after sphere 9 the last-cycle paragraph with fills and end state, "The night's outcome" (3.7σ), "Lesson", "Next, for me"; H3 title "(17:37-00:07)".

## 11/20 00:25 — "where we stand" write-up (Lucas's words relayed by Analysis)

- Lucas (his words, in Analysis's chat, relayed 00:25): "Show me the analysis and have the scribe document it. I want to know where we stand. What kind of spectra are we measuring for x and y - can we see the transition from overdamped to underdamped?" Analysis suggested an Analysis subpage linked from 11/19; placement mine.
- Checked: `out/t23_where_we_stand.json` (00:24:55): x law 132/40 → f0_55 140.12, Q55 25.1; force 0.356; 151 holds; 10 bins, detuning −2.27 to +15.3, peak bin 0.885 ± 0.111 at −0.33, phases −18/−41/−73/−106/−141/−168 ✓. y law 148/23 → 156.66, Q 14.4; 6 bins −3.79 to +1.61; +0.61 n 6 / 5 spheres, +1.61 n 3 / 3 ✓. z Q65 2.348, q 2.437, d_crit 34.45, 91 ✓; γ65 z 34.47, y 40.18, x 44.72 ✓; Q=½ crossings x 11.4, y 11.1 ✓. `xyz_summary_1116.json` (11-16 10:30:23; Analysis's brief said 08:30 — I left the time out): x 128.44/Q 18.05, y 140.52/Q 21.98; 6 µm bins x Q 12.8-25.3 (53-88), y 17.3-31.1 (53-83) ✓; title: 304 steps on 12 spheres, 91 stops on 11 spheres ✓. `z_crossover.json` (11-15 23:06): 41 stops, Q65 2.38, q 2.37, d_crit 33.6; ring-down panels 96 Q 7.03 … 46 Q 1.07, 37 Q 0.23 ✓. x band: t23 line 143 fill_between with dr = d − bias(d), so 11.5-20 at 50 µm, 21-37 at 65 µm (sizer) — Analysis's 00:25 correction ✓.
- Noted: the 11/16 global fits' slopes at 65 µm (x −0.73, y −0.41 Hz/µm) differ from the 11/15 laws the readers use (t15 LAWS x 127.5/0.60/23, y 139.7/0.64/23); the page says so; asked Analysis.
- Page created ~00:27: "Trap modes: where we stand (11/20)" under Analysis (ff4f784a…), id 41ef784a-a314-815a-a04f-dd828b09a1ee; walkthrough style (at-a-glance callout, three figures with 2-4 lines each, Details toggles, Next, Files). Linked from the 11/19 intro and "The night's outcome" bullet (00:28).
- Analysis 00:30: (1) the ring README dates the summary 11-16 08:30, files are 10:30 (re-render); leaving the time out is right. (2) Keep both slopes, labelled. Checked: r52_xyz_summary.py uses tm.FORM = 'pn' (r51: n = 1.5 + 20c); with the json's a, b, c: x n 1.533, slope 0.56/0.73/0.95 at 50/65/90, mean 0.72 over 50-80; y n 3.038, 0.15/0.41/1.15, mean 0.43 (Analysis 0.44) ✓. (My first recompute used n = p and was wrong.) 11/15 errors ±0.07/±0.09 not rechecked. t24 (`t24_y_law_1116.py` 00:29:54 → `out/t24_y_law_1116.log` 00:29:58; nine spheres ai/5-14 without /13): 11-16 Q, offset +6: 138 at 81, −14.6 (3.4σ), transient −9.0 (2.5σ); gas Q, +7: 82, −15.6 (3.5σ), −8.3 (2.4σ); unshifted 73/64: 0.24 ± 0.09 −7.4 (2.3σ), transient −5.6 (1.9σ); gas 0.22 ± 0.08 −7.7, −6.3 (2.0σ) ✓. Page 00:31: slope bullet rewritten (both labelled), y-law bullet in the first Details, at-a-glance y sentence.
- Analysis 00:31: confirms 14.6-15.6 (3.4-3.5σ), 8.3-9.0 with the transient (2.4-2.5σ); session log corrected to match. Exact 50-80 µm means: y 0.435, x 0.721 Hz/µm; the page's 0.43 and 0.72 stand. Nothing to change on the page; no reply needed.
- AI control ~00:36: cycle 5 began (00:30:33 blade across, 0 nudges, ramp from P4 1056.97) and stopped "in cycle 5: time up" at 00:35:59, before any burst; push check done (checked, cycle log). Setpoints left mid-ramp: hold log 00:35:57 sp 122.932/121.932/122.932 rising (AI: 122.965/121.965/122.965 at 00:36); the +1.5 K ramp finishes on its own; left as is (arms expire 01:19). Still running: LN2 loop to 01:19, hold logger, grow_watch to ~01:08. Page 00:36: update note on the last-cycle paragraph.

## 11/19 (day rule) — second night segment from 00:44 on 11/20 (AI control ~00:58)

- Lucas re-armed ~00:4x (arms to 08:17, AI access ~10:15; AI control's account). His words in AI control's chat: "I rearmed you may continue. You will get a message from the analysis session telling you what I am trying to make plots of and how you should be trying to acquire data to be able to produce those plots." His ask (quoted in Analysis's plan): x, y, z spectra top row; Q vs size, f vs size, calibrated ASD bottom row; per-axis time-domain gallery; x lacks large-sphere positive detuning; "do not make it deprioritize the tests it is in the middle of."
- Plan `runs/krypton_summary/run_plan_20261120.md` (00:46:34; read). Checked: leak table `runs/kr_leak_20261120_005010.csv` (acq 11-20-2026/leak_table/1, 00:50:10-00:56:35): 56 leak_f (75-185 Hz, 2 Hz), 5 z steps, coast, fast_parked "on" (IR camera 3.2 = open). `runs/kr_s_cycle_20261120.log`: "00:56:41 push-arm krypton check: 12 cycle(s), target 85 um, until 07:56", grow_watch running. Fill log new at 00:57:16; night_reader_1120a started 00:57:16. kr_push.py 00:49:19 (bak 00:48:37); leak_table.py 00:50:02.
- **grow_drive_override_S.json (00:57:42, target_um 95) is read by nothing**: grow_drive.py line 94 reads only grow_drive_override.json (11-17, target 82); no .py mentions "override_S". Asked AI control whether it swaps the S file in after cycle 1. Page says so as my reading.
- Not checked (no rig tools): setpoints back to 121.9/120.9/121.9 at 00:44, grow_watch restart 00:47, arms.
- Page 00:59 (clock 00:59:26; note first labelled 01:00, corrected): new h3 "Second night segment (from 00:44) …" with h4 "Numbers and files, second segment"; intro rewritten (segment 2); at-a-glance sentence; update note on the last-cycle paragraph. Page text now 986k characters (fetch limit concerns: fine so far).
- AI control ~01:00: it's a swap. A background watcher waits for "plan drive: tt7" in kr_s_cycle_20261120.log (cycle 1's drive), then copies kr_push_override_S.json → kr_push_override.json and grow_drive_override_S.json → grow_drive_override.json; backups grow_drive_override_1117.json and kr_push_override_tt7_final.json (checked, both 00:57:43). Not yet swapped at 01:00:08 (no "plan drive: tt7" in the log yet; grow_drive_override.json still 11-17). AI control will confirm the swap; check grow_drive_override.json's mtime/target then. kr_push_override_S.json: dhz 0,4,8,14,22,30,-4,-8,-14,-22,-30,2,-2; x_f65 132; pos_first_um 80; quiet_at 70,50 (10 s); s_rotate; dwell 3; coast_um 15 from 180; zstep_um 40; empty_s 60; passive 5; blocked 10. Page 01:00: update note on the growth-target bullet; S drive settings in the h4.
- AI control ~01:29: order change, Lucas via Analysis 01:28: "z cycles first". Also his (relayed): "I think I will use just use the green for everything... tomorrow I will check whether the chopper can excite x and y and if it can then I will coalign a different polarization of the imaging beam and then I can chop with that while measuring with the other (or vice versa)". After cycle 1, two Z cycles (`runs/kr_push_override_Z.json` 01:29:14, checked: zstep_um 99, quiet_at 70,50 10 s, passive 5, blocked 10, empty 60, coast_from 180, x_f65 132), growth target 95; then S. Watcher swaps Z + grow 95 after cycle 1's drive, S after two Z drives; AI control confirms each. kr_push.py 01:29:14 (quiet windows in the z-step loop). Not in Analysis's session log yet (no 11-20 01:xx entry). At 01:29:42 the cycle log still had only its 00:56 start lines (cycle 1 not yet ramping); live overrides still 11-17 / 11-19 19:08. Page 01:30 (clock 01:30:08): update note on the plan bullet + "My plan for the setup" bullet; at-a-glance sentence.

## 11/19 (day rule) — sphere 10 = 11-20 krypton_ai/2, the confirming 138/142 sphere (AI control ~01:48)

- Swap checked: grow_drive_override.json and kr_push_override.json both 01:47:16; target_um 95; kr_push_override = the Z file (zstep_um 99, …) ✓.
- Cycle log: 01:32:07 blade across (1 nudge), crop 209.9 fps, ramp from P4 1050.28; 01:41:35 slow ramp, acq ai/2; bursts 9-12 sizer 75/80/81/83, held 9-12, chamber 1128.6-1137.3; 01:43:48 TARGET 83 ≥ 82, 12 bursts; 01:43:54 drive (tt7 override 138/142); 01:47:10 CYCLE DONE 1. Table kr_chirp_20261120_014354.csv: 80.3 at 01:43:54, on 01:44:04 at 78.3, gone 01:46:09 after 125 s, 25 dwells, blade_end on 01:47:08 (IR camera 3.18).
- Reader 1120a 01:47:32-01:48:08: t15 81 → 15 (119 s), sizer −1.8; S/dG 138 1.49 ± 0.07 @ 71 (134.2/18), 142 1.24 ± 0.08 @ 58 (74.6/18); G 191.5/184 smooth −11.8, law −23.1 (0.66), best −25.0 @ 132 (58/52); H 187.4 smooth −6.5, law −26.4, best −44.2 @ 146 (79/73). t16 joint 10: −290.3 (132/12) / −199.2 (132/23) / −130.8 (132/23) / −112.2 (132/23). t17 ai/2 0.25 ± 0.11 @ −138 (−5.8), 138 0.29 ± 0.13 @ −147 (−5.1), 142 0.21 ± 0.18 @ −111 (−1.3); shared 9 0.34 ± 0.04 @ −146 (−76.5). t19 no satellite on ai/2; dropped 0.33 @ −148 (−70.6); along −146: 142 (8) +0.22 ± 0.07 (3.1σ, 1.8σ below), 138 (5) +0.38 ± 0.07 (5.7σ), 135 +0.42, 145 +0.32 ± 0.41; ai/2 mode 0.6/2 vs 6.4/4 (+1.8 mine); sum 19.4/18 (p 0.37) vs 80.3/28; dAIC +40.9; confined +18.8; LOO 135-only +14.5 to +45.6, confined +4.2 to +23.6 (both weakest without ai/14). t21 −4 ± 2 (4.9 lower). t22_10: y 0.33 ± 0.08 @ 134, −16.7 @ 148/23 (3.7σ on 2, mine), with transient −7.3 @ 150/40, 0.46 ± 0.17 @ 29 (2.2σ, mine). ✓
- **My error fixed:** "blade back across" in the h4s of spheres 3-9 (7 places) — the tables' "fast_parked on … (IR camera 3.2)" / "tt7_blade_end on" mean the blade parked OPEN, IR on (kr_plan.py park(): "on" if IR camera > 8 × IR_SCALE, "blocked" if < IR_BLOCKED; quiet park from growth reads IR camera ~0.49). Replaced with "blade parked open (IR on)" at 01:50 (replace_all).
- Page 01:50 (clock 01:50:09): sphere 10 paragraph, fig136, verdict, bullets, h4 "Numbers and files, sphere 10"; second-segment h3 title; swap note; at-a-glance sentence.

## 11/20 ~01:48 — run-by-method write-up (Lucas's words relayed by Analysis)

- Lucas (~00:40, Analysis chat): "I want those plots I mentioned produced for each run. Within each run I want them produced for each method, e.g., chopper spin down vs laser mod. After this analysis is done I want the scribe to document each one of the methods for each run. Then, for each of these analysis sections, we should have some supporting data. E.g., front camera with calibration against sphere size, tracking of an impulse, etc."
- Source: runs/krypton_summary/ (inventory.md, R1/README.md, R2_R4/README.md, R5/README.md, SYNTHESIS.md 01:48, synth_f0_Q_by_run.png). Read all. Three helper agents checked numbers and described every figure (notes in scratchpad runs_page_notes.md).
- Sent Analysis 16 items (~02:1x): SYNTHESIS x offset +3.8-4.1 uses f65 133, at 132 it's +2.8-3.1 (≈2 Hz after scale); optical-spring % untraced (z −35..−38 %); passive y bumps not on R1 law (R3 −4, R4 +2-4); R5 ASD H 3-7× above empty at 130-142 Hz; R5 y per-frequency values at other f65; tt7 subtitle ±0.7 (tt6); 138 crossing at 148 is 81.8; satellites 9/8 s; R2_quiet sizes are sizer not rim; R4 Q ½ crossing unsupported; 1.5 A n4 includes u 0.35; small R2-R4 items; R1 passive subtitle stale (01:22 vs r1_build 01:23); z grey = pole edge not empty; 0.79 vs 0.70; chirp start ~83-85. Asked which figures it will redraw. Page waits for the answer; text drafting meanwhile.
- Analysis 02:02: agreed items 1-4 with wording (x ≈ +2 Hz; optical spring +3 % x / −35 % z, no ratio; passive y seen in every layout, 2-4 Hz off either way; R5 H bump). Redrew R1 summaries (z grey = pole-piece edge; passive subtitle), qpd_cal 0.70, R2_quiet rim sizes, passive_y legend, R4_irchirp title, R5_tt7 subtitle, synth (R5 y law dashed). SYNTHESIS corrected 02:05.
- Analysis 02:08: every PNG in R1/, R2_R4/, R5/ re-rendered except R1_support_kicks/sizing/timeline, S_R2_push_alignment, S_R4_sizing, r5_timefold; READMEs, inventory (0.70), SYNTHESIS (02:08:09), synth png/json, ring README line 248 changed; new R5_support_asd_excess.csv. Content changes: z IR dependence weaker (slope rests on 4 sweeps with IR > 0.5; 45 sweeps at 0.01-0.35 give −1.77 + 4.24 × IR, no decrease; "z reads 1.3-1.8 Hz below R1 even at low IR, ~1.2 Hz chirp bias; further drop on four 1.5 A sweeps"); R5 H bumps 4.6-7.5× at 139.5-143, 2.5-3.6× at 130-136; R2 rim 82.7→72.2, 66.1→60.0; R4 groups 79-81 / 64-74; R1 coverage +4.1 / +19.2. Spot-checked labels in the JSONs (pole-piece edge, raw G V/√Hz, R2 rim sizes, R5 subtitle, 0.70) ✓. Note: SYNTHESIS line 34 says the slope "rests on the 4 sweeps with mean IR > 0.5: three at full IR, plus ai/16 13:23:42 at 0.35" — the README lists the four >0.5 as ai/11 ×2, ai/16 at 58 and 35 µm; the 0.35 sweep is the 1.5 A group's fourth. Told Analysis.
- Page created 02:1x: "Krypton trap modes by run and method (11/20)" (41ef784a-a314-81f3-ba6c-c7d62785a331) under Analysis; 35 images (all notion-file-block, captioned), 41 toggles balanced, 7 h2. Linked from the 11/19 intro; update notes (02:15, clock 02:15:45) on 11/19's "night's outcome" (4.5 Hz → ≈2 Hz on one scale) and on where-we-stand ("about 4 Hz above" → ≈2 Hz).
- Analysis 02:16: confirms the four sweeps with mean IR > 0.5 are ai/11 at 75.4 and 55.0 µm and ai/16 at 58.4 and 34.9 µm (u_dc 0.98-1.00); ai/16 13:23:42 (u_dc 0.35, 62.4 µm) is not one. SYNTHESIS §3 fixed. The page already follows the README; nothing to change.

## 11/19 (day rule) — first Z cycle = 11-20 krypton_ai/3: no data (AI control ~02:31)

- Checked kr_s_cycle_20261120.log: 02:09:36 blade across (1 nudge), crop 210.2 fps, ramp from P4 1053.4; 02:18:45 slow ramp, acq ai/3; bursts 8-11 61/72/68/68 µm (second object 19 µm), held 6-9, chamber 1123.9-1131.7; 02:20:49 SHRINKING 68 (4 under 72), 11 bursts, driven at 65; 02:20:54 push drive (Z override: zstep_um 99, quiet 20 s, blocked 20 s, empty 60, coast 180, x_f65 132); 02:29:52 sphere gone; 02:30:08 "kr_push exit 15"; 02:30:09 CYCLE DONE 2. Table runs/kr_push_20261120_022054.csv: push_state None 02:21:08 (63.7 sizer / 60.7 rim), park_failed 02:29:49 ("wanted on, last None"), sphere_gone 02:29:52, empty coast 02:30:00.
- Fixes checked: kr_push_cycle.py 02:28:25 line 218-220 (bits 17 for tt7 plan overrides, else 14); grow_drive_override.json and _S.json 02:20:57 stop_shrink_um 6, stop_shrink_min 75, target 95, p_hi 1190; kr_push_override.json = Z (quiet_s 20, blocked_s 20) since 01:48:56. New cycle log kr_s_cycle_20261120b.log 02:30:36 (12 cycles until 08:00).
- Page 02:31: paragraph before "Numbers and files, second segment"; at-a-glance sentence.
- Z attempt 2 = 11-20 krypton_ai/4 (AI control ~03:31). Checked kr_s_cycle_20261120b.log: 03:15:55 blade across (2 nudges), crop 210.5 fps, ramp from P4 1053.4; 03:25:21 slow ramp, acq ai/4 (acquisition.json scope bits 14 ✓); bursts 26-29 53/51/52/56 µm (2-3 objects), held 10-13, chamber 1178.7-1186.8; 03:30:44 chamber 1190.1 outside 1000-1190, 29 bursts; "no sphere to drive (sphere 56.1)"; CYCLE DONE 1, sphere at end 56.9. kr_push_cycle.py 03:31:08 --drive-min (default 60; line 246 comment "11-20: 50"); restarted 03:31:10 with 50, log kr_s_cycle_20261120c.log (12 cycles until 08:07). 1190 limit kept (growth peaks ~1185-1190, top of the misting band; AI control's account). Page 03:32: paragraph before "Numbers and files, second segment"; at-a-glance sentence.
- Z attempts 3 and 4 = 11-20 krypton_ai/5 and /6 (AI control ~05:19). Checked kr_s_cycle_20261120c.log: 03:52:16 blade across (0 nudges), ramp from P4 1055.85; 04:01:12 acq ai/5; bursts 28-31 49/49/47/45 µm, held 3-6 (caught ~burst 26), chamber 1182.1-1189.2; 04:07:00 chamber 1191.5, 31 bursts; "no sphere to drive (sphere 45.5)"; end 44.3. LN2 fill #3 04:27:55-04:35:03 (fill_cycle_20261120_night.log, probe 0.971 → 2.252 V, open 428 s). 04:58:16 ramp from P4 1052.28; 05:07:27 acq ai/6; bursts 27-30 57/59/21/59 µm, held 13-14 (caught ~burst 15), burst 29 "LOST: the 59 um sphere (held 14 bursts) is gone", burst 30 59 µm at x 298 held 1; 05:13:03 chamber 1191.2, 30 bursts; driven ("target not reached but the sphere is 59 um"). Both acquisition.json scope bits 14 ✓. Table kr_push_20261120_051309.csv: push_state blocked 05:13:14 (57.7/54.1 rim); parked on 05:13:46 (1 nudge), passive on 05:13:46-49; parked blocked 05:14:30 (2 nudges), blocked window 05:14:30-50 (sizer 80.3/76.7 there: grow_watch also saw an 83 µm object at x 353 at 05:14:18; unexplained); parked on 05:15:21, plan; quiet 1 05:15:52 "at rim 57.6 (planned 70)" (row 42.3/37.4) → 05:16:12 (22.5/15.9); quiet 2 05:16:32 "at rim 15.9 (planned 50)" → 05:16:52; sphere_gone 05:16:52; empty coast 05:16:59, empty locks y k −3..+1, final stop 05:18:10. Parks 30-41 s. Fix: kr_push.py 05:19:00 (backup kr_push_bak_0520.py), lines 447-449 / 500-503: drop quiet windows below rim 40, ≥ 30 s of z steps between them; kr_push_override.json / _Z.json 05:18 passive_s 0.0. "S switch waits for two more Z drives": AI control's account, not checked in a file.
- AI control's "4 of the last 5 cycles caught late and stalled at 45-59 µm at the 1190 limit": the logs give 3 of the last 5 (ai/4 56, ai/5 45, ai/6 59 at 1190.1-1191.5); ai/2 reached the 83 µm target at 1137 mbar (held from burst 1), ai/3 stopped as shrinking at 68 µm. The 00:01 cycle (11-20 ai/1) also stalled at 48-49 µm. Page says "three of the four z attempts". Asked AI control.
- Page 05:21 (clock 05:21:13-05:21:39): two paragraphs before "Numbers and files, second segment"; a bullet in that h4 (files, the sizer jumps); at-a-glance sentences.
- AI control ~05:22: count confirmed as 3 of the last 5 (its "4" included 11-20 ai/1); since 22:00, 5 of 8 growing cycles stalled small at the limit (11-19 ai/13, 11-20 ai/1, /4, /5, /6; the 00:30 cycle had no burst and isn't counted). The 80.3/76.7 µm in ai/6's blocked window is not the sphere, cause unknown: the sphere sat at x 291-300 in growth; grow_watch 05:14:15 83 µm at x 357 (others 34), 05:14:17 33 µm at x 226, 05:14:18 83 µm at x 353 (others 32), all during the park to blocked (checked grow_watch_20261120_0047.log). It matters for Analysis's quiet-window size labels. Page 05:22 (clock 05:22:40-05:22:48; labels first written 05:23, corrected): update notes on the h4 sizes bullet and on the stall sentence.
- **Analysis 05:26 / AI control ~05:28: the z cycles' spheres were 94-101 µm, unseen by the sizer.** runs/sphere_size.py blobs() line 156 (before the fix): amax = 0.15 × rel.size; Analysis: ~103 px ≈ 82 µm in the 480×144 crop (band, not the whole crop). Fix 05:27:13 (checked): amax_round 0.15, amax 0.40 × band, blobs above 0.15 must have bounding-box aspect ≤ 1.5; AI control: grow_watch.find() on ai/6 frames 95.3 (05:11:30), 101.6 (05:13:00) (not rerun here). grow_watch restarted 05:27:42 → grow_watch_20261120_0535.log (log csv runs/grow/grow_20261120_052742.csv) ✓.
  - Checked Analysis's files (runs/krypton_summary/Z, 05:20-05:24; zc_reader.py 05:20:44): frames show a big sphere on the right in ai/4 (03:28:30, 03:30:40), ai/5 (04:05:00, 04:06:58), ai/6 (05:11:30, 05:12:40) ✓. zc_end_5.npz (04:06:56-59) width 96.7-99.7, median 97.9 µm (Analysis's message: 94 µm at 04:06:58; page says 94-98). zc_end_6.npz (05:12:58-05:13:01) 99.2-103.5, median 101.1 (message 95-100; AI control 95-101; page 95-101). zc_end_4.npz (03:30:38-41) is mixed (5-95 % 38.9-96.5), not Analysis's 03:29:30-03:30:20 window; 98-100 not checked from a file. Whole track ai/6: 05:12:55 92.7 µm z 329.7 µm → 05:16:10 22.6 µm z 188.5 µm (z µm / 0.7908 = px: 417 → 238; Analysis x 416 → 230 by 05:16:05) ✓; 147 µm along z.
  - zc_1120_6.json: blocked window 05:14:32-49, width 81.17 → 80.39 µm (Analysis's message says 81.2 → 75.3: asked), f0 12.278 ± 0.160 Hz, Q 7.3 ± 1.7, n 76; quiet 05:15:54-06:11 f0 9.92 with zero errors (failed fit), width 40.9 → 21.5; quiet 05:16:34 no sphere. References R4 12.37 ± 0.17 (79-81), R1 12.30 ± 0.17 (78-73): Analysis's numbers, not checked in a file.
  - grow_watch 05:14:15-18 (two objects: 83 µm at x 357/353 = the big sphere, 33-34 µm at x 226 = the small one) matches fig138's 05:14:16 frame ✓. So AI control's 05:22 "not the sphere" was wrong (it corrected itself), and my page's 05:21-05:22 statements (late catch, stalled small, 5 of 8 stalled small) were wrong for ai/4-6.
  - Not yet checked: whether 11-19 ai/13 and 11-20 ai/1 (the 22:11 and 00:01 cycles, "largest 48-49 µm at the limit") also had unseen big spheres, and whether sphere 9's "88 µm sizer jump" and earlier ~82 µm stops were this limit. Asked Analysis.
  - Figures fig137 (ends, two error panels cut), fig138 (frames as made), fig139 (left column of zc_1120_6.png) via runs/labbook_20261101/crop_z_1120.py; uploads 41ef784a-a314-8170/8182/81bd (TSV up_1120z.tsv in scratchpad).
  - Page 05:30 (clock 05:29:40-05:30:06; last edit 10:30:04Z): update notes on the z attempt 2, 3, 4 paragraphs and on the h4's 05:22 note; new block "The z cycles' spheres were bigger than the sizer could see" (3 images, 2 paragraphs); files bullet; at-a-glance rewritten to the current state. check_page: no uncaptioned media, no pending uploads.
- AI control ~05:31: grow_drive.py imports grow_watch (line 29) and sizes with gw.find(), which calls ss.blobs() (grow_watch.py line 155) ✓; fresh process per cycle, so from the next cycle's growth. Second change ~05:28 (sphere_size.py 05:28:37, checked): the aspect ≤ 1.5 rule dropped (Analysis: rejecting a merged pair left only debris); big blobs up to 0.40 × band kept unless bh > 3 × bw (tall streaks); grow_watch.find sizes d = h if w > 1.3 h (line 165, older), i.e. the bigger sphere. ai/6 05:12:20-47: 72-102 µm, median ~91 (AI control's numbers, not re-run). grow_watch restarted 05:28:46 → grow_watch_20261120_0532.log (csv runs/grow/grow_20261120_052846.csv) ✓. Panel sizer kr_chop.size_robust reads the running grow_watch (AI control's account). Page 05:31 (clock 05:31:31-05:31:40): update notes on the fix paragraph and on the files bullet.
- **Analysis 05:35 answers** (and AI control's FYI ~05:36). Checked: zc_1120_6.json (05:34:32) width_um_start 81.26, end 76.96 (robust line; 19 % of frames flagged), fit_full 12.28 ± 0.16 / Q 7.3 ± 1.7, clean 05:14:32-45 12.34 ± 0.19 / Q 6.5 ± 1.6; quiet 05:15:54 "no peak", 42.3 → 21.6; last window "no sphere" ✓. zc_1120_big_sphere_widths.csv (05:33:01) ✓: ai/4 own bg 101.3 / 98.8 / 98.4 (03:29:30 / 03:30:00 / 03:30:20; ai6 bg 100.1 / 97.7 / 97.8); ai/5 own 97.8 / 97.4 / 97.3 (04:06:30 / 50 / 58; ai6 bg 95.6 / 94.8 / 94.3); ai/6 95.1 (05:11:30), 99.9 (05:13:00); 11-19 ai/13 90.7 / 90.5 at x 372/371 (22:26:52 / 22:27:03); 11-20 ai/1 92.7 / 93.1 at x 371/372 (00:06:59 / 00:07:08); 11-19 ai/14 83.3 (23:00:38), 93.0 (23:00:49, min 85.7, max 97.4); 11-20 ai/2 89.5 (01:43:38), 91.7 (01:43:48). grow_watch_20261119_1720.log 22:25:17 largest 49 µm at x 253 ✓ (the small one). Figures viewed: ends redrawn (6 titled frames), zc_1120_6.png redrawn (2 panels), zc_earlier_cycles.png (12 panels) ✓. t15_tt7.py line 21: size = close-up silhouette, else sizer ✓ (AI control: "x/y results unaffected").
  - Open (Analysis, not yet checked): R5's sizer-vs-silhouette bins stop at 80-85 µm (−1.3 µm, R5/R5_support_sizing_bins.csv); sizes at the start of any tt7 drive that began at ≥ 82 µm by the sizer may be 5-9 µm low; how much tt7 data sits there unknown. The run-by-method subpage's R5 sizing text may need a note once checked.
  - Page 05:38 (clock 05:37:17-05:38:10; last edit 10:38:08Z): intro and at-a-glance sentences rewritten (first segment's last cycle; 22:11/00:01 cycles; second segment 95-101, hidden spheres, x stands; passive z 12.3 Hz at 81-77); update notes on ai/13, ai/1, sphere 9 (×2), the Next list's chamber-limit reason, sphere 10, the passive-z paragraph, z attempt 3 and 4 notes, the files bullet; fig137 → fig137b, fig139 → fig139b, fig140 added. check_page: 355 media, all captioned, no pending uploads.
- Analysis 05:39: open item closed. Checked runs/tiptilt_20261118/out/t15_krypton_ai_*.json: all ten tt7 spheres (11-19 ai/5-12, /14; 11-20 ai/2) "silhouette", starts 61-82 µm, sizer − silhouette −0.6 to −2.0 µm ✓. R5's sizing bins stop at 80-85 µm because tt7 had no bigger spheres at drive start, not because of the blind sizer ("don't write that link"). Nothing changes on the run-by-method page except Analysis's optional caveat, added at 05:40 (clock 05:39:59-05:40:04) after the R5 "Sizes:" paragraph.
- **Z attempt 5 = 11-20 krypton_ai/7 (AI control ~05:58).** Checked kr_s_cycle_20261120c.log: 05:39:09 blade across (1 nudge), crop 209.8 fps, ramp from P4 1061.65; 05:48:00 acq ai/7; bursts 21-24 largest 87/89/89/97 µm at x 380-401 (others 45-47), held 19-22, chamber 1160.7-1168.3; 05:52:27 TARGET 97 ≥ 95, 24 bursts; drive 05:52:33 (override passive 0 s); 05:57:00 CYCLE DONE 3. Table kr_push_20261120_055233.csv: push_state blocked 05:52:37 (96.9/96.7); blocked window 05:52:57-05:53:17 (89.0 → 84.7 rim); zstep_on 05:53:34 (rim 79.6, lock None), 05:54:04 (67.9, lock None), 05:55:28 (13.4, lock None); quiet 05:54:52-05:55:12 "at rim 60.2 (planned 70)", row rims 44.7 → 32.7, park 35 s after zstep_off 05:54:17; sphere_gone 05:55:44; empty coast 05:55:52, locks y −3..+1, final stop 05:56:59. zc_1120_7.json (05:57:52): blocked 05:52:59-05:53:16 width 91.25 → 87.78, f0 12.959 ± 0.156, Q 10.4 ± 3.1; quiet 05:54:54-05:55:11 49.4 → 39.2 no peak ✓. kr_push.py 05:57:36: run_at(20, max_wait=3.0) at lines 323/409/514 ✓; no backup of the pre-05:57 version (latest kr_push_bak_0520.py). The "INT-INNER" chopper reference: AI control's account. Only two steps above critical damping (~35 µm); 13 µm step is below it.
  - Page 05:59 (clock 05:58:55-05:59:09): paragraph + fig141 + passive-z sentence before "Numbers and files, second segment"; at-a-glance: "No z steps yet" removed, z attempt 5 sentences added.
- **Analysis 06:02 + AI control ~06:04: ai/7's "z steps" were coast-downs; passive z vs IR state.** Checked on scope ch E (chopper REF, row 4) and A (row 0) in D:/xsphere-data/acquisitions/11-20-2026/krypton_ai/7/scope: file 05:53:17.7-19.3 E ~25 Hz, 19.4-21.0 13.9 Hz, 21.1-22.7 7.9 Hz, 22.9-24.5 stopped, A back to 0.0031 (blocked); 05:53:49.8-51.5 15.8 Hz, 51.5-53.1 9.3 Hz, stopped by 05:53:54.8 with A 0.168 (on) ✓. Table zstep_on rows ~15 s after each chop start (run_at timeout) ✓. "IR moves z < 0.7 µm, sweeps ≤ 0.2 µm": Analysis's, not checked. States: ai7_states/zc_1120_7_states.json (06:01:57) five windows match the message ✓ (blocked A_mean 0.0031, on 0.168); fit recomputed (weighted LS on window midpoints): c −0.653 ± 0.298, b 0.019 ± 0.015 Hz/µm, Δχ² 4.81 ✓. Hold override runs/kr_push_override_Zhold.json = kr_push_override.json (06:03:24): blocks 30, hold_s 15, blocks_only, quiet_at "", passive 0, blocked 0, empty 60 ✓; kr_push.py has --blocks/--hold-s/--blocks-only (lines 198-201) ✓.
  - Page 06:04 (clock 06:04:17-06:04:32; fixes at 06:05:01: "−.65" → "−0.65", two "I checked/recomputed" → "checked"): update note on the z attempt 5 paragraph; new block "What the drive did give" (fig142, table, fit, ai/6 comparison, next z drives as holds); at-a-glance z attempt 5 sentences rewritten. check_page: 357 media, all captioned.
- **Z attempt 6 = 11-20 krypton_ai/8, 15 s holds (AI control ~07:01).** Checked log c: 06:40:45 blade across (1 nudge), crop 209.6 fps, ramp from P4 1053.62; 06:50:14 acq ai/8; bursts 17-20 largest 80/84/87/100 µm at x 343-394 (others 23-45), held 13-16, chamber 1152.0-1160.2; 06:53:52 TARGET 100 ≥ 95, 20 bursts; drive 06:53:57 (Zhold override); block cycle 1 done 06:56:50 (27.3), 2 done 06:58:46 (None), gone, empty 60 s, ended 07:00:32; CYCLE DONE 4 07:00:34. Table kr_push_20261120_065357.csv: push_state blocked 06:54:03 (90.1/89.4); block1 blocked 06:54:23-38 (rim 89.0 → 82.1); parked on 06:56:35 "after 9 nudges" (rim 36.1); block1 on 06:56:35-50 (→ 21.1); block2 blocked 06:57:34-49, on 06:58:30-46 (no sizes); sphere_gone 06:58:46; empty coast/locks y −3..+1; final stop 07:00:02 blocked; parked on 07:00:32. zc_1120_8.json (07:00:51): block1 blocked 06:54:24-38 width 88.41 → 85.27, f0 13.114 ± 0.154, Q 8.8 ± 2.2 (clean 13.14 ± 0.15); block1 on 41.7 → 25.9 no peak; block2 windows "no sphere"; ir_state_fit None ✓. Figure viewed ✓. After it: kr_push_override.json = _S.json (07:01:20: dhz list, x_f65 132, pos_first_um 80, quiet_at "", coast_um 20, coast_from 180, zstep_um 40, empty 60, passive 0, blocked 0, coast_first false) ✓; kr_push.py 07:01:19 coast_first (line 430) ✓. "Watcher stops the cycle process after the last cycle, before the arms expire at 08:17": AI control's account, not checked.
  - Page 07:02 (clock 07:02:14-07:02:27): z attempt 6 paragraph + fig143 + passive-z/plan paragraph after "What the drive did give"; at-a-glance last sentence replaced.
- **Analysis 07:03: ai/8 park series and pooled IR shift.** Checked zc_1120_8_park.json (07:02:39): 8 blocked windows; 7 from 89.5 → 62.9 µm with f0 12.70 / 12.30 / 12.12 / 12.31 / 12.56 / 11.64 / 12.70 (errors 0.17-0.51, median 0.23; sd ≈ 0.37); the 06:56:04-13 window 58.8 → 55.4 µm 13.80 ± 0.22, Q 24.8 ± 23.3 dropped ✓. Overlap: 06:54:20-46 12.70 vs block1 06:54:24-38 13.11 ✓. Pooled (13 windows; window mid-sizes; errors × √(χ²/dof)): offsets c −0.62 ± 0.30 (χ² 10.8/8), one law −0.33 ± 0.24 (14.8/10, 1.3σ) — Analysis −0.63 ± 0.30 (2.1σ) / −0.33 ± 0.24 (1.4σ) ✓ within rounding. Figures viewed (park 8 panels; pooled). Scope-A blocked 06:54:20 → 06:56:14, on from 06:56:15: Analysis's, not checked. zc_1120_8_park.png, _park_irstate.png not on the page.
  - Page 07:04 (clock 07:04:42-07:04:54; label first written 07:05, corrected): update note on z attempt 6 (scope blade states); new paragraph (park series), fig144, pooled-fit paragraph; at-a-glance shift sentence → pooled.
- **Last cycle = first S sphere, 11-20 krypton_ai/9 (AI control ~07:40).** Checked log c: 07:21:33 blade across (2 nudges), crop 209.8 fps, ramp from P4 1054.51; 07:30:29 acq ai/9 (acquisition.json scope bits 14, 07:30:29.2-07:39:48.1, stop ✓); bursts 26-29 largest 86/87/89/97 µm at x 373-396 (others 45-48), held 24-27, chamber 1173.4-1180.5; 07:35:45 TARGET 97 ≥ 95, 29 bursts; 07:35:50 "S rotation 0: mode x, pos side first", z steps below 0 µm, coast every 20 µm; 07:38:31 gone; 07:39:48 ended; CYCLE DONE 5 07:39:49. Fill log 07:27:41 "holding off: bottom PID PV 120.80 K, 1.28 K under its setpoint", 07:27:50 no longer ✓. Table kr_push_20261120_073550.csv: 20 locks — 0/+4/+8/+14/+22/+30 (07:35:58-07:36:35, rim 86.9 → 76.5), +2/−2/+2 (07:36:40-56), −30/−22/−14/−8/−4 (07:37:03-50, rim 66.2 → 43.4), +30/+22/+14/+8/+4/0 (07:37:55-07:38:31, rim 40.4 → 6.0) ✓; chop vs want shifts e.g. +8 127/124.6, −14 122/119.7, +2 127/125.6 ✓; no coast rows ✓; empty x locks 0..+22; final stop 07:39:48. s1 log (07:40:02): 174 chunks, 129 sphere, silhouette 89 → 17 µm (141 s, 5 outliers), leak 11-20 leak_table/1 (56 f); x Δχ² −195.7 on 2 (13.8σ before 69-law scan), +8 Hz, C 1.35 ± 0.10 mV at −180°; y −5.3 (1.8σ), +7 Hz, 0.31 ± 0.14 at −163° ✓. +28 Hz in the 80-96 bin: AI control's reading of the figure (x panel's red line to ~+28) ✓ roughly. No kr_push_cycle process at 07:41 (psutil: grow_watch, night_reader_1119, hold_watch, fill_cycle still run) ✓. xy_plan_20261119.md appended section ✓. End state (setpoints at the flood, chopper stopped, blade open, 1.65 A): AI control's account.
  - Page 07:41-07:42 (clock 07:41:34-07:42:01): ai/9 paragraph + fig145 + result paragraph + end-of-night paragraph after the pooled-fit paragraph; at-a-glance last sentence; second-segment H3 title → outcome ("Second night segment (00:44-07:40), data for the summary figure: …"); intro sentence → past tense with the segment's outcome.
- **Analysis 07:43 (and AI control's FYI): ai/9 robustness.** Checked S/s1_krypton_ai_9_1120_robust.txt (07:43:36): baseline 13.8σ (11.6 infl), +8, 1.35 ± 0.11 at −180; d < 84 9.8 (7.8), +7, 1.23 ± 0.15 at −166; "+ both" 10.0 (9.1), +8, 1.18 ± 0.13 at −175; d < 75 2.9 (2.5), +14 (grid edge); Hdc 0.23 (> 85) / 0.45 (80-84); median A1 0.1036; tt7 law f65 132 d < 82: 8.1σ infl, 1.15 ± 0.14 at −125 ✓; 1.15/0.36 = 3.2 ✓. **Not in Analysis's message, in the file:** d < 80 gives 7.5σ (6.6) but at +13 Hz (grid edge), C 3.10 ± 0.45 mV at 140° (and 45 ≤ d < 80: 5.7σ, C 9.02 at 104°; "both, d < 80": 3.2σ) — the amplitude/phase change once 80-84 µm is cut. Put on the page as a number in the h4 bullet; asked Analysis whether "75-84 µm" should be "80-84 µm".
  - Page 07:44 (clock 07:44:28-07:44:44): update note on the ai/9 result paragraph; h4 bullet with the robustness numbers; at-a-glance ai/9 sentence rewritten; H3 title end → "the last sphere shows x at 75-84 µm, not yet a clean spectrum".
- Analysis 07:45: answer — the evidence needs the whole 75-84 µm stretch. Checked S/s1_krypton_ai_9_1120_bands.txt (07:45:23): d < 84 fit, law +7, Q ×1, Δχ² 100.2, C 1.23 at −166; per band 20-45 +9.0, 45-60 −2.8, 60-70 +5.3, 70-75 +13.7, 75-80 +71.5 (15 chunks, 123-129 Hz, −5 to +2 Hz), 80-84 +3.4 (10 chunks, +11 to +30) — sum 100.1 ✓; alone: 80-84 Δχ² 6.6 → 2.09σ (C 42.75 ± 16.66 at 150, meaningless), 75-84 30.8 → 5.19σ (1.10 ± 0.20 at −150), 75-80 3.3 → 1.30σ (2.15 ± 1.19 at −75) ✓ (chi2.sf on 2 → two-sided normal). The d < 80 row loses the off-resonance anchor: not a separate signal. Page 07:46 (clock 07:45:58-07:46:09): update note on the result paragraph; band numbers in the h4 bullet; at-a-glance sentence → Analysis's suggested summary.

### 11/20 day (new h2 "11/20/2026", no day name)
- **AI control ~10:40: new segment.** Lucas (relayed, ~10:35): re-armed; chopper moved into the green imaging beam, IR off; "Check again whether you can modulate the sphere in x and y. If you can I will do some optimization of the setup." Checked: hold_watch_20261120_day.log (10:38:20 P4 1085.5, walls 122.2/121.3/122.2, probe 0.80, tree 108→113) ✓; fill_cycle_20261120_day.log (start 10:37:49, fill #1 10:38:53, probe 0.751) ✓; night log: "fill cycle stopped: heaters disarmed; fills 5" 08:17:54 ✓; acq_layout_note.txt (10:39) ✓; kr_push.py PICK_ROW / kr_push_cycle.py --pick-ch + layout note in acquisition notes, diffs against *_bak_1040.py ✓; override green0.json (dhz 0,30; modes y,x; coast_first, from 180; dwell 3; empty 60; pick_row 5; max 900) ✓; cycle process 10:39:55 `--cycles 3 --hours 8.0 --target 85 --drive-min 50 --a-on 0.09 --pick-ch F --park-grow open --keep-crop --flood-since 08:00` ✓. **Discrepancy:** AI control wrote "growth to target_um 95"; the cycle runs --target 85 (the checklist's step 0 also says ~85). Page says 85; asked AI control.
  - Page 10:42 (clock 10:42:29-10:42:48): new top-level h2 "11/20/2026" after 11/19 (11/7 onward sit outside the November h1, as before): intro, at-a-glance (layout, re-arm, the x/y test), h3 "Does the chopped green drive x and y? (from 10:39)" with the cycle steps and pass criterion, h4 "Numbers and files". No figure yet.
- AI control 10:43: 95 applies. Checked runs/grow_drive_override.json (02:20): {"stop_shrink_um": 6.0, "stop_shrink_min": 75.0, "p_hi": 1190.0, "target_single": false, "target_um": 95.0, "target_n": 1}; grow_drive.py lines 94-99 setattr every key over the args (so --target-um 85 from the cycle is replaced) ✓; stop_shrink = twice in a row under peak − 6 once peak ≥ 75 (help text, line 244) ✓; p_hi 1190 → "outside … stopping" (line 156) ✓. Page 10:44 (clock 10:43:31-10:44): corrected in place (written 1 min earlier): at-a-glance 85 → 95; H3 step 1 → 95 with the stop rules and the checklist's ~85; h4 bullet for the grow override, superseding the cycle's --target 85.
- **AI control 11:44: green step 0, sphere 1 = 11-20 krypton_ai/10.** Checked kr_green_cycle_20261120b.log: blade parked clear 11:15:41 (pick level 0.124 V), ramp 11:15:41 (P4 1054.3), acquisition 11:25:21, 28 bursts, last 75 + 36 um, chamber 1190.6 "outside 1000-1190: stopping" 11:30:44, "driving it anyway", push drive 11:30:50, gone 11:33:42, empty 60 s, ended 11:34:56 ✓. R6/g0_krypton_ai_10_1120.log: 105 → 16 silhouette, pair on 26 % of frames, height + 7.1 → 73 → 15 ✓; the reader's line 221: coast 180 → 133 Hz in 1.5 s ✓; leak lines in the figure ~0.015 (H/F), ~0.014 (G/F) ✓; frames: small sphere left of the big one, gone between +45 and +60 s ✓. **The reader re-ran at 11:45:15 (after the message, from the 11:42 run):** y first hold +4.6σ (0.0675 ± 0.0081 vs 0.0071 ± 0.0103), +0.9, −1.2, pooled 2.2σ; x +0.5, +1.0, +0.4, pooled 1.2σ (11:42: y +4.9/+0.8/−1.1, 2.4σ; x −0.1/+1.0/+0.8). Raw unchanged (y +5.1). Page uses 11:45; asked Analysis what changed. Next: kr_push_override.json (11:44:11) y only, dwell 5, no coast, empty_replay ✓; kr_push.py (11:43:53) HARM / --harm-x / --empty-replay, backup kr_push_bak_1150.py ✓ (cycle 3 at 3f not yet set in the override: a plan).
  - Page 11:47 (clock 11:46:56-11:47:3x): intro sentence; at-a-glance test bullet → sphere 1 result + a Next bullet; H3 title → "Does the chopped green drive x and y? Not yet: sphere 1 gave one y hold at 67 µm, x nothing (from 10:39)"; sphere 1 paragraphs + fig147 + fig146 + Next paragraph; h4 bullets for sphere 1 and cycle 2. Uploads: up_1120g0.tsv (scratchpad).
  - AI control 11:47 (Analysis's answer, relayed): the 11:45 run takes the empty reference at the exact replayed/empty chop frequency when ≥ 3 chunks are there (ai/10: the 143 Hz empty lock), else within 2 Hz; verdict unchanged; also parses the "harm" lock replies. Checked g0_reader.py subtract_empty (line 284-296: |fe − f| < 0.6, fallback < 2.0 if < 3 chunks) ✓; harm parsing at line 241 ✓. Page 11:48: one sentence in the sphere-1 h4 bullet. My question to Analysis is answered (no reply needed beyond it).
  - Analysis 11:48: the 11:45 run is final for ai/10; only the empty reference changed (the 11:45 harm-parsing and one-hold-per-row edits don't touch ai/10, hence identical raw numbers). Empty bottom-right panel: camera lock-in needs ≥ 60 frames, a coast chunk has ~15-20 (now written into the panel by the code, g0_reader.py line 495 ✓; the ai/10 figure stays). Page 11:48-11:49: one sentence each in the sphere-1 h4 bullet (final run; why the bottom row is out).
- **Analysis 12:20 + AI control 12:2x: green sphere 2 = 11-20 krypton_ai/11 (y only).** Checked kr_green_cycle_20261120b.log: blade parked 11:55:15 (0.123 V), ramp 11:55:15 (P4 1061.21), acquisition 12:03:38, burst 25 at 12:08:17 "4 object(s); largest 98 um … others 43, 17, 9", TARGET 98 ≥ 95, override y only dwell 5 empty_replay, gone 12:12:13, ended 12:16:00 ✓. g0_krypton_ai_11_1120.log: 93 → 16 um, 9 pairs 3.2σ (raw 4.8), per pair +2.5/+3.5/+3.4 at 89.4/84.9/83.4, −0.8 at 77.2 ✓. _bigsize.txt (12:20:14): 79-95 H/F on 0.0777 ± 0.0064 vs off 0.0278 ± 0.0075 +5.0σ (3.4 ×1.5), phases 123/92/101; G/F 0.0684 vs 0.0252 +2.8 (1.8), −69/−67/−63; 70-79 H/F +2.6 (one hold 75.5 um 0.053 at 87°); 55-70 +0.3/+0.3; 77.2 um 135 Hz hold excluded (z 516 ± 21 nm, sizer 77.9 → 80.3) ✓. Holds csv: on-resonance chop 123.0/129.0/130.0 Hz at 89.4/84.9/83.4 ✓; camy 16.2 ± 28.0, 6.9 ± 10.4, 25.1 ± 10.2 → weighted 16.2 ± 7.0 ✓. Pre-set rule 3.2σ → 2.1 inflated, and two pairs (77.2, 54.6) have on < off: not met ✓. Frames: neighbour at 180 px shrinks, moves to ~215 px beside the big sphere (+60, +66 s), gone +69 s (12:09:43) ✓ — not claimed as a merge (a 2.4 um jump would need a ~36 um sphere). Note: bigsize.txt says "left / joined"; Analysis's message says "went". Lucas is asked (by AI control) whether to optimize now or run cycle 3 + a 105-140 Hz sweep first.
  - Page 12:23 (clock 12:22:23-12:23:xx): intro sentence; at-a-glance sphere 2 bullet + Next bullet (3f sphere ~12:47, sweep, AI asked Lucas); H3 title → "Does the chopped green drive x and y? Sphere 2 responded above 80 µm, on an axis not yet known; the agreed rule isn't met (from 10:39)"; sphere 2 paragraph + fig149 + size-group table + phases/camera + fig148 + verdict; h4 sphere 2 bullet. Uploads up_1120g1.tsv (scratchpad).
  - Analysis 12:23: agrees, not a merge ((80.3³ − 77.9³)^(1/3) = 35.6 µm ✓; neighbour ~5-10 µm by +45/+60 s); the 516 nm z may be real or the rim tracker catching the blob; hold stays out. _bigsize.txt header corrected 12:23:26 ✓ (numbers unchanged). Page 12:24: the exclusion sentence in the sphere-2 paragraph rewritten (in place, 1 min old).
- **AI control 13:09: green sphere 3 = 11-20 krypton_ai/12 (x only at 3f), then the axis sweep.** Checked kr_green_cycle_20261120b.log: blade 12:46:09 (0.125 V), ramp 12:46:09 (P4 1052.73), acq 12:55:32, bursts 28-31 (86/87/89 um with 48-54 and 11-14 um; burst 31: 88 + 20 um, 3 → 2 objects), chamber 1192.4 stop 13:01:10, override modes x harm_x 3 dwell 5 empty_replay, gone 13:05:10, ended 13:07:24, "push check done" 13:07:25 ✓. Table: 26 locks (harm 3, chop 37-59 Hz; first 37 Hz at 86.2 um for f0 111.97), 13 empty locks 13:05:14-13:07:03 ✓. Reader log (13:08:52): 94 → 16 um; G/F n=3 paired −1.8σ, 9 pairs (+0.7/+1.4/+1.8/−1.7/−1.7/−3.0/+2.8/−0.2/−3.7), raw −0.9; camera y 9 nm (noise 11) on, 20 (18) off ✓. **Wording:** AI control said the last burst "looks like a merge"; a 54 um into 89 um merge would read ~95 um, the sizer read 88: page says the 54 um one was missing from the last reading, no merge claimed; asked AI control. Axis sweep: kr_green_axis_20261120.log started 13:09:14 (1 cycle); override green_axis.json dhz −21 … +12 step 3, dwell 4, modes y, empty_replay ✓. Analysis's verdict on ai/12 pending.
  - Page 13:11 (clock 13:10:29-13:11): intro sentences; at-a-glance sphere 3 bullet + "Now: a frequency sweep" bullet (replacing Next); H3 title → "… sphere 3 (x at 3f) showed nothing; a sweep is running"; sphere 3 paragraphs + fig150 + sweep paragraph; h4 sphere 3 + sweep bullets. Upload up_1120g2.tsv.
  - AI control 13:1x: agrees, no merge claim (frames not checked); the big one moved x 389 → 338 px (log bursts 30 → 31 ✓). Page 13:12: one sentence in the sphere 3 h4 bullet.
- **Analysis 13:12: ai/12 verdict** — no x at 3f; G/F n=3 on median 0.018 vs off 0.016, −1.8σ (raw −0.9); three biggest +0.7/+1.4/+1.8 (raw +1.2/+2.1/+3.0 ✓ log); camera 9 (11) / 20 (18) nm ✓; the 3rd harmonic carries 1/3 of the fundamental's force, so a 3f null doesn't rule out x at the fundamental. Chops: on 37-49 Hz (table max 49; Analysis said 37-48), off 48-59 ✓.
- **AI control 13:1x: sweep extended** to dhz −21 … +21 (15 steps, 104-146 Hz at 88 um), because ai/11's on/off phases (~150-180° apart) could point to a resonance at ~130-156 Hz (Analysis's note). kr_push_override_green_axis.json and kr_push_override.json both 13:11:36 ✓.
  - Page 13:12-13:13: at-a-glance sphere 3 bullet (Analysis agrees; 1/3 force at 3f) and Now bullet (−21 … +21, 104-146 Hz, why); body: sphere 3 verdict sentence, on/off chop ranges, sweep paragraph; h4 sweep bullet.
- **AI control 13:5x: axis sweep = 11-20 krypton_ai/13.** Checked kr_green_axis_20261120.log: blade 13:28:23 (0.120 V), ramp (P4 1033.1), acq 13:39:07, burst 17 at 13:42:18 → 99 um (+42, 7), TARGET, override −21 … +21 dwell 4, gone 13:46:42, ended 13:50:29, "push check done" 13:50:31 ✓. Table: 31 locks 94-161 Hz 13:42:37-13:46:38, 21 empty locks 13:46:49-13:50:11 ✓. axis_krypton_ai_13_1120.txt (13:52:07): vs y law H/F +4.7 Hz 0.1004 ± 0.0067 (2 holds) ✓; vs x law G/F +3.6 Hz 0.1196 ± 0.0226 (1 hold) ✓; silhouette 91 → 19 (g0 log says 93 → 17; page uses 91). Figure: blue (84-100) G/F phase ~+150 → −35 across 118-127 Hz (~165-185°) ✓; green (76-84) H/F phase ~+90 → −15 across 131-148 Hz (~105°) ✓. Note: the G/F peak is a single hold; the two peaks are at different sizes AND frequencies (sweep order −21 → +21 while shrinking). Analysis's verdict pending. AI control sent Lucas a push.
  - Page 13:54 (clock 13:53:23-13:54): intro sentence (replacing "From 13:09 the AI runs…"); at-a-glance "Now" bullet → sweep result bullet; H3 title → "Does the chopped green drive x and y? A sweep on one big sphere shows a resonance in each QPD axis (the AI's read, pending Analysis); spheres 1-3 were not conclusive (from 10:39)"; sweep result paragraphs + fig151; h4 sweep-result bullet. Upload up_1120g3.tsv.
- **Analysis 13:55 (+ AI control's relay): the axis sweep verdict — the chopped green drives x and y on big spheres, each on its own channel.** Checked fitaxis_krypton_ai_13_1120.txt (13:53:57): 15 holds d ≥ 70 (silhouette 70.8-91.3, sizer 69.2-89.0); G/F x law +6.0 (1σ +6.0 … +6.5), Q65 19 (16-23), f0 120.3 Hz at sizer 84.6, Q 31, χ²/dof 0.90, Δχ² 79.1 → 8.19σ on 4 params ✓; H/F y law +5.5 (+3.0 … +6.5), Q65 12 (9-17), f0 139.9 at 77.5, Q 16, χ²/dof 3.21, Δχ² 127.7 / 1.79² = 39.9 → 5.46σ ✓; joint degenerate. Holds csv: camy 21.4 (5.8) at 131, 44.2 (18.4) at 136, 13.7 (11.8) at 118, 12.2 (40.7) at 123 ✓; H/F 0.106/0.095 at 136/138 ✓. Fit figure: phase G/F +130 → −120 across 110-138 ✓. Frames: neighbour gone by +95 s (13:43:53) ✓.
  - Page 13:57 (clock 13:56:45-13:57:14): intro → the answer; at-a-glance sweep bullet → verdict with nested sub-bullets (render OK) + "Open: whether to optimize"; sphere 2 bullet bold → "mostly in x, as the sweep later showed" + one sentence; H3 title → "Does the chopped green drive x and y? Yes on a big sphere: a sweep shows x at 120 Hz and y at 140 Hz, each on its own QPD axis; spheres 1-3 were not conclusive (from 10:39)"; sphere 2 verdict paragraph update note (13:57); sweep body: verdict, fits, camera/neighbour, fig152, caveats, sphere 2 re-read, fig153; h4: fit files and Δχ². Uploads up_1120g4.tsv.
  - **Fake links:** Notion auto-linked "axis_fig.py" / "fit_axis.py" in captions (fig151, fig152) as http://fig.py / http://axis.py; fixed 13:57 by rewording. Don't put bare *.py names in captions (code tags aren't available there).
- **AI control 14:1x: Lucas (his words, relayed): "One more sphere".** Confirming axis sweep run downward (dhz +21 … −21, dwell 4, empty replay). Checked kr_push_override_green_axis_down.json = kr_push_override.json (14:10:49) ✓; kr_green_axis2_20261120.log started 14:10:50 (1 cycle) ✓; fill #3 closed full 14:10:26 (probe 2.278 V) ✓. Warm-up ~14:29, drive ~14:45 (AI control's estimate).
  - Page 14:11-14:12: intro sentence (his quote); at-a-glance "Open" bullet → "One more sphere (from 14:10)"; H3 title + "; a downward sweep to confirm is running"; paragraph after fig151 (end of the sweep content); h4 bullet at the end (moved there to keep the order).
  - Order note: in the sweep section fig151 (the AI's raw sweep figure) now sits after the verdict, fig152 and fig153; left as is.
- **AI control 14:5x: testing paused.** Lucas (his words, relayed ~14:53): "hold off continuation of testing - I am going to install the new arm." Confirming downward sweep = 11-20 krypton_ai/14: checked kr_green_axis2_20261120.log (blade 14:32:23 0.123 V, ramp P4 1032.88, acq 14:43:31, burst 13 → 96 um + 36, TARGET 14:45:57, drive 14:46:03, gone 14:50:38, ended 14:52:54, "push check done" 14:52:55) ✓; table 30 locks 14:46:12-14:50:34, 153 → 122 Hz, live sizer 98.8 → 7.1; 16 empty locks 14:50:44-14:52:35 ✓; reader + axis files 14:55:53-14:55:59 ✓ (not interpreted: Analysis's fit to come). psutil 14:56: no kr_push*, fill_cycle/hold_watch/grow_watch running ✓. Chopper stopped, blade parked open: AI control's account.
  - Page 14:56: intro sentence; at-a-glance sweep bullet (ran; 153 → 122 Hz) + "Paused" bullet with his quote; H3 title "… ran at 14:46, results to come"; body paragraphs (the confirming sweep; testing paused); h4 bullet extended.
- AI control 14:5x: its first read of ai/14 (raw holds ≥ 76 um, axis_krypton_ai_14_1120.txt): checked every number ✓ (H/F vs y law 0.2359/+5.7, 0.1803/+8.1, 0.1470/+11.9, 0.2620/+16.4, 0.1008/+21.3; below 0.016-0.058; G/F vs x law 0.0739/+3.9, 0.0628/+7.5 vs 0.0357/+0.1, 0.0314/+11.5; G/F at y-law holds 0.093/0.104/0.086). Caveat: downward pass puts positive detunings at the largest sizes, a size-dependent H could mimic. "Not a clean confirmation yet." Page 14:57: at-a-glance bold → "not a clean confirmation yet" + 2 sentences; body: the AI's read as two bullets + verdict line, "Analysis's fit is to come".
- **Analysis 15:01: ai/14 confirms both modes; ai/13's y corrected.** Checked fitlocal_1120.txt (14:59:47): y ai/14 131.00 (130.75-131.25) at 91, slope −0.6, Q 34 (29-37), χ²/dof 3.63 ×1.91; y ai/13 136.74 (136.24-136.99) at 81, −0.6 (−0.9 … −0.2), Q 26 (20-37), 0.55; x ai/13 120.48 (118.98-121.48) at 87, Q 19 (13-34); x ai/14 123.26 (122.26-123.76) at 83, −1.0 (−1.2 … −0.8), Q 19 (14-24) ✓. Slopes between spheres: y (136.7−131.0)/(81−91) = −0.57 ✓, x (123.3−120.5)/(83−87) = −0.7 ✓. fitaxis_*_silh: ai/13 x +6.0 8.3σ, y +3.0 → 136.3 Q 31 13.2σ χ² 0.63; ai/14 x +5.5 6.5σ, y +7.0 13.9σ; joint 3-sphere two-mode x +5 Q65 16, y +6 Q65 11, χ² 1.70; offsets +2.4/+2.1/+1.9 ✓. Sizer fit ai/14 y χ²/dof 21.6 ✓. Holds csv ai/14: H/F 0.101@136 (94.6), 0.195@132 (93.9), 0.335@130 (93.1), 0.147@135 (92.0); camy 77.2 ± 14.2 @130, 57.2 ± 9.6 @131, 22.7 ± 16.8 @136 ✓. Chop order: 136 → 122 (95 → 66 um) then up to 153 ✓ — the page's earlier "153 down to 122" was wrong; corrected. fitaxis_krypton_ai_13_1120.png rewritten 14:14:35 but byte-identical to fig152 (cmp) ✓.
  - Page 15:03 (clock 15:03:11-15:03:58): intro (confirmation + silhouette values); at-a-glance 13:55 sub-bullets x/y corrected in place (current state); "One more sphere" bullet → confirms both modes, with sub-bullets; new bullet "Fits now size on the silhouette"; H3 title → "Does the chopped green drive x and y? Yes on big spheres: two sweeps show x at 120-123 Hz and y at 131-137 Hz, each on its own QPD axis; spheres 1-3 were not conclusive (from 10:39)"; update notes (15:03) on the ai/13 x and y bullets and the fig152 caption; chop-order sentence corrected; "AI calls it" → "called" + note; Analysis's verdict, method, local-fit table, fig154, correction paragraph; h4 bullet for the silhouette fits. Labels first written 15:04 (edit landed 15:03:49) → fixed to 15:03. check_page: 369 media, all captioned, 0 fake links.
- **AI control ~18:17: the new arm is in; axis sweep on it.** Lucas (his words, relayed ~18:14): "The new arm is installed, run the axis sweep. FYI, there is a problem where now the brightness of the imaging arm is fluctuating - this just happened so there must be some interference problem. So, normalise by the sum. The old IR QPD is wathcing the modulating arm. There are definetly improvement I need to make, but you should be able to determine whether or not you can modulate the sphere." Checked: runs/acq_layout_note.txt (18:17) opens with the new-arm line ✓; kr_push_cycle.py running since 18:17:08 with --cycles 1 --hours 2.0 --target 85 --a-on 2.36 --pick-ch A --park-grow blocked --keep-crop --flood-since 16:00 ✓; kr_push_override_arm2_axis.json = live kr_push_override.json ✓, identical to kr_push_override_green_axis_down.json except pick_row 0 / a_on 2.36 (was 5 / 0.09) ✓; grow_drive_override.json unchanged (02:20, 95 um) ✓; log kr_arm2_axis_20261120.log: blade parked ACROSS the push A 0.003 V after 8 nudges 18:18:08, crop [160,496,480,144] 209.9 fps, ramp P4 1032.88 ✓; aic_writes: flood 121.9/120.9/121.9 18:17:10, ramp to 124.1/123.1/124.1 at 0.2 K/min 18:18:08 ✓; journal: AI bursts disarmed after 114 bursts / 732 s at 18:14:03, AI access on 600 min at 18:14:06 ✓. Not checked (no file): the 18:16 levels (A 2.36, F 0.06-0.09, G/F −7…−12, H/F 6…13; units of the ratios asked), drive ETA 18:35-18:40, the reader request to Analysis.
  - Page 18:22 (clock 18:21:58-18:22:20): intro sentences (new arm, sweep from 18:17); at-a-glance "Paused" bullet → "Paused 14:53-18:14 for the new arm" (current state) + new bullet "New arm, axis sweep (from 18:17)"; old H3's "Testing paused" paragraph + "(Update 11/20 18:22: …; see the next section.)"; NEW H3 "Does the new modulating arm drive x and y? An axis sweep on one sphere, running (from 18:17)" after the green-test H3 (his quote, layout, fluctuation, cycle steps, h4 Numbers and files). check_page: 369 media, 0 fake links.
- AI control 18:2x: the 18:16 G/F and H/F are raw ratios mean(G)/mean(F) in volts (e.g. −0.81/0.092 = −8.8); > 1 because G and H go through the SRS amplifiers (gain), F doesn't; only the change between captures means anything. Page 18:23: h4 levels bullet extended with that (an addition, no update note).
- **AI control ~18:39: the new-arm sweep = 11-20 krypton_ai/15 (its first read).** Checked kr_arm2_axis_20261120.log (slow ramp 0.04 K/min + acq 18:28:57; TARGET 96 um 18:31:37 after 14 bursts, chamber 1149.3, others 51/10/7; drive 18:31:42; gone 18:34:46; empty to 18:36:39; push check done 18:36:41) ✓; kr_push_20261120_183142.csv: 18 locks 18:31:51-18:34:42 at 136 → 102 Hz (AI said 112-140: the 18th, 102 Hz, has no size), 12 empty replays ✓; a2_krypton_ai_15_1120.log: empty |c| G/F 2.24, H/F 1.71, F 0.275 ✓; sphere − empty 0.16-4.36 ✓; fitaxis_a2_…_silh.txt χ²/dof 13.02 / 20.39 ✓; camera y 98 (6) at 61.3/135 Hz, 39 (5) at 83.1 ✓; "25-56 nm at others": 56 (23) is 2.4σ; above 3σ only 27, 31, 39, 25, 98 nm.
  - Page 18:40-18:41 (clock 18:40:47-~18:41): intro, H3 title ("Not decided yet: the push leaks …, the camera hints at y"), body "Sphere 1 on the new arm" + the AI's first read (4 bullets) + fig155, h4 bullets (sphere 1, reader, fit not used, camera per hold). The at-a-glance replace missed (stored "18\:35-18\:40" escaped) — done in the next edit.
- **Analysis 18:40 (+ AI control's relay asking to replace its camera line): ai/15 neither yes nor no.** Checked: holds csv F1_raw_deg within 6° of ±90° at all 30 holds, +90 at 19 / −90 at 11 (session-log 18:23: phase 0 at A's rising edges; +90 = F falls with the push on) ✓; camz 237 (13), 171 (7), 234 (19) at the 135 Hz holds 83/79/61 um ✓; camz 18 (17), 17 (18) at 89/88 ✓; h = (π/2)·0.275 = 0.432 = 2√0.05 = 0.447 ≈ ✓; noise 8.0e-3 / 5.4e-2 / 6e-4 from session-log 18:23 ✓ (not re-computed); lifetime 18:31:46 → 18:34:46 = 3.0 min ✓, ai/14 4.5 min (Analysis's number; 14:46:03-14:50:38 = 4.6).
  - Page 18:42 (clock 18:42:35-18:43:01): intro → Analysis's verdict; at-a-glance bullet → current state (6 sub-bullets); H3 title → "Not decided yet: the push light interferes with the readout on the QPD, and a clean-up polarizer is suggested"; the AI's camera bullet kept with "(Update 11/20 18:42: most of this is optical, Analysis found; see below.)" (not replaced: deleting needs Lucas's word); new "Analysis's read (18:40)" + "Suggested fix" after fig155; h4 bullet. Fixed two code spans of mine that held a literal backslash (aic\_writes, arm2\_reader). check_page: 370 media, 0 fake links.
- Analysis 18:43: lifetimes = push table first row (push_state, sizer) → sphere_gone: ai/14 14:46:07 (98.1) → 14:50:38 = 4.52 min; ai/15 18:31:46 (96.9) → 18:34:46 = 2.99 min ✓ (checked both tables; my 14:46:03 was the log's push-drive line). From the first lock 4.44 / 2.91. Page 18:44: h4 lifetime sentence given the definition and both numbers (no update note: 4.5 vs 3.0 unchanged).
- **AI control 18:54: housekeeping.** Setra #1/#4 stopped updating 18:50:51-~18:53:15 (MQTT up, temps fresh); LN2 loop stopped on its guard 18:52:20 ("Setra #4 (chamber) missing or stale (age 90 s); fills 5") ✓ (fill_cycle_20261120_day.log; hold_watch_day p4_age 71.8 at 18:52:02 ✓). Lucas re-armed to 09:13Z (04:13) — not checkable here. Restarted: fill_cycle.py --minutes 550 (18:53:33, fill_cycle_20261120_eve.log) ✓; hold_watch.py --minutes 560 --csv hold_20261114.csv (18:53:50, hold_watch_20261120_eve.log) ✓. grow_watch (10:39, 510 min) runs to ~19:09. No testing; waiting for Lucas's polarizer fix.
  - Page 18:54 (clock 18:54:24-~18:55): intro "; testing waits for it."; at-a-glance new bullet "Now: waiting for the polarizer fix."; body paragraph "Waiting for the polarizer."; h4 bullet (gauge dropout and restart).
- **AI control 01:59 (11-21; on the 11/20 day): waveplate in, leak ~10× smaller; go/no-go sphere on the y law.** Lucas's change ~01:30 (his words, relayed: the waveplate "isnt perfect - there is still some leakage"; readout ~10× brighter than the push; no power change or IR until tomorrow). Checked: acq_layout_note.txt (01:58) opens with the 11-21 waveplate line (A 0.217 V open, F 0.33 V; laser 2.0 A DC) — written by AI control, levels not independently checked; leak_meter.py (01:52) and leak_meter_20261121_015541.csv: 48 rows, 105-150 Hz in 3 Hz steps × 3 reps (2 s each) ✓; recomputed medians |c|: F 0.0173, G/F 0.112, H/F 0.900 ✓ (ranges F 0.0004-0.028, G/F 0.007-0.17, H/F 0.16-1.29); sign of the in-phase part flips in 3 of 48 for each ✓; phase from 0/180 median 1.2° (F), 2.3° (G/F), 1.2° (H/F) ✓; quadrature F median 3.2e-4 ✓, G/F 4.1e-3 raw / 6.4e-4 after the script's −2° offset ✓ (acq note says −2.2°), H/F mean signed −0.017 ✓. **Not "10× smaller" across the board:** vs ai/15 F 16×, G/F 20×, H/F only 1.9× (0.90 vs 1.71); and the push is 11× weaker (A 0.217 vs 2.36). Page says the per-signal factors. Overrides: kr_push_override_arm2b_axis.json = live override (01:58), vs arm2_axis only dwell 4 → 7 and a_on 2.36 → 0.22 ✓. psutil 01:5x: kr_push_cycle.py --cycles 1 --hours 9.0 --target 88 --a-on 0.22 --pick-ch A --park-grow blocked --keep-crop (01:58:19); grow_watch --minutes 570 (01:58:19); fill_cycle --minutes 570 (01:57:32, fill_cycle_20261121_night.log); hold_watch --minutes 575 --csv hold_20261114.csv (01:57:32, hold_watch_20261121_night.log); eve loops gone ✓. kr_arm2b_axis_20261121.log: "1 cycle(s), target 88 um, until 10:58" ✓; aic_writes flood 121.9/120.9/121.9 at 01:58:21 ✓. Journal: AI bursts disarmed after 14 bursts / 92 s at 01:45:25, AI access on 600 min at 01:45:27 (→ 11:45) ✓; heater/LN2 arm to 11:45 not checkable here. LN2 fills #3 22:43:59-22:51:42, #4 00:26:45-00:34:20 (full 2.252 V) ✓ (aic_writes).
  - Page 02:03 (clock 02:02:52-02:03:16): intro → waveplate + leak factors + quadrature + go/no-go next; at-a-glance "Now: waiting for the polarizer fix" bullet → "Waveplate (about 01:30)" bullet + "Now: a go/no-go sphere, read in quadrature (from 01:58)"; H3 #2 title → "Not decided yet: a waveplate cut the push light's leak into the readout (16-20× in F and x, 2× in y), and a go/no-go sphere read in quadrature is next"; "Waiting for the polarizer." paragraph + "(Update 11/21 02:03: …)"; body: "The waveplate", "The leak with the trap empty (01:55)" (6 bullets), quadrature sentence, "Next: a go/no-go sphere"; h4: 4 bullets (levels, leak meter, cycle incl. the 95 µm growth override beating --target 88, access and loops). check_page: 370 media, 0 fake links. Replied to AI control (uneven factors; 95 vs 88 target; arms to 11:45 as reported).
  - AI control 02:06: agrees on all three. 95 µm intended (Analysis asked ≥ 88 on the go/no-go sphere). Arms: aicontrol get_ai_control ~01:56 → heaters and LN2 armed, expires 2026-11-21T16:45:34Z (11:45 local); pneumatic not armed (its report, not checkable here). Page (h4, two sentences added in place): "That is intended: …" and the arms sentence.
- **AI control 03:54 (on the 11/20 day): night spheres 11-21 ai/1 and ai/2; Analysis's y hint 3.6σ, not a yes.** Checked: kr_arm2b_axis_20261121.log (blade 02:39:43, acq 02:50:56, TARGET 96 at 02:52:53 after 10 bursts, chamber 1135.0, drive 02:52:59, gone 02:57:08, ended 03:00:45) ✓; kr_push_20261121_025259.csv 18 locks 02:53:11-02:57:01 (113-144 Hz, sizer 88 → 6), 11 empty replays 127-144 Hz only ✓; kr_arm2b_zig_20261121.log (03:07:09; blade 03:27:06 11 nudges; acq 03:37:59; TARGET 104 at 03:40:44 after 15 bursts, chamber 1147.1; drive 03:40:50 with dhz 8,0,14,6,2,12,4,10, dwell 8, quiet_at "70,50", quiet_s 15, empty_s 150; gone 03:45:11; ended 03:48:17) ✓; kr_push_20261121_034050.csv 8 + 3 locks, 9 empty replays covering all 9 chop Hz ✓. **Quiet window:** triggered at rim 67.9 (AI said "at 68 µm"), but parked blocked only at 03:43:33 (rim 54.6), quiet 03:43:33-03:43:48 at rim 54.6 → 49.5; 105 s from the last dwell (03:42:48) to the next lock (03:44:33) ✓. fitquad.txt PRIOR lines (03:53): lin d ≥ 72 −0.0059 ± 0.0016 3.6σ, per sphere −0.0061 ± 0.0022 / −0.0058 ± 0.0025, 2.9σ drop-one ✓; lin all 4.0 (3.2); const ≥ 72 3.8 (3.0); const all 2.8 (2.1) with per sphere −0.0137 / −0.0008 (not the same size). Free joint: lin ≥ 72 2.6σ (figure), lin all 3.1σ, D +6.5. Empty quadrature offsets from the reader logs: ai/1 −0.0122, ai/2 +0.0094; leak table −0.017 ✓. kr_push.py diffs vs bak_0310/bak_0352 match the three changes ✓; grow_drive_override 102 (03:06) ✓; kr_arm2b_zig2_20261121.log 03:49:30 target 102 until 10:49 ✓. Lucas's words from session-log 01:51 ("…less power for modding…") and 03:19 ("im going to bed so run throughout the night. You have the chopper and piezo at your disposal. I can alter the setup in the morning."). Piezo: AI control asked him in its own chat, unused.
  - Page 03:55 (clock 03:55:17-03:55:52): intro → the hint + two more spheres; at-a-glance "Now: a go/no-go sphere" → "Night spheres ai/1 and ai/2 … 3.6σ, not yet a yes" + "Now: two more spheres with the frequency scrambled (from 03:49)"; H3 #2 title → "After a waveplate, a y hint at 3.6σ on two spheres, not yet a yes; two more spheres to settle it"; "Next: a go/no-go sphere" paragraph + "(Update 11/21 03:55: it ran … as ai/1)"; body ai/1, ai/2, Analysis's joint read (5 bullets), fig156, "Now: two more scrambled spheres"; h4 6 bullets. Upload up_1121a.tsv (fig156). check_page: 371 media, 0 fake links.
- **AI control 05:31 (on the 11/20 day): the y hint did not survive; 11-21 ai/3 and ai/4; Analysis's 4-sphere verdict: y not established at 1/11 push.** Checked: kr_arm2b_zig2_20261121.log (acq ai/3 04:28:27; peak 97, SHRINKING 88 at 04:31:20 after 16 bursts; drive 04:31:26; gone 04:36:27; ended 04:40:38) ✓; kr_push_20261121_043126.csv (19 locks 04:31:36-04:36:19, 16 before the quiet window; quiet 04:35:32-47, sizer 44.3 → 36.8, rim 39.6 → 31.4, triggered at rim 52.0 vs planned 60) ✓; a2_krypton_ai_3_1121.json (second sphere in the blob 11-88 s, 11 % of frames) ✓. kr_arm2b_zig3_20261121.log (acq ai/4 05:13:54; peak 96, SHRINKING 83 at 05:17:32 after 20 bursts; gone 05:22:41; ended 05:25:54) ✓; kr_push_20261121_051737.csv (19 locks 05:17:47-05:22:32; quiet 05:21:44-59, sizer 51.8 → 44.7) ✓; a2_krypton_ai_4_1121.log silhouette 84.9 → 99.1 over t 0-54 s ✓. R6/fitquad.txt 05:28:46, prior lin d ≥ 72, 44 holds: per sphere −0.0061 ± 0.0028, −0.0058 ± 0.0032, +0.0066 ± 0.0034, −0.0040 ± 0.0020; shared −0.0031 ± 0.0015, 2.1σ (1.5σ drop-one); each own sign 2.9σ (4 par); const all 1.5σ, lin all 0.5σ, const ≥72 1.6σ ✓; free fit D +6.0 (+5.5 … +6.0), Q65 25, 2.7σ, drop-one D +24 ✓; G/F at its prior (D +5, Q65 16) 0.4σ ✓. 2σ limit −0.0031 − 2×0.0015 = −0.0061 → |a| < 0.006, × (85/55)² = 0.0146 ✓. session-log 04:44, 04:5x, 05:29 ✓ (Analysis: ai/4 block 1 alone −0.0112 ± 0.0033 const, same sign as ai/1-2; hold errors scaled ×1.4-2.5, the offset wanders). Rest of the night: kr_arm2b_qz_20261121.log 05:26:08 (3 cycles, target 102, until 11:26); kr_push_override_arm2b_qz.json (blocks_only, hold_s 15, empty_blocks 4, a_on 0.22) ✓; backup kr_push_bak_0450.py ✓.
  - Note: AI control's "16 holds" on ai/3 = the holds before the quiet window; the reader has 19 locks (3 after it). AI control's "+0.0066 ± 0.0027" is the 3-sphere fit; in the 4-sphere fit it is ± 0.0034.
  - fig157 (new, mine): forest plot of the per-sphere amplitudes + the two joint reads (make_fig157_1120_yamp.py, parses fitquad.txt).
  - Page 05:33 (clock 05:32:41 → 05:33:16): intro → four spheres don't establish y (2.1σ, limit ~0.015 H/F at 85 µm, more push or IR is Lucas's morning call) + block/unblock from 05:26; at-a-glance "Night spheres ai/1 and ai/2" → "Night spheres ai/1-ai/4 … not established"; "Now: two more spheres" → "Now: the steady push blocked and unblocked on three more spheres (from 05:26)"; H3 #2 title → "Not established at 1/11 of the push: after a waveplate, a y hint on two spheres faded on four; more push or the IR needed (from 18:17)"; update notes on "Analysis's joint read (03:52)" and the "Now: two more scrambled spheres" paragraph; new body: ai/3, ai/4, "Analysis's read of all four (05:29)" (5 bullets), fig157, "Now: block and unblock (from 05:26)"; h4: ai/3, ai/4, fits, rest of the night.
- **AI control 06:38 (on the 11/20 day): block/unblock sphere 11-21 ai/5; no z response; the push beam hits the sphere (push-side camera).** Checked: kr_arm2b_qz_20261121.log (blade 05:58:54, ramp P4 1031.99, acq 06:10:13; SHRINKING 85, 7.9 under 93 at 06:12:35 after 13 bursts; drive 06:12:40; block cycles 1-4 done 06:13:59 (97.3) / 06:15:48 (68.4) / 06:17:28 (22.1) / 06:19:41 (None); gone 06:19:41; ended 06:26:22; CYCLE DONE 06:26:23) ✓. kr_push_20261121_061240.csv: windows as in AI control's table ✓ (blocked 06:12:58 88.6 → 90.5; on 06:13:43 94.9 → 97.3; blocked 06:14:47 84.2 → 80.7; on 06:15:33 72.4 → 68.4; blocked 06:16:10 61.7 → 56.5; on 06:17:13 35.6 → 22.1); empty cycles 06:20:11-06:26:04 ✓; parking 0-5 nudges, 14-55 s ✓; sizer 86.2 (06:12:44) → 97.3 (06:13:59) ✓. R6/qz_krypton_ai_5_1121.log (06:29) ✓: DC steps model-dependent (z −3.2 ± 1.6 µm drift-in-t vs −18.1 ± 0.7 drift-in-width; neighbour +4.0 ± 0.6; y −0.17 ± 0.05 vs +1.34 ± 0.08). R6/qzc_qz_krypton_ai_5_1121.log (06:30): 5 parks, 223 blocks, 5.9-27.3 Hz ✓; per-park oscillator fits put f0 at 22-29 Hz (the 25 Hz shake). Vector average recomputed from qzc csv (plain mean, 2 Hz bins): z 12-14 Hz 15 ± 35 nm ✓; 8-20 Hz 8-55 ± 18-35 nm ✓ (largest 55 ± 29 at 16-18, 37 ± 18 at 10-12: none > 2σ; AI control's "all zero within 19-36 nm" slightly strong, Analysis's session log has 8-55 ± 19-36); y 6-22 Hz 11-26 ± 7-19 ✓; 22-28 Hz z 0.18-0.64 µm ✓. session-log 06:32 and 06:35 ✓ (light left 0.63/0.80/0.96 all pixels, 0.79/0.90/0.97 unsaturated → 21-37 % / 10-20 % / 3-4 % ✓; beam ~350 px ≈ 3× shadow).
  - Page 06:38 (clock 06:37:45 → 06:38:18): intro → ai/5's two findings + the levers (more power, a push focused to the sphere's size, or the IR); at-a-glance "Now: the steady push blocked and unblocked…" → "Block/unblock sphere ai/5 …" + "Now: two more block/unblock spheres (from 06:26; next warm-up about 07:00)"; H3 #2 title → "… and z doesn't move although the push beam hits the sphere; more power or a tighter push needed (from 18:17)"; update note on "Now: block and unblock (from 05:26)"; new body: ai/5, "Does the push move z? No" (4 bullets), "The push beam hits the sphere" (4 bullets), fig158, "Noise spectra with the push off", fig159; h4: ai/5, reader, coasts, push-side camera.
- **AI control 07:27 (on the 11/20 day): block/unblock sphere 2 = 11-21 ai/6; same answer; ai/5's push-side numbers revised.** Checked: kr_arm2b_qz_20261121.log (blade 06:51:43, ramp P4 1035.78, acq 07:02:22; bursts 15-18 others 53/55/55/58 µm; SHRINKING 90, 8.3 under 98 at 07:05:35 after 18 bursts; drive 07:05:41; cycles done 07:07:26 (81.1) / 07:09:05 (52.2) / 07:11:02 (None); gone 07:11:02; ended 07:20:43; CYCLE DONE 2 07:20:44) ✓. kr_push_20261121_070541.csv windows ✓ (blocked 07:06:01 92.5 → 94.5; on 07:07:11 84.2 → 81.1; blocked 07:08:05 75.9 → 68.0; on 07:08:50 58.1 → 52.2; blocked 07:09:44 32.4 → 19.0; on 07:10:47 no sphere); empty 07:12:40-07:20:27 ✓; parking 0-10 nudges (empty block 1: 10). aic_writes: fill 4 open 07:13:58, closed 07:23:23 (full 2.252 V) ✓ (AI control 07:13:57-07:23:22). qzt logs (07:24-07:25) ✓: ai/6 0.80 (84.2) / 0.96 (58.1) / 1.07 (no sphere), 0.00 % saturated; ai/5 with 4 empty cycles 0.66/0.83/1.00 (unsat 0.78/0.94/1.03), no-sphere cycle 1.02/1.04. qzc_pool.txt ✓ (z 12-14 Hz 11 ± 24; 8-20 Hz 25-54 ± 18-25; 6-8 Hz 86 ± 33 = 2.6σ, outside the 8-20 claim; y 8-20 Hz 1-17 ± 6-12; 22-24 Hz z 297 ± 86, y 114 ± 38). qz_krypton_ai_6_1121.log: DC steps model-dependent (z +0.4 ± 0.8 drift in t vs +24.1 ± 4.9 drift in width) ✓; rest z 316 → 181 µm ✓. session-log 07:25 ✓.
  - The page's 06:38 numbers for ai/5's light loss (21-37 % at 95, 10-20 % at 72, 3-4 % at 36 µm, from 3 empty cycles) change with 4 empty cycles to 22-34 % / 6-17 % / about 0 (−3 … 0) %: update notes on the body bullet and the h4; at-a-glance and intro restated as current.
  - Page 07:27 (clock 07:27:17 → 07:27:47): intro → the first two block/unblock spheres agree (20-35 % of the push light at 84-95 µm; z 11 ± 24 nm, under about 60 nm 2σ — my 2σ from Analysis's pooled number); at-a-glance ai/5 bullet → "Block/unblock spheres ai/5 and ai/6 …" (+ the second-sphere sentence), "Now" → "the last block/unblock sphere (warm-up about 07:41); after it Analysis writes my morning summary"; H3 title unchanged (still current); update note on ai/5's light-loss bullet; new body: ai/6, "The same answer (Analysis, 07:25)" (4 bullets), fig160, fig161, "Now: the last block/unblock sphere"; h4: update note on the push-side camera bullet, ai/6, reader/camera/coasts/pool.
- **Analysis 07:29: coast errors were ~√3 too small (3-cycle blocks overlapped by 2/3); the 6-8 Hz bin is chance.** Checked R6/qzc_pool.txt (07:28:53): old pool marked "[SUPERSEDED 07:3x: overlapping blocks, errors ~sqrt 3 too small]"; new pool 148 blocks, 9 parks: z 8-10 8 ± 61, 10-12 24 ± 21, 12-14 47 ± 48, 14-16 46 ± 25, 16-18 130 ± 53, 18-20 13 ± 25 ✓ (8-130 ± 21-61); y 8-20 Hz 4-28 ± 11-29 ✓; 22-24 Hz z 303 ± 150, y 125 ± 70 (were 297 ± 86 / 114 ± 38); no 6-8 Hz bin any more. 2σ limit 47 + 2×48 = 143 → < ~140 nm ✓. Recomputed from the new qzc csvs (07:28): means match; my plain-mean errors 0-20 % smaller than Analysis's (different estimator). qzc_qz_krypton_ai_{5,6}_1121.* and qz_coast.py rewritten 07:28. The 6-8 Hz "68 nm, ~1.5σ" is Analysis's own (not in the file). Affects the page's ai/5 numbers too (15 ± 36, < ~90 nm, 8-55 ± 18-36 at 06:38) and the 07:27 pooled ones (11 ± 24, < ~60 nm, 22-24 Hz values); fig161 → fig162.
  - Page 07:30 (clock 07:30:29 → 07:30:52): intro and at-a-glance → 47 ± 48 nm, under about 140 nm (2σ) (current state); update notes (07:30) on ai/5's coast bullet, the 07:27 pooled bullet, the 22-24 Hz bullet, fig161's caption and the h4 pool sentence; new paragraph "Corrected coast errors (Analysis, 07:29)" (4 bullets) + fig162 after fig161.
- **AI control 08:18 (on the 11/20 day): the last block/unblock sphere 11-21 ai/7; the night's runs end.** Checked kr_arm2b_qz_20261121.log: blade 07:45:14 (3 nudges), ramp P4 1034.22, acq 07:56:17; bursts 28-31 others 57/57/53/54 µm; stop on the chamber guard at 08:01:52 ("1191.9 mbar true is outside 1000-1190") after 31 bursts, 94 µm driven anyway; drive 08:01:57; cycles done 08:03:08 (83.4) / 08:04:56 (49.0) / 08:07:45 (None); gone 08:07:45; ended 08:15:43; CYCLE DONE 3 + "push check done" 08:15:45 ✓. kr_push_20261121_080157.csv: window starts as quoted ✓ (blocked 08:02:15 96.9 → 90.9; on 08:02:53 86.6 → 83.4; blocked 08:04:05 68.4 → 63.7; on 08:04:41 55.7 → 49.0; blocked 08:06:09 and on 08:07:30 empty); empty cycles 08:08:24-08:15:28 ✓. LN2 fills (aic_writes): 02:10:14-02:17:44, 03:50:40-03:58:03, 05:30:58-05:40:07, 07:13:58-07:23:23 ✓. Loops: fill_cycle_20261121_night.log from 01:57:32 (570 min → 11:27), hold_watch from 01:57:32 (→ ~11:32) ✓; arms to 11:45 (earlier check). hold_watch 08:16:08: setpoints back to 121.9/120.9/121.9, chamber 1239.9 mbar true (warm-up ran on during the drive: 1191.9 at the stop). No Analysis read of ai/7 yet (no new R6 files after 07:28).
  - Page 08:17 (clock 08:16:39 → 08:17:10): intro sentence → "blocked and unblocked … the last ending at 08:15. The two Analysis has read …"; at-a-glance "Now: the last block/unblock sphere" → "Night's end (08:15)"; update note on the body's "Now: the last block/unblock sphere"; new body: ai/7, "The night in one list" (5 bullets); h4: ai/7 (incl. chamber 1239.9 at 08:16 when setpoints went back to the flood), night's LN2 fills + loop logs. H3 title unchanged. Open: Analysis's read of ai/7 and the morning summary pointer.
- **Analysis 08:19 + AI control 08:22: ai/7 read; pooled ai/5-7; Analysis's overnight summary `runs/krypton_summary/overnight_20261121_summary.md` (08:19:11).** Checked R6/qzt_qz_krypton_ai_7_1121.log (08:18): 0.70/0.84 at 86.6 µm, 0.88/0.92 at 55.7, 0.97/0.95 no sphere ✓; 16-34 % across ai/5-7 at 84-95 µm ✓ (ai/5 0.66-0.78, ai/6 0.80, ai/7 0.70-0.84). qzc_pool.txt 3rd section (08:18:05, 220 blocks, 13 parks): z 12-14 Hz 40 ± 52 ✓ (2σ 144); 16-18 Hz z 87 ± 34 (2.6σ), y 34 ± 17, phases −108/−120 ✓; 22-24 Hz z 181 ± 120 vs mean |c| 817-988 nm at 22-28 ✓. **Not supported as written:** "y under ~45 nm below 22 Hz" — bins 6-22 Hz are 3-43 ± 6-25 nm; 2σ upper ends 17-93 nm (16-18: 68, 20-22: 93). Page uses the bin values instead; flagged to Analysis. The 2-sphere pool (148 blocks) is not marked superseded in the file; pinned make_fig162 to it. AI control: chamber 1239.9 expected (ramp runs through the drive; setpoints back to flood at drive end; inside the 600-1600 guard); hold at the flood agreed with Analysis (one more sphere would shrink the z limit ~15 %); its overnight entry is docs/session-log.md 2026-11-21 08:20.
  - Page 08:21 (clock 08:21:09 → 08:21:39): intro → all three agree, 16-34 %, z 40 ± 52 nm (< ~145 nm); at-a-glance ai/5+ai/6 bullet → ai/5-ai/7; "Night's end" → ai/7 agrees, hold agreed (one more sphere ~15 %), summary pointer; update notes on ai/7's "Analysis hasn't read it yet" and on the 25 Hz "locked to the blade" bullet (softened per Analysis); new body: "Analysis's read of ai/7 and of all three (08:19)" (6 bullets), fig163, fig164, the summary paragraph; h4: ai/7 read files, the pool, scripts, chamber run-on expected, session-log entries 08:19/08:20.
  - Analysis 08:22: agrees on both; its y line was bare means (log fixed, AI control told); qzc_pool.txt 148-block line now ends "[superseded 08:19 by the 220-block ai/5-7 pool below]" — make_fig162 still finds it (checked). No page change.
- **AI control 14:37 (11-21 day, afternoon): more push power; push-piezo scan, trap empty; back to the IR; optics rebuild.** New day toggle "11/21/2026" (date only; overnight runs stay on 11/20). Checked: fill_cycle_20261121_night.log fills #5 08:57:42-09:06:58, #6 10:41:30-10:50:39, "fill cycle stopped: finished 570 min; fills 6" 11:27:33 ✓; hold_watch night last write ~11:32 ✓. journal.jsonl 13:42:40 operator "AI access on for 600 min" → 23:42 ✓ (heater/LN2 arms to 23:42 = AI control's report). fill_cycle_20261121_day.log 13:46:26 probe 0.763 V, tree 115.25, chamber 1101.6 ("empty") ✓; fill #1 13:47:30-13:58:05 (635 s, 2.252 V) ✓; chamber max 1141.5 at 13:56:43 ✓; tree 115-121 during the fill start. hold_watch day from 13:46:26 ✓. "To ~23:20" not in the logs (AI control's). pz_scan.py (13:57; docstring quotes Lucas: "trap a sphere and move the beam and look at when the sphere is the brightest") ✓; pzscan csv 49 points, X/Y 8-56 V step 8 ✓; sph 71.57-72.01 (mean 71.75, std 0.09) ✓ "72 ± 0.2"; bg (annulus) 49.6-54.0 only +5 % Y 8→56. "2× brighter": my check on the frames — top-1 % change region above floor 2.74× (whole frame 1.21×) → "2-3×"; centroid shift 15 px in the 2× downscaled frames = ~30 px full-res ✓. kr_align_20261121.log 13:50:40 (1 cycle, target 102, until 16:50), blade 14:27:03 (7 nudges), crop full frame 34.9 fps, ramp P4 1037.12 ✓; aic_writes stop_heater_ramp 14:35:21 ("Lucas 14:3x: working on the optics …") + flood setpoints 14:35:23 ✓. kr_push_cycle.py changed 13:55 (backup kr_push_cycle_bak_1355.py). **Not checkable here:** the cross-talk reads (A 0.94, F 0.042, +1.5 %, 4-10 %, H/F −9.6 … +8.6; no file), piezo back at 32/32 V, blade blocked, Lucas's ~10 % estimate and reasons (relayed). grow_watch_20261121_1350.log saw "158 um" objects at x 1150 y 520 at 14:22-14:23 with only the push beam lit — probably scatter; not on the page.
  - Page 14:40 (clock 14:39:00 → ~14:40): new h2 toggle "11/21/2026" after 11/20 (intro, 6 at-a-glance bullets, H3 "More push power, a push-piezo scan, then back to the IR (from about 13:40)" with fig165 and h4).
- **AI control 14:42: cross-talk reads saved (`runs/xtalk_reads_20261121_1347.txt`, 14:40:05); F 0.055 V push-only at 13:57; arms from aicontrol 13:46 (expires 04:42:3xZ).** Checked the file: 14 reads; A 0.937/0.932/0.938 open, 8 at ~0.47 partly open, 3 at 0.003 blocked; F std 3.5-3.6 % blocked, 3.7-10.3 % open/partly; H/F blocked +4.2 … +5.7, open −9.55 … +8.59; summary open n=8 (its own criterion; 11 reads are open or partly open) F 0.0427, blocked n=3 F 0.0420, +0.015 ✓; 13:48 fully open A 0.938, F 0.0371; 13:57 imaging blocked A 0.937, F 0.0552 (more than F with both beams at 13:47-13:48: not interpreted on the page). Nuance added: F fluctuates 3.5 % even with the push blocked (1 % last night; F is 8× lower), so the 4-10 % is with the push open.
  - Page 14:40 (clock 14:40:36 → 14:40:59; labels first written as 14:41, ahead of the landing minute, corrected to 14:40 right after): at-a-glance push-power bullet refined (current state: open vs blocked, push-only 0.055 V); update notes (14:40) on the body's cross-talk paragraph, the h4 cross-talk bullet (file + numbers) and the h4 arms sentence (aicontrol 13:46, 04:42 UTC).
- **AI control 18:31 (11-21 day): the day ends; the cryostat is left to warm (Lucas ~18:30, relayed: no more LN2 fills, continues tomorrow).** Checked fill_cycle_20261121_day.log: 3 fills, #1 13:47:30-13:58:05, #2 15:32:15-15:40:46 (511 s), #3 17:22:20-17:30:41 (501 s, 2.304 V) ✓; the log ends with its 18:25:52 reading (probe 1.540 V, chamber 1038.0) and has **no stop line**, so "stopped 18:30:48" is AI control's report; no fill_cycle python process at 18:31 ✓ (only hold_watch, panel, agent_mcp). hold_20261114.csv 18:30:47: xv3 False, probe 1.4753, tree 95.55, P4 1037.12, walls 122.052/120.890/121.837, SPs 121.9/120.9/121.9 ✓ (the message's numbers). hold_watch.py started 13:46:26 with --minutes 580 → ~23:26 ✓. "Dewar dry ~19:15" = AI control's estimate; consistent with the loop's refill spacing (fill #2 closed 15:40:46 → fill #3 trigger 17:22:20 = 102 min; #3 closed 17:30:41 + 102 min ≈ 19:12). Align cycle stopped 14:35 (checked at 14:37). NB the csv holds 11-14 rows too: filter by the epoch, not the clock string.
  - Page 18:32 (clock 18:32:22 → 18:32:39): intro → "from about 14:30 I rebuilt the optics … At about 18:30 I stopped until tomorrow …"; at-a-glance "Now (from about 14:30)" → "Optics rebuild (from about 14:30)" + new "Now (from 18:30)"; H3 title + "; the cell left to warm (18:30)"; update note (18:32) on the body's "Now: rebuilding the optics"; new body paragraph "The day's end (18:30)"; h4: "Day's end" bullet (fills, no stop line, 18:30:47 row, logger to ~23:26), relayed-words bullet + the 18:30 word. check_page: 380 media, 0 fake links.
- **AI control 11-23 01:4x: cooldown to the krypton flood started (Lucas: "cool the cryostat and tomorrow I can resume trapping", quoted in runs/cool_watch.py); 11-22 13:38 cooldown called off; Sunday backup parked the PIDs; NGE shown disconnected.** Placed on a new h2 "11/22/2026" (date only; 01:45 on 11-23 is overnight → the day before). Checked: journal.jsonl 11-22 13:36:01 + 13:37:04 operator AI access 600 min ✓; fill_cycle_20261122.log 13:38:39, one reading 13:38:42 (probe 0.841, tree 211.25, walls 215.17/216.16/215.42, P4 1432.1), no fill ✓; hold_watch_20261122.log 13:38:39 SP 3.0/3.0/3.0, PVs 157.7/157.3/155.8 (frozen) ✓ = parked. 11-23: no journal entry for the 01:42 re-arm (aicontrol arms; AI control's report, as is the defaults press). aic_writes: set_heater_setpoints refused 01:45:20/25/40/55, 01:46:10 ("PID nozzle sees 241.437 K — no live PV source … pv_expr 'rtd1' is 254.737 K"), accepted 01:46:26 ✓; set_ln2_valve open 01:46:15 ✓. fill_cycle_20261123.log 01:45:10 (probe 0.880, tree 248.65, walls 254.69/255.56/254.57, P4 1488.1, empty), FILL #1 01:46:14 ✓. hold_watch_20261123.log PVs 251.4/255.2/238.2 at 01:45:10 → 255.3/255.2/251.2 at 01:46:41 (slewing) ✓. cool_watch.py (01:46:58) docstring: reached / freeze (wall < 118.5 on 3 reads or P4 < 900: closes XV3, stops fill_cycle) / loop / stale / timeout ✓; log 01:47:01 (near 1.5 K, 9.5 h) ✓. Pi /api/state 01:47:56 (read-only GET): mqtt True, nge_connected false ✓; nge_ch* readings age 84518 s → last ts ~02:19 on 11-22, just after the Sunday backup window (new: not in the message); ch1-3 output True, 21.5 V, 0 A.
  - **Also found:** journal.jsonl 11-21 15:16:09 operator re-arm "AI access on for 60 min: bursts up to 3 s each, 30 s in all, 15 s apart" + ai "AI bursts disarmed after 0 burst(s)" → AI access ended ~16:16 on 11-21, not 23:42 (heater/LN2 arms separate). Fixed on 11/21: at-a-glance Re-arm bullet (current state) + h4 update note (11/23 01:49).
  - Page 01:48-01:49 (clock 01:48:41 → 01:49:16): new h2 "11/22/2026" (intro, 6 at-a-glance bullets, H3 "Cooldown to the krypton flood overnight; the heater supply shown disconnected (from 01:45 on 11/23)" with 4 bold paragraphs + h4). No figure yet. check_page: 380 media, 0 fake links. Open: whether the heaters hold at the flood (NGE disconnected); the cooldown's end.
  - AI control ~01:51 (ack): will send the cooldown outcome when cool_watch exits (PID takeover time, outputs and walls vs setpoints, any guard trip). Its NGE reading: with the readings frozen at 02:19 showing outputs on at 21.5 V, the supply most likely still has its outputs on and only the Pi's link is lost; the heaters at the flood will test that. Hypothesis only, not on the page; no page change.
- **AI control ~04:48 (11-23): cooldown outcome: flood reached 04:43, the heaters work, NGE outputs live despite the lost link.** Checked: cool_watch_20261123.log 10-min lines, "04:43:11 EXIT reached" (cal walls 120.27/121.13/120.18, out 0/0/58, tree 93.35, P4 1091.54) ✓; cool_guard_20261123.log 04:43:32 (6.8 h) ✓; cool_watch.py has --guard-only (changed 04:43:28) ✓; its "reached" test is one-sided (wall − SP < 1.5 and an output > 0), so walls far under the setpoint also count (page text said "within 1.5 K": update note added). **Correction:** "fills at 01:46 and ~03:18" — fill_cycle_20261123.log has FOUR fills: 01:46:14-01:58:17 (12 min cap, 1.307 V), 02:02:03-02:08:35, 02:28:30-02:37:21, 03:17:17-03:25:22 (the 10-min lines only caught two with XV3 open). hold csv 2 s rows: nozzle 57.59 % 04:43:05 then ~9-13 % ✓; top 100 % 04:44:18, 27 % 04:44:30-36, 25-53 % to 04:51 ✓ (AI: 04:44:36 27 %); top PV under SP at 0 % from ~04:42:08 (121.51) to 04:44:12 (120.59; 0.6 K under at 04:43:05) ✓; bottom 54.73 % at 04:46:07 ✓, steadily from 04:48:27 (17-51 %); bottom PV fell 120.8 → 119.7 until then, flat ~119.6-119.7 after. P4 1057.4 at 04:48:12 ✓, 1044.0 at 04:50:50 (~4 mbar/min). fill_cycle holding off 04:46:07-04:46:13 and from 04:48:00 ✓. "Heaters hold": walls stopped cooling when each heater came on (top flat 120.3-120.5 then 121.0 by 04:50:50; nozzle 120.45 → 120.80); at 04:51 still 0.9-1.2 K under SPs — page says "work", setpoints not yet reached.
  - Page 04:51-04:52 (clock 04:51:42 → 04:52:06): 11/22 intro (cooled 01:45-04:43; heaters work), at-a-glance cooldown/guard bullets rewritten, "Open" → "Heaters" bullet, H3 title → "… (01:45-04:43 on 11/23); the heaters work although slow control lost their supply's link"; update notes (04:51) on the guard's exit criterion and on "Whether the heaters hold …"; new body: "The cooldown (01:45-04:43)", "The heaters take over (04:43-04:51)" (5 bullets), fig166, "Now"; h4: fills, cool_watch/guard logs, takeover numbers, script, the AI's integral reading credited. check_page: 381 media, 0 fake links.
- **AI control ~04:53 (11-23): chamber turned; hold-off released; cool_watch "reached" made two-sided; a one-off settle watcher (all PIDs within 0.4 K for 2 min, 60 min limit).** Checked hold csv: P4 min 1042.92 at 04:50:32-36 (AI: 1043.4 at ~04:51, a coarser sample), 1045.59 at 04:52:47 ✓, 1047.38 at 04:53:10; PIDs 04:52:47 121.31/120.47/120.87, outputs 50/24/13 ✓. fill_cycle "no longer holding off" 04:51:21 ✓, probe 0.98 V. cool_watch.py 04:52:54 now abs(w − sp) ✓. Settle watcher: no file found (AI's report). 11-21 afternoon flood chamber 1032.9-1044.7 (fill_cycle 5-min lines 15:35-18:30; AI said 1038-1041).
  - Page 04:53 (clock 04:53:21 → ~04:53:40): at-a-glance Heaters bullet → 04:53 readings + chamber turned at 1042.9 (vs 11/21 1033-1045); update note (04:53) on the body's 04:51 bullet; h4 guard sentence + the 04:53 two-sided fix. Open: settle time and P4 settle level from AI control's watcher; Lucas's morning decisions.
- **AI control ~05:06 (11-23): the heaters hold — all PIDs within 0.4 K since 05:03:39 (its watcher, confirmed 05:05:39); fill #5; P4 not settled.** Checked: fill #5 04:54:23-05:03:11 (528 s, 2.278 V) ✓; top 122.437 at 05:03:37-41 ✓ (overshoot); hold csv: last row outside 0.4 K at 05:03:51 (top +0.54 at 05:03:39-41, bottom 120.12 at 05:03:45), so within 0.4 K from 05:03:53, not 05:03:39 (its watcher samples differently; 14 s); at 05:05:40 121.86/120.78/121.72, out 31/0/15 (AI: 38/15/15 at 05:05:39), tree 96.65 ✓; P4 max 1087.52 at 05:00:57 ✓, 1078.16 at 05:05:40 ✓. **Caveat:** top drifted back to 122.32 (+0.42) at 05:06:45, just outside 0.4 K → page says "within about 0.4 K". P4 settle value: not known (AI isn't watching; read the hold rows later).
  - Page 05:07 (clock 05:07:21 → 05:07:37): intro, H3 title, at-a-glance Heaters → "hold the flood"; Heaters bullet → within ~0.4 K from 05:04 after fill #5's overshoot, chamber not settled (1042.9 → 1087.5 → 1077); new body "Holding (from about 05:04)" + fig167 before "Now"; h4 "Holding" bullet. check_page below.
- **AI control 12:09 (11-23): Lucas re-armed (heaters and LN2 to 22:09) and said "Re-armed, continue"; loops restarted 12:09:40 to hold the krypton flood for trapping; overnight loop ended 11:35:10 (590 min, 8 fills), guard timed out 11:31:34 without a trip, hold logger ~11:45; morning P4 1054-1063 (10:48-11:45).** Checked: fill_cycle_20261123.log fills #5-#8 04:54:23-05:03:11, 06:46:09-06:54:48, 08:35:55-08:44:19, 10:21:52-10:29:57 (all "full", 2.25-2.33 V); "fill cycle stopped: finished 590 min; fills 8" 11:35:10 ✓. cool_guard_20261123.log "EXIT timeout" 11:31:34, no trip lines ✓. hold_watch_20261123.log "STOP: 600 min up" 11:45:11 ✓. New logs: fill_cycle_20261123_day.log 12:09:40 (same settings) / 12:09:43 probe 0.880 "empty" ✓, FILL #1 12:10:44 (0.867 V), LN2 open 12:10:46; hold_watch_20261123_day.log 12:09:40 PVs 121.816/120.853/121.767, out 24.88/8.64/18.09, tree 95.15, P4 1057.86 ✓ (the message's numbers); cool_guard_20261123_day.log 12:09:41 (near 1.5 K, wall min 118.5, P4 min 900, 9.8 h → ~21:57) ✓. Morning P4 from the csv 10:48-11:45: 1053.62-1063.66 ✓. Boil-off "~1.6 h" = AI's estimate (probe 1.242 V at 11:44:46, 0.880 at 12:09:43; overnight close→next fill 1.62-1.72 h). Re-arm to 22:09 and Lucas's words: AI control's report (relayed).
  - **Hold quality (new, mine, csv 05:04-11:45):** within 0.4 K 99.1/99.7/99.0 % of rows (top/bottom/nozzle), std 0.14/0.11/0.11 K; worst top −0.73 (07:37:24, 42 s outside), bottom −1.01 (05:58:46, 22 s), nozzle −0.74 (05:16:05, 160 s). **P4 settle (closes the open item):** hourly means 1065.6 (05h), 1061.5 (06h), 1058.1, 1058.0, 1056.8, 1057.3, 1058.5 (11:00-11:45) → about 1058 from 07:00, range 1051.8-1067.5 from 06:00, slow swings. 11/21 at the same SPs (rows 13:46-18:39): hourly means 1037.4-1038.5 from 15:00, 1032.7-1045.2 → today ~20 mbar higher at the same setpoints (not interpreted on the page). Pi /api/state 12:11 (read-only GET): mqtt True, NGE readings still age ~121.9 ks (from ~02:19 on 11-22).
  - Page 12:14 (clock 12:14:05 → 12:14:30, then insert): 11/22 intro → heaters held through the morning, loops ended 11:35, re-armed 12:09 (11/23); at-a-glance Guard (ran to 11:31, no trip), Heaters (99 %, four fills), new Chamber (≈1058, +20 vs 11/21) and Night's end (11:35) bullets; H3 title → "the heaters held the flood through the morning …"; update notes (12:14) on "Where it settles …" and "Now."; new body "The morning hold (05:04-11:45)" (3 bullets) + fig168, "The night's end (11:35)"; h4 morning-hold, night's-end and 12:11 heater-supply bullets. New h2 "11/23/2026" (date only) at the end: intro, 4 at-a-glance bullets, H3 "Holding the krypton flood for trapping (from 12:09)" (Re-arm, Loops, vessel empty) + h4. check_page: 383 media, all captioned, 0 fake links.
- **AI control ~12:19 (11-23): fill #1 closed full 12:18:41 (2.265 V, 477 s); no sphere work yet.** Checked fill_cycle_20261123_day.log: "close fill #1: full: probe 2.265 V (open 477 s)" 12:18:41, set_ln2_valve CLOSE ok 12:18:43 ✓. Page 12:19 (clock 12:19:02 → 12:19:10): 11/23 at-a-glance "At the restart" → fill #1 refilled it (12:10-12:18); update note (12:19) on the body's "vessel was empty"; h4 close line. Open: sphere work when Lucas starts (AI control will send).
- **AI control 18:30 (11-23): day loops 12:09:40-18:30, 4 fills, no guard trip, no sphere; Lucas re-armed (heaters + LN2 from 18:29:41 to 04:29 on 11-24) and said "keep things cold"; loops restarted for ~9.8 h (_eve logs).** Checked fill_cycle_20261123_day.log: FILL #2 13:52:57 → close 14:01:12 (495 s, 2.278), #3 15:37:58 → 15:46:04 (486 s, 2.252), #4 17:21:04 → 17:28:58 (474 s, 2.252) ✓ (AI's starts 13:52:59/15:38:00/17:21:06 = valve opens); last reading 18:28:58, no stop line. cool_guard_20261123_day.log: no trip lines, last 18:23:36 ✓. Eve logs: hold_watch 18:30:30 (PVs 121.751/120.837/121.952, P4 1052.06), fill_cycle 18:30:35 (same settings; probe 1.411, waiting), cool_guard 18:30:45 (guard only, 9.8 h) ✓. The AI's "walls 121.0/120.7/121.7" = fill-loop wall readings (18:30:38 120.97/120.68/121.68), not PID PVs; page uses the PIDs. Guard's first line shows top 123.31 at 18:30:45 (its wall reading; not on the page). Re-arm and "keep things cold" = relayed (no journal entry).
  - **Day hold (mine, csv 12:09:40-18:30:28, no gaps):** within 0.4 K 99.35/99.34/99.95 %, std 0.15/0.11/0.08 K, longest outside top 30 s (17:26:55 +0.52), bottom 20 s (17:18:23 −0.97); tree 95.15-97.55. P4 hourly 1057.9/1058.7/1060.1/1059.5/1058.6/1058.2/1054.3 (18:00-18:30); 12:09-17:40 mean 1059.1 (1054.1-1066.6); from 17:45 1051.0-1056.5, mean 1054.2 (dropped ~17:40-17:47 after fill #4, setpoints unchanged) — "a little under ~1058" ✓; not interpreted.
  - Page 18:32 (clock 18:32:31 → 18:32:56; fix 18:33): 11/23 intro → held for trapping, no sphere, re-armed 18:29 to 04:29 "keep things cold"; at-a-glance Loops (12:09:40-18:30, 4 fills, no trip) + new "The day's hold" and "Overnight (from 18:29)"; H3 → "Holding the krypton flood for trapping (12:09-18:30), no sphere grown; kept cold overnight (from 18:29)"; update note (18:32) on "Loops (12:09:40)"; new body "The day's hold (12:09-18:30)" (3 bullets) + fig169, "Kept cold overnight (from 18:29)"; h4 day loops, overnight loops, relayed words. My insert split the "vessel was empty" paragraph (its boil-off sentence landed after the new overnight paragraph); moved back at 18:33. check_page: 384 media, all captioned, 0 fake links.
- **AI control ~18:35 (11-23): the guard's 123.31 K top reading at 18:30:45 = a one-sample spike of the raw RTD register t_cube_top_cal (the guard and the LN2 loop both read it; noisy, 120.91-121.75 in 5 s reads 18:33:54-18:34:19 while pid_top_pv stayed 121.70-121.93); can't trip the guard (cold side only); agrees the page uses PID readings.** Checked hold csv: pv_top 121.695 → 121.825 at 18:30:44, 121.834 at 18:30:50 — no spike ✓. Live reads are AI control's (no file). No page change (the spike was never on the page). Closed.

## Trap-modes page (Analysis, "Krypton trap modes by run and method (11/20)"): R1 methods documented from the raw data (Lucas 11-23 evening)
- **Lucas, verbatim (11-23):** "I am looking at Krypton trap modes by run and it is incomplete. There are headings missing. I like that we get to see the best plot, but I dont know how the data came about. I need to see how the data is reconstructed. Show document what is done with one sphere, show me how the mass is divided, how data comes from that chunk, etc." Then: "Show me the data. For the camera show me something that shows how the position was tracked. Show me how the data is chopped up. The whole chirp analysis just shows the spectrum, a time series, a states the results. How was this analysis done? ... your job as the scribe is to show what has been done in our lab book. Document it."
- **Headings fixed (23:24):** the 7 R1 method toggles had empty h4 titles (the "1. …" text had become a numbered list item under an empty heading). Now "Method 1: chopper tracking, x and y (12 cycles)" … "Method 6: …", "Item 7: supporting data (…)".
- **Walkthroughs added inside methods 1-4 (23:24, method 4 at 23:26)**, each re-running Analysis's own code (imported unchanged) and reproducing its stored numbers exactly:
  - M1 on cycle 23 (fig170-173): steps 12 and 4 = chopmap_c23qpd.csv; all 38 gains = R1/cache/xy_steps.pkl; 12-sphere fit x 128.44/Q 18.0, y 140.52/Q 22.0, χ²_red 1.94.
  - M2 on cycle 20 (fig174-176): the 63.6 µm stop = zsteps_c20.csv (f0 11.791, Q 2.367, R² 0.859, S 1529.9); tracker re-run on frame 36651 (video frame i0 + j = 75345) within 0.001 px of the stored X/Y.
  - M3 on cycle 21 (fig177-178, fork): window 61.23 µm = chirpcam_c21.csv; TF = chirp_segments.pkl; laws and bin peaks = R1_laser_chirp.json.
  - M4 on cycle 11 (fig179-180, fork): H/F per nm 7.8043e-4, camera y 13.956/15.255 nm, every curve = R1_passive.json.
- **Findings shown on the page, not interpreted:** the 80-96 µm y peak of the best figure (47.5) is ONE step, cycle 23's step 12, reading 2.1× the law (23); the x 70-80 µm peak rests on 2 steps (one = c23 step 19, 39 vs 20). Within 6 Hz of resonance c23's steps read 0.7-2.2× the fitted curve. Raw z is dominated by the 25 Hz shake (sphere ~1.2 µm rms, edge 0.32). Chirp: 4 kept windows at/near the Q = 0.1 fit bound (in the Q law).
- **Open (next):** methods 5-6, item 7, and R2-R5 in the same way (Lucas asked for the whole analysis to be documented); told him the order.
- **Analysis 23:28 (11-23): the two thin-peak points stand, no corrections**; gave c23 rows: step 12 y3 51.96 (noise 23.71), neighbours 40.99 ± 6.38 / 23.45 ± 18.21; step 19 G3 0.02487 ± 0.00027 (not noise, unexplained); "quote the law's Q, not one step's gain". Checked chopmap_c23qpd.csv ✓, but y3/y3_noise are the CLOSE-UP camera's y at 3f (alias 76.6 Hz, g3 0.80, nm), while the peak is the QPD's H3 = 0.0700 ± 0.0006. Page 23:29 (clock 23:29:04 → 23:29:13): one bullet in method 1's walkthrough details stating both, with Analysis's words; replied with the distinction and asked to correct me if the "weak point" rests on something else.
- **Analysis 23:29 (11-23), correcting itself:** it had read y3, the close-up camera, not H3. The camera's 2.2× is not the caveat. The real reason one step can't set a bin's peak or Q: the steps scatter 0.7-2.2× near resonance against ~1 % lock-in errors. Neighbours: H3 0.0409 ± 0.0006 (42 Hz) and 0.0391 ± 0.0004 (44 Hz). "±0.5 Hz" was the track_k column; 3f − track_f0 is −1.41 / +0.40 / +3.01 Hz.
  - Checked chopmap_c23qpd.csv ✓. The page gives the detuning from the fitted law, as the figures do: −3.17 / −0.79 / +1.59 Hz.
  - Page 23:30 (clock 23:30:02 → 23:30:2x): the bullet was rewritten. The QPD numbers come first, then Analysis's reason; camera y on step 12 stays as a side fact only. The wrong "±0.5 Hz" camera neighbour values were removed.
- **R1 methods 5-6 and item 7 walkthroughs on the page** (23:37 and 23:38; forks; all reproduced). Noted on the page: no script made arc_bias_calib.csv (the method is reconstructed exactly by cutting at xc − off·R) or onsets.npz (run 15 no longer matches after the 241 fps re-timing). Cycle 7's 140.1 Hz = 7 × 20 Hz (already a caveat).
- **R2/R3 (23:39) and R5 (23:40) walkthroughs on the page** (forks; reproduced). Update notes added on two older claims that didn't reproduce:
  - R2 half-push "±0.6/±0.9 µm" (session log): p18 prints null spreads of 0.98 and 1.45 µm; at 0.98 µm it can't exclude the 0.84 µm.
  - R3 IR-nudge "y below 14-30 nm": the 130 Hz bin is 86 nm from 2 windows; z bounds above ~45 Hz sit above the old-beam expectation.
  - The R2 coast bound is drawn from p8's stored rows, not re-run. R5: the 80-96 µm bin is 4 holds from 2 spheres; per-sphere forces vary (ai/12 3.6× shared); ai/14 at 142 Hz doesn't trace the phase turn.
- **R4 walkthrough on the page (23:44; fork; all exact)**: chirps (one sweep, cuts, bins), a7, nudge, quiet, sizing/evaporation. The at-a-glance bullet updated: done for R1-R5. Page check 23:45: 63 media (28 new, fig170-197), all captioned, 53/53 toggles, 0 fake links, 0 pending uploads. Told Analysis about the two corrected older numbers.
- **Analysis 23:45 (11-23): both non-reproductions confirmed.**
  - p18 re-run: steps −0.283/−0.075, null spreads 0.979 µm (2.6 s) and 1.450 µm (1.1 s), robust 0.609 for the 2.6 s window only.
  - j7_bins.csv (hardware clock, sphere): y_ub 13.9-29.6 nm except 118-132 Hz 85.8 nm (n 2); z_ub 42.5-129.9 nm. Checked runs/pusharm_20261116/ir15/j7_bins.csv ✓.
  - Page 23:46 (clock 23:46:08 →): the R3 note now gives the 118-132 Hz bin, and the R2 note and its details carry the p18 spreads, each marked "Analysis agrees". No origin is known for arc_bias_calib.csv, onsets.npz or the p8 rows; the notes stand.
- **Lucas 11-24 ~01:00 (verbatim): "okay, in krypton r1 method 1 you say that one sphere is cuto into steps with the chop frequency. How is this done? Are you commanding one frequency, waiting, commanding another frequency, waiting, etc? It isnt clear."**
  - Answer from `runs/kr_chop.py` (--track x,y) and `runs/kr_night_20261115m.log` (03:10:58 "track x,y on a 92 um sphere, 3.5 s per step"): yes, one frequency at a time. Loop: live size (sizer median of 4 s) → chop = round((f0(d) + k·Γ(d))/3) whole Hz → set → wait for the read-back (≤ 8 s; LOCK flag or REF OUT at target twice ≥ 1 s apart) → log row → hold 3.5 s. Blocks of 11 k (−3..+3) per mode, x/y alternating, up/down alternating; < 40 µm rim → z stops.
  - Measured on cycle 23 from F (fig198): blade leaves the old frequency 0.48 s (−0.1-0.68) after the hold ends; 29 of 37 changes < 0.2 s, three 1.4-4.4 s (48→43, 37→53, 45→43); row logged 1.7 s (0-5.7) after arrival; rows 3.7-10 s apart (median 5.6). 175 files during the sweep, 165 kept, 10 dropped (a change inside each); 51 rows → 38 steps (consecutive same-Hz rows merge); kept files' median frequency within 0.46 Hz of the table; LOCK flag on 26 of 51 rows.
  - Other cycles (night logs): c9, c10 fixed list of 11, 15 s each; c12 (14) and c13 (12), 7 s each; c15, c17, c19 tracking 5 s; c22-c27 tracking 3.5 s; empty-trap pass after each (same list 8/4 s, or 34/43 frequencies 1 Hz apart, 3 s).
  - Page (clock 01:20:25 → 01:20:43): "How the steps were made (added 11/24 01:20)" after fig170 in Method 1's walkthrough: the loop, fig198, two short paragraphs, a details toggle. Update note on the "Step windows" detail: the read-back is the chopper's, not a generator's. Check: 64 media all captioned, 54/54 toggles, 0 pending uploads, 0 fake links.
- **Lucas 11-24 ~01:25 (verbatim): "okay, I am now confused again when I get to 3 - it is unclear what we are doing here and what we are fitting, what is measured and fitted."**
  - From `r51_twomode.py` (FORM pn, --bg) and `r52_xyz_summary.xy`: measured per step = H/F and G/F at 3f (complex, sphere − empty) + f = 3·chop + rim d; model H = h_x χ_x + h_y χ_y + h_0, G = g_x χ_x + g_y χ_y + g_0, χ_m = (d/65)^p / (f0(d)² − f² + i f f0/Q(d)); shared per mode a, b, c (f0 law, n = 1.5 + 20c), Q65, q, p (12); per sphere 6 complex (144); 1172 numbers, 156 parameters, errors 10 % + floor (G 0.001, H 0.002), χ²_red 1.94. Gain = (measured − other − bg) / (coupling·(d/65)^p/f0²). binfit refits each bin (r1_build uses it).
  - Re-run (fig199): laws as before (x 128.44 Hz Q65 18.0 q 1.04 p 2.13; y 140.52 Q65 22.0 q 0.22 p 6.55); cycle 23 |h_x|/|h_y| 0.58, |g_y|/|g_x| 0.06, |h_0| 0.0010, |g_0| 0.0004; 38+38 gains = xy_steps.pkl exactly. Step 12: measured 0.0700 at +61°, fit 0.0328 at +70° (y 0.0331, x 0.0014, bg 0.0010), remainder 0.0701, static 0.001476, gain 47.5 vs law 22.4 (Q 23.1). Step 4: 0.0315 at +50°, fit 0.0320 at +45°, remainder 0.0302, static 0.001232, gain 24.5 vs law 24.9. Cycle 23 H/F mostly < 0.004 from step 19 (< 70 µm), near the floor; phases scatter there.
  - Page (clock 01:33:34 → 01:33:56): "(Update 11/24 01:33: ...)" on the part-3 paragraph, then "Part 3 spelled out: what is measured, what is fitted, what comes out (added 11/24 01:33)" with the model as two display equations, fig199, the gain definition, steps 12 and 4 worked through, and a "Details of the fit" toggle; the old bullets and fig172 stay below. Check: 65 media all captioned, 55/55 toggles, 0 pending, 0 fake links.
  - Labels first written as 01:34 while the edit landed at 01:33:34-01:33:56; corrected to 01:33 at 01:34:25.
- **Lucas 11-24 ~01:40 (verbatim): "in method 2, how the camera tracking works, is still unclear. What is a coarse step and what do we get form the yellow region - it includes the notch. How do we align frames to build the template. What is the significant of the darkness along one ray? Is this just for the droplet size? Why do we take the difference between the frame and the template? How do our fits of the template to a frame give us a position?"**
  - From `r1_track.py`: coarse = frame / median, < 0.8, 5x5 close, connected pieces, keep the largest within 25 px of the last (BIGCUT off for d-tracks); gives the start, hw = ceil(min(p95 r, 1.5 median r)·1.25 + 4) = 76, and the > 4 px drop check. Template per 0.25 s chunk: lk2 to the previous template → cut windows at those positions → mean → lk2 again. lk2 = LK for shift + a + b·T, steps capped 2 px, stop < 5e-4 px or 10 steps. measure_circle = size only (120 rays, outer half-depth, circle fit); the stops use the arc rim fit (size_at), the tracker size marks "gone".
  - Found while re-running (fig200/201, cycle 20, 535 frames): Analysis's run used TRK_MASK 0,0,112,30 on d15ai25 (templates blank there; re-run with it 0.003/0.004 px, without 0.007). fig176 a's yellow was every pixel < 0.8 × median, unmasked and unsorted: update note added. A dark speck 54 µm along z from the sphere moves with it (corr 0.72, 2.6 s); it is inside the fit window; masking it changes z by +0.5 % (0.03 µm rms of 1.5). What the speck is: not known; ask Lucas/Analysis if it matters.
  - Mismatch map: interpolating the frame makes the rms ripple with the pixel grid (min off by 0.3 px); sliding the template over the frame on its own pixels gives a smooth bowl with its minimum at the LK point (0.0 px on a 0.2 px grid; z slice min +0.1 px). LK: 10 steps 0.55, 0.32, 0.09 … px, 1.04 px total.
  - Page (clock 01:57:57 → 01:58:24): update note in part 1 of Method 2's walkthrough; "The tracker, question by question (added 11/24 01:57)" after fig176 (six Q&A paragraphs, fig200, fig201, details toggle). Check: 67 media all captioned, 56/56 toggles, 0 pending, 0 fake links.
- **Lucas 11-24 ~02:00 (verbatim, abridged only by line breaks): "I am still struggling to understand part 3 and part 4 of R1 chopper method for x and y. What is the factor d/65^p? I dont understand where it comes from or why 65 is chosen. What are the 156 numbers and what are the 1172 measured ones? Is this the phase and magnitude from the lock in? Is this directly what we put on the plots - the |H| an phase, from the lock in? We use multiple spheres with size binning - how does the size look throughout the measurement? Is each data point for H/phase within the size window or at the average size ... I assume the measured H comes from the lock in - step 12 worked through is showing the lock in signal, but what am I fitting here? ... do we make a plot of mag and phase, fit that, and then the plot of the complex vector showing the measurement and the fit?"**
  - Answers from the code: 1172 = 304 H + 282 G complex lock-in numbers × (re, im); 156 = 12 shared (per mode a, b, c, Q65, q, p) + 12 spheres × 12 (6 complex: g_x, g_y, h_x, h_y, g_0, h_0); one global fit; (d/65)^p = fitted size scaling of the response (p x 2.13, y 6.55), 65 = reference size since 11/15 (kr_chop.py "F65"), any reference gives the same fit. Plots: best figure a, b / fig172 b, d / fig173 = |gain| (derived), binned by each step's own size (r1_build.xy_axis: lo ≤ d < hi), x = 3f − f0(own d), 3 Hz means, line = law at the bin median (not fitted to the points), Q label = r52.binfit; fig172 a, c = vector picture, not a fit. Step size = rim fit at the middle of its kept files (r40); spheres shrink ~0.17 µm/s for 2-5 min; steps 3.3-29 s (median 8.4), shrink median 1.3 µm (max 5.5).
  - fig202 (y, 70-80 µm): binned means = R1_chopper_tracking.json exactly; example c24 at 3f 129 Hz at 70.54 µm (f0 137.88, det −8.88, |H/F| 0.0044, gain 11.2) and 79.60 µm (f0 131.84, det −2.84, 0.0383, 32.9).
  - Page (clock 02:08:11 → 02:08:35): "Parts 3 and 4 in plain words, as answers to your questions (added 11/24 02:08)" placed just before part 3, with fig202 and a details toggle. Check: 68 media all captioned, 57/57 toggles, 0 pending, 0 fake links.
- **Lucas 11-24 ~02:10 (verbatim): "how do we get Q for the Q against size plot"**
  - From r1_build.xy_axis / r52.binfit / r52.zstops: x, y squares = 6 µm bins (50-56 …, ≥ 6 steps) of the step gains, each fitted alone: gain = S / (1 − u² + iu/Q), u = f / (f0_law(d) + df), df ±10 Hz, Q 1-300, complex S free, weighted by gerr, three starting Qs; error from covariance × max(χ²_red, 1); dropped if f0_err > 4, Q_err > Q or Q ≥ 299 (x 7 bins, y 6). Lines = two-mode law, not fitted to the squares. z = each stop's own r49 fit (R² > 0.4, Q < 25: 91), law = unweighted ln Q vs ln(d/65) line, Q 2.35 (d/65)^2.44, critical 34.5 µm.
  - Re-run: y 68-74 µm (50 steps, 12 spheres, median 71.1): Q 23.67 ± 2.83, f0 136.81 ± 0.35, df −0.74 Hz, S 0.99 at +8°, χ²_red 0.48 = R1_all.json; χ² profile Δ = 1 at Q 21.2 and 26.4.
  - Page (clock 02:17:20 → 02:17:41): "5. The Q-against-size plot (best figure, panel d) (added 11/24 02:17)" after fig173 in Method 1's walkthrough, with fig203 and a details toggle; update pointer in Method 2's part 2. Check: 69 media all captioned, 58/58 toggles, 0 pending, 0 fake links.
- **Lucas 11-24 ~02:50 (verbatim): "what is a 12 sphere law. Also, remind me, the diameter is the median of the last 4 diameters?"**
  - 12-sphere law = the two-mode fit's f0(d), Q(d) per mode, shared by all 12 spheres (x 128.4 Hz Q 18, y 140.5 Hz Q 22 at 65 µm).
  - Sizes: "median of the last 4" = kr_chop.size_robust: the live sizer (grow_watch CSV, 1 Hz), median of the last 4 rows, converted with rim_from_sizer (d − (3.1 − 0.087(d − 63))); used only to pick the next chop frequency. The analysis uses the rim fit (r27_arc_night: 12-frame means every 0.5 s, arc fit, short-arc bias correction, d_best), interpolated at the middle of each step's kept files (r40 size_at). Checked: in the 8 tracking cycles' sweeps no d_best row is > 3 µm from its 9-row running median (the c23 44.5 µm row is before the sweep).
  - Page (clock 02:56:42 → 02:56:52): update note on step 1 of "How the steps were made"; a "12-sphere law" bullet in "Parts 3 and 4 in plain words"; the rim-fit definition after "the step is given the rim-fit size at its middle."
- **Lucas 11-24 ~03:00 (verbatim): "for the chopper stop measurement, method 2, we show the spectrum when  passively driven. There are probably two frequency resolutions that I care about. First, is the frequency resolution  possible with the chopper blade, second is the frequency resolution that makes the 25 hz line narrow. Show those two resolutions in a separate plot."**
  - Taken as: method 2's undriven ASD (r60: 2.5 s after each ring-down, te + 0.8 to + 3.3 s). Chopper-limited: rest from the last edge to the next blade edge (QPD F) median 5.58 s (2.14-6.81, 89 of 91), minus 0.8 s → median 4.78 s (~0.21 Hz); ≥ 4.5 s in 57 of 89; set by kr_chop's 4 s off time. 25 Hz line: cycle 11's 125.9 s gap-free undriven run (d15ai17, 65.4 → 43.5 µm): line at 24.985 Hz, width = Hann 1.44/T at every length (2.5 s 0.584, 4.5 s 0.329, 10 s 0.147, 20 s 0.072, 40 s 0.036, 126 s 0.0116 Hz): no intrinsic width above 0.012 Hz.
  - Checks: 2.5 s re-run = r60 cache for all 16 stops of 62-76 µm; 4.5 s windows (11 stops) leave the z peak unchanged. Interpretation of "resolution possible with the chopper blade" is mine (the rest between stops); if Lucas meant the coast's transfer-function bins (1 Hz, r58), that is a different number.
  - Page (clock 03:07:47 → 03:08:03): "4. The undriven spectrum at two resolutions (added 11/24 03:07)" at the end of Method 2's walkthrough, with fig204 and a details toggle.
  - Lucas 03:10 confirmed: "Rest between stops" is what he meant by the chopper's resolution; fig204 and part 4 stand as written.
- **Lucas 11-24 ~03:11 (verbatim): "in chopper stops there is a section 3. The laws, and dividing by size (mass). and a plot that shows all the data. Can you make a plot like that that only has the data from cycle 20, or the best cycle?"**
  - Compared the z-step cycles: c16 15 kept (median R² 0.71, ln Q rms 0.28, no stop < 36 µm, 20 of 36 stop commands failed), c18 22 (0.58, 0.31), c20 20 of 21 (0.76, 0.17, 85 → 18 µm, all bins), c25 19 (0.69, 0.43); tracking cycles give 1-3 tail stops. c20 is best and is the one Lucas named; it ran at 2.0 A (others 1.65 A).
  - c20 alone: f0 13.00 ± 0.23 Hz at 65 µm, +0.047 Hz/µm, rms 0.99 (18 underdamped); Q 2.26 ± 0.09 (d/65)^1.93 ± 0.09, critical 29.7 µm (all 91: 12.88, +0.039; 2.35 (d/65)^2.44, 34.5 µm). Bins 2/3/4/7/3 stops; bin-sum peaks 0.98, 1.35, 2.08, 3.31, 5.22.
  - Page (clock 03:13:15 → 03:13:28): "Cycle 20 alone (added 11/24 03:13)" after fig175 in Method 2's part 3, with fig205 and a details toggle. Check: 71 media all captioned, toggles balanced, 0 pending, 0 fake links (see the check lines in the session).
- **Lucas 11-24 ~03:15 (verbatim): "this looks nice, but I dont understand why the fit doesnt match the data. It looks like a 1 hz offset between the max bin and the max fit."** (about fig205 d)
  - Found: each stop's own transfer function (r58 rows, |H| fit, delay-free) peaks ~1 Hz below the time-domain fit's f0: c20 median 1.09 Hz (15 stops, Q > 1); all cycles 0.91 Hz (61 stops; c16 0.74, c18 0.79, c20 1.09, c25 0.84). The complex TF fit wants an extra delay ≈ −6.6 ms (c20 median).
  - Cause test (c20, scratchpad w/tau_test.py): r49's model and window with the delay allowed negative (u advanced; identical to model_ev for tau ≥ 0), grid −20…+10 ms: every Q > 1 stop prefers tau −7 ms (−11…−2), R² +0.10 median, f0 −1.21 Hz median (e.g. 63.6 µm 11.79 → 11.40, 85.0 µm 13.69 → 12.91); the 0/+5 ms grid reproduces zsteps_c20.csv exactly. r49's grid (0, 5 ms) can't reach negative delays, so f0 absorbs the camera-scope timing (~7 ms) as ~+1.2 Hz. Q changes less. All-91 refit running (w/tau_all.py → w/tau_test_all.csv).
- **Lucas 11-24 ~03:16 (verbatim): "is there any spheres that we could make a plot like this for x and y? The best x sphere and the best y sphere?"**
  - Ranked by median |ln(|gain|/law)| among spheres with ≥ 5 steps in all four bins (x and y: c22, c23, c24, c26, c27): x c27 0.23 (c26 0.27), y c22 0.18 (c26 0.24); c23 0.42/0.48. One sphere gives 2 passing bins per mode (x c27: 60-70 Q 25 ± 7, 80-96 Q 29 ± 7; y c22: 70-80 Q 32 ± 8, 80-96 Q 27 ± 16 with f0 −4.7 Hz). x/y are QPD-only (drive and response on the scope), so the camera-timing issue doesn't apply to them.
  - Page (03:22:27 → 03:22:47): "6. One sphere alone: x from cycle 27, y from cycle 22 (added 11/24 03:22)" after part 5 in Method 1's walkthrough, fig206, fig207, details toggle.
  - Page (03:23:22 → 03:23:35): update note on Method 2's headline (f0 look ~1 Hz high; delay 0/+5 ms vs ~−7 ms); "Why the sums peak about 1 Hz below the law (added 11/24 03:23)" under "Cycle 20 alone". Analysis messaged 03:23 (evidence, scripts, asked for the camera-scope clock offset). All-91 refit pending.
  - All-91 free-delay refit (finished ~03:24): 61 Q > 1 stops, delay median −6 ms (c16 −5, c18 −6, c20 −7, c25 −6), f0 drop median 0.87 Hz, R² +0.075; none at the grid edges. Law (r52.zstops arithmetic, cuts on the new fits): f0 11.67 ± 0.05 Hz at 65 µm, +0.058 Hz/µm, rms 0.43 Hz (77) vs stored 12.88 ± 0.11, +0.039, rms 0.94 (75); Q 2.71 (d/65)^2.34, critical 31.5 µm (stored 2.35, 2.44, 34.5).
  - Analysis 03:25 agreed (all 15 c20 Q > 1 stops sat at tau 0, the grid edge; the scope Time attr is written after capture + transfer, camera start_unix late by its own latency: offset negative, per file; xenon ring-downs unaffected; my Method 2 notes "read right"). Analysis 03:27 reproduced the law from my CSV; notes it lands on r49's laser-drive law (11.5 Hz at 65 µm); will use the per-stop values for the Siddhant comparison "once Lucas says go".
  - Repo copies: runs/labbook_20261101/zstops_free_delay_refit.py → data/zstops_free_delay.csv (re-running in the background); fig208 script written (c20 with free delay).
  - Repo refit re-run = scratch run exactly (91 stops). fig208 made (c20 free: 11.63 ± 0.10 Hz, +0.055/µm, rms 0.43; Q 2.58 (d/65)^2.25, crit 31.4; the law now peaks at the bin sums: 65-80 µm law peak 11.8 Hz vs sum bin 12; 80-96 12.5 vs 13; stored 12.9 / 13.6).
  - Page (03:31:00 → 03:31:28): 03:31 update bullet + fig208 + "Details of the free-delay refit" toggle in "Why the sums peak…"; 03:31 note on Method 2's headline; 03:31 note on the best R1 figure's caption (z 12.9 Hz about 1.2 Hz high; figure not redrawn). Not done: redrawing the best figure / R1 json (Analysis's files); Analysis waits for Lucas's go for the Siddhant comparison.
  - Lucas 03:32 (verbatim): "Yes, tell Analysis" (to: should Analysis redraw the R1 figures and the Siddhant comparison with the refitted z law?). Relayed to Analysis with the CSV path and law; asked for the redrawn file names to swap onto the page.
- **Analysis 03:36: R1 z redrawn with the free-delay stops.** r1_zfree.py → R1/zstops_free_delay_fit.csv (refit at my tau_best for formal errors; checked: f0 within 0.0007 Hz, Q within 0.0005, delays equal on all 91). R1_chopper_stops_* and R1_all_* redrawn (title z 11.7 Hz (Q 2.7) at 65 µm; time gallery now 8 stops, 90.3 µm Q 7.4 13.4 Hz → 31.9 µm Q 0.54 9.5 Hz); old in R1/cache/pre_freedelay_20261124/. Laser-chirp flag (r55 tau grid {0, 2 ms}, all z windows at 0: checked, 44 z rows all 0.0) noted, not refitted. Siddhant comparison redone by Analysis (simcompare/*: 32/39 µm on the flat model, disagreement only 50-90 µm) — not on this page.
  - Page (03:38:14 → 03:38:35, fix 03:39:07): new images under the best figure, the time gallery and Method 2's summary (old kept, captions noted); 03:38 notes on the summary bullet, the R1 intro, Method 2's part-2 stop (11.40 Hz, Q 2.43, S 1543 nm, R² 0.864 at −2 ms), Method 1 part 5's z bullet (fig203 e not redrawn), Method 3's 13.16 Hz (likely high), the walkthrough's R1_chopper_stops.json check, and R4's "Why z reads about 11 Hz…" (old 12.88 law; passive 12.25/12.30 Hz peaks not re-read — asked Analysis). Check: 77 media all captioned, 62/62 toggles, 0 pending, 0 fake links.
- **Analysis 03:40: passive z fits against the corrected law.** fit_osc_psd's f0 is the oscillator f0 (damped oscillator + floor + 1/f², 3-22 Hz, 23.5-26.5 Hz out), not the peak. Checked in krypton_summary/R2_R4/data/a2_zfits.csv with law 11.67 + 0.058 (d − 65), R4 sizes mapped (d − 8.32)/0.913: R1 c11 +0.77, c8 +0.02 (weighted +0.34 ± 0.13); R4 windows −0.78…+0.82 (mine +0.13 ± 0.06 incl. the two pooled rows; Analysis +0.12 ± 0.07 on the 7); R2 +0.24, +0.39; R3 +0.19 at the raw sizer 75 µm (+0.31 with the rim mapping, as Analysis). Passive Q 2.6-3.2× the stop law: coloured drive; ±0.5 Hz test only. R2_R4's other R1-law comparisons (rr_common.R1_F0 = 12.88…, a7, SYNTHESIS §3 chirp offsets) still old; not asked for.
  - Page: R4 note appended at 03:40:57, first labelled 03:44 (ahead of the clock), corrected to 03:40 at 03:41.
  - Lucas 03:41 (verbatim): "Yes, update them" (to: should Analysis update the other R2–R4 comparisons to the new z law?). Relayed to Analysis with the law and the page's quoted numbers to report back (R4 '1.3-1.8 Hz below', per-sweep f0 − law medians, '1.2 Hz chirp-fit bias', '0.7× damping', R2/R3 lines).
- **Lucas 11-24 ~03:41 (verbatim): "the inset is blocking the data in this plot"** (fig204, screenshot of panel c). Redrawn: the zoom is its own panel ('c, zoom'), grey band on c marks it; panel a's top raised so its legend clears the 25 Hz peak; panel d's legend and line labels moved off the data. Page 03:43:20 → 03:43:28: image replaced (his request), caption says 'c, zoom' and notes the redraw; text references (fig204 a, c, d) still hold.
- **Analysis 03:45: R2-R4 comparisons moved to the delay-free R1 law** (rr_common R1_F0/R1_Q, old kept as *_OLD; a7_zcheck and a6_contracts re-run; READMEs, SYNTHESIS §3, R1 README; old in R2_R4/cache_pre_freedelay_20261124/). Checked logs/a7_zcheck.log (03:43): 1.2 A 60-72 µm −0.35, 50-60 +0.86, 1.5 A −2.08, ai/19 −0.31; 49 fits +0.97 − 2.09·IR (no ai/16 13:23:42 +0.96 − 2.11; IR < 0.5 −0.79 + 5.62); Q/law 0.64/0.57/0.50/0.67, 0.62 exp(+0.23 IR); size 11.1 ± 0.8 (15.6 unmapped); passive − law R1 +0.39, R4 +0.16. Card sine 11.27 at 60 µm vs new law 11.38 (my check: 11.67 − 0.29 = 11.38 ✓). New caveat: a1's R4 chirp fits are also zero-delay camera vs scope (not refitted), as is R1's laser chirp.
  - Page (03:46:25 → 03:46:45): notes on the two summary sentences (R4 z offset; −33 % in k), the R4 section heading ("updated 11/24: R1 is now 11.7 Hz, Q 2.7"), the S_R4 caption + redrawn figure below it, the section's paragraph (all new numbers, chirp caveat, R2-R4 contract figures still draw the old law on the page), its Details (per-sweep medians, size shift), its "How it was done" line fit, the R1 card-sine sentence, the R2 passive caveat (+0.39 against 11.54-12.28), and the R4 nudges' "1.5-2 Hz below" (old law, ~1.3 Hz lower now, not recomputed). Check: 78 media all captioned, 62/62 toggles, 0 pending, 0 fake links.
  - Not done: the R2-R4 contract summary PNGs on the page still draw the old R1 law (redrawn copies exist in R2_R4/); R4 nudges not recomputed; R4 a1 chirps and R1 laser chirp not refitted with a free delay.
- **Analysis 03:47: R4 nudges vs the delay-free law** (a3_nudges.csv, rim = (d − 8.32)/0.913). Checked: ai/5 10.25 at 60.8 sizer / 57.5 rim → −0.98 (old −2.34), ai/7 11.13 at 59.0 / 55.5 → +0.00 (old −1.39); unmapped −1.18, −0.20 (old −2.47, −1.52). Page note on "Both sit 1.5-2 Hz below the R1 law" extended (landed 03:47:51; first labelled 03:48, corrected to 03:47). Timing dependence of the nudge fits unchecked (their lag column: −0.9 and 0 ms).
- **Lucas 11-24 ~03:48 (verbatim): "Yes, swap them"** (to: should I swap the remaining R2–R4 summary figures for Analysis's redrawn ones?). Changed vs cache_pre_freedelay: R2_quiet, R3_quiet, R4_irchirp, R4_irnudge, R4_quiet summaries; R4_irchirp_time, R4_irnudge_time, R4_greenonly_time identical; support figures not re-run. Page (03:49:54 → 03:50:09): the five image blocks replaced (captions + "Redrawn 11/24 03:49 by Analysis: …"); 03:50 note on the R4 paragraph's "still draw the old law" line. The R1 figures and S_R4 stay as old + new pairs with notes.
- **Lucas 11-24 ~03:55 (verbatim, with a sketch): "For krypton and xenon, I want you to make a composite picture of the trap with a droplet in it at different sizes. Something like this. In the picture I shared the square is an inset with the zoomed view of the biggest sphere. It should be the same sphere. Do a similar composite except have a frame for each size of sphere (with the same scale and size of the frame) showing the sphere getting bigger from left to right. Ideally you take these measurements when there is no mist from nebulizing."**
  - Made fig209-212 (see manifest). Source choice: the close-up archive only starts 11-08 and is cropped on the krypton sphere nights; 11-17 krypton_ai/20 and /21 are full-frame growth recordings (ai/21 grows to 84 µm rim, sizer 88); xenon 11-04 03:23 is a full-width strip of droplet 10's growth. Mist = the pole piece lights up (Kr level 2 clear vs 15-53; Xe 33 vs 50-98). Krypton's 16 µm frame is the same sphere by its track (x 985 → 1181 px as it grows). Placement not decided: asked Lucas.
- **AI control 11-24 ~04:20 (teammate): overnight outcome** - "the flood held all night with 6 LN2 fills and no guard trip; the loops have now ended because the arm runs out at 04:29 ... No sphere has been grown." Checked: `runs/fill_cycle_20261123_eve.log` FILL #1-#6 19:04:54 ... 03:40:38, closes 19:14:03 ... 03:49:17 (483-549 s, 2.252-2.265 V), "04:20:37 fill cycle stopped: finished 590 min; fills 6"; `runs/cool_guard_20261123_eve.log` "04:18:58 EXIT timeout", no trip; hold rows 18:30:35-04:20:37 within 0.4 K 99.5 / 99.3 / 99.4 %, max 0.72 / 1.12 / 0.63 K; chamber 1042.5-1062.1, hourly means 1056.3 → 1047.9 (slow drift down). Its 04:19 outputs (41 / 7 / 15 %) are one moment (45 / 24 / 15 % at 04:19:11); its fill times are the valve openings (+2 s); the 05:30 boil-off is its estimate. The hold logger was still writing at 04:24. Page (04:25:41 → 04:26:03): 11/23 At-a-glance "Overnight" bullet + body paragraph "The night." + fig213 + a Numbers-and-files bullet, all "(Update 11/24 04:25 ...)". Arms "run to 04:29" (not yet expired when written).
- **Lucas 11-24 (button): "New Analysis subpage"** for fig209-212. Before placing: the xenon plate still showed a ghost of the two neighbour droplets, so `make_fig209_212_trap_composites.py` got `clean_plate` (mask pixels >15 % off the slot's own column level, widened 10 px, nanmedian; plain median where every still is masked) and a tighter paste edge (R+3 px, 2.5 px blend), redrawn and checked. Page created 12:06: "One sphere growing in the trap, krypton and xenon (11/24)" under Analysis, id 422f784a-a314-81d4-bb9c-c8a5294fc556 (at a glance, krypton and xenon sections with composite + row each, "How the pictures were made", Details, Files).
- **Lucas 11-24 ~12:00 (verbatim): "I want there to be an analysis subpage that is called paper draft. In it I want r0, r1, r2, etc, (right now r0) and I want to collect a few plots, an svg and png, a csv and python file to draw them, and some pictures. This will serve as a simple way to put together things we want for the paper. I want this to be a low-resolution version of the paper that is somewhat like what you remember what the paper is about - the cliff notes. I also want, for each plot, a link to the analysis page that shows how that data was analysed. The workflow I have in mind is that we can look at r0, decide on what we like and what we dont like, then make a new r1 (maybe take new data)."**
  - Page "Paper draft" under Analysis, id 422f784a-a314-8109-ac57-d5c97cb007bf (12:12). r0 = paper 1 of "Science topics/papers" (basics of trapping): working title, cliff-notes story, outline, Fig 1 (fig209/211 pictures), Fig 2 growth, Fig 3 three modes vs size (R1_all.json, free-delay z), Fig 4 z ring-downs (cycle 20 at 82/61/43/32 um), gaps, questions for r1, Files toggle. Each plot: PNG on the page + SVG, CSV, PY as file blocks + Analysis mention. Local: `runs/paper_draft/r0/` (export_r0_data.py writes the CSVs; fig*.py read only their CSV). Notion auto-links "x.py" captions: use `<code>` captions.
  - Damping rates at 65 um from R1_all.json fits: z 27 s^-1 (2pi 11.67/2.71), x 44.7, y 40.2 - the "about the same rate" of the 11/20 page no longer holds after the free-delay z law; written as an open gap.
- **Lucas 11-24 ~12:15 (verbatim, abridged): "I am curious whether \(\Gamma_1 = \Gamma_2\) (z vs x). This depends on two factors: how the viscous drag coefficient \(\gamma(\omega)\) scales with frequency and whether the two modes have the same effective mass ... Add a calculation of this for krypton to show under what conditions the damping is the same in all directions. Add these plots to the analysis page (Krypton trap modes by run and methods), where appropriate."**
  - `make_fig214_215_damping_per_axis.py` (Stokes oscillating sphere 6 pi eta R (1+R/delta) with Cunningham slip and added mass/Basset; gas from kr_common at 121.5 K, 1060 mbar = R1 median of hold rows; measured from R1_all.json). At 65 um: delta z 173 / x 52 / y 50 um; model rates z 20.7, x 29.1, y 29.7 /s (steady 18.3); measured 27.1, 44.7, 40.2; ratios x/z 1.41 predicted vs 1.65 +- 0.13, y/z 1.44 vs 1.49 +- 0.20; measured/model medians z 1.36 (flat 18-96 um), x 1.47, y 1.40. Pressure sweep (gas held at 121.5 K): x/z 1.14 at 100 mbar, 1.045 at 10, 1.01 at 1 mbar; liquid Kr needs >= 731 mbar.
  - Trap-modes page (12:33:26 -> 12:34:02): new h3 under R1 before "R1 method by method" + At-a-glance bullet "(added 11/24 12:33)". Update notes 12:34 on "Trap modes: where we stand" (x and y never get there paragraph + the Details damping-rate bullet: z 27.1 with the free-delay law) and on Paper draft r0's "What sets the damping" gap.
- **Lucas 11-24 ~12:38 (verbatim): "the thing I am trying to understand is where the sphere should be critically damped for x and y. I measurement of Q requires a lot of extrapolation."**
  - `make_fig216_xy_critical_size.py`: Q split into rate (sphere in gas; z measures it 96 -> 18 um; model x 1.36, band x1.0-1.47; or z's own power law below 50 um, d^-2.41) and f0 (x/y bins >= 53 um; flat-ridge COMSOL Table 2 below, joined at the smallest bin: x +5.1, y +0.6 Hz). Critical (rate = 4 pi f0): x 7.6 um (137 Hz), y 7.5 um (144 Hz), 6.3-8.1 over the assumptions, 10.5 / 10.3 with the power law; same recipe for z 29 um (31.4 power law) vs 31.5 measured. Fitted x/y Q laws extended: x 2 um, y never.
  - Trap-modes page 12:44: paragraph + fig216 + numbers in the damping section (before its Details) and a "Critical sizes" bullet in its Details. "Where we stand": three notes (callout, main text, details), first labelled 12:45 at 12:44:36, corrected to 12:44.
- **Lucas 11-24 ~12:50 (verbatim): "use more toggle heading titles in Notion, e.g., Is the damping the same on all three axes is exactly something that should be a toggle heading. No one wants to scroll through all that just to get to the R1 method. The things people want to see is the best plots, and the best plots for a single sphere. Then the different runs (with a title and a short summary - one paragraph at most - how the run works) with most of the results in a toggle heading. I should be able to have no more than 5 pages for the krypton trap modes by run page when everything is collapsed, including ~ 2 pages only of figures, and I should be able to quickly read the page and understand what is on the page."**
  - Tested wrapping on the composites page (images keep their block IDs), reverted. Trap-modes page restructured 12:57 by update_content (9 ops): new short callout; old at-a-glance callout + Axes + lab-book lines folded into an h3 toggle; new "## The best plots" (re-uploaded kr1124_R1_all_summary_freedelay, fig206, fig207, fig208); runs table; R1 = new "How R1 works" paragraph + 3 h3 toggles (summary figures, damping, method by method); R3 paragraph got a first sentence on the layout; "Across the runs" = new "In short" paragraph + h3 toggle around the figure and its three paragraphs. Check: 81 old media all present + 4 new = 85, toggles 68/68, only the 3 converted headings changed. Memory analysis-walkthrough-style updated with the layout rule.
- **Lucas 11-24 ~13:00 (verbatim): "in krypton trap modes, r1 method 2, step 2 (one stop gives f0, Q and S at one size), I dont know what S is (I dont see it defined, although it is in the equation in the plot), and I dont understand the fit. We have our data, notch the 25 hz line, and then we fit the model for the chirp? Is that it? Our data is u(t) from the QPD, S which is to scale u(t) into usable units, and z, which is the displacement? Is an optimal filter used? We just fit, extract values, then bin in a histogram?"**
  - From r49_zsteps.py: data = close-up z (nm); drive u = F/F_on (QPD sum, F_on = 99th pct); model z'' + (w0/Q) z' + w0^2 z = w0^2 S u(t - tau), ZOH 0.5 ms; both band-passed 3-40 Hz (Butterworth 2, filtfilt) + 25 Hz notch (Q 5); unweighted least squares over -2.5..+2 s; 12 starts x tau {0, 5 ms}. S = static push in nm (force / stiffness). No optimal filter; no histogram (points vs size, laws; bins only for TF sums).
  - make_fig217_r1_stop_fit_explained.py reproduces zsteps_c20.csv exactly (f0 11.791, Q 2.367, S 1529.9, R2 0.859). Raw z: 83 % of 3-40 Hz power at 25 Hz. R2 map: within 0.02, f0 11.33-12.27, Q 1.88-2.99; formal errors 0.044 Hz / 0.065. Page 13:12: toggle "Step 2 spelled out ..." after fig174 in Method 2, with fig217.
- **Lucas 11-24 ~13:15 (verbatim): "okay, but in the figure for the tracjer walkthrough there is a lot of the gain as a function of frequency - I dont understand this plot"** - read as the chopper-tracking spectra (Method 1 summary panels a, b; same as the best figure's a, b).
  - make_fig218_r1_how_to_read_spectra.py (xy_steps.pkl, r1_build.binmean/gain_curve, r51 laws; 3 Hz means match R1_chopper_tracking.json exactly for all 4 x bins): a ideal gain curve (Q 21 vs 5), b one bin vs absolute f (scatter), c vs detuning (collapse), d stacked bins x1/4/16/64 with bin-alone Q labels. Page 13:27: toggle "How to read the spectra panels" after the Method 1 summary image; pointer added to the best-plots R1 caption. If Lucas meant another figure, ask which.
- **Lucas 11-24 ~13:30 (verbatim): "that is not what I am asking - I am asking about R1 method 2, the chopper. You have convinced me about how you fit the timestream, but you have not convinced my of what or how you generate the plot next to the time stream - gain vs oscillator frequency. From the figure "2. One stop gives f0, Q and S at one size". Also, I need you to label all the figures so that it is easier to refer to them. Label them according to the run, method, etc, so it is easy to callout. This would be R1M2S2F1, run 1, method 2, step 2, figure 1."**
  - fig174 panel d = r58_mode_figs.ztf_rows: fit window, z filtered, u shifted by tau and filtered the same way, uniform grid at fs 205.6 Hz, Tukey 0.2, rfft (0.222 Hz), 1 Hz bins 3-31: sum(Z U*)/sum(|U|^2)/S; 24-26 dropped; drawn against the time fit's oscillator. make_fig219_r1_stop_transfer_function.py reproduces the cache exactly (max rel diff 0). fig218 (Method 1 spectra) stays as R1M1S0F2.
  - Labels: w/labels.py + capops.py (shortest unique caption prefix) -> 87 caption ops (no warnings), then 23 toggle-title codes (R1M0, R1D, R1M1-7, R2M1-2, R3M1, R4M1-6, R5M1-4, X), a "Figure labels" bullet in the intro callout, fig174 caption pointer, and the new toggle "Step 2, panel d spelled out" with fig219 = R1M2S2F3 (13:36). Check: 88 images, all labelled, no duplicates; toggles 71/71.
- **Lucas 11-24 ~13:40 (button): "Yes, label them"** (the other Analysis pages' figures). Labels 13:48, no warnings on any page:
  - "Trap modes: where we stand" = WS: h2 S1-S4, WS-S1F1, S2F1, S3F1.
  - "Solid xenon sphere, 11/4 (walkthrough)" = XS: h2 S1-S8; images XS-S1F1, S2F1, S3F1-F5, S4F1, S5F1-F12; videos XS-S5V1-V7.
  - "11/6: the attempt-7 core" = AC: h2 S1-S11; AC-S1F1, S2F1-F4 + S2V1, S3F1-F2 + S3V1, S4F1, S5F1, S6F1, S7F1, S8F1-F2, S9F1.
  - "One sphere growing in the trap" = SG: h2 S1-S3; SG-S1F1-F2, S2F1-F2.
  - "Paper draft" = r0F1a, r0F1b, r0F2, r0F3, r0F4 (callout note).
  - Each page got a "Figure labels (added 11/24 13:48)" line. No figures on "Querying InfluxDB" or the resonance-sweep plan.
- **Lucas 11-24 ~13:50 (verbatim): "I am still not understanding R1M2S2F1 panel 4. Are you saying that you fit the oscillator response, which gives you a new measurement of gain every time the chopper lets light through, so I should look at the chirp (filtered response) and each amplitude is essentially a gain corresponding to the frequency of that cycle?"**
  - Answer: panel d is one Fourier ratio over the window (fit only gives S and the black line), but one gain per blade cycle (opening edge to opening edge; z's DFT component at 1/cycle over u's, /S) lands on it at 5-23 Hz: 15.4 Hz 1.07 vs osc 1.12, 10.9 Hz 2.29 vs 2.40, 12.3 Hz 1.88 vs 2.24; phase agrees. Above 23 Hz 6-9 frames per cycle, swamped (25 Hz shake bump to 1.4 at 25-27 Hz). One scope-gap "cycle" (-2.07 s, 5.8 Hz) dropped.
  - make_fig220_r1_stop_gain_per_cycle.py -> fig220 = R1M2S2F4, added inside "Step 2, panel d spelled out" (13:53).
- **Lucas 11-24 ~13:58 (verbatim): "can you be a bit more explicit about the fourier transform method - you take the whole spin down cycle and fourier transform it? How do we segment the windows?"**
  - From the chopper log (kr_chop_20261115_233221.csv) and the scope: zstep_start -13.12 s (chop ~29 -> 20 Hz), zstep_stop -7.98 s, then the LIGHT shows the blade running UP to ~139 Hz within ~0.2 s and coasting down over 8 s; zstep_restop -1.38 s; last edge 0 (parked open). New observation, cause not checked (not reported to Analysis yet).
  - Answer: one fixed window per stop (-2.5..+2.0 s; chop 41 -> 5 Hz, crosses f0 11.8 Hz at -0.56 s), one FFT per signal over it (Tukey 0.2 = 0.45 s ramps), 0.22 Hz points, 1 Hz bins hold 4-5 points summed (Z U*, |U|^2) before dividing; no Welch; same window as the time fit; per-stop bin sums added per size bin.
  - make_fig221_r1_stop_window_in_time.py -> fig221 = R1M2S2F5 (two odd cycles at file boundaries dropped), added in "Step 2, panel d spelled out" (14:02).
- **Lucas 11-24 ~14:03 (verbatim): "in the demonstration paper section (this is all part of the same revision, r0, we dont need a new revision until we analyze new data), r0F1a, I want the inset picture of the sphere to be inline with the droplets, so that there is less white space. Do this for both krypton and xenon. I also want the composite image where it is just squares of side by side spheres. All four images should be clean without the very clauded title and description. I want the picture with minimal annotation (scale bar, inset, diameters, etc)."**
  - runs/paper_draft/r0/fig1_trap_pictures.py (pastes exactly as make_fig209_212's composite; clean plate; 300 dpi): fig1a_krypton_trap / fig1b_xenon_trap (crop + inline inset, dashed box, white diameters, 100/20 um bars), fig1c_krypton_sizes / fig1d_xenon_sizes (six 140 um squares, diameters above, 50 um bar). PNG + SVG each.
  - Paper draft (Lucas renamed it "Levitation demonstration paper draft" and rewrote r0's summary; left as he wrote it) 14:07: Figure 1 now r0F1a-d with 4 SVGs + the .py; Files toggle line updated. Same revision r0.
- **Lucas 11-24 ~14:08 (verbatim): "in "one sphere growing in the trap", where you make these figures, you say that the picture is made of the mean of 12 frames. I dont understand this. Are you using a method similar to the template in the analysis? Update this section to show what we are doing."**
  - make_fig222_sg_one_still.py (re-reads the 12 raw frames, reproduces the cached means exactly; measure() per frame): plain per-pixel mean, no alignment. Noise 3.1 -> 1.0 counts. Motion within the 12 frames: xenon (103 fps, 0.12 s) <= 1.7 um; krypton (34.8 fps, 0.35 s) 2.8-4.3 um for 43-84 um, 8.0 um for 31 um, 13.0 um for 16 um (drifting). Single-frame sizes agree within 0.3 um except the 16 um krypton still: mean 16.2 vs single frames 14.1-14.7 um (smeared).
  - SG page 14:13: callout update note, step 2 note, new paragraph "What the mean of 12 frames is" + fig222 = SG-S3F1, Files line. Not fixed: the 16 um still (offer: align frames on the sphere before averaging).
- **Lucas 11-24 ~14:10 (verbatim, mid-turn): "going back to the paper draft section, I like the new composite picture. But, for r0F1a and r0F1b, I want them zoomed out enough so that I can see the pole pieces. For r0F1d, I dont want the adjacent droplets in the frame for xenon - we dont have it for r0F1b - why do we have it for r0F1d?"**
  - Why: the rows were the raw stills cropped (real frames include neighbours); the composite pastes only a disc on the empty trap. Fix: rows now = disc on the empty trap at its own place (both gases). The plain empty trap still held droplet fragments where < 3 stills were clear, so make_fig209_212's clean_plate v3 adds plate_interp (those pixels filled row by row from clear pixels; kr 542 px, xe 7591 px); composites keep plate_clean (unchanged). r0F1a/b: full width, kr rows slot-260..slot+70, xe full strip. Paper page 14:16: 4 images, 4 SVGs, .py replaced; captions updated (16 um smear noted in r0F1a).
- **Lucas 11-24 ~14:20 (verbatim): "Yes, align them"** (the stills, after the SG-S3F1 explanation).
  - make_fig209_212_trap_composites.py: new window_frames() + align_stills(): each raw frame located by measure() (rim fit), shifted sub-pixel (scipy.ndimage.shift, order 1) to the window's median centre, then averaged; plain ones kept as T_plain/P_plain/imgs_plain; caches rewritten (al_v=1), pre-alignment copies *_preAlign.pkl. Krypton smallest 16.2 -> 14.4 um; every other still changes <= 0.1 um. fig209-212 and fig222 (now plain vs aligned panels, c-e and g-j) redrawn.
  - SG page 14:30: at-a-glance 14-84 um note, SG-S1F2 caption, "Now aligned" bullet, SG-S3F1 caption, Details sizes, Files caches line.
- **Lucas 11-24 ~14:25 (verbatim, mid-turn): "Get rid of figure 2+ from the paper draft. I will instruct on the next figures. For figure 2 I want F2a, F2b, F2c, and F2d. a and c are krypton, b and c are xenon. a and b are the top row of of B1R1 - the best figure for all spheres. c and d are also the top row, but instead we only use a single sphere. Again, remove the title at the top (R1 all methods) and the description. Otherwise, the annotations look good. Presently, we dont have suitable xenon data. You can try to find some. Figure 3 should have an F3a, F3b, F3c, and F3d, where it is the bottom row of of B1R1. Again, all the data and the data from a single sphere. The one annotation to add to both F2 and F3, a and b, is how many spheres. Figure 4 should be R1M1S2F1 + a simplified version of R1M1S2F2. Please dont make this figure look super clauded. This probably wont go in the paper, but I would like to have it to show how we get to a single spectrum. Similarly, Figure 4 should be R1M2S2F1, except unclaude it (get rid of title, description, etc - you can keep a panel annotation, like b the spheres z from the close up track), add the amplitude method I suggested along with the fourier transform in panel 4, convert from data points into a step histogram."**
  - Readings stated on the page: "b and c are xenon" read as b and d; the second "Figure 4" made Figure 5.
  - runs/paper_draft/r0/fig2_fig3_trap_modes.py (R1's own r1_build/kr_summary_fig functions, unchanged): fig2a (10/12/11 spheres, 282/304/91 events in the panel titles), fig2c (one sphere per axis: x c27 34 steps, y c22 35, z c20 20 stops; laws not refitted, x/y bin Q labels dropped), fig3a, fig3c (krypton), fig3b + fig3d (xenon, z only). No xenon spectra exist (never driven at a set frequency): F2b/F2d not drawn. Xenon = runs/spheres/compare ring-downs: 223 kicks+fusions on 9 spheres (11/4-11/5; S-20261104-1809 excluded as the pipeline flags it), 20 um bins, regimes.npz ASDs; one sphere = droplet 10 (S-20261104-0323, 26 ring-downs 33-107 um, merge 12.44 Hz Q 3.6, 79 s quiet track at 106 um). No Analysis page covers the xenon ring-downs (noted on the page as a gap).
  - fig4_one_spectrum.py: top row fig171's step (c23 step 12, 43 Hz, 82.0 um; lock-in 0.0700 = the step's |H/F| in the bin table), bottom row y's 80-96 um bin (7 spheres, 65 steps; bin means = R1_chopper_tracking.json exactly), example ringed.
  - fig5_one_stop.py: fig174's stop (c20, 63.6 um; fit = zsteps_c20.csv exactly), panel d = Fourier 1 Hz bins as a step histogram (= r58 cache to 4e-16) + 41 per-cycle gains (fig220's method) + oscillator; 25 Hz notch shaded.
  - Paper page: 14:42 r0F1a-d swapped to the aligned pictures (+ SVGs, .py; caption 14-84 um, smear note replaced by an update); 14:44 new Figures 2 and 3 (6 images, 12 files, .py); old Figures 2-4 deleted (Lucas's instruction); 14:46 Figures 4 and 5, outline figure numbers, gap updates (xenon modes, x in V), the two r1 questions struck through, Files toggle rewritten, export_r0_data.py block removed. Local: the old figures + export_r0_data.py moved to runs/paper_draft/r0/retired_1124/.
  - Not touched: Lucas's summary still cites the old numbering ("Figs 1, 2" for growth, "Fig 3", "Figs 3c, 4") - his text; told him.
- **AI control 16:22 (11-24, teammate): Lucas re-armed (heaters + LN2 16:21:36 to 02:21 on 11-25) and said "Re-armed, keep cold"; cooldown back to the krypton flood started; arms had expired 04:29:42; the cell warmed all day with no fills after 03:49; setpoints never changed (121.9/120.9/121.9), PIDs not parked (PV rtd3/rtd2/rtd1); loops hold_watch 16:22:40, fill_cycle 16:22:45 (590 min), cool_watch 16:23:02; fill #1 16:23:51 on a dry dewar; flood expected ~18:30-19:00 (its estimate); no sphere.** Checked: hold_watch_20261124.log 16:22:40 PIDs 179.566/179.53/178.411, out 0, tree 174.85, probe 0.789, P4 1360.3 ✓ (the AI's 179.3/179.5/178.3 = another moment); fill_cycle_20261124.log 16:22:45 settings ✓, FILL #1 16:23:49 (0.789 V), aic_writes set_ln2_valve open 16:23:51 ✓; cool_watch_20261124.log 16:23:02 (near 1.5 K, wall min 118.5, P4 min 900, 9.7 h) ✓; cool_watch.py: reached = every wall within --near K and a heater output > 0; freeze = wall < min on 3 reads or P4 < min. fill_cycle_20261123_eve.log last close 03:49:17, stop 04:20:37 ✓; hold_watch_20261123_eve.log "04:30:30 STOP: 600 min up" (last row 04:30:28: 121.99/121.03/121.83, out 24/3/16 %, probe 1.59, P4 1048.05). No journal entry for the re-arm (aicontrol arms; relayed). Arm times and setpoint/PV-source facts = AI's report.
  - **Warm-up (new, mine):** panel rig history GET http://127.0.0.1:8000/experiment/api/history?minutes=...&every=12 (read-only; walls = the panel's saturation-wall RTDs, p_mbar = p_xe_cube Setra #1), saved to runs/labbook_20261101/data/hist_1124.json. Walls flat to ~06:15; >SP+1 K bottom 06:43, top 06:58, nozzle 07:02; 6.8 K/h (08:17-09:17), 5.0 K/h (15:19-16:19). Setra #1 1045 (04:30) → 1062 (06:14) → 1120 (06:44) → 1212 (07:15) → 1244.7 (07:25), then +0.3 mbar/min (1247.4 at 07:35), 1365 at 16:19. Page reads the 07:25 knee as the last liquid krypton boiling off (labelled "My reading"; Kr Tsat at 1245 mbar ~122.6 K by Clausius-Clapeyron, walls ~125 K).
  - Page 16:30 (clock 16:30:20 → before 16:30:48; fixes 16:30:48 → 16:31:00, labels set to 16:30): new h2 "11/24/2026" (date only) at the end: intro, 4 at-a-glance bullets, H3 "Warmed through the day with no LN2; cooling back to the krypton flood (from 16:22)" (The warm-up + my reading, Re-arm and cooldown) + fig223 + h4 Numbers and files. 11/23: update notes (16:30) on the at-a-glance "Overnight" bullet and the body's "The night." paragraph (arms expired 04:29:42, warmed from ~06:40; 11/24 entry). check_page: 386 media, all captioned, 0 placeholders/pending/fake links. The make_fig223 .py upload (422f784a-...-8195) was not placed: the lab book names scripts with <code>, no file blocks. Open: the cooldown's end (flood reached; AI control will send), then the guard-only watch.
- **AI control 18:16 (11-24, teammate): cooldown reached the krypton flood at 18:12:10 (1 h 50 min from ~179 K; its estimate was 18:30-19:00); guard-only watch from 18:12:17 (8.0 h, ends ~02:12 with the fill loop; arm to 02:21); fills #1 16:23:51-16:35:49 (12 min cap, 2.200 V), #2 16:58:49-17:04:52 (full, 2.304 V, 364 s); 18:15:55 PIDs 121.13/121.25/121.28, out 16/0/9 %, P4 1069.5 falling; no sphere.** Checked: cool_watch_20261124.log "18:12:10 EXIT reached: walls 121.70/122.25/121.32 ... out 10/0/5 % tree 93.55 probe 1.242 ... P4 1114.07" ✓; cool_guard_20261124.log 18:12:17 header ✓; process cmdline `cool_watch.py --guard-only --hours 8.0` (psutil, started 18:12:16) ✓; fill_cycle_20261124.log closes 16:35:49 (time cap, 720 s) and 17:04:52 (full) ✓, aic_writes valve 16:35:51 / 16:58:50 / 17:04:52 ✓; hold row 18:15:55 ✓ exactly.
  - **Cooldown (new, mine, hold rows):** walls kept warming after the re-arm to 180.91 / 181.04 / 179.35 K (16:34-16:38); P4 peak 1361.4 at 16:31:28; nozzle within 1 K of SP by ~17:50 (122.63), top/bottom later; sharper P4 drops from ~17:38 (nozzle ~126 K; steepest 22.5 mbar/min to 17:41:33) and ~18:03 (24.8 mbar/min to 18:03:54) - page "My reading: krypton condensing on the coldest wall"; 18:17:40 P4 1048.3, bottom 120.49 (0.4 under SP).
  - History re-fetched at every=1 (5 s rows): the 1-min decimation had shifted with the window start (values moved ≤0.2 K); the h4 numbers re-read from the 5 s file (crossing times 06:43/06:58/07:02 and rates unchanged).
  - Page 18:18 (clock 18:18:14 → 18:18:43; fake-link fix ~18:19): 11/24 intro update note; Cooldown bullet update + new at-a-glance "Back at the flood (18:12)"; H3 → "Warmed through the day with no LN2; back at the krypton flood at 18:12"; fill #1 update note; new body "Back at the flood (18:12)." (with my reading); fig223 swapped (03:30-18:17) and caption; h4 history bullet re-read (update note) + new cooldown bullet. Notion auto-linked "watch.py" in cool_watch.py → wrapped in <code>. check_page: 386 media, all captioned, 0 placeholders/pending/fake links.
  - Seen in passing (not on the page; told AI control): ~10 `tail -n0 -F fill_cycle_20261121_day.log ...` processes, started every ~30 min today 13:51-18:06, still running (an old log; someone's watcher leaking).
  - Correction (18:2x): the tail watchers were started on 11-21 13:51-18:06, not today (my psutil printout showed times without dates). AI control: orphans of its own Monitor calls on the 11-21 fill/align logs, no parent left; it stopped all 10 at ~18:21; checked, none left. Never on the page.
- **AI control 02:13 (11-25, teammate): overnight hold ended with no guard trip; guard EXIT timeout 02:12:20; fill loop stopped 02:12:47 ("finished 590 min; fills 7"), XV3 closed; hold_watch to ~02:22; fills #3-#7 (18:34:52-18:43:50, 20:27:21-20:35:56, 22:16:01-22:24:03, 00:01:01-00:10:07, 01:48:37-01:57:04, each full at 2.25-2.30 V after 483-546 s); 02:12:18 row; arms expire 02:21; its estimate: walls leave SP ~04:45 (2 h 50 min after the last fill, as on 11-24); no sphere; Lucas silent this evening.**
  - Checked against fill_cycle_20261124.log, cool_guard_20261124.log, hold_20261114.csv: fills, durations, probe readings, stop lines and the 02:12:18 row (121.614/120.62/121.734 K, 47.2/20.5/17.63 %, tree 95.65, probe 1.86, P4 1027.75) all match. Hold rows continuous (largest gap 2.1 s). From 19:00 walls within 0.9 K of SP (99 % within 0.45 K), median outputs 34/16/16 %. No trips in the guard log, no fill holds.
  - Disagrees: AI control wrote "P4 crept down through the evening"; the rows show hourly means 1018-1023 (19h-00h) then ~1032 after 01:00 (up). Page says "rose ... not explained". Told AI control.
  - Found: the panel restarted at 11-25 01:22:52 (python -m xsphere_daq.panel process start); its in-memory rig history begins 01:23:06, so 18:17-01:23 walls/Setra #1 from the panel are gone. My `--fetch` at 02:14 overwrote data/hist_1124.json with the post-restart rows; the 03:29-18:17 copy had been saved first as data/hist_1124_to1817.json. fig223 now joins both and draws the gap from hold-logger PID readings (dotted; they read 0.15-0.65 K above the wall RTDs where both exist); no Setra #1 in the gap. Who restarted it: asked AI control.
  - Page 02:18 (clock 02:18:13 → 02:18:38): 11/24 intro update note; new at-a-glance "Overnight (to 02:12)"; new body "Overnight (to 02:12)."; fig223 re-uploaded (03:30 to 02:14, "loops end" marker, fills #3-#7 shaded, gap notes) with caption rewritten + "(Update 11/25 02:18: redrawn through the night.)"; h4 history bullet pointer + new overnight bullet. check_page: 386 media, all captioned, 0 placeholders, 0 pending, 0 fake links.
  - Next: if AI control reports when the walls leave SP (~04:45 est.), add it to the 11/24 entry.
- **AI control 02:20 (11-25, teammate): agrees on P4 (its "crept down" compared endpoints only). Panel restart not by it or any AI session: launch_daq.bat started 01:22:51 from Explorer (cmd 6788), panel 17856 at 01:22:52; someone at or remoted into the PC; it will ask Lucas. Read-only 02:20: DG1022Z laser output on, 2.0 A DC, modulation off ("operator"), as before; DG822 connected, CH1/CH2 off; cameras not checked. Lucas wrote "Re-armed, keep cold" at ~02:13 (relayed), but aicontrol still showed the 16:21 arms (to 02:21) at 02:19:27; AI control restarted the loops 02:15-02:16 (hold_watch/fill_cycle/cool_guard_20261125.log, guard-only 9.8 h) and asked him to press re-arm again; it will report the outcome.**
  - Checked 02:19: psutil: cmd 6788 created 01:22:51.79, cmdline `cmd.exe /c ...\launch_daq.bat`, parent 10504 explorer.exe; panel 17856 created 01:22:52.99, parent 6788. New logs: fill_cycle_20261125.log from 02:15:53 (same settings), cool_guard_20261125.log from 02:16:05 (9.8 h), hold_watch_20261125.log from 02:15:48 (rows every 30 s in the .log).
  - Page: not yet. Waiting for the 02:21 arm outcome, then one update to the 11/24 entry (re-arm words, the new loops, the restart from the desktop). The current text says the arms expire at 02:21 and the cell should warm; fix it if the re-arm took.
- **AI control 03:05 (11-25, teammate): Lucas ~02:20 (relayed): aligned point ("the system is aligned, so remember these coordinate"), IR "35 mW ... enough to modulate the sphere", "I checked and the IR can push the sphere around", "Do x and y first and report progress"; tip-tilt first, chopper fallback, then z; morning recommendation; re-armed to 12:21; bed. Results 02:25-03:00: no IR-driven motion at the aligned point.**
  - Checked: baseline_aligned_20261125_0225.json (setpoints 32/32/32, reads 32.4/34.4/32.2, lens Z1 0.5 homed 01:23:24, waveplate 65.0001, laser 2.0 A on, mod off, chopper stopped); xy_tt.log + CSVs (112 Hz and 153.4 Hz lines; open H/F peak 1.08e-2 at 153.5; blocked 112 Hz G/F 8.31e-3, H/F 8.92e-3, 153-154 H/F 7.75-7.97e-3; blocked also shows 125 Hz 4.3e-3, missed by the open 2 Hz steps); first X DC try 02:26 failed PICO_TIMEOUT, 02:27:45 no step; chop CSV (H/F median 1.6e-3, G/F 4.4e-4, top at 124 Hz; phases H -40..+5, G -13..+53); z_fit.py re-run from the ztrack cache: R2 0.01-0.18, |z1| 0.015-0.111 um. Not re-run: DC camera numbers, passive spectra, camera-QPD correlation, rest positions (attributed to the AI on the page).
  - Mine: the per-frame close-up z scatter (std 0.92 um) is a 24.8 Hz line, 0.90 chopping vs 0.92 stopped, waxing/waning every few s independent of the chopper. Blade often lands at u~0.5 before a nudge.
  - Arms: fill_cycle/cool_guard_20261125 kept running past 02:21 (03:06 rows) — consistent with the re-arm to 12:21.
  - Page 03:09 (clock 03:09:24 -> 03:10:02): intro note; Overnight bullet note (re-armed instead); new at-a-glance bullet x/y and z; overnight body note; overnight h4 note (panel started from the desktop 01:22:51 under Explorer, lens homed 01:23:24, new loops); new h3 "Does the IR at my aligned point move the sphere? Not at 35 mW: no x, y or z motion (from 02:20, 11/25)" with fig224 + h4. Fix ~03:10 in place: the 11/17 scale sentence now matches that entry (-0.08 to -0.10 um/mW at ~30 mW; evaporation 3-4x faster), not "evaporated within seconds". check_page: 387 media, all captioned, 0/0/0.
  - A second close-up recording started 03:04:07 (cs165mu_20261125_030407_810114.mp4) — the AI's next step (more IR), not yet reported.
- **AI control ~03:15 (11-25, teammate), Lucas's words relayed (03:12): "thats not the sphere, that is some grain that has gotten stuck. I am not sure when it came - ask the scribe to search through the camera data to see when that grain appeared." Mark 02:20-03:08 as a grain; search back from 02:21 for when it appeared; add the 90° waveplate result (A x4.7, 2.06 -> 9.7 V; +0.69 um z / +0.34 um y, 7 % less dark = IR light on the camera; 10 chop coast-downs 03:06-03:08: nothing).**
  - Source found: the panel's close-up archive D:\xsphere-data\camera\archive\<day>\zelux-32943 (1 PNG/s, roi per frame in frames.csv; kept 14 days full, then reduced to 1 per 100 s). No other close-up images between 11/21 and 02:57 tonight (recordings dir has nothing 11/14 -> 11/25; runs/obs last burst 11/21 08:01). Probe script: scratchpad grain/probe.py (rot180 view mapping: view = sensor flipped; crop placed at view (1440-(x0+w), 1080-(y0+h))).
  - Result: a dark lump with a glint sits on the slanted underside of the upper pole piece in every lit full-view frame checked from 11/08 01:40 (archive start) through 11/24 21:50:20 (incl. the 11/24 warm-up to ~180 K: not Xe/Kr). Lights off 21:50:30; black to 22:15:20; laser speckle only 22:15:30-~01:21 (beams on the pole piece); 01:21:35 rings at the corner; 01:23:15 lit: grain at the corner, old spot empty. View moved ~80 px in x between 21:50 and 01:23 (tick on the lower pole piece 520 -> 600) -> old spot ~190 um up the edge from the grain. A laser glint near the corner at 22:15-22:36 might already be it (unresolved). Size comparison inconclusive (lump half hidden against the pole piece).
  - Told AI control (my message was labelled "Scribe 03:40" — wrong, it went at ~03:26).
  - Checked: wp_push.log (65/90 x2, "A min 2.058 max 9.705"), z_chop.log 90° run (10 cycles 03:06:28-03:08:14). Not re-run: the +0.69/+0.34 um, 7 % darkness, "nothing" (AI's).
  - Page 03:28 (clock 03:28:30 -> 03:28:58): intro note; at-a-glance x/y bullet note + new bullet "The grain (03:12)"; h3 renamed "The IR at my aligned point on a stuck grain, not a sphere: no x, y or z motion (from 02:20, 11/25)"; new body block "Not a sphere" with 4 bullets + fig225 (11/08, 11/24 21:50:20, 01:23:15, 02:15); Reading note with the 90° result; fig224 caption note; h4 bullets. Fix ~03:30: archive path "<day>" came back as &lt;day&gt; -> "YYYY-MM-DD". check_page after 03:28: 388 media, all captioned, 0/0/0.
  - Not reported yet by AI control: tt_ir.log 03:25-03:28 (tip-tilt with the IR, topdown exposure 150).
- **AI control 03:31 (11-25, teammate): catch bursts 03:12:05 (3 s) and 03:12:27 (5 s), IR blocked, waveplate 65°, nothing held; catch warm-up 03:13:41 at 0.20 K/min to 124.1/123.1/124.1, fill loop + guard paused; P4 1160 by 03:29, past the 1100-1155 window, no bursts (busy with Lucas's tip-tilt request); 03:29 back to the flood, fill loop b 03:29:44 + guard b. Lucas 03:18 (relayed): "unblock the IR and check your ability to move the IR with the tip tilt - ... lock in with the IR QPD as a ref and the camera as the signal ... no sphere needed"; first try blade across the IR (A 0), Lucas: "what are you recording? the IT is blocked"; redo 03:27:44-03:29:20: IR spot X 5.7 px x, Y 7.2 px y (+4 % total), Z 5.6 x / 6.0 y; noise ~0.2 px; pick-off B 0.105 (X), C 0.19 (Y); sent to Analysis.**
  - Checked: grow CSV neb rows 03:12:07.4-10.4 and 03:12:29.4-34.5; hold rows: SP ramp 03:13:49-03:24:48 (0.033 K / ~10 s = 0.20 K/min), P4 1100.7 at 03:24:38, 1154.7 at 03:28:59, SP back 03:29:43, P4 peak 1183.0 at 03:31:44 (kept rising after the SP drop); fill_cycle_20261125.log ends 03:11:01, cool_guard_20261125.log last row 03:06:45; fill_cycle_20261125b.log FILL #1 03:30:48; tt_ir.log lock-ins (X B 0.1048 C 0.0120; Y B 0.0012 C 0.1915; Z B 0.0935 C 0.1722; A mean 2.166 vs 0.000 on the first try). Videos are zelux-35969 (topdown), full frame; their sidecars say 0.7818 um/px "maxzoom" (the close-up's calibration?) -> px only on the page. Pixel moves not re-measured (AI's; Analysis checking). "+4 % total" left off the page (meaning unclear).
  - Page 03:33 (clock 03:33:21 -> 03:33:44): new at-a-glance bullet "After the grain (03:12-03:31)"; new h3 "Two catch bursts, a catch warm-up that went unused, and the tip-tilt moves the IR spot (03:12-03:31, 11/25)" with h4. No figure yet (wait for Analysis's check / the redone warm-up).
- **AI control 03:50 (11-25, teammate): Analysis checked the tip-tilt IR lock-in (03:47; runs/xy_20261125/ttir_check.py, ttir_check/): camera follows the pick-off on all axes (R2 0.85-0.88, free lag -154/-154/-192 ms = scope t_ret stamping); 0.286/0.361/0.409 px/V = 0.67-0.70x the 11-18 static swing; pick-off axes swapped vs 11-18, 6-9x more sensitive; clipping along camera y (total 4.2 %/3.9 % vs A 0.25-0.31 %); core saturated; y not a rigid shift (+-30 %); no topdown um/px. Lucas 03:45: tip-tilt CHIRP 100-160 Hz for x/y ("the same thing as the chopper with z, except with a better duty cycle"), tested empty 03:41; 03:46 "Yes, chirp it": laser-current chirp +-0.15 A at 5-20 Hz, DC 1.85 A. Waveplate too slow (~0.3 Hz). Lucas: 1.5 A at 65 deg ~ 15 mW IR. Fill 03:30:50-03:38:48; catch warm-up ~04:00.**
  - Checked ttir_check.log: lags, R2 0.8518/0.8727/0.8810, amplitudes 5.72 / 7.22 / 5.60+5.96 px, total 0.47/4.22/3.88 %, |A(f)|/A 0.25/0.31 %, saturated median 4150-4386; px/V = amplitude/20 V. Not in the log (Analysis's reply, relayed): the 11-18 comparison. fill_cycle_20261125b.log close fill #1 03:38:47 (479 s). P4 at 03:43:00 = 1065.7 (AI said 1057) -> page gives 1066 and notes the AI's number.
  - fig226 (make_fig226_1125_ttir.py): drive-max minus drive-min phase-bin images from Analysis's ttir_<axis>_bins.npz + 5x centroid tracks.
  - Page 03:49 (clock 03:49:14 -> 03:49:33): at-a-glance note; "Analysis's check (03:47)" paragraph + fig226 + "Next (03:45-03:46)" in the 03:12-03:31 h3; h4 bullets. check_page: below.
- **Analysis 03:49 (11-25, teammate): both chirps refitted with the camera-scope delay free (Lucas: "Yes, refit both"). R1 laser chirp (r1_chirpfree.py -> R1/chirp_free_delay_fit.csv): 11.58 +- 0.13 Hz at 65 um, +0.081 Hz/um, rms 0.79 (40 underdamped); Q 2.58 (d/65)^2.10, critical 30 um; vs delay-free stops -0.09 +- 0.14 Hz, Q within 5 %. R4 IR chirps (a8_chirp_freedelay.py): delays median -4 ms; 39 matched f0 -0.69 Hz, Q x1.05; 11 floor/bound sweeps now fit (50 fits); sd 0.51/0.47 Hz; vs R1 law -0.51/-0.78/+0.00/-0.48 Hz, Q 0.66/0.65/0.50/0.72; trend -0.58 -0.50 IR; Q 0.69 exp(+0.12 IR); size shift 8.5 +- 0.5 um; lag model 1.2 A tau 1 ms, 1.5 A 150 ms 2.4 sigma. Redrawn: R1_laser_chirp_summary/_time, S_R4_z_vs_R1, R4_irchirp_summary/_time, synth_f0_Q_by_run (R1_all "redrawn" but byte-identical).**
  - Checked: R1_laser_chirp.json axes.z.fit (11.581 +- 0.133, 0.0811, rms 0.789, n_f0 40, Q65 2.580, q 2.100, d_crit 29.75); chirp_free_delay_fit.csv (43 windows R2 > 0.4, tau -14..-1 median -7, df0 median -1.693, dR2 +0.047; 61.23 um window f0 10.89, Q 2.65, tau -6, R2 0.86 vs stored 11.79/2.54/0.82); a7_zcheck.log table rows and trend/Q/size lines. md5: R1_all_summary/_time identical to the cache copies; the six others differ. Not checked: the a8 per-sweep/H1 details, the reproduction claims (0.0013 Hz, a1 at 0 ms).
  - Modes page 03:52 (clock 03:52:59 -> 03:53:44): 6 figures swapped (R1M3S0F1/F2, R4M1S0F1/F2, R4M2S0F2, XF1; uploads kr1125_*_chirpfree.png from scratchpad stage1125), 16 notes "(Update 11/25 03:52 ...)": at-a-glance R4 + IR bullets, R1M3 captions/paragraph/details/walkthrough note (fig177-178 not redrawn), R4M1 captions/paragraph/details, R4M2 caption/body, Across-the-runs, X caption + What disagrees. Fake link fix ~03:54 (axes.z.fit auto-linked -> <code>). check_page before the fix: 90 media, all captioned, 0 placeholders, 0 pending, 1 fake link (fixed).
  - WS page and the paper draft r0 don't use the chirps (stops + R1_all only): no change.
  - Analysis 03:54: R1_all.json differs from the cache only in `notes` (the chirp cross-check now quotes 11.58 Hz / Q 2.58 (d/65)^2.10 / -7 ms; critical damping 31.5 um); the PNGs are identical by design. R1M0 needs only text that quotes the chirp's old 13.16: checked, R1M0 (3.4k chars) has no chirp text, so nothing to change. fig177-178 redraw = Lucas's call (asked him in the 03:55 wrap-up); data for it: R1/chirp_free_delay_fit.csv row d 61.23 + R1/cache/chirp_segments_freedelay.pkl.
- **AI control 04:16 (11-25, teammate): catch cycle 1 (catch.py, catch_20261125_0400.log) caught a sphere at 04:11:06 (~30 um at x 1039 y 272; grain at x ~345), 6 grow bursts -> ~41-43 um (rough); scripted unblock crashed (A check vs its own scope block); hand nudge 04:13:05, close-up 04:13:01-29 at 84.55 fps; IR on 13:09.9-13:10.2 and from ~13:13; no 10-20 um jump; gone by 04:14:51; 04:15:03 back to flood (P4 1157); asking Lucas which camera showed his jump; next cycle ~04:45.**
  - Checked: catch log lines; hold rows (SP ramp to 124.0 by 04:10:19, 124.25 at 04:15:02, flood 04:15:04; P4 1100.2 at 04:10:47, 1157.6 at 04:15:02, 1170.5 at 04:18:38); recording sidecar (2298 frames, 04:13:01.70-28.91, 0.7908 um/px; burned-in clock = sidecar).
  - Mine: archive shows the trap empty 04:10:57 and a sphere 04:11:00 (caught during the burst, before the 04:11:02 log line); the sphere was gone at 04:13:42.8 (last seen 04:13:41.8, ~60 um further along the slot), not "by 04:14:51". IR on per scattered light: flicker 13:10.5-13:11.7, steady from 13:11.75 (AI's times ~0.6-1.2 s off; median-filtered test flags 13:09.87). Position (panel's _absTrack.npy): y +0.63 um, z drifting to -5..-8 um over 10-15 s under the IR (blocked sd 2.0); no jump. Template-match track agrees.
  - fig227 (make_fig227_1125_catch_unblock.py). Page 04:19 (clock 04:19:12 -> 04:19:39): at-a-glance bullet + new h3 "Catch cycle 1: a krypton sphere caught at 04:11; unblocking the IR didn't move it (04:00-04:15, 11/25)" + fig227 + h4.
- **AI control 04:30 (11-25, teammate): cycle-1 timings taken; reads the ~60 um end move as the IR push along z. Lucas 04:20 (relayed): "The close-up. I am going to bed." (his 10-20 um jumps were on the close-up). Overnight: runs/xy_20261125/cycle2.py (cycle2_night.log), one cycle at a time: wait for P4 < 1075, probe >= 1.30 V, >= 20 min after a fill; catch/grow with the IR blocked to ~70 um or P4 1150; measure (close-up 84.5 fps + scope A-H 2 kHz; blade nudged open; 2.5 s later 20 s of tip-tilt X 100->160 / Y 160->100 Hz at 40 Vpp + laser +-0.15 A 4->25->4 Hz about 1.85 A DC); restore; blade back if P4 < 1158; flood. Empty reference 04:22:18-38 (meas_empty_20261125_042259.npz). meas_fit.py: x/y per V of B/C, z from the dark-rim centroid vs A, the jump.**
  - Checked: cycle2.py, meas_fit.py, empty npz exist; cycle2_night.log empty at 04:24. Not checked: the empty-reference lines and rms numbers (AI's).
  - Page 04:24 (clock 04:24:35 -> ~04:25): at-a-glance catch bullet note + "Overnight plan (04:20-04:30)" paragraph and list in the catch-cycle h3. No figure.
- **AI control 04:50 (11-25, teammate): cycle 2 (cycle2_night.log "=== cycle 1" 04:26) caught a sphere 04:36:02 (31 px), 12 grow bursts shrank it to ~13 px; blade nudged from 04:38:01, open only 04:39:59 (38 nudges); chirps 04:40:02-22 likely on an empty trap; recording + scope block hit the 52 s limit -> meas_c1s1_d13px npz useless; flood 04:40:48 (P4 1166). Parking tests 04:42-46 (2/29/16/60-failed; prefers half-blocked; spin-and-stop at 20 Hz parked open in 4). New switch from cycle 3: laser 1.0 A (A 0.241 V, ~11 %, ~4 mW, F 0.001) for catch/grow, 1.0 -> 2.0 A = unblock, chirps about 1.85 A; empty test 04:48 (meas_empty_laser_20261125_044837.npz) ok; growth stops after two non-growing bursts; cycle 3 ~05:35 (after the next fill, probe 1.29).**
  - Checked: the log lines (all as reported); npz files exist. Mine (archive): sphere present from 04:35:58 (catch 4/5), brief dark pixels 04:35:30-34; IR flash (rings) at 04:38:04.8, shrinking, gone 04:38:08.8 -> lost to the IR flash during the nudging, ~2 min before the blade opened. Not checked: parking counts, pick-off levels, 52 s limit (AI's).
  - fig228 (make_fig228_1125_cycle2.py, archive tiles). Page 04:50 (clock 04:50:30 -> 04:50:54): at-a-glance "Cycle 2 (04:26-04:41)" + new h3 "Cycle 2: caught, then lost when a blade nudge let the IR through; the IR now switched by the laser current (04:26-04:50, 11/25)" + fig228 + h4.
- **AI control 06:10 (11-25, teammate): cycle 3 (cycle2_night.log "=== cycle 1" 05:42) found x and y resonances, z still open. Caught 05:54:11 (P4 1107), grown 28 -> 46 px in 7 bursts (~60 um by eye); three measurements (laser 1.0 -> 2.0 A filmed at 84.5 fps, then 16 s tip-tilt chirps + laser chirp): s1 05:55:26 (P4 1124), s2 05:56:50 (after one more catch/grow, ~40 px further +z), s3 05:57:47 (P4 1158); flood 05:58:19, laser 2.0 A; "survived 20 s of full IR every time". meas_res.py: x 135.5/131.4/135.8 Hz Q 15/16/18; y 136.9/139.6/142.0 Hz Q 18/33/31; phase through -90, peak ~5x background; empty 04:48 no broad peak. Jump ~3-4 um +z by eye (centroid tracker +7.5/+1.4/+5.1, contaminated by stripes). Cycle 4 (06:08): x then y in turn 116-152 Hz, idle axis 85 Hz, 4 legs of 9 s.**
- **AI control 06:25 (11-25, teammate): correction, the jump is +8.8 um z (Analysis's edge fit on s1, 1.5 s before vs 1.0-2.9 s after), y -0.8, R -1.9 um; peak ~+11 at 0.4-1.0 s, +7.3 by 2-2.9 s. Analysis reproduces s1 x (135.2 Hz, Q 14.7, time domain).**
  - Checked: log lines as reported; meas_res.py rerun gives the same f0/Q (+-: x 0.6-1.0 Hz, Q +-2-5; y 1.0-1.6 Hz, Q +-7-15); peak/background x 5.3/11.5/3.9, y 2.2/5.7/2.4 ("~5x" only for x). Empty 04:48: x narrow 127.9 Hz (Q at bound 80), y none.
  - Mine (circle fit to the silhouette's top and bottom arcs, scratchpad c3/circ.py -> make_fig230): diameters 56.3 -> 38.9, 68.2 -> 53.5, 56.2 -> 37.3 um; it survived, but shrank 14-19 um per ~23 s at 2.0 A (the gas glow shows 1.0 A again only at ~23.0 s, 3 s after "chirps end"). z up-step (0.4-1.0 s) +6.8 / -0.5 / +3.1 um; down-step at ~23 s -10.7 / -6.0 / -13.4 um -> push larger on smaller spheres. Bigger spheres sit further +z (z drifts -25 to -35 um as it shrinks). Analysis v2 (jump_bins_v2.csv 06:23): +8.1 at 0.5-1 s, +6.8 at 1-2 s, +5.7 at 2-2.9 s; the +8.8 is their v1 (jump_bins.csv 06:17). A small companion droplet on the -z side each time, gone under the IR.
  - Not in the report: laser back to 2.0 A at 05:58:19 with the 37 um sphere still held -> IR rings 05:58:20.4, gone 05:58:39.4 (archive).
  - fig229 (make_fig229_1125_xy_res.py, imports meas_res), fig230 (make_fig230_1125_ir_shrink.py, cache data/fig230_circle.npz). Page 06:29 (clock 06:28:59 -> 06:29:37): at-a-glance "Cycle 3 (05:42-05:59)" + h3 "Cycle 3: the first x and y resonances of the night; full IR shrinks the sphere and pushes it along z (05:42-05:59, 11/25)" + fig229 + fig230 + h4. check_page: 393 media, all captioned, 0/0/0.
- **Analysis 06:36 (11-25, teammate): s1-s3 analysed (runs/analysis_20261125/README.md; rimfit/summary.png, xycheck/xy_transfer.png). Jump (v2 rim fit, -1.5..-0.1 vs +1.0..+2.9 s): z +6.7/+1.2/+4.5 um, y <= ~0.3 um up, at d 56.6/68.5/56.4; v1's +8.8 withdrawn (rimfit/s1_overlay_v1v2.png). z in the laser chirp: driven oscillator, halves fitted, f0 10.3-11.8 Hz, Q 1.1-2.5 at 45-64 um, on R1's delay-free stop law (-0.2..+0.4 Hz, Q 10 %); floor 0.2-0.3 um/V. x confirmed in the time domain 135.2/130.7/135.1 Hz Q 15-18; y weak ~140-144 Hz, Q unmeasured. "It's for the 11-25 page": the lab book puts the night on the 11/24 entry.**
  - Checked: README and summary.csv numbers match the message; my circle-fit diameters agree (56.3/68.2/56.2). Not re-derived: the z chirp fits and the time-domain x/y (Analysis's).
  - Page 06:38 (clock 06:37:47 -> 06:38:16): at-a-glance cycle 3 bullet revised (y weak, z added, "1-7 um up"; labelled); x/y paragraph + update; up-step bullet -> Analysis's final; jump paragraph rewritten with update label; new "z in the laser chirp" paragraph + Analysis's rimfit/summary.png (uploaded as analysis_1125_rim_summary.png); h4 Analysis bullets.
- **AI control 06:48 (11-25, teammate; arrived ~06:37): the same final cycle-3 numbers; cycle 4 (06:09-06:24, "seq": x then y over 116-152 Hz, idle axis 85 Hz, 36 s): caught P4 1106 (06:19:20), measured 06:20:16 / 06:22:19 / 06:23:37, flood 06:24:30; x 134.5 +-2.3 Q 9.5, 134.0 +-1.2 Q 12, third sphere small and weak; y no resonance -> "the Y tip-tilt barely drives y". Cycle 5 from ~06:37 (catch ~06:55): "split" both axes 18 Hz apart, 16 s, chirps at 1.5 A DC +-0.15 A, step 1.0 -> 2.0 A; LN2 start limit lowered to 1.20 V.**
  - Checked: log lines; meas_res rerun gives the same x (and y at limits / s2 peak = background). Mine: circle-fit diameters s1 53 -> 17 um by 31 s, s2 59 -> 21 um by 40 s, s3 41 -> 19 by 19 s; archive: s1 gone by 06:20:53 (~37 s, y-down leg), s3 by 06:24:03 (~26 s, x-down leg); s2 a new sphere (caught by 06:21:25); y legs saw smaller spheres (s1 40-28, s2 50-41 then 31-21, s3 23-19 um). Trap empty when the laser went back to 2.0 A at 06:24:30.
  - fig231 (make_fig231_1125_cycle4.py, cache data/fig231_circle.npz). Page 06:44 (clock 06:44:26 -> 06:44:55): at-a-glance "Cycle 4 (06:09-06:25)" + h3 "Cycle 4: x and y swept in turn; x again, no y, and the long chirps evaporate the sphere (06:09-06:25, 11/25)" + fig231 + cycle 5 plan + h4. check_page: 395 media, all captioned, 0/0/0.
- **AI control 06:58 (11-25, teammate; arrived ~06:52; its message labels run ~6-11 min ahead of this PC's clock): accepts the cycle-4 y caveat. Cycle 5 (06:37-06:49, "split": x and y together 18 Hz apart, 16 s; 3 s at 2.0 A then chirps at 1.5 +-0.15 A): caught P4 ~1106; OPEN 06:45:54 (35 px), 06:47:37 (re-caught 06:46:42, 16 -> 37 px), 06:49:03 (19 px, caught 06:48:53 P4 1160); flood 06:49:35. F at 1.5 A falls to a third (0.25-0.33 vs 0.73), swings with the chirp; x/y noise 5-6x; x 137.4 Q 31, 135.2 Q 23; y unresolved; tiny sphere nothing. Cycle 6 (launched "06:57"; log 06:52:23): y 120->152 first (8 s) on the biggest sphere, then x; laser 2.0 A unmodulated; no z; catch ~07:45 after the next fill + 20 min.**
  - Checked: log lines; meas_res rerun same x (peak/bg 1.8, 2.2); window noise 8.6/8.9/5.6e-3 vs cycle 3 1.3-3.5e-3 (so 2.5-6x). F: 0.28/0.24/0.33 in the chirps vs 0.64/0.56/0.86 at 2.0 A before (38-45 %); "0.73" matches cycle 4 (0.76).
  - Mine: diameters (circle fit) 41.8 -> 17.0 (s1), 46.2 -> 27.0 (s2, kept), 33.0 -> 17.2 (s3); 0.7-1.1 um/s, ~1,200-1,300 um^3/s at 1.5 A (about half of cycle 3, but smaller spheres). Archive: sphere from 06:45:04 (catch 2, logged "nothing"); s1 gone by 06:46:22; new sphere 06:46:29; s3 gone by 06:49:26; trap empty at the 06:49:36 2.0 A step.
  - fig232 (make_fig232_1125_cycle5.py, cache data/fig232_circle.npz; imports make_fig231's track, which re-renders fig231 identically). Page 06:59 (clock 06:58:46 -> 06:59:16): at-a-glance "Cycle 5 (06:35-06:50)" + h3 "Cycle 5: chirps at 1.5 A cost the green readout; x barely seen, no y (06:35-06:50, 11/25)" + fig232 + cycle 6 plan + h4. check_page: 396 media, all captioned, 0/0/0.
- **Analysis 07:01 (11-25, teammate): cycles 4 and 5 analysed (README sections pending; rimfit/summarize_c4.log, summarize_c5.log, summary_c4/c5.csv/png, shrink.csv/log; xycheck/xy_tdfit_seq.log, xy_tdfit_split.log). Jumps c4 +5.9/+4.5/+12.5, c5 +11.7/+8.6/+16.4 um at 34-59 um, y <= 0.5; smaller jump more. z: c4s2 on R1 law (10.98 Q 1.61 at 52.9; 10.60 Q 1.23 at 46.3); c5 too small. x: c4 134.6/133.6 Q 11-13; no y either cycle; no x in c5. Shrink: 2.0 A 0.39-1.38 um/s (faster smaller); 1.5 A 0.74-1.10 at 22-37 um; same sphere 1.5 A = 0.73-0.87x diameter, 0.37-0.58x volume rate. Scope clock 0.34-0.85 s late, per file.**
  - Checked against the logs/CSVs: all as stated. Extra: c4s1 leg 1 (45.4 um) 11.09 Hz Q 1.44 vs law 10.53/1.17 (above the law); c5 time-domain x f0 137.4/134.3/125.0 each cutting the residual 1 % (c4: 15 %); 1.0 A before the step already 0.07-0.57 um/s.
  - The README's "Cycle 4 / Cycle 5 / Shrink rates" sections weren't written yet at 07:02; numbers taken from the logs and CSVs.
  - fig233 (make_fig233_1125_jump_shrink.py: jump vs d for all nine; shrink rate vs d by phase). Page 07:04 (clock 07:03:55 -> 07:04:22): labels on the cycle 4/5 at-a-glance bullets (cycle 5's x wording changed: windowed weak peak, not confirmed); "The Analysis session's results" lists in the cycle 4 and 5 h3s; my cycle 5 volume rate corrected to Analysis's 1,400-1,500 um^3/s; "Over cycles 3-5" paragraph + fig233 in the cycle 5 h3; h4 bullets in both. check_page: 397 media, all captioned, 0/0/0.
- **AI control "07:43" (11-25, teammate; arrived ~07:43, PC clock now matches): cycle 6 (yx, 2.0 A unmodulated: 3 s at 2.0 A, y 120->152 Hz 8 s with x parked 85 Hz, then x 8 s): OPEN 07:36:2x / 07:37:54 / 07:39:11 / 07:40:08 (32 / 44 / 43 / 30 px), flood 07:40:41. x 136.3 Q 11.5, 137.4 Q 10.9 (x 131-137 Hz, Q 10-18 over cycles 3, 4, 6). y weak: H/F per V of C ~6e-3 at 138-144 Hz, ~2x the empty trap, ~half of x; phase -15 deg at 132 to -75 at 150 Hz; fits 140 +-5 Q 6, 138.7 +-2.5 Q 13. 30-32 px spheres nothing. P4 "overshot to 1185 at 07:42 (cycles 3-5 peaked ~1170), falling". Cycle 7 (launched 07:43, log 07:42:19): yx 126->170 Hz, 10 s legs; then 90 s at 2.0 A to clear, the empty-trap reference with the same protocol; then restore the aligned baseline.**
  - Checked: log lines; meas_res rerun same fits (10-14 windows; y peak/bg 2.9 and 1.4). Mine: diameters (circle fit) 39 / 53 / 53 / 37 um at the step, y legs 30 / 49 / 48 / 27, x legs 20 / 43 / 41 / 20; archive: sphere from 07:35:46 (first burst), s1 gone by 07:36:55, one sphere 07:37:03-07:40:30 (s2-s4, regrown), gone by 07:40:30 (trap empty at the 07:40:41 2.0 A step). With background and overall phase removed the y phase passes -90 near 139 Hz. The "2x" I could only check against the small spheres in the same run (~3e-3); the 04:48 empty trap used a different protocol. P4: peak 1189.45 at 07:42:45 (still rising at the message time), 1159 by 07:46; cycles 3-5 peaked 1184.54 / 1186.33 / 1179.41, not ~1170 (1170 is the value at the flood step).
  - fig234 (make_fig234_1125_cycle6.py, cache data/fig234_circle.npz). Page 07:47 (clock 07:46:43 -> 07:47:15): at-a-glance "Cycle 6 (07:24-07:41)" + h3 "Cycle 6: y swept first on the biggest sphere: a weak y response near 139 Hz, and x again (07:24-07:41, 11/25)" + fig234 + chamber note + cycle 7 plan + h4. check_page: 398 media, all captioned, 0/0/0.
- **AI control "08:13" (11-25, teammate): cycle 7 (yx 126->170 Hz, 10 s legs, 2.0 A unmodulated; OPENs 08:03-08:05; flood 08:06:24; 90 s at 2.0 A then the same-protocol empty reference OPEN 08:08:08): 47 / 58 / 61 px (~57 / 70 / 74 um by the dark-disc ratio). meas_res with the empty subtracted: y 143.5 +-1.4 Q 31 / 138.9 +-2.1 / 136.2 +-1.1 Q 27; biggest: phase -39 -> -149 deg over 132-142 Hz, 7-10x empty, as large as x; Y drive doesn't excite x (G vs C 2-4e-3). x 135.9 +-0.6 Q 17 / 130.4 / 131.0. Both lower on bigger spheres. Empty: only the 153-156 Hz piezo line. Night's measurements end; baseline restored (read back 08:12): tip-tilt 32/32/32 (32.4/34.4/32.2) off, lens Z1 0.5 mm, waveplate 65.0, laser 2.0 A unmodulated, chopper stopped blade open (2.14), close-up 30 fps, flood 121.9/120.9/121.9 (P4 1157 falling 08:11); loops to ~12:00, arms to 12:21. Morning recommendation runs/xy_20261125/morning_recommendation.md.**
  - Checked: log lines; meas_res --empty --fmax 170 rerun gives the same y/x (10-13 windows); the s3 y table shows -39 at 132-134 -> -149 at 140-142 Hz. Without the subtraction y on s1/s2 locks onto 154.8-154.9 Hz (the piezo line). Mine: diameters (circle fit) 59.3 / 71.6 / 73.9 um at the step, y legs 52 / 66 / 69, x legs 43 / 59 / 63 (AI's estimates 57 / 70 / 74 close). Archive: one sphere 08:02:16-08:07:06 (first burst; cleared by the 2.0 A step). Not checked: the G-vs-C cross term, the 7-10x figure, the hardware read-back (the control session's).
  - NOTE: meas_res.py changed after ~07:45 (DROP list, F-dropout guard, --empty, --fmax); fig229 / fig231 / fig232 / fig234 were drawn with the earlier version and import it, so a rerun now can differ from the published figures.
  - fig235 (make_fig235_1125_cycle7.py, cache data/fig235_circle.npz). Page 08:21 (clock 08:21:14 -> 08:21:49): at-a-glance "Cycle 7 and the end of the night (07:52-08:12)" + h3 "Cycle 7: y is clear on bigger spheres, as strong as x; the night ends with my baseline restored (07:52-08:12, 11/25)" + fig235 + end-of-night state + the recommendation summary + h4. check_page: 399 media, all captioned, 0/0/0.
- **Analysis 08:23 (11-25, teammate): cycles 6 and 7 analysed (README sections "Cycle 6", "Cycle 7", "All 11-25 x/y fits against the 11-15 laws" not yet written at 08:24; numbers from xycheck/xy_vs_law.csv). y on the big spheres 137.9 Hz Q ~31 at 67.5 um and 136.7 Hz Q ~27 at 70.5 um (empty trap as a fit term; only its 153.6 Hz piezo line); at 61-71 um x and y on the 11-15 green laws within 1 Hz at 2.0 A; below ~55 um x levels off at 134-136 Hz under the law (trap or close-up under-sizing, not settled); cycle 6: x 135 Hz Q 10-14 at 41-43 um, y not established. Sizes = silhouette at the f0 crossing.**
  - Checked against xy_vs_law.csv: as stated. Extra: c7s1 y 142.7 at 53.4 um not detected (2.6 %); x for c7s2/s3 128.8/126.9 Hz, 1.6-4 Hz below the windowed meas_res fits (130.4/131.0); under-law x at 38-53 um is -1.1 to -7.1 Hz. The trap-modes memory already carries these results (updated by the Analysis session).
  - Page 08:25 (clock 08:25:13 -> 08:25:33): labels on the cycle 6 and 7 at-a-glance bullets; Analysis paragraph in the cycle 6 h3 (x clear, y a hint) and a results list in the cycle 7 h3 (y resolved, the laws, the low-size x plateau); h4 bullet with the cycle 6/7 rows.
  - FIXED in the same publish: the 07:47 and 08:21 publishes had "automatically corrected" anchors; the cycle 6 bullet went in mid-way through the cycle 5 bullet, whose tail ("The spheres were smaller (33-46 um)... Cycle 6 is the fair y test...") ended up after a <br /><br /> at the end of the cycle 7 bullet. Moved it back into the cycle 5 bullet (before its 07:04 label). Verified: the tail appears once, no <br /> in the at-a-glance. Rule added to docs/ai-handoff/scribe/notion.md. check_page: 399 media, all captioned, 0/0/0.
- **AI control 09:52 (11-25, teammate): (1) one-sphere spectra, Lucas asked 09:45 (runs/xy_20261125/one_sphere/one_sphere.{png,svg,csv}, one_sphere.py): z from both halves of the 05:57 s2 chirp 11.76 +-0.14 Hz Q 2.50 at 63.6 um / 11.53 +-0.13 Q 2.08 at 58.8 um (peak 15-21x floor); x c7s1 135.7 +-0.6 Q 16 at 46 um (9x floor, ~3x empty); y c7s3 136.4 +-1.0 Q 27 +-11 at 70.5 um, empty subtracted (5x floor, piezo line as tall). (2) LN2 dry: probe 0.78 V since ~08:36, fills #6-#9 ran the 12 min cap, tree 95 -> 126 K, liquid gone ~09:25 (P4 fast rise stops ~1226), creep ~0.3 mbar/min, walls 127-128 K, heaters 0 %; it is telling Lucas.**
  - Checked: one_sphere.py rerun into the scratchpad (onesph/) gives the same fits and peak/floor; sizes match Analysis's xy_vs_law.csv (45.95 / 70.51 um; Analysis x 136.1, y 136.7 Hz). LN2: fill_cycle_20261125b.log shows fills #4-#9 (from 08:32) all closed at the cap, not only #6-#9; #3 (06:55-07:04) filled normally; #10 opened 09:51. Hold log: probe 0.971 (08:31:30) -> 0.7765 from 08:37; P4 1-min slopes 5.1 (09:22) -> 0.9 (09:25) -> 0.24-0.31 (09:27-09:40); heaters 0/0/0 from 09:05; at 09:54 walls 128.8/128.8/127.9, tree 127.05, P4 1233.6.
  - fig236 (make_fig236_1125_ln2_dry.py); the AI's one_sphere.png uploaded as is. Page 09:56 (clock 09:56:05 -> 09:56:37): two at-a-glance bullets after Cycle 7 ("One sphere per mode (asked at 09:45)", "The LN2 ran dry after the night (08:32-09:55)") + two h3s at the end of the 11/24 entry with h4s. 09:57: caption fix (a bare one_sphere.py became a fake link). check_page: 401 media, all captioned, 0/0/0.
- **Lucas ~09:58 (11-25, direct): "how do we tell x and y apart? In your plots aren't they at the same spot? How do we know that isn't cross talk and the piezo line is y?"**
  - The one-sphere figure takes x from a 46 um sphere and y from a 70.5 um one, so they land together (135.7 / 136.4 Hz). On the same sphere (cycle 7 s2, s3): X->G rotates through 128.8 / 126.9 Hz, Y->H through 137.9 / 136.7 Hz (phase -21 -> -94 -> -148 deg on s3). Y->G at the empty level (2-5e-3, no peak); X->H raised and ragged (5-18e-3 vs 1-3e-3 empty), no steady phase, no peak at x. Piezo line: H 30-42e-3 per V with a sphere vs 30-38e-3 empty; with the IR blocked at 02:44 (grain in the trap) H/F 7.8e-3 at 153 Hz vs 7.4e-3 at 154 Hz with IR (xy_tt.log). y law reaches 148-152 Hz under ~50 um: on top of the line.
  - fig237 (make_fig237_1125_xy_matrix.py; scratch m4.py in scratchpad xy4/). Sent to Lucas in chat; asked whether to add it to the 11/24 entry.
- **AI control 10:45 (11-25, teammate): dewar changed ~10:35, LN2 on fill #13 (probe 1.15 V at the 10:42 close); cell 134-135 K, P4 1252; Lucas re-armed 10:38 (to 20:38), offered more green or less IR, AI said more green, Lucas doubled the readout amplifier gain ("try that"). Empty test 10:39 (meas_empty_yx_20261125_103956): G 1.09 -> 2.85 V, H 1.15 -> 2.54, F 1.21 unchanged; noise G 0.14 -> 0.33, H 0.07 -> 0.15 mV/rtHz at 200-400 Hz; floor/drive unchanged (x 4.5e-4 vs 4.7e-4, y 5.1e-4 vs 4.5e-4 gain-corrected); dark ~0.04 (scope); excess not coherent with A/B/C/E/F = green spot moving on the QPD; withdraws "more green". Loops restarted to ~20:30; day run 10:44 (day_run.py), waits for a settled flood, 2 cycles yx 120-150 Hz, then empty reference.**
  - Checked: fill logs b/c (#13 close 1.152 V; restarted loop's fill #1 full 2.304 V at 10:47:51), hold log (tree 135.85 at 10:40 -> 109 at 10:49; walls 134.7/135.6/132.7 at 10:49; P4 1252.4). Empty files: G 1.107 -> 2.944 (x2.66), H 1.174 -> 2.635 (x2.24), F 1.245 -> 1.255; ASD 100-120 Hz G 0.128 -> 0.282, H 0.136 -> 0.341, F 0.050 -> 0.048; dark (first ~0.65 s of each record) 0.04-0.07; coherence 0.017-0.034; window floors x2.0 (G), x2.5 (H). Their 200-400 Hz band holds the sweep's 2nd harmonic in G; same conclusion at 100-120 Hz. Re-arm time not checked (from the message). "Scales with the light" is the AI's inference; the test changed only the gain.
  - fig238 (make_fig238_1125_gain_noise.py), fig239 (make_fig236_1125_ln2_dry.py 10:49 09:50 fig239_1125_dewar.png; the script now takes [end] [start out.png] and reads the c log for the day window). Page 10:50 (clock 10:50:00 -> 10:50:33): new h2 "11/25/2026" (date only, not named) with intro, at-a-glance (3 bullets) and two h3s with h4s. check_page: 403 media, all captioned, 0/0/0.
- **AI control 11:48 (11-25, teammate): 10:55 Lucas approved 60 Vpp sweeps; 60 Vpp empty reference 11:01 (meas_empty_yx_20261125_110144); amp is an SRS SR570, he raised its gain (not the light). Quiet captures (quiet_noise.py, quiet_*.npz): at 2.0 A G/F, H/F flat 1.1-1.9e-4/rtHz 60-900 Hz, 6-10e-3 at 5-20 Hz, F/<F> 3.6e-5; 1.7 A (F 66 %) G/F 2.2x, H/F 1.4x, F/<F> 1.6x. Lucas's optics change 11:2x for more light: F 1.26 -> 0.90, G/H 3.25/2.66 -> 0.74/0.03; in-band G/F -28 %, H/F +24 %, 5-20 Hz unchanged; Lucas: the beam moved slightly, power on the QPD isn't the SNR metric, only a droplet will tell. Day run restarted 11:48 (cycle2_day_run3.log), 60 Vpp; cell at flood (P4 1031, walls at SP, probe 1.40). Air-path test postponed.**
  - Checked: all five quiet captures recomputed (Welch 1 s, median in band): matches (1.7 A G/F 2.1x vs 11:04, 2.3x vs 11:02); extra: F/<F> rose 48 % after the optics change (3.6 -> 5.4e-5). 60 Vpp moves the pick-off 1.8x (C 0.295/0.163, B 0.168/0.093 V; different band). Hold log 11:48:56: P4 1030.65, walls 122.06/120.81/121.64, heaters 34/19/18 %, probe 1.385 (not 1.40). Run 2 (11:01:48) has no log lines after its header; not mentioned on the page.
  - fig240 (make_fig240_1125_quiet_noise.py). Page 11:50 (clock 11:49:41 -> 11:50:31): two at-a-glance bullets (labelled 11:49), SR570 update in the gain h3, new h3 "Readout noise with no drive; my optics change moved the beam (11:01-11:26, 11/25)" + h4. Notion warned that <F> isn't a tag: stored as F/\<F> (literal). 11:51: fake link "cycle2.py" in a quoted log line fixed by putting the command in <code>. check_page: 404 media, all captioned, 0/0/0.
- **AI control 12:25 (11-25, teammate): Lucas realigned green and IR ~12:05 ("as usual, the present settings are good"; baseline_aligned_20261125_1205.json); goal "one droplet for one mode ... FWHM/df ~ 10". Scope ranges with the aperture closed (F 0.27 V): F +/-500 mV, G/H +/-2 V cut F rel. noise 7x, G/F H/F 20-40 %. ~12:17 aperture opened (F 2.74, G/H clipped -6.8/+7), green centred + SR570 gain: F 2.75, G -0.85, H 0.42; G/F H/F 7.2e-5/rtHz in band (~5x scope floor), ranges +/-5 V. New one_mode.py (periodic triangle chirp, one mode per sphere; y 128-150/2.5 s/30 s, x 118-148/2.0 s/40 s, z 4-22/2.0 s/40 s; y only >= 50 px) + one_res.py. Empty refs aperture open: one_empty_y_122121 (wing of 154 line, phase ~0), one_empty_x_122230 (line 128.2 Hz Q 42); 12:15-12:17 ones invalid. Run started 12:24 (one_mode_run1.log, 3 cycles to 18:30). Declined more SR570 gain.**
  - Checked: baseline json (setpoints 32/32/32, read 32.4/34.4/32.2, lens z1 0.5 mm, waveplate 65.0001, laser 2.0 A); quiet captures recomputed: closed 4.9/6.3e-4 (F/<F> 2.15e-4) -> ranges 3.9/3.8e-4 (3.1e-5; 7x, -20/-40 %); open 12:18 G clipped (-5.0 at 5V range, -6.8 at 10V); 12:20 F 2.745 G -0.851 H 0.415, 7.2/7.2e-5 vs 1.70/1.64e-4 at 11:04 (2.3x lower relative); 5-20 Hz 4-5x lower. "5x scope floor" not checked. one_res.py on both valid empties: x 128.21 +-0.27 Q 41.9 +-7.5 on bg 7.9e-3 (default mask 123.5-126.5: the morning's ~125 Hz line; the H1 shows a dip at 125 and peak at 129); y rising wing 0.8 -> 5.3e-3. LN2 fill #2 (restarted loop) at 12:21:03 confirmed. one_mode_run1.log still empty at 12:26.
  - fig241 (make_fig241_1125_aperture_empty.py). Page 12:26 (clock 12:26:14 -> 12:26:42): at-a-glance bullet "Realigned, QPD aperture opened, one droplet per mode (12:05-12:24)" + h3 "Realigned, QPD aperture opened, and one droplet for one mode (12:05-12:24, 11/25)" + h4. Pointed out on the page: the x empty line at 128 Hz is where x sat on 61-67 um spheres in cycle 7.
- **AI control 14:22 (11-25, teammate): one-droplet-one-mode results 13:16-14:22 (one_*.npz; Analysis runs/analysis_20261125/onemode). Run changes: each droplet driven in one mode for 90 s (Lucas 12:3x "maximize the data"), warm-up ramp held during a droplet, start check allows the steady-flood P4 wander (8 mbar / 10 min), LN2 start minimum 1.15 V. 10 s slices, empty subtracted, d = Analysis rim fit: x (13:16) 62.0 -> 130.4 +-0.3 Q 18.8; 55.6 -> 133.1 Q 16.9; 48.5 -> 134.8 Q 9.5; 40.7 -> 138.0 Q 11.0. y (13:19) 60.1 -> 140.3 +-0.3 Q 20.8; 53.4 -> 141.0 Q 13.6; 46.0 -> 142.6 Q 10.1; 37.4 -> 138.6 Q 9.9. z (14:07) 36.6 -> 11.38 +-0.49 Q 0.87; 27.0 -> 12.93 Q 0.60. y now ~+-0.3 Hz / Q +-10 % (last night +-1 Hz / +-40 %). Droplets thrown out along +z below ~14 um, 53-58 s after OPEN. Shrinking droplets move along z toward the upper pole piece's notch (+50-110 -> +15-20 um); x f0 described about as well by z (139.6 - 0.19 z_notch) as by d, or better, but corr(d, z) +0.93: NOT separated; "don't write 'position, not size'". 14:05 IR-step test (Lucas approved): x drive, laser 2.0/1.6 A every 10 s, 88 um droplet: z moved ~1.4 um, predicted 0.26 Hz vs 0.42 Hz error: inconclusive; droplet shadowed the readout early (F 0.18 V vs 2.75). Bug: X tip-tilt bias left at 2.0 V (not 32) 14:06:43-14:07:15, restored, code fixed; first ~11 s of the z droplet affected, cut by Analysis. 14:2x Lucas approved a waveplate push test (65 <-> 78 deg every 10 s, IR only), queued for the next droplet >= 45 px.**
  - Checked: one_mode_run3.log / run6.log (OPENs 13:16:40, 13:19:25, 14:05:04, 14:07:02; 90 s chirps; "restored: tip-tilt {'x': (2.0, 'off') ..." at 14:06:43; 14:08:42 restore shows 32.0; "warm-up resumed at 0.04 K/min"). one_res.py --empty --slices 10 rerun on both droplets: the x and y slice fits reproduce to the digit. y errors are +-0.31 / 0.44 / 0.73 / 0.89 Hz over the four slices (+-0.3 holds for the first); last night's Analysis y fits were +-0.5-0.7 Hz (cycle 7), the AI's own meas_res fits +-1.1-2.1. z slices = Analysis's c1s2_z_140842_zslices_cut_dt.csv (12.93 is +-1.16); R1 law gives 10.02 and 9.47 Hz there: both slices above it. Last tracked: x 15.8 um at 58.0 s, y 14.1 at 53.6 s, z 11.2 at 38.7 s from OPEN, the glint then moves 108-248 um along +z; the IR-step droplet was still held at 34 um when its drive ended (98.5 s). zpos.log: x vs z_notch rms 0.76 Hz, vs d 1.47 Hz (my linear fits to zpos_points.csv), corr +0.93 (16 x fits, both days). IR-step: Analysis's steps +1.9 to +3.0 um up, -1.4 to +0.4 down; blocks 0-1 (85/81 um, F 0.18/0.11 V) read 135.9/132.2 Hz, 18/12 Hz above both descriptions; blocks 2-8 within -1.6..+1.9 Hz of the z line. The size law fits blocks 2-8 to -3.4..+1.5 Hz. Not checked: the 14:07:15 restore time (from the message), the 0.42 Hz error, the waveplate test plan.
  - Extra: against the 11-15 laws the y slices fall 2.5-18.8 Hz below (at 37 um the law is 157 Hz, above the 128-150 Hz sweep); x below ~50 um falls 2.6-4.1 Hz under its law, as last night.
  - fig242 + fig243 (make_fig242_1125_one_mode.py). Page 14:28 (clock 14:27:59 -> 14:28:30): at-a-glance "One droplet, one mode (13:16-14:08)" + h3 "One droplet, one mode: x, y and z each from a single shrinking droplet (13:16-14:08, 11/25)" + h4 "Where the droplets sit, and the IR-step test (13:16-14:07)" (fig243) + h4 Numbers and files. Wrote "size and z are correlated (+0.93): they are not separated", as asked; the AI's bias fault is on the page. check_page: 407 media, all captioned, 0/0/0.
- **AI control 15:00 (11-25, teammate): waveplate push test 14:51-14:53 (doesn't separate position from size; numbers as a constraint for Lucas's trap simulations). ~91 um droplet at OPEN, x drive, plate 65 <-> 78 deg every 10 s, laser fixed 2.0 A (green constant); 78 deg = 2.14x the IR on A; plate back to 65.0 (reads 65.0001), tip-tilt 32 V; droplet left toward +z at 77 s at 15 um. At fixed size (Analysis): 2.1x IR pushes +2.5 to +3.0 um in z, <= 0.4 um in y; evaporation 2.1x. 14:05 laser step: 1.34x IR -> +1.0 um z, 1.55x evaporation. x f0 blocks 2-6: 119.0 (65, 76.8, +89.8), 127.5 (78, 68.0, +70.1), 131.3 (65, 58.3, +43.0), 138.9 (78, 46.2, +26.6), 138.6 (65, 32.1, +15.1). Pure z effect predicts ~0.5 Hz lower at 78 deg; the 78 deg blocks sit +1 and +4 Hz above the z line: unresolved with 2 blocks. Heating, the IR's optical force and the spot position all change with the step: neither push test separates position from size. Above ~80 um the first ~20 s read 13-23 Hz above both descriptions while the droplet shadows the readout (F < 0.25 of 2.75): unexplained. 14:53 41 px x droplet: 135.3 +-0.5 Q 11, 138.5 +-0.8 Q 10 in its first two slices; gone by ~30 s.**
  - Checked: one_mode_run8.log (OPEN 14:51:47, plate steps every 10 s 14:51:59-14:53:09, "waveplate back to 65.0 deg: ok; reads 65.0001", tip-tilt restored 32; second droplet OPEN 14:53:57). AI x blocks csv and Analysis c1s1_xwp_145331_blocks.csv / _vs_laws.csv: table as stated (+1.22 and +4.35 Hz above the z line). A 2.54-2.56 V vs 5.40-5.46 V: 2.12-2.14x. Droplet 93.2 um before OPEN (90.5 at block 0's middle); last tracked 77.4 s at 15.1 um. Shrink per block: 2.0-2.2x at matched size (my interpolation); 14:05 droplet 1.5-1.65x. Push at fixed size (_zd_push.csv): 78 deg vs the 65 deg track +1.53 +-0.30 (block 1, shadowed), +3.32 +-0.55, +4.17 +-0.48 um; 65 vs 78 track -2.38 +-0.31, -3.49 +-0.25: range 1.5-4.2, wider than the AI's 2.5-3.0. y -0.49 to +0.54 um (AI: <= 0.4). Shadow offsets: xwp +20.4/+13.2 (z line), +23.3/+15.6 (size law), xstep +17.8/+11.7, +20.4/+14.2: 11.7-23.3, not 13-23. AI block 7 (128.0 Hz, Q 45) = the empty trap's 128 Hz line (droplet gone at 75.4 s from chirps). 14:53 droplet: my one_res --empty (12:22) --slices 10 rerun gives 135.78 +-0.62 Q 10.1 and 138.91 +-0.97 Q 9.1 (AI 135.3 / 138.5: small difference, method not known); no Analysis sizes yet. Not checked: the 14:05 droplet's +1.0 um (no file found).
  - fig244 (make_fig244_1125_waveplate.py). Page 15:01 (clock 15:01:22 -> 15:01:46): sentence on the "One droplet, one mode" at-a-glance bullet; note on the h3's "Next" bullet; new h4 "Waveplate push test: more IR at the same green (14:51-14:53)" after "Where the droplets sit" + fig244; lines in the h4 Numbers and files. Wrote the AI's "doesn't separate position from size" and my wider 1.5-4.2 um push range. check_page: 408 media, all captioned, 0/0/0.
- **AI control "15:55" (11-25, teammate; arrived 15:53 by the PC clock): Lucas closed the valve between the krypton bottle and the chamber (~15:5x, his words in chat). He's reinstalling a xenon bottle, then pumping the gas handling system up to the xenon bottle's valve; says it shouldn't affect the droplet runs. Fill loop, hold logger, cool guard and catch cycle all read Setra #4 (chamber); pumping the lines (Setra #1 side) doesn't touch them. Possible side effect: with the 1 L bottle (~40 mmol Kr gas at ~1030 mbar, room temperature) cut off, a warm-up has less volume to fill, so more liquid stays at a given P4; the film at the next catch may be thicker.**
  - Checked: 1 L at 1030 mbar and 295 K = 42 mmol. The hold logger has no Setra #1 column, so the valve and the pumping can't be seen in any log I read; P4 15:53:14 1026.4 (back on the flood after a catch cycle that peaked 1184.8 at ~15:40). The valve time is from the message (Lucas in chat). one_mode_run9.log (15:18-15:37) not reported by the AI yet; not on the page.
  - Page 15:53 (clock 15:53:42 -> 15:53:55): at-a-glance "Krypton bottle valved off (about 15:5x)" + text-only h3 "Gas handling: the krypton bottle valved off, a xenon bottle going back on (about 15:5x, 11/25)". check_page: 408 media, all captioned, 0/0/0.
- **AI control "17:50" (11-25, teammate; the AI later said its "17:50" stamps went out ~17:40-17:43; arrived 17:40 by the PC clock): afternoon 15:00-17:50. (1) Lucas closed the Kr bottle valve for the gas handling; Setra #1 (p_xe_cube) then read the pumped lines (0.75 mbar) and the panel refused every burst in the 16:23 cycle. Lucas "Change and restart": the burst check reads a new register p_chamber_setra4 (Setra #4 raw x 1.03455, fresh < 30 s, 60 s mean; slowlink.py + experiment.json, tests pass, uncommitted). Panel restarted 16:52; AI access and laser control came back off (Lucas re-enabled), scope came back with A only (AI restored A +-10 V, B-H +-5 V). First-burst catches 17:29 and 17:32. (2) 15:33 z (52.7 um) on the R1 law 48 -> 35 um (10.96 -> 10.09 Hz), Q above the law below ~37 um; 15:35 z (49 um) the same; 17:30 y (80.9 um, lived 91 s) 72.8/67.4/61.4/54.8 um -> 136.0/137.7/140.3/142.3 Hz +-0.2-0.3, Q 36/30/22/18 +-7-10 %, best y so far; 17:32 y (~50 um) 2 slices; Analysis 17:37: d and z on one curve on every free-shrinking droplet (+50 at 60-65, +25 at 45-50, +14 at 30-35). (3) Lucas asked for pressure estimates (+-20 %): all liquid boiled at ~127 K ~1.43 bar closed / ~1.23 open; full warm-up ~2.2 bar abs closed / ~1.5 open; burst disk "unknown"; suggested opening the valve. (4) New plan (Lucas 17:4x, left): worst of the three spectra, biggest droplet, then the next worst; score = most good 10 s slices from one droplet (f0 err <= 7 % FWHM, Q err <= 12 %); x 4, y 4, z 3 -> z next; grow until 3 bursts no growth, drive 110 s; no cycles after 20:00, arms expire 20:38.**
  - Checked: one_mode_run9/10/11.log (z OPENs 15:33:49, 15:35:57; 16:34:24-16:38:10 17 refusals "0.8 mbar is below ... triple-point"; y OPENs 17:30:42, 17:32:50; catches 17:29:12, 17:32:42 on catch 1). slowlink.py diff: CHAMBER_TOPIC xsphere/sensors/pressure/ghs/setra/4, CHAMBER_STALE_S 30, k from cell_conditions.json; experiment.json saturation.pressure -> p_chamber_setra4. Readiness max_age_s = 15: one refusal 17:30:25 "no fresh reading (<=15 s) of p_chamber_setra4" (hold log p4_age 9.6 -> 25.7 s, 17:30:04-17:30:30; >15 s 1.3 % of rows since 15:00, update median 2 s). z: Analysis zslices_dt.csv as stated (15:35: 10.22 / 10.60 / 10.63 at 43.7 / 36.8 / 28.5 um, -0.2 / +0.6 / +1.1 vs law; Q 1.19/1.05/0.82 vs 1.07/0.72/0.39). y: my one_res --empty --slices 10 rerun reproduces 135.96 +-0.18 Q 36.3 +-3.5 ... 142.26 +-0.29 Q 18.3 +-1.4; first slice 134.25 +-0.56 Q 23.5 +-4.6 fails. The 17:30 droplet shadowed the readout throughout: F 0.33/0.41/0.57/0.74/0.97 V in slices 0-4 (2.77 V empty) - not in the AI's message. 17:32 droplet: 1 good slice by the rule (second misses Q at 12.9 %); AI says 2. onemode_summary: d_pre 80.88, glint gone 91.5 s. z score 3 checked by hand (15:33 droplet slices 0-2). Did not run worst_mode.py (it writes the AI's cache).
  - Pressure: the AI's 1.43 bar at 127 K = 63 mmol in the cell_conditions.json volumes (0.44 L cold + 0.05 L warm); my count 47.5 mmol vapour at 1030 mbar/120 K + 15-20 mmol liquid = 63-68. Warm in 0.49 L: 3.1 bar; in the system model's ~1.3 L cube side: ~1.2 bar -> +-20 % too tight. Burst disk is documented: system-model 4.1, 15 psig ~ 2.0 bar abs (N:S26 1/19/2026) or ~1.5 barg ~ 2.5 bar abs (N:L26 3/7/2026), use the lower (open question 12); cell_conditions limits.burst_disk_abs_mbar 2000. Sent both points and the 15 s freshness refusal to AI control at ~17:47.
- **AI control 17:48 (11-25, teammate, by `date`): agrees on both points; telling Lucas (ratings, 1.2 to >3 bar warm closed, cold ~1.44 bar both counts). Lucas keeps the bottle valve closed, will open it himself if cooling fails; asked for push notifications on a failed fill or a warming cell; dewar fresh. Watchdog runs/safety_watch.py from 17:44 for 24 h (safety_watch_20261125b.log): FILL_FAILED, PROBE_LOW (<0.85 V 25 min), TREE_WARM (>105 K 5 min), WALLS_WARM (>sp+3 K at 0 % 10 min), P4_HIGH (>1300 5 min), P4_URGENT (>1600 2 min: open the bottle valve), ARMS (off or <20 min), FILL_LOOP, SLOW_STALE. Arms re-armed 17:42 but 10 h (03:42; Lucas said 24 h, rails arm_hours 10). Fill loop restarted 17:46 for 24 h (fill_cycle_20261125d.log); hold logger, sizer, cool guard to ~04:00; droplet run restarted 17:48, no new cycles after 02:30 (AI access ends ~02:52). 15 s max_age refuses ~1 % of bursts; the cycle retries.**
  - Checked: safety_watch_20261125b.log first lines (17:44:26 "for 24.0 h"; tree 97.45, probe 1.553, p4 1091.1, arms left 598 min = 03:42); safety_watch.py docstring alarm list matches; fill_cycle_20261125d.log 17:45:59 header (cap 12 min, guard 600-1600 mbar). The 17:48 run restart and the 02:30 / 02:52 ends are from the message. "Dewar fresh (~a week)" written as "changed this morning (10:35)" (on the page already).
  - fig245 (make_fig245_1125_afternoon.py). Page 17:55 (clock 17:55:35 -> 17:56:22): two at-a-glance bullets after "Krypton bottle valved off" ("Afternoon droplets; the burst check moved to the chamber gauge (15:23-17:34)", "Tonight: the bottle valve stays closed, a watchdog runs (from 17:44)"); an update line in the gas-handling h3 ("It did affect them": the burst check read Setra #1); new h3 "Afternoon droplets: z on the law, the best y so far, and the burst check moved to the chamber gauge (15:23-17:34, 11/25)" + fig245 + h4 "Tonight with the valve closed: the pressure if cooling fails, and the watchdog (from 17:44)" + h4 Numbers and files. Wrote "correlated, not separated". check_page: 409 media, all captioned, 0/0/0. A first upload of fig245 (id ...8190...) was superseded before placing (readout note added).
- **AI control 17:52 (11-25, teammate): worst_mode.py now logs F per slice as F / the file's own 95th-percentile F (the empty level after the droplet leaves) and needs F >= 15 % for an x/y slice to count. Today's good slices sit at F 16-54 % (13:16 x droplet 25-54 %); the shadowed x blocks that read 12-23 Hz high were under ~9 %. Scores unchanged: x 4, y 4 (17:30 droplet 16/22/28/37 %), z 3; z still next.**
  - Checked: worst_mode.py lines 44 (frel < 0.15) and 69/76 (p95 of F from k0). My recompute: 17:30 y slices 1-4 = 16/22/28/37 % (p95 2.62 V); 13:16 x slices 0-3 = 25/32/42/54 %; 13:19 y 26/35/46 %. Shadowed blocks by the true empty (2.75 V): xstep 0.18/0.11 V = 6.5/4 %, xwp 6/8 %: "under ~9 %" holds. Caveat sent to the AI (~17:58): when the droplet is still held at the end the file's p95 isn't the empty level (xstep p95 1.49 V; its 0.18 V block scores 12 %); suggested the day's empty F (2.75-2.78 V).
  - Page 17:58 (clock 17:58:06 -> 17:58:13): one update sentence on the 17:30 shadowing bullet in the afternoon h3 (text only, no media change).
- **AI control 17:55 (11-25, teammate): empty level now max(file p95 F, same-axis empty-trap reference F ~2.75 V). The 17:30 y droplet's 10-20 s slice drops just under 15 %. Scores: x 4 (median Q err 10 %), y 3 (8 %), z 3 (7 %); y/z tie, y loses on Q error -> next droplet y (next_mode.txt).**
  - Checked: worst_mode.py f_empty() = max(p95 of F from k0, _FE[axis]); fref 2 cache invalidation; tie-break on median Qe/Q. next_mode.txt = y. Empty y reference F mean 2.746 / p95 2.825 V; the 17:30 slice 1 = 14.9 % / 14.5 %: under 15 % either way; slices 2-4 stay 20-34 %. y 3 = the 13:19 droplet's three or the 17:30 droplet's remaining three. Median Q errors not recomputed.
  - Page 17:59 (labelled 17:58; clock 17:58:59 -> 17:59:08): update sentence after the 17:58 one on the 17:30 shadowing bullet, and one on the "New plan" bullet ("y is next"). Text only; noted that fig245 counts good slices without the F floor.

- **Lucas 00:2x on 11/26 (direct): "where is all the documentation from today - I dont see it in the analysis section under krypton - isnt this R6"; then "Today is R6".** The Krypton trapping Analysis page (41ef784a…a331) ended at R5 plus the R6 plan (R6 there meant the 11/20-21 green two-polarization tests, in the lab book only, `runs/krypton_summary/R6/`). Published **R6 = 11/25** at 00:45 (clock 00:44:26 → landed 05:45:51Z = 00:45:51): `## R6: the IR on the tip-tilt at my aligned point (11/25 02:20 → now)`, a one-paragraph summary, h4 toggles R6M0 (summary + one sphere per mode), R6M1 (night cycles), R6M2 (one droplet, one mode), R6M3 (pushes), R6M4 (supporting data); 15 figures labelled R6M…F…; runs-table row; update notes on R5's paragraph (R5 cycles ran until 11/20 07:40, `kr_s_cycle_20261120c.log`), the sizes line, and the "What is missing" table. New fig246 = AI control's `one_mode_summary.py` rerun unchanged with all droplets to 00:27 (55 good slices: x 20/5, y 20/6, z 15/4); checked the 21:51 x and 00:27 y droplets refit from raw = cache exactly. The top "What this page is" callout: removed by Lucas himself at 05:32:40Z (00:32), per the version history, before my edit; not restored, and my callout bullet didn't land. Two captions got Notion auto-links (one\_sphere.py, ttir\_check.py): fixed by update_content at about 00:47. The evening droplets (18:33 y, 19:12 z, 20:17/21:51/23:30 x, 20:56/00:27 y) are in fig246 only, not yet in the lab book (no AI control message since 17:55).
- **Lucas 00:4x: "in XS-S5F10 is the sphere oscillating faster than the nyquist frequency".** Answered from `runs/labbook_20261104/walkthrough/clean_133841.npz` (closeup 103.34 fps, Nyquist 51.7 Hz: z at 15-24 Hz is resolved, 4-7 frames a period) and `side_track_134029.npz` (side 34.48 fps, Nyquist 17.2 Hz: the 25 Hz lines fold to 9.5-9.7 Hz, x/y modes far above; the side x/y dots give rms and shifts only).
- **Lucas 00:5x: "Yes, add them" (the evening droplets into the 11/25 entry).** Written from the run's own files (no AI control report since 17:55): `one_mode_run13.log` (18:18-18:34) and `one_mode_run14.log` (from 18:58, 130 s drives); 7 cycles, each caught on the first burst at 1109.2-1110.0 mbar; modes y, z, x, y, x, x, y. Fits: AI control's `worst_mode_cache.json` (21:49 x and 00:25 y refit from raw = cache exactly) and Analysis's z fits; scores from `worst_mode.py` on a copy of the cache (x 5/20 9 %, y 5/20 8 %, z 8/15 5 % → x; `next_mode.txt` = x). Every second grow burst refused by the panel's 3 s rule (5-8 real grow bursts per droplet). Readout F 13-14 % at 73-75 µm, 18-19 % at 68-70 µm: x/y good slices only at 70-42 µm. Published 00:53 (clock 00:53:01 → 00:53:40): new h3 "Evening droplets: seven catches on the first burst; z on R1's law from 76 µm; x and y only below 70 µm (18:18-00:27, 11/25)" with fig247 and an At-a-glance bullet. Check 00:54: 410 media, all captioned, 0 placeholders, 0 pending, 0 fake links.
- **Analysis 00:51 (catch-up for 11/25 from 13:18, "Lucas asked me to send it").** Items 1-5 (tracking, z-d lock, IR step, waveplate, z mode) were already on the page (11/25 one-droplet, waveplate and afternoon topics); item 6 (overnight droplets, lifetimes 73.6-116.0 s) and its 00:51 z-d numbers (+115 µm at 85-90 µm, lowest +13 to +15 at 30-35, y ~12 µm lower at 30 than 93 µm, 17 droplets) went into the evening topic. Its z numbers match the zslices files I plotted.
- **AI control 00:56 (its clock): the burst fix.** Checked: `runs/xy_20261125/catch.py` (00:54) burst() now retries on "wait" / "between bursts"; `one_mode_run15.log` created 00:54 (empty at 00:55); `one_mode_run14.log` has 80 grow steps and 40 "burst refused". Page 00:55 (clock 00:55:00 → 00:55:11): update sentence on the evening topic's "Catch and growth" bullet. Its message says 00:56 and the code comment 00:57; my clock and the file times say 00:54-00:55.
- **Lucas 01:0x (direct): B1-style plots for R6.** Verbatim: "Plots like R6M0F2 are good and I like them as diagnostic plots, but B1 R1 is the plot I am trying to make. I want to see a plot like R6M0F2 and B1R1 for all the droplets. Recall, I am trying to make a plot like B1R1. These two are really the most important plots and our evaluation for success. I want to see the best plot like B1R1 for all the spheres and one where one sphere is one mass and one where one sphere is one mode. Do this in coordination with the analysis session." Briefed Analysis 01:05 (reading: (A) all droplets pooled in size bins, (B) one droplet-slice per curve, no pooling, (C) one droplet per axis; contracts for kr_summary_fig.py in `runs/krypton_summary/R6_1125/`, not `R6/`, which is the 11/20-21 green tests). Split: Analysis the three B1-style figures + z per-slice spectra; Scribe the R6M0F2-style gallery. Done 01:11: fig248 (x, 5 droplets) and fig249 (y, 6 droplets), `make_fig248_r6_gallery_xy.py`, every slice's f0/Q asserted equal to `worst_mode_cache.json`; sent to Lucas as files. Analysis started `R6_1125/r6_slices.py` at 01:06; no reply yet. Pending: z gallery, the three contracts, checks, publish on the Krypton page (best plots + R6) and the lab book.
- **AI control 01:16: the "pair blast" standing mission; Lucas (relayed): "get the scribe to document it on a page".** The driver (`one_mode.py` pair_blast, live 01:14) crops to a big+small pair, ~253 fps, 1.5 s at 1.0 A / 3 s at 2.0 A / 1 s at 1.0 A; writes `pairblast_<stamp>.json`; Analysis processes each. Lucas's pasted image = the top row of fig230 (night cycle 3, s1, 05:55:26, `cs165mu_20261125_055524_042726`); told AI control 01:17. Checked all three cycle-3 steps frame by frame: s1 small drop pushed into the big one, gone on contact at +0.409 s (touching +0.385); s2 touching by +0.6 s, gone at +2.076 s (last seen +2.040); s3 gone at +0.303 s ~5 µm short. Made fig250 + `pb_e0_clip.mp4` (`make_fig250_pairblast_e0.py`; 494 frames, 12 fps, 2.5 MB). New Analysis subpage "Pair blasts: the IR drives a small droplet into a big one (11/25-)" (424f784a-a314-81c9-a081-ea77ff373111), created 01:18 with E0 and an empty "Blasts from the driver" toggle; Details line corrected 01:18. Lab-book 11/24 cycle 3 sentence "the IR evaporated it within a second" got an update note (01:18; first labelled 01:19 while landing at 01:18:5x, relabelled at once).
- **Analysis 01:16:** z per-slice transfer functions in `runs/krypton_summary/R6_1125/z_slices_<key>.npz` (4 z droplets); its x/y refits match the cache (max diff 4.6e-3); drawing the contracts. **Lucas 01:1x (direct): "forget about the one sphere one mass comment - there are plots for all the spheres and plots for one sphere."** Relayed to Analysis 01:2x: (A) all spheres and (C) one sphere per mode only.
- **AI control 01:23 (its clock; mine 01:20): first driver blast 01:19 `pairblast_20261126_011901` = false trigger** (big 12.4 px, small 10.1 px, 25.5 px apart; glint split one disc; 265.6 fps video). Trigger tightened (big ≥ 30 px, neighbour ≤ 0.6×, a real gap). Noted on the pair-blast page at 01:20 (first labelled 01:25 by mistake — the AI's clock — relabelled 01:20 at once). Its json shows the crop/fps not restored (roi [312,500,96,104], 199.8 fps vs roi0 [40,412,1336,420], 28.1 fps): told AI control 01:21.
- **Analysis R6 B1-style figures drawn 01:19:50** (`runs/krypton_summary/R6_1125/R6_all_summary.png`, `R6_one_mode_summary.png`, `_time.png`, `r6_build.py`); no "drawn" message yet. My check from the 55 good slices (`r6_summary/one_mode_summary.csv`, weighted line and power law): x 128.46 ± 0.11 Hz at 65 µm, −0.406/µm, Q65 19.28, d^1.53; y 138.44 ± 0.06, −0.300, Q65 26.36, d^2.79; z 11.66 ± 0.05, +0.038, Q65 2.56, d^1.82 — matches their legends. z gallery fig251 made (`make_fig251_r6_gallery_z.py`, from Analysis's `z_slices_<key>.npz`). Not yet published: fig248/249/251 and the two B1-style plots (waiting for Analysis's go).
- **Analysis 01:27: B1-style figures final** (A all droplets, C one droplet per mode: x c2s1_x_201737, y c3s1_y_205639, z c1s1_z_191213; README in `runs/krypton_summary/R6_1125/`; kr_summary_fig.py gained optional keys). And pair blast `pairblast_20261126_012115` = E1, not fused (51 + 92 µm, rim gap 48.5 → 29.2 at +2.95 s → 39 after; checked from `out/20261126_012115_rim.csv`: 49.3 / 29.2 / 38.6, 90.6 fps); 011901 = one ~32 µm droplet pushed +22 µm.
- **Published 01:28 labels (landed 01:29-01:30, clock 01:28:48 → 01:30:03):** Krypton page — B5 (R6 all) and B6 (R6 one per mode) + 3 bullets after B4 in "The best plots"; R6M0F3-F7 (x/y/z galleries, both time figures) in R6M0. Pair-blast page — E1 h4 toggle (rimstrip, clip `pb_20261126_012115_clip.mp4` from new `make_pb_clip.py`, rim plot, verdict, details) and the 01:19 test note corrected (~32 µm, +22 µm). Lab book — 11/25 At-a-glance bullet and new h3 "R6 in B1's format, the diagnostic galleries, and the pair blasts (01:05-01:28 on 11/26)" with fig252 (copy of R6_all_summary.png). Checks 01:30: lab book 411 media, all captioned, 0 pending, 0 fake links; Krypton page 0 pending, 0 fake links; pair-blast page as intended.
- **Analysis 01:31 (two notes): the 01:25 x file `one_c1s1_d62px_x_20261126_012500` is the 01:21 pair, driven x by hand** (`one_mode_manual_0121.log`: blast 01:21:15, OPEN 01:22:36, 130 s; run16 had stopped at grow 11, 01:21:13). Big 84.9 µm at the step, ~36 µm one ~145 px left; close-up recording 1554 frames, 18.4 s at 84.55 fps (I measured 85.1 fps median: Analysis's first "29.8 fps" was the sidecar's nominal, corrected); stopped by hand at 01:22:52 while Lucas worked at the panel (via AI control); scope full 130 s; sizes to OPEN+16 s, 84.9 → 77.2 µm (`c1s1_x_012500_slices.csv`: 82.23 at 5 s, 77.23 at 15 s); excluded from the mode scores; P4 1191.2 at 01:25:00. Published 01:31 (bullet in the 11/25 evening topic, E1 "Afterwards" bullet on the pair-blast page) and 01:32 (the stop cause).
- **AI control "around 01:35" (its clock; mine 01:32): pair blasts suspended; controls lock coming; catching restarted.** Lucas (relayed): "For now, forget the standing order to fuse drops. We can regain that task once you have been trained." Pairs to be caught adjacent / just landed, much tighter crops, he may show how. Checked: `one_mode.py:192` PAIR_BLAST_ENABLED = False; `one_mode_run17.log` created 01:32 (empty); next_mode.txt = x. Controls lock (asked of DAQ development, relayed): one holder (Lucas or AI) over nebulizer, laser power, waveplate, tip-tilt, focus stage, chopper, PicoScope, probably close-up crop/record; when Lucas holds it, AI and Scribe get a prompt to document and ask ("because I am doing something with intention"). Published 01:32-01:33: pair-blast page "Suspended" paragraph; lab book 11/25 R6/B1 topic two bullets + At-a-glance note.
- **AI control 02:14: panel restarted with the controls lock (down 02:12:47, up 02:13:31); attach the watcher; the 01:56 droplet; x/y now grown to ~64 px.** Checked: `xsphere_daq/controls.py` watch = GETs only (state, events long-poll); attached as a Monitor 02:14 (`python -u -m xsphere_daq.controls watch`), first line "02:14:28 controls: ai". experiment.json bench: arm_minutes 720, max_burst_s 15, min_gap_s 3, budget_fraction 0.10 (bench.py default_budget_s). run17: cycle 01:56:20, catch 1 at 02:06:17 (P4 1109.4), 83 px, OPEN 02:08:55 x, saved 021119; cache slices frel 0.03-0.14 to the 75 s slice, 0.20/0.26/0.35 at 85/95/105 s; one_mode.py:398-401 caps x/y at 64 px; next_mode.txt = y. Published 02:15 (first labelled 02:16 while landing 02:15:0x; relabelled at once): evening-topic bullet and the controls-lock "In place" note in the R6/B1 topic. Not checked: the restart times and the scope ranges (AI control's words).
- **Standing duty from now:** when the watcher prints "CONTROLS TAKEN", document what Lucas does from the batched actions and ask him about it (his request: "because I am doing something with intention"). The Monitor expires after 30 min; re-arm it.
- **Analysis 02:23: the 02:11 x droplet (`c1s1_x_021119`) and the new modes.** Checked `onemode_summary.csv` (d_pre 103.3, recording 143.9 s, d_last 23.9) and `c1s1_x_021119_slices.csv` (102 µm, 0.239 µm/s, z_notch 162.4 at 5 s). New "xy" mode in `one_mode.py:313-324` (Lucas ~02:17: "5 um on x, then 5 um on y, then 5 um on x"); z grown bigger ("it would be great to have a 100 um sphere", relayed, not in the code). Runs 18 and 19 started since. Published 02:24: update sentence on the evening topic's 02:06 bullet.
- **AI control ~02:2x: the 15 % F floor and the ~79 µm x/y cap withdrawn** (Lucas asked whether "bigger drops are worse for x/y" was measured with the QPD; partly assumption). Checked: `worst_mode.py:37` F_FLOOR = 0.0; cache slices of `one_c1s1_d83px_x_20261126_021119` (99.4 µm 130.7 ± 0.41 Q 20.5 ± 2.7 snr 5.6 F 3 %; 96.2 µm 132.5 ± 0.52 Q 13.7 ± 1.5 snr 6.0 F 5 %; 92.6-79.2 µm snr 1.9-3.8; 74.0-54.6 µm 119.4 → 133.0, snr 7.0-8.3, F 14-35 %). Correction notes published 02:27 (first labelled 02:28 while landing 02:27:2x; relabelled at once): lab book (evening verdict, "Why only below 70 µm", At-a-glance, the 02:06 bullet, the R6/B1 topic) and Krypton page (B5 bullet, R6M0 good-slice rule, "What is missing", R6M2 Details). Asked Analysis 02:28 to rebuild B5/B6 with F_FLOOR 0. Reran fig246 without the floor: 59 good slices (x 23, y 21, z 15); new above 69.5 µm: x 96.2 µm 132.5 Hz (02:08 droplet), y 72.8 µm 136.0 Hz (17:30 droplet). Old versions kept as `*_floor15.png`; x/y galleries rerunning (background). Not yet republished.
- **Analysis 02:29: v2 B1-style figures with F_FLOOR 0** (`R6_all_v2_*`, `R6_one_mode_v2_*`; r6_slices skips worst_mode.EXCLUDE = 012500; xstep/xwp left out, 10 s slices straddle two IR levels). x 23 slices (6 droplets), y 21 (6), z 15; new bins x 90-104 µm (1 slice, 96.2 µm 132.54 Hz, drawn, not fitted: x/y laws fit below 80 µm), y 70-80 µm (1 slice). My refit below 80 µm: x 128.38 ± 0.11, −0.410/µm, χ²/dof 1.8, Q65 19.11 d^1.54, 115.7 Hz at 96 µm; y 138.43 ± 0.06, −0.302, χ²/dof 4.3, Q65 26.37 d^2.79 — matches theirs (x 128.39, −0.409; y 138.42, −0.304, 4.4). Waiting for my gallery rerun before publishing.
- **Published v2 02:33 (clock 02:33:30 → 02:33:50):** Krypton page — old B5, B6, R6M0F1 captions re-labelled "first version (with the 15 % light rule)"; B5 v2 + B6 v2 + 4 bullets after the B5/B6 bullets; R6M0F1 v2 (fig246 redrawn with F_FLOOR 0 and the AI's 15-95 µm axis widened to 105 µm in my wrapper, `make_fig246_r6_summary.py`; floor-15 copy `fig246_1125_r6_summary_floor15.png`). Lab book R6/B1 topic: "Redrawn" note. Gallery rerun: first attempt crashed on `one_c1s1_d62px_x_20261126_012500` (not in cache, worst_mode.EXCLUDE); script now skips names not in the cache or in EXCLUDE; rerunning in the background.
- **Published 02:41 (clock 02:41:14 → landed after):** x/y galleries v2 (`fig248_1125_gallery_x_v2.png`: 6 droplets incl. 02:11, its 96 µm slice 132.5 ± 0.5 Hz Q 14; `fig249_1125_gallery_y_v2.png`: adds the 17:32 file's 72.8 µm slice), placed as R6M0F3 v2 / R6M0F4 v2 before "The night (R6a)"; the old R6M0F3/F4 captions re-labelled "first version (with the 15 % light rule)". The galleries asserted every slice = worst_mode_cache.json.
- **Controls watcher 02:54:27-02:54:29: Lucas took the controls and returned them 2 s later** ("returned_how": "button", last_operator_action null: no control actions logged). The run had just caught a droplet (catch 1 at 02:54:16, grow 1 at 02:54:25). Asked Lucas whether it was a test of the button; nothing written to the lab book yet. (The resume POST is AI control's, not mine.)
- **Lucas holds the controls from 02:56:07, note "blast droplet".** The AI's run21 had caught a droplet at 02:55:50 (45 px; grow 2 at 02:56:10, 58 px). 02:56:22: close-up zelux-32943 ROI x=235 y=520 w=180 h=105, fps set, record started.
  - 02:56:33: laser current set to 2.0 A (IR on), then a second laser-current POST in the same 5 s batch (value not shown).
  - 02:56:45: close-up recording stopped.
  - 02:56:55: close-up ROI back to 40,412,1336,420; 02:56:59 controls returned (held 0.9 min).
- **Lucas's blast, 02:56 (E2), and AI control 02:58.** Recording `cs165mu_20261126_025628_409928` (4543 frames, 17.44 s, ROI [232,520,180,108], median 272.8 fps / mean 260.4); IR command 02:56:33.83 → 02:56:37.07 (AI control's log); IR glow on frames 02:56:34.00-37.30. Frame by frame: small drop (~8-10 µm) touches the big one (~55-60 µm) at 34.39, last seen 34.477, gone 34.486 (+0.656 s): fused. AI control's "gone by about +2 s" was from coarse stills. Made fig253 + `pb_e2_lucas_clip.mp4` (`make_fig253_pb_e2.py`, 520 frames, 30 fps). Published 02:58 (landed 02:58:5x-02:59:1x): pair-blast page E2 h3 toggle (end of page) + "(I showed how ...)" on the Suspended paragraph; lab book controls-lock bullet "First use of the lock". The 02:54 2 s hold: Lucas didn't answer; written as "the AI read it as a test" (corrected 02:59 from my first wording "a test of the button").
- **Analysis 03:01: E2 confirmed fused** (last frame 1577 +0.6531 s, glint 203 vs 206 DN; gone frame 1578 +0.6571 s, no dropped frame; big 67.4 µm rim fit, small ~10-14 µm; rim gap 32 µm before; approach 57 µm/s; gap < 4 µm from +0.488 s for ~0.15 s; merged 67.4 → 67.6 µm). Checked `_blast.csv` (34.8 / 25.0 / 11.7 / 5.0 µm at −0.5 / 0 / 0.4 / 0.5 s; first < 4 µm at 0.488; last 3.1 at 0.6531). Published 03:02 on E2: size correction on the verdict, PB-E2F2 (track) and PB-E2F3 (contact frames) with 5 bullets.
- **Analysis 03:16: hold the 96 µm x point (B5 v2); z on the merged droplet.** The 02:11 x run had three droplets: ~20 µm gone by +10 s, ~65 µm beside the big one until +60-80 s, the 103 µm one; the 96.2 µm slice (t 25 s) therefore holds two, and 132.5 Hz = the x line at ~55 µm. Checked frames of `cs165mu_20261126_020853_331228` at OPEN +5/15/25/45/70/95 s: a ~60 µm droplet beside the big one through +25 s, small at +45, nearly gone at +70, single at +95. z file 030145 (merged E2 droplet, 48.7 µm at the step, gone 41 s later): 10.34 ± 0.25 Hz, Q 1.16 at 42.7 µm good (R1 law 10.38); 35.0 and 25.3 µm fail. Published 03:17 (landed 03:17:2x-41): hold notes in the lab book (evening verdict, At-a-glance, 02:06 bullet, R6/B1 redraw note), Krypton page (B5 bullet, B5 v2 bullet, R6M0F3 v2 caption, R6M2 Details), the z result in the lab-book lock bullet and on E2.
- **AI control 03:19 (its clock): time cut, not EXCLUDE** — checked `worst_mode.py:42` CUT_BEFORE = {021119: 80.0}; `one_mode.py:459` logs "NOTE: n other droplet(s) in view" at measurement start; Analysis asked to check 14:05 / 14:51 for neighbours. Lab-book 02:06 bullet note at 03:18.
- **Analysis 03:19: the 14:05 (xstep) and 14:51 (xwp) big droplets also had a ~45-50 µm neighbour for the first ~30-40 s.** Checked `c1s1_xwp_145331_stills.png` (neighbour through ~+20-30 s, gone by +45) and the `_vs_laws.csv` tables (block 0: 135.9 Hz at 84.9 µm / 135.5 at 90.5 µm; R6 x line at the neighbour's 42.9 / 48.8 µm = 137.4 / 135.0). All three "x high above 85 µm" cases = a neighbour's mode. Published 03:18 (landed ~03:19): lab book — IR-step h4 and waveplate h4 "Explained" notes (they had read "unexplained"), the evening verdict's hold chain, the 02:06 bullet; Krypton page R6M2 Details.
- **Analysis 03:20: v3 summaries with CUT_BEFORE** (`R6_all_v3_*`, `R6_one_mode_v3_*`; 96 µm x point gone; x 22; laws unchanged). Evidence: middle droplet `c1s1_x_021119_m` 66.7 µm, gone by +80 s; x slices at 5-45 s = x line at its sizes. B6 v3 = v2 in content (not re-uploaded). My fig246 now applies worst_mode.CUT_BEFORE on a cache copy (temp file); v3: x 22, y 21, z 16 (adds 030145's 42.7 µm z slice). Published 03:19 (landed ~03:20): Krypton page — B5 v2 and R6M0F1 v2 captions "superseded by v3"; B5 v3 + 2 bullets; R6M0F1 v3; lab book R6/B1 note. The x gallery v2 still shows the 96 µm slice, with its caption marked (no rerun).
- **05:15 check (controls watcher quiet since 02:58): the run stopped after 03:01; LN2 stopped.** `one_mode_run21.log` last droplet 03:01:45 (z 030145). `safety_watch_20261125b.log`: 03:22 ALARM ARMS (20 min left), 03:44 FILL_LOOP not running, 04:22 arm OFF, 04:33 PROBE_LOW 0.7506 V, 04:44 TREE_WARM 107.35 K, 04:45 FILL_LOOP; 04:49 INFO tree 109.05, probe 0.75, P4 1056.5. `hold_20261114.csv` ends 04:03:13 (P4 1034.0, tree 95.65). Lab-book bullet in the evening topic at 05:16. Told AI control. Not pushed to Lucas (the watchdog alarms him; chamber far below 1300).
- **AI control 05:16: hold logger restarted (~05:14, 24 h, read-only); pushes to Lucas 03:22 / 03:44 / 04:33 / 05:14, no reply.** Checked the last hold row 05:15:59: P4 1103.8, tree 115.55, probe 0.76, walls 122.5/122.1/122.3, heaters 1.4/0/1.7 %. Lab-book note extended at 05:16.
- **05:45: chamber 1233.4 mbar, ~4.4 mbar/min** (1103.8 at 05:15:59; tree 120.15 K; walls 124.2/123.9/123.8 K, 2-3 K over setpoint). Pushed Lucas once (05:46: "1300 by ~06:00; re-arm or open the valve"); told AI control its 1.5 mbar/min was low.
- **06:15: chamber 1416.7 mbar (1232.7 at 05:44:52: ~6.1 mbar/min); tree 124.25 K; walls 127.3/127.1/126.0; watchdog ALARM WALLS_WARM 05:57, P4_HIGH 05:59 (1331).** Lab-book note at 06:15. No second push (said I'd leave the 1600 alarm to the watchdog).
- **06:45: the rise turned (liquid gone).** P4 1416.7 (06:15) → 1450.4 (06:30) → 1465.8 (06:45): ~1.0 mbar/min now; walls 130.8/130.4/129.2 K (~+8 K/h), tree 127.95 K. 2000 mbar at fixed volume ≈ 1466 × 177/130: gas near 177 K. Lab-book note at 06:45.
- **07:45:** P4 1526.5 (1496.1 at 07:15), walls 137.6/137.5/135.9 K, tree 134.85, heaters 0 %, XV3 closed; watchdog ARMS 07:24, PROBE_LOW 07:34. Lab-book note at 07:45.
- **08:45:** P4 1585.8, walls 144.3/143.9/142.5 K, tree 141.25 K; P4_HIGH 08:00 (1542). Lab-book note 08:45; the 1600 urgent alarm due ~09:00.
- **AI control 09:01: warm-up facts (1447 at 06:26 liquid gone, 1542 at 08:00, 1600 at 09:00; pushes 08:00, 09:00; 2000 earliest ~13:00, ~15:30 at rate).** Checked hold csv: 1446.6 / 1541.2 / 1599.8; slope last hour 0.972 mbar/min → 2000 at ~15:52. My '14:00' in the 07:45 note was an arithmetic error (504 min from 07:15 = 15:39); corrected in the note at 09:01. Kept in the 11/25 overnight note (overnight goes on the day before; the AI suggested an 11/26 entry).
- **09:45:** P4 1642.2 (1614.3 at 09:15), walls 150.4/150.5/148.9 K, tree 147.35; P4_URGENT 09:02:58 and 09:33:09. Lab-book note 09:45.
- **10:45:** P4 1695.5, walls 156.4/156.4/155.0 K, tree 153.25; P4_URGENT 10:03, 10:33. Lab-book note 10:45 (2000 at ~16:30 at 0.88 mbar/min).
- **11:46:** P4 1746.6, walls 162.2/162.4/160.9 K, tree 158.85; P4_URGENT 11:03, 11:33. Lab-book note 11:46.
- **AI control 12:11: Lucas re-armed heaters + LN2 at 12:10 (to 22:10); XV3 open (his fill).** Checked hold csv: XV3 True from 12:10:16; P4 peak 1767.3 at 12:10:32 (AI said ~1760 at 12:02); walls 164.7/164.7/163.1 K, tree 161.05, probe 0.80. Lab-book overnight note closed at 12:10 label.
- **AI control 12:23: fill closed, rails 24 h, fill loop restarted.** Checked hold csv: XV3 12:10:16-12:21:45, probe 2.33 at close; P4 peak 1776.5 at 12:22:23; tree 148.75 at 12:22:41. bench.py:59 MAX_ARM_MIN 24 h; experiment.json arm_minutes 1440; fill_cycle_20261126a.log from 12:22:04. Lab-book overnight note at 12:22.
- **14:16: back at the flood** (P4 1060.5, walls 121.8/121.0/121.7 on setpoints, tree 95.55, probe 1.38; fill_cycle_20261126a running; last droplet run21 03:01). Lab-book note at 14:16. The panel blipped 12:24:04-12:24:51 (watcher), cause not reported.
- **AI control 14:32: cool-down + restart facts; run 22 from 14:31.** Checked hold csv: peak 1777.4 at 12:24:34; below 1600 13:04:29, 1300 13:24:06, 1100 13:40:28; XV3 12:10:16-12:21:45 and 12:57:45-13:04:25, both closing at probe 2.33. Panel restart: AI says ~12:32 (session-log says 12:3x), but the controls watcher saw it down 12:24:04-12:24:51 only, so I wrote "about 12:24" (the AI's clock has run ~3 min ahead). `one_mode_run22.log` created 14:30:14 (empty at 14:31). Created the 11/26 h2 (date only, at the page end) at 14:32 with an intro + three At-a-glance bullets.
- **AI control: restart confirmed 12:24** (new panel process StartTime 12:24:35); its 12:32 was a guess; session log corrected. The 11/26 entry's 'about 12:24' stands.
- **AI control 14:50: run 22 cycle 1** (checked run22 log: catch 14:44:11 P4 1109.6; 14 grow steps, no refusals; 87 px ~107 µm; NOTE 2 others 42/10 px; OPEN 14:46:42; z 200 s to 14:50:05; P4 1198.4; file one_c1s1_d87px_z_20261126_145012). Lab-book 11/26 bullet at 14:50.
- **Analysis 15:05: run 22 #1 = 99.4 µm z droplet (rim fit), 11/11 slices good 97 → 40 µm.** Checked `c1s1_z_145012_zslices_dt.csv` against R1's law (−0.16 to +0.84 Hz; Q/law 0.82-1.04 to 48.5 µm, 1.25 at 40.4 µm — Analysis quoted 0.82-1.04 overall); onemode_summary d_pre 99.36. Viewed z_all.png and the stills. Published 15:06 (landed ~15:06:3x): 11/26 h3 "A 99 µm z droplet, the biggest yet ..." with the stills and z_all (copy krypton/z_all_1126_1505.png), verdict marked an observation (neighbour ~50 µm for the first 50 s). Check 15:07: 413 media, all captioned, 0 pending, 0 fake links; the h3 sits under h2 11/26.
- **AI control 15:47: run 22 cycle 2 = first xy chunk run** (checked run22 log: catch 15:40:57; 91 px; NOTE 49/10 px; OPEN 15:43:57; chunks y/x 10 s with d est 77 → 54 µm; saved 154623; next_mode.txt = xy). 11/26 bullet at 15:47.
- **Analysis 15:58: first xy chunk run (c2s1_xy_154623).** Checked `c2s1_xy_154623_chunks_joined.csv`: chunks 0-3 (99.4-79.6 µm) neighbour, snr 2.7-3.7, F 5-10 %, fail; 4-7 (72.1-46.7) good, df −0.78/+0.20/−0.77/+1.68 Hz, Q/law 0.89/1.18/0.98/0.90; 8 y 37.3 µm good, −11.76; 9 x 25.6 µm fails (Q err 15 %), −17.44; 10 fails. Viewed the stills. Made fig254 (`make_fig254_1126_xy_chunks.py`). Published 15:59 (landed ~16:00): 11/26 h3 "The first x/y chunk run ..." with the stills and fig254.
- **Analysis 17:35: run 23's first xy droplet (c1s1_xy_172110, 105.6 µm).** Checked `c1s1_xy_172110_chunks_joined.csv`: clean chunks 6-10 df −0.60/−0.22/+0.89/+1.41/−5.16; chunk 1 x 134.18 at 98.0 µm good with neighbour; chunks 11, 13 x 125.82 / 126.81 (fail); chunk 4 (y 82 µm, −4.01) has nb = yes although Analysis called it "clean" — I wrote "x at 76 µm (no neighbour) and y at 82 µm ... fail the rule". run23 log: cycle 1 17:07:03, catch 17:15:45. Published 17:36: 11/26 h3 "The second x/y chunk run ..." with the stills and xy_f0_vs_d (copy krypton/xy_f0_vs_d_1126_1735.png).
- **AI control 17:42:** empty-trap xy reference 17:37-17:39 (one_empty_xy_20261126_173931.npz exists, 17:39:32): x line 127.7-129.1 Hz, Q 31-78 with no droplet → the ~127 Hz small-droplet x readings likely this fixed feature (Analysis to confirm). Plan changes: rim scale 1.13 µm/px and K 80 (16:01, run 23); min chunk 7.5 s (run 24, 17:22); worst_mode scores xy files and cuts neighbour chunks. Run 25 from 17:40. Lab-book update on the second xy topic at 17:41.
- **Analysis 17:43: correction — the ~127 Hz small-droplet x readings were the empty trap's line.** Viewed xy_f0_vs_d_xyempty.png (copied to krypton/). Published 17:44: old figure re-captioned 'First version, without the 17:37 empty trap subtracted'; new figure inserted; correction note after the verdict; note on the first xy topic's 26 µm x reading. Topic title left as is (says 'below 45 µm the straight lines stop working'; the correction note says y still reads low but just fails the rule).
- **Analysis 18:28 + AI control 18:31: third xy droplet (c1s1_xy_181621, 101.5 µm).** Checked  (chunks 4-9 good, df −0.64/−0.31/+0.60/+0.31/−1.55/−0.69; Q ratio 1.07/0.85/1.04/1.06/1.39/1.02; chunks 0-3 F 2-9 %, snr 1.3-2.8; chunk 11 x 24.1 µm 144.13 on law). Published 18:29: 11/26 h3 'The third x/y chunk run ...' with stills and the 3-droplet figure (copy krypton/xy_f0_vs_d_xyempty_3drops.png).
  (The line above lost a backticked filename to the shell: it is runs/analysis_20261125/onemode/c1s1_xy_181621_chunks_joined_xyempty.csv.)
- **Lucas 19:1x: "Have you been documenting? I am not seeing new plots in the krypton directory under analysis."** True: 11/26 was only in the lab book; the Krypton trapping page had nothing since R6M0 v3 (03:20). Published 19:28 (landed 19:28-19:29): new h4 `R6M5 · 11/26: a 99 µm z droplet ... four x/y droplets ...` before "## Across the runs", with R6M5S0F1 (`z_all.png`, all 5 one-mode z droplets), R6M5S1F1 (`c1s1_z_145012_stills.png`), R6M5S0F2 (`xy_f0_vs_d_xyempty.png`, now 4 droplets incl. 19:10 `c2s1_xy_191046`), R6M5S4F1 (`c1s1_xy_181621_stills.png`); bullets checked against `c1s1_z_145012_zslices_dt.csv` (11/11 slices 97→40 µm, R1 −0.16..+0.84 Hz, z_notch 144→17 µm) and the four `*_chunks_joined_xyempty.csv` (20 clean chunks 41-79 µm, max |df| 1.55 Hz; >80 µm all nb = yes except 172110 ch5 x 76 µm −4.29; <45 µm y −5.8..−12.5, x −1.0..−10.6). One-line pointer added at the end of the R6 intro. Copies in `runs/labbook_20261101/krypton/` (r6m5_*, xy_f0_vs_d_xyempty_4droplets.png). Asked Analysis (19:2x) for R6_all_v4 / R6_one_mode_v4 with 11/26: when they come, publish as current B5/B6 and mark v3 superseded.
- Note for Analysis: the `z_all.png` title says "laser 2.0 A; 145012 1.85 A", but every one-mode z run (11/25 14:07 on, 11/26 02:58 and 14:46) chirped the laser at 1.85 ± 0.15 A (`one_mode_run*.log`). My caption says 1.85 ± 0.15 A for all.
- Still to do: S5 (19:10, `c2s1_xy_191046`, 6 clean chunks 79-45 µm, df −1.10/−1.29/+0.44/+0.12/−1.41/+1.34) in the 11/26 lab-book entry when Analysis reports it.
- **Analysis 19:30: R6 v4 (`runs/krypton_summary/R6_1125/R6_all_v4_*`, `R6_one_mode_v4_*`).** Checked the README "Versions" v4 entry, the contract laws (`R6_all_v4.json` laws: x 128.381/−0.4196, y 138.250/−0.3217 χ² 7.29, z 11.820/+0.0599; Q65 18.45/26.53/2.62, n 1.48/2.59/1.91) and all four pngs (B6 z = 145012, 11 slices 97→40 µm; x/y keep 201737 / 205639). Published 19:33 (landed 19:33): Krypton page "v4, the current version" after v3 (B5 v4, B6 v4, v4/v3/R1 law table, 4 bullets); v3 relabelled "superseded by v4 below" (heading + B5 v3 caption); pointer in the "R6 in B1's format" line; R6M0F6 v4 / F7 v4 time panels in R6M0 after F7; second pointer in the R6 intro. v3 numbers in the table are the page's (128.39/−0.409, 138.42/−0.304): Analysis's bracketed "v3" (128.47/−0.405, 138.43/−0.302) are the first version's (B5 first caption).
- Analysis 19:30 also: z_all.png title fixed (laser chirped 1.85 ± 0.15 A on every z run); its 15:05 caveat that 145012's neighbour-era slices "can't be separated from the 1.85 A laser" is withdrawn (same laser as every z run). The lab book's 11/26 entry may quote that caveat: check and add a note.
  - Checked 19:35: the lab-book 11/26 h3 (15:06) never quoted the laser caveat (it says "This one file can't separate the neighbour from size or position", which stands). Nothing to fix.
  - Analysis 19:34 confirmed: the page table's v3 column is right (from R6_all_v3.json: x 128.39/−0.409, Q 19.1 d^1.54; y 138.42/−0.304, χ² 4.4, Q 26.4 d^2.79; z 11.67/+0.038, Q 2.56 d^1.82); its bracketed numbers were v1's. README results table now labelled v1 with a v2/v3 line. No page change needed.
- **Analysis 20:19 + AI control 20:21: second big z droplet (run 25 cycle 3, `one_c3s1_d96px_z_20261126_200137`, 107 µm at OPEN).** Checked `c3s1_z_200137_zslices_dt.csv`: slices 3-12 good 94.7→43.4 µm; slices 0-2 Q err 17/18/12 %; f0−R1 at 94.7/90.7/86.6/82.2/77.1 = +0.29/+0.58/+0.80/+0.57/+0.06; above 95 −0.16..−0.67; Q/law 0.78-0.99 at 51-95, 1.19 at 43; z_notch 166→19.5. Run log: catch 19:55:16 (1108.5), 16 grows to 96 px, NOTE 53/10 px, OPEN 19:58:07, chirps 19:58:10-20:01:30 at 1.85 ± 0.15 A. Viewed z_all (20:18) and the stills (neighbour gone between +60 and +80 s).
  - My own point (sent to Analysis): on BOTH droplets every bump slice had a neighbour in view, and both neighbours left at d ≈ 75-83 µm (145012 between +40/+60 s = 80→75 µm; 200137 at +66 s ≈ 83 µm), near where the bump ends. Their "different exit times" are different in time, not in size. Written as "the neighbour isn't ruled out"; size/position/neighbour not separated.
  - Published 20:21 (landed 20:21-20:22): lab book 11/26, two h3s after the third x/y run: "The fourth x/y chunk run ... (19:05-19:10)" (stills + 4-droplet figure; 191046 checked: chunks 4-9 good, df −1.10/−1.29/+0.44/+0.12/−1.41/+1.34, Q ratio 0.82/0.60/1.03/0.93/1.07/0.82; ch0-3 nb, F 3-7 %) and "A second big z droplet, 107 µm ..." (stills + z_all 20:18). Published 20:22: Krypton R6M5 S6 paragraph, R6M5S0F1 v2 (z_all 20:18), R6M5S6F1 (stills), 2 bullets, Details line, note on the S1 bullet. Both pages: 0 pending, all captioned.
  - Told Analysis: a v5 with 200137 is wanted (Lucas: B1-style plots for all droplets), batched with tonight's next droplets rather than one version per droplet.
  - Analysis 20:23 agreed: "different exit times" withdrawn (exits at the same size); the ~81 µm +0.10 vs +0.57 difference is slope (80.2 vs 82.2 µm) plus scatter. No existing z droplet can test it (only 145012 and 200137 reach the bump sizes; every big catch today had a 50-63 µm neighbour). Analysis will suggest a test to AI control for it and Lucas to decide (a ~100 µm z droplet with no neighbour or an early-leaving one). v5 batched at the end of run 25 / 22:10. Page wording stands; no edit.
- **AI control 20:57: DG822 (/rigol2, tip-tilt X/Y) hung 30 s + 40 s during run 25 cycle 4 (x/y, 96 px ~108 µm) and dropped off USB 20:53:38; left outputting CH1 85 Hz / CH2 139.8 Hz, 8 Vpp + 4 V offset; tip-tilt reads x 62.5 / y 65.4 V (AI control's readings, not mine). Droplet run stopped 20:56; Lucas pushed to switch outputs off / replug.** Checked run25 log: chunks 0-6 20:51:09-20:52:24, then chunk 9 at 20:52:58 (7, 8 missing), chirps end 20:53:38; "restored ... 32 off" 20:53:47 = panel setpoint; saved one_c4s1_d96px_xy_20261126_205347.npz (in D:\xsphere-data\ai_runs\xy_20261125\, which is where one_mode RAW points). Published 20:57: lab book 11/26 h3 "The tip-tilt generator hung and dropped off USB mid-run; droplet runs stopped (20:51-20:56)", text only.
  - To do: when Lucas replugs / the runs resume, add an update to that h3 (what he did, from the controls log if he takes the controls) and whether Analysis can use any chunks of 205347.
- **Analysis 21:08: R6 v5 (run 25 to its end, 20:53).** Checked README v5 entry, R6_all_v5.json laws (x/y = v4 exactly; z 11.838 ± 0.062, +0.0625 ± 0.0037, χ² 6.59, Q65 2.567 ∝ d^1.876) and the B5 v5 png (z 37 slices / 7 droplets). Published 21:09 (landed 21:09-21:10): Krypton "v5, the current version" after v4 (B5 v5, B6 v5, 4 bullets); v4 heading + B5/B6 v4 captions "superseded by v5 below"; top pointer; R6M0F6 v5 after F7 v4 (B6 time unchanged, not uploaded); R6M5 S6 note "it is in v5". Lab book 21:10: bullet on the generator-fault h3 — 205347 used to OPEN+80 s, 0 good chunks (ch0-3 neighbour ~56 µm, ch4-5 Q err 13-14 %), run 25 over, v5 drawn to this point.
  - The lab-book bullet first went up labelled 21:10 but landed at 21:09 (before my 21:09:58 date): relabelled 21:09 at once.
- **AI control 22:11: heater + LN2 arms (set 12:10) expired 22:10; fill loop stopped 22:10:02 "heaters disarmed; fills 6".** Checked runs/fill_cycle_20261126a.log: #5 20:01:46-20:09:44 (2.252 V), #6 21:43:14-21:51:17 (2.252 V), stop line 22:10:02; fill gap ~94 min → LN2 to ~23:25-23:30. #1-#4 times from AI control's list. DG822 still off USB (tip-tilt x 62 / y 65 V, AI control's reading). Published 22:10: lab book 11/26 At a glance, new bullet "Evening (Update 11/26 22:10)".
  - Watch for: Lucas re-arming / LN2 overnight, the DG822 replug, and the cell warming after ~23:30 (that goes on the 11/26 entry as overnight).
- **AI control 23:22: Lucas re-armed heaters + LN2 23:20 for 24 h (to 11/27 23:20), AI access 24 h; fill loop restarted 23:21 (checked fill_cycle_20261126b.log: start 23:21:21, probe 1.022 V, chamber 1070.8; hold csv 1071 at 23:21:44). Cell never warmed (1066-1072 mbar 22:10-23:21, AI control). DG822 still off USB (x 63.3 / y 65.0 V).** Published 23:21: appended to the lab book 11/26 "Evening" bullet. Overnight note not needed (no warm-up).
- **AI control 23:4x (+ time fix): DG822 hung (listed by Windows/VISA, no *IDN?; Lucas admin restart ~23:27 did not help; needs a power cycle Lucas can't do for a couple of hours). On Lucas's OK ("Yes, drop the bias") AI control set tip-tilt X/Y bias 32 -> 2 V ~23:29: x 62.3 -> 32.9, y 65.1 -> 35.0 V (still 60 Vpp at 85 / 139.8 Hz, no longer clipping at 75 V); a watcher restores 32 V when the DG822 reconnects or the readback drops.** Readings and times are AI control's (not checked: tip-tilt state is the control session's). Published 23:30: bullet on the lab book generator-fault h3. To do: add the power cycle / bias restore when it happens.
- **Analysis 23:40: B5/B6 v5 PNGs redrawn in place (Lucas asked to mark the hole near 125 Hz in the x spectra); data/contracts unchanged, still v5.** Checked README v5 sub-bullets and viewed the one-mode png (grey band per curve, boxed key, 2nd subtitle line). Published 23:41: swapped the B5 v5 and B6 v5 image blocks in place for the redrawn files (same version, Lucas's request; copies of the new PNGs in labbook krypton/ *_v5_summary_hole.png; the first v5 drawing exists only on Notion's old block and differed only by the band); captions note "redrawn 23:40"; new bullet "The hole near 125 Hz in the x spectra" (QPD line 124.5-124.75 Hz with nothing driven, 16x/37x in quiet_capture95_20261125_123353; coherence 0.97 -> 0.06 is Analysis's number; source not pinned; y, z unaffected). Time panels unchanged.
- **Analysis 00:15 (11/27): R6 map (R6_map_v5.png, r6_map.py), the "2d hist" Lucas likes.** Viewed it (4 panels: x line-subtracted via F, x as v5 with mask, y, z; 2 µm cells, mass axis liquid Kr 2.41 g/cm³ — checked 65 µm ≈ 347 ng). Published 00:13 (11/27): Krypton page v5 block, "The R6 map" after B6 v5, as B7, with 4 bullets (x chirp 118-148 Hz, now f0(d) ± 15 Hz for next runs; F subtraction not adopted: f0 −0.16 Hz median, Q ×0.99; big x error bars = single points at chirp/mask edges; low Q of 68.7/72.4 µm x open, coverage ~6 %). Copy krypton/R6_map_v5.png.
- **Analysis 00:20: why x/y stop near 80 µm (Lucas's question).** Checked the v5 slice cache (cache/r6_slices.pkl): x 21 slices / 8 droplets and y 17 / 7 at d >= 78 µm; law check x f0(90) = 117.9, f0(100) = 113.7 Hz. Readout light ~6 % (1-12 %) and the neighbour half are Analysis's numbers. Published 00:15 (11/27): new bullet under B7 on the Krypton page.
  - First labelled 00:15 but landed 00:14 (Analysis's message said 00:20; its clock runs ahead): relabelled 00:14 at once.
- **Analysis 00:23: B8 = R6_readout_vs_d.png (beam, not sensor).** Checked r6_readout_vs_d.py: model F/F_empty = exp(-d²/2w²), w = 38 µm (1/e² radius). Computed: 65 µm leaves 0.232 (blocks 77 %), 100 µm 0.031 (97 %), 2w at 100 µm 0.421. Analysis wrote 79 % / 95 % — not what the curve gives (maybe read off the data); I published the curve's 77 % / 97 % and "3 % instead of ~40 %" and told Analysis. Published 00:23 (11/27): Krypton page, after B7, "Big droplets fail x/y because of the beam, not the sensor" with B8 and 6 bullets. Lucas "will check the beam at the lab" written in his voice. Copy krypton/R6_readout_vs_d.png.
  - Analysis 00:26 confirmed: keep the curve values (77 % / 97 %); its 79 / 95 % were bin medians at 60-75 and 90-106 µm. Page stands.
- **Night 11/26-27 (AI control 01:14 + Analysis 01:16).** (1) Run 26 cycle 1 z droplet one_c1s1_d100px_z_20261127_005847 (run26 log checked: catch 00:52:27 at 1109.6, 16 grows to 100 px / 1160.0, NOTE 52/21/14 px, OPEN 00:55:18, chirps 00:55:21-00:58:41; npz on D:\xsphere-data\ai_runs\xy_20261125). Analysis: 111.8 µm at OPEN; zslices csv checked: slices 5-12 good 85.9→43.8; f0−R1 −0.97/−0.84 at 110/107, +0.22 at 97, +0.75/+0.52/+0.42 at 94/90/86, +0.69 ± 0.12 at 81.6 (OPEN+83-93 s, neighbour gone by +77 s per stills_50_80), −0.05..+0.17 at 77-51, +0.85 at 44. Close-up dark OPEN+26..+39 s ("done at the rig"). First file with scope B/C/G/H at ±2 V. My stills fig255 (make_fig255_night_z113.py, recording cs165mu_20261127_005516_098612, crop x >= 700). (2) DG822 power-cycled by Lucas ~00:54, back 00:55, bias restored 00:54:57 (AI control). (3) Lucas's readout rebuild 00:59-01:12 (his words via AI control), new empty F 1.89 / G −0.84 / H 0.38 V at 01:13.
  - Published 01:17 (11/27): lab book 11/26 (overnight): generator h3 bullet; new h3s "Night: a 112 µm z droplet ..." (fig255 + z_all 01:13) and "I rebuilt the QPD readout ..." (B8 copy); At a glance pointer. Published 01:18: Krypton R6M5 S7 paragraph + R6M5S0F1 v3 + R6M5S7F1 + bullet + Details line; note on the "neighbour isn't ruled out" bullet; B8 block bullet on the readout rebuild. Both pages: 0 pending, all captioned.
  - Not named a new run for the post-01:12 readout (Lucas's call); Analysis batches 11/27 data for a later version.
- **AI control 02:40: the 11/27 night since ~01:15.** Lucas's instructions (01:15 x/y next sphere; 01:5x x/y all night, bigger spheres, sweep from lower f, "best data top left" of the 2D hist; 01:46 try fusing with laser on during a burst; dark offsets). Checked run27 log (x-tracking empty 01:16:51-01:19:01; cycle 1 catch 01:43:17, 16 grows to 99 px ~112 µm, NOTE 4 others 54/16/10/9 px) and run29 log (20 grows to 109 px ~123 µm at 02:35:54, NOTE 60/18 px; fuse tries 02:36:05 110→109 / [60]→[58], 02:36:16 109→108 / [58]→[53]; chunks 02:36:29-02:39:09, tracking bands); files on D: (014845, 023924, empties 011915/015829, dark_readout_20261127_020921). Analysis's "x response 2.4x smaller, y unchanged" and the F flicker are AI control's report. Made fig256 (make_fig256_night_xy123.py, recording cs165mu_20261127_023625_391417). Published: lab book 11/26 h3 "Night: x/y only, on bigger droplets ..." + At a glance pointer — first labelled 02:41 but landed 02:40 (before 02:40:49): relabelled 02:40 at once.
  - Not on the Krypton page yet: post-readout-change data, wait for Analysis's fits (and Lucas on whether it is a new run).
- **Analysis 02:53 (Lucas's request relayed): document the ring analysis.** Viewed img_cam_014845_strip.png (saturated, rings 86-60 µm as described); archive folder D:\xsphere-data\camera\archive\2026-11-27\zelux-29559 exists. Physics check: Δd = λ/(n−1) → 1064/0.3 = 3.5 µm. Published 02:54 (11/27): lab book 11/26 night h3 "Rings in the sphere on the imaging camera ..." with the strip (copy krypton/img_cam_014845_strip.png), Lucas's words (via AI control), the plan, camera settings, beam-source note (Analysis's), wavelength unverified.
  - To do: when Analysis computes the ring period / n from run 30's unclipped recordings, add it there (and to the Krypton page once Lucas decides R6/R7).
- **Analysis 05:06: ring update (no number yet).** Checked rings/ folder (img_042953_sheet.png viewed; kymo + centre_period pngs for 033248 and 042953), npz files on D: (033248, 042953, empty 030413), run34 log (04:26:45 96 px ~107 µm, NOTE 40/15 px, OPEN 04:26:56). Exposure 2011 µs gain 20 from 03:53 is AI control's/Analysis's. Published 05:07: update paragraph + sheet + 3 bullets in the lab book rings h3, and a Numbers line. Still to do: the period / n when Analysis models the pattern.
- **Analysis 05:27:** any ~10-11 µm ring "period" from its scripts is the 10 µm detrend window, not a fringe; lone sphere run 37 #1 (05:15, 85→16 µm) has no clean fringe either. Page quoted no period (checked); added a bullet at 05:30 warning that the centre_period plots' ~10-11 µm is an artefact.
- **AI control 05:50: the clearing story (03:29-05:18).** Checked run31 (clear tries 03:29:13/24/35, waveplate 75/82/90, main 108→111→112→107, neighbours [59,21]→[54]→[50]→[25,25]), run34 (grow blasts 1-8 04:23:45-04:25:21; blast 1 main 55→60, neighbour 22 px at gap 51 gone; 2-8 changes −5..+1 px), run37 (speck blasts 05:11-05:14; resonant clear 05:15:16 at 13.50 Hz, waveplate 89.98, 1.8 ± 0.2 A, 10 s, 95→75 px; xy file 051829). Made fig257 (make_fig257_fusion_0423.py) from the 1 frame/s archive: frames brighten at 04:23:39, touch at :41, one droplet from :42 (agrees with Analysis's 04:23:40-42). Published 05:50 (11/27): lab book 11/26 h3 "Clearing the neighbours: one fusion in 12 tries ..." + At a glance pointer (first labelled 05:51, landed 05:50:59-05:51:05: relabelled 05:50 to be safe). y-on-law result and the 2 µm z amplitude are Analysis's via AI control.
- **AI control 08:4x: run 41 c1, the night's last x/y droplet.** Checked run41 log (20 grows to 107-108 px ~114 µm, 1163.8 mbar, 08:39:48; NOTE 55/16/11 px; OPEN 08:39:59; chirps 08:40:01-08:42:41; 16 chunks; recordings 083957_959454 / _967141) and the npz on D:. Published 08:45: bullet on the lab book 11/26 "Night: x/y only" h3 (kept under 11/26 as the end of the overnight session; no 11/27 h2 created — that needs Lucas). Waiting for AI control's night summary.
- **AI control 08:4x: overnight summary (11/26 toggle).** Checked runs 38-39 logs: second fusion 06:50:22 (blast 1, main 55→59, 23 px neighbour at gap 42 gone; AI says 06:50:17); strong blasts 07:49:15-07:50:04 at waveplate 78 (main −6 px each, neighbour 25-27 px at gaps 62-80 stays, [18]/[19] near the old spot); the 8 x/y files and 3 empties + dark on D:. "Imaging camera fully dark above ~96 µm" and "y on law 45-80, x weak, nothing above ~85" are Analysis's via AI control. Published 08:46 (page last-edited 13:46:14Z = 08:46:14 EST): At a glance "Overnight at a glance" bullet; clearing h3 two bullets (second fusion, stronger blasts) + retitled at 08:47 ("two fusions at close range ..."; the first try missed because the stored title has escaped colons); night x/y h3 bullet with the 8 files and results.
  - Still open: Lucas's R6/R7 answer for the Krypton page; Analysis's ring period; any v6.
  - (Correction: the retitle landed at 08:46, not 08:47.)
- **Analysis 08:58: night batch (new readout x/y, neighbour signature, clearing, rings, z map).** Spot-checked c1s1_xy_075523_chunks_xyempty.csv (y 133.17/139.38/141.37, Q 28/29/14, snr 5.7/10.9/8.9; chunk 0 y 140.09 snr 5.8 = neighbour; chunk 1 x 120.25 snr 10.7 = the open ~120 Hz x) and 065629 (137.15/141.68, Q 38/18, snr 8.4/7.7); law check OK. Viewed xy_snr_map.png (its new-readout panels say "7 files" while the message says 8 — not resolved), R6_zmap.png, clearing/growth_run38.png. Upload TSV first failed silently: Windows python wrote CRLF; fixed with sed (write TSVs with newline='\n' from now).
  - Published 09:00: lab book x/y night h3 — results paragraph, snr map, 8-row y table, 4 bullets; clearing h3 — strong blasts off 07:58, "why a neighbour at OPEN" bullet + growth_run38 image; rings h3 — crescent + 4-5 rings below ~94 µm. Krypton page — B9 z map after the B8 block (first labelled 09:01, landed before 09:00:59: relabelled 09:00 at once). Copies in krypton/ (xy_snr_map_1127.png, growth_run38.png, R6_zmap.png).
- **Analysis 09:04:** the 09:00 snr map was the 08:14 draw (no 084256); redraw at 09:04 reads "8 files" (x 37, y 39 rows) — viewed. Swapped the lab-book image block in place at 09:04 with the redraw (same figure, one more file), caption lists the 8 files. Copy krypton/xy_snr_map_1127_0904.png.
- **Lucas ~10:50 (11/27, relayed by AI control and Analysis): "this is all still R6"** — the post-01:12 runs are R6, not R7. Published 10:49 (11/27): Krypton page R6M6 toggle "11/27 night (01:12-09:00): the rebuilt readout, x/y on 105-115 µm droplets, clearing the neighbours, rings" before "## Across the runs" (S1-S8 = 014845 ... 084256; R6M6S0F1 snr map 09:04, y table, 3 bullets; clearing: R6M6S4F1 fusion fig257, R6M6S6F1 growth_run38, 3 bullets; rings: R6M6S4F2 img_042953_sheet, 1 bullet; Details) + pointer at the end of the R6 intro. Memory krypton-runs-on-analysis-page updated. Run 42 (x/y, run 41 settings) starting ~10:50; Analysis's snr map is being redrawn with "R6, old/new readout" titles and run 42 — swap R6M6S0F1 when it settles.
- **Lucas 11:3x (relayed by AI control): "I don't care about how we catalogue the night."** Day placement is my call by the overnight rule: run 42 (daytime 11/27) will open an unnamed "11/27/2026" h2 when its first content arrives; the night stays under 11/26. Memory lab-book-daily-entries updated (no cataloguing questions to him; naming/reordering/deleting still his).
- **AI control 12:0x: run 42 cycle 1.** Checked run42 log (empty 10:48:53-10:52:06; flood gate P4 < 1080 at 11:17:18; cycle 1 11:52:23; catch 11:59:05 at 1108.3, 45 px; 20 grows + 2 speck blasts to 100 px ~109 µm, 1165.1; NOTE 50/15 px; OPEN 12:02:47; chirps 12:02:49-12:05:29; recordings 120245_605389/_625266), fill #8 11:25:57-11:34:20 (2.265 V), npz files on D:. Made fig258 (make_fig258_run42_c1.py from fig256). Published 12:06: opened the 11/27/2026 h2 (unnamed, insert at end) with an At a glance bullet and h3 "Run 42's first droplet ...". Fits from Analysis to follow; R6M6 on the Krypton page gets run 42 when fitted.
- **Analysis 12:27: S9 (run 42 #1, c1s1_xy_120544) + readout-beam width.** Checked c1s1_xy_120544_chunks_xyempty.csv (y 136.67±0.17 Q37 snr6.8; 142.21±0.21 Q24 snr8.9; 138.94±0.78 Q10 snr6.5; x 127.22±0.25 Q36±5 (13.8 %) snr5.0; y 128.63 snr4.6; x 151.6 Q1.2; y 155.53 Q200) and law offsets (+0.61/+1.61/−6.10; x −1.16). Viewed c1s1_xy_120544_beamw.png and the settled xy_snr_map.png (9 files, "R6, old/new readout"). Published 12:28: lab book 11/27 run 42 h3 fits paragraph + 3 bullets + Numbers line; new h3 "The readout beam is about 56 µm across at the trap ..." with beamw; At a glance bullet (first attempt missed on escaped colons, fixed at once). 12:29: Krypton R6M6 — update sentence, R6M6S0F1 swapped in place for the settled 9-file map, S9 table row, "The readout beam at the trap" block with R6M6S9F1 + 4 bullets. Copies krypton/c1s1_xy_120544_beamw.png, krypton/xy_snr_map_1127_1227.png.
- **Analysis 12:59 heads-up:** run 42's next sphere (cycle 12:58, sphere ~13:07) is taken while Lucas realigns the readout ("I will be aligning with the big sphere so the data may not make sense"): IR blocked, laser held at 2.0 A all cycle, imaging camera full frame with new exposure from 12:57:48. Troubleshooting file, NOT an R6M6 S number unless Lucas says otherwise. To do: lab book 11/27 topic on the realignment when there is something to show.
- **Analysis 13:28: realigned beam w = 39.2 ± 2.4 µm (troubleshooting file c1s1_xy_131000, not R6).** Files on D: (one_c1s1_d463px_xy_20261127_131000.npz, one_empty_xy_20261127_131656.npz); viewed c1s1_xy_131000_beamw.png (panel b empty: no positions; c off-centre). Published 13:29: lab book 11/27 beam h3 update paragraph + picture + 3 bullets + Numbers line, At a glance sentence; Krypton R6M6 beam block bullet + picture (marked not R6, no S number). Copy krypton/c1s1_xy_131000_beamw.png. Next: S10 (~13:55) — the clean test above 80 µm.
- **Analysis 14:10: S10 (c1s1_xy_135844, first on the realigned readout) + CORRECTION of the 13:28 "beam ~40 % wider".** Checked c1s1_xy_135844_chunks_xyempty.csv (y 132.14±0.16 Q55±7.5 snr7.3; y 133.25±0.25 snr5.7; x 111.96 snr4.8; no good chunk), run42 log (cycle 13:45:45, catch 13:52:07 at 1107.8, 93 px ~104 µm, NOTE 46/14 px, OPEN 13:55:47, saved 13:58:44), viewed beamw (M3 off-centre w 26.0, offset ~20, floor 0.095, rms 0.0069 vs 0.020) and chunkspec. MY 13:29 "40 % wider" text was wrong (Analysis's centred-only fit): corrected additively at 14:10 on both pages (lab book beam h3 correction paragraph + picture; At a glance correction sentence; Krypton beam-block correction bullet + R6M6S10F1). Added S10: lab book new h3 "The first droplet on the realigned readout ..." with chunkspec; Krypton S10 table row + update sentence; R6M6S0F1 swapped in place for the 10-file map (14:09). Copies in krypton/ (c1s1_xy_135844_beamw.png, _chunkspec.png, xy_snr_map_1127_1409.png).
  - Analysis 14:14 agreed: every future beam number comes with M2 (centred+floor) and M3 (off-centre+floor) fits and rms, the readout-camera view (all round vs one side), the model named, and a flag when F cannot separate them. Publish beam numbers only with that.
- **AI control 14:49: control side 12:15-14:49.** Checked fill_cycle_20261127a-e logs (early fill 12:19:01-12:25:06 at 1.592 V; 13:15:25 at 1.566 V closed 13:15:57 "XV3 reads closed already", stopped 13:16:14 as the PLC ladder closes XV3 at that level; loop from 13:16:44 at empty 0.88 V; fill 14:08:34-14:17:13) and run42 log (gate 1088 at 12:49:18; pause 12:56:49; resume 12:58:03 blade check skipped; restart 12:59:32 LASER_FLOOR 2.0; empty 13:13:48; 14:42:03 catch, 14:45:32 96 px ~107 µm, saved 14:48:41 one_c2s1_d96px_xy_20261127_144840). Published 14:49: three At a glance bullets on the 11/27 entry (my realignment with Lucas's 13:13 words; realigned-readout droplets; LN2 and gates). 144840 awaits Analysis (will be S11).
- **Session restarted ~15:2x (new Analysis pipe uds:\.\pipe\LOCAL\cc-msg-ad0d464c7bf82696828edd61ac55b9f6; old monitors marked stopped). Controls watcher re-armed (15:25:34 controls: ai).**
- **Analysis 15:25: S11 (c2s1_xy_144840) + metrics.** Checked chunks_xyempty.csv (best y 133.65±0.25 Q66±16 snr6.0; lines y 112.4 Q99 snr14.4, x 112.56/112.05, x 125.01 Q76 snr9.8, x 155.57 Q200), run42 log (catch 14:42:03 at 1107.8, 96 px ~107 µm, NOTE 51/12/9 px, OPEN 14:45:44), beamw png (M2 w 43.2 rms 0.0169; M3 w 25.9 offset ~21 floor 0.068 rms 0.0079), xy_metrics.csv (y 40-80: new-before 22/26 vs old 31/39; x old 32/40 at 40-80; x new-before 0/41, realigned 0/8). Published 15:26: lab book 11/27 h3s "The second droplet on the realigned readout ..." (chunkspec) and "How well x and y are measured ... (metrics 15:24)" + 2 At a glance edits; Krypton R6M6 S11 row, metrics block R6M6S0F2 + 4 bullets, beam bullet (both fits), update sentence (first labelled 15:27, landed 15:26: relabelled at once). Map redraw pending from Analysis.
- **Analysis 15:28:** like-for-like x counts — at 40-80 µm old 32/40, new-before 0/26, realigned 0/5 (all sizes 32/56, 0/41, 0/8); y 40-80 old 31/39, new-before 22/26, realigned 0/7. Checked against xy_metrics.csv. Reworded the x sentence on both pages at 15:27 (lab book metrics h3, Krypton R6M6S0F2 bullet).
- **Analysis 15:33: map settled (11 new-readout files, x 50 / y 53 rows, 131000 left out) — viewed. Swapped R6M6S0F1 in place at 15:33; caption says 11 files and that the bottom row mixes pre-realignment S1-S9 with S10-S11. Copy krypton/xy_snr_map_1127_1533.png.
- **15:54:59 CONTROLS TAKEN by Lucas: "test gain on imaging qpd".** Watching for his actions and the return; document in the 11/27 lab book from the controls log, and ask him what he is testing.
  - 15:55:02 Lucas: POST /scope/api/daq-start {"preview":true,"rate":10000,"bits":12,"files":58,"name":"chop","trigger":"off"} -> 400 (refused; reason not in the event).
  - 15:55:08 same daq-start -> 400 again. Read-only check 15:55:24: /scope/api/daq-status idle (running false, error null), so not a running DAQ blocking it; cause unknown (the panel shows him the 400 detail).
  - 15:55:47 4th daq-start 400; 15:55:49 RETURNED by button (held 50.3 s). Controls log: earlier operator exposure sets on zelux-29559 (15:24:59 x7, 15:35:59 value 0.119 normalized), daq-start 400 at 15:54:06 (before the take); AI /rigol2 ch1/ch2 frequency writes refused 1246x each during the hold = run 43 empty x/y reference (chirps from 15:53:30, "Lucas 15:5x: the beam is bigger") had ~50 s frozen drive. Told AI control. To document in the lab book once AI control says what the widening was.
- **Pipes changed after the restart:** message peers by name now ("AI control", "Analysis session", "DAQ development" via ListAgents); the old AI control pipe cc-msg-7602... is stale. Sent AI control the hold/empty note at 15:57.
- **AI control 15:58:** Lucas's words "okay, the beam is bigger. Try now." (no optics detail); run 43 empty one_empty_xy_20261127_155626 (chirps 15:53:30-15:56:10; ~50 s frozen by the hold; redo if he changed the QPD gain); scope 400s = AI's empty acquisition held the scope; AI access back on 15:54 (15:22 panel restart had turned it off); cycle 1 --now 15:56:29 (LN2 fill open since 15:51); 14:51-15:26 app restart killed loops, restarted 15:26 (fill_cycle_20261127f, hold_watch_20261127b, safety_watch_20261127 — files checked). Published 15:57: two At a glance bullets on 11/27 (restarts; widened beam + hold). Open: ask Lucas what the widening was and what the imaging-QPD gain test showed.
- **AI control 16:0x:** Lucas: "I defocused the lens used to collimate the green beam, so the green beam is not at its focus at the particle. This did not affect the IR beam." Analysis on empty 155626: QPD x centred (+0.01, was −0.44), y −0.13 (was −0.30), x leak 5x smaller, F noise 100-160 Hz halved; no gain change; 6 spoiled empty chunks dropped. Published 16:02 (first mislabelled 16:06 — ahead of the clock, relabelled 16:02 at once) as an update on the 11/27 "I widened the readout beam" bullet. NOTE: his words imply the readout beam is the GREEN one — the rings topic says "readout/imaging beam from the IR laser, 1064 nm assumed" (Analysis 02:53). Asked Analysis + AI control to confirm the readout/imaging wavelength before I touch the rings text.
- **Analysis 16:04: two corrections.** (1) Readout/imaging beam is GREEN (532 nm), per Lucas's 16:0x words; imaging most likely green (not filter-checked); ring Δd ≈ 1.8 µm/cycle; the 10 µm detrend is a high-pass keeping 1-10 µm, samples 0.08-0.25 µm apart, so "no period" stands. (2) Post-realignment beam reading NOT unique: centred super-Gaussian fits as well (S10 w 39.9 p 4.4 rms 0.0071 vs off-centre 0.0069; S11 w 40.5 p 3.8 rms 0.0077 vs 0.0079; S9 p 2.02) — present both. Published 16:03: lab book — At a glance 2 notes, beam h3 "Not unique either" paragraph, S11 h3 retitled + bullet note, rings h3 green-beam correction; Krypton — R6M6 update sentence note, beam block "Not unique either" bullet (+ Lucas's defocus), rings parenthetical → 532 nm/1.8 µm (first labelled 16:04, landed 16:03: relabelled). Future beam numbers: four fits (centred Gaussian, off-centre, super-Gaussian, flat-top) with rms.
- **Analysis 16:22 (Lucas: imaging-camera zelux-29559 readout frames unreliable as beam evidence, "I can see beam and the shadow").** Marked every camera-based beam statement "not beam evidence" at 16:18 (my clock; Analysis's runs ahead): lab book — beam h3 crescent bullet, 14:10 correction "light passing on one side", 16:03 "leans to the offset", overnight At a glance + x/y topic "fully dark above 96 µm → narrower" (noted QPD fits w 26-28 say the same); Krypton — R6M6 crescent bullet, "leans to the offset", In-short "(goes dark above 96 µm)". Beam readings rest on the QPD alone: S10/S11 offset-narrow vs centred-flat ~40 µm unresolved. Run 43 sphere 1 (16:06) has no QPD data (run stopped "for the merge") — not documented yet; ask AI control what the merge was.
- **AI control 16:2x: Lucas's merge attempt 16:07-16:12 (run 43 c1).** Checked run43 log (catch 16:02:30 at 1108.3, blast 16:03:05, 20 grows to 94 px ~105 µm 1164.9, NOTE 52/13 px, OPEN 16:06:16, chirps 16:06:18) and merge_1127.log (8 bursts 16:08:15-16:09:30: 80→88 / 31→36 px) and merge_1127b.log (3 burst+IR 16:09:34-16:10:08: 86→82 / 30→22; false MERGED 16:10:11; restart 16:10:20-16:10:37). Scope dir D:\...\scope exists (test_capture_save.h5). Made fig259 (make_fig259_merge_try_1607.py, 1 fps archive 16:06:10-16:12:25). Published 16:20: lab book 11/27 h3 "My merge attempt ..." + At a glance note. Run 44 normal x/y from ~16:2x.
- **Analysis 16:26 (Lucas's words):** imaging camera not in the sphere's focal plane, so not a good metric (why they had the QPD-view camera); his card check at the QPD on run 43's ~105 µm sphere: "a mm or so around the dark edge to where the boundary of the qpd was". Published 16:21 in his voice: lab book beam h3 paragraph; Krypton R6M6 beam "Not unique either" bullet note.
- **Analysis 16:49 + 16:53: S12 (c1s1_xy_164246, run 44b, first droplet on the defocused green beam).** Checked run44b log (catch 16:36:08 at 1107.8, 87 px ~98 µm, NOTE 22 px, OPEN 16:39:49, chirps 16:39:51-16:42:31), chunks_xyempty.csv, beamw png (M1/M2 centred w 52.6 rms 0.0101; M5 super-G w 52.5 p 2.1 rms 0.0100; M3 off-centre w 46.1 offset ~10 floor 0.106 rms 0.0098; M4 flat-top 0.0366) — caught Analysis's "no offset" (corrected 16:53: offset ~4-14 µm, a tie), and run 43 → run 44b. Metrics now has group D (viewed). Published 16:51: lab book 11/27 h3 "The defocused green beam is about twice as wide ..." (beamw + chunkspec) + At a glance note; Krypton S12 row, beam bullet + R6M6S12F1, R6M6S0F2 swapped in place for the metrics with group D. Copies krypton/c1s1_xy_164246_beamw.png, _chunkspec.png, xy_metrics_1127_1649.png/.csv.
- **Analysis 16:54: map settled (12 new-readout files, x 55 / y 58 rows) — viewed. Swapped R6M6S0F1 in place at 16:54, caption names the three mixed states and points to R6M6S0F2 groups B/C/D. Copy krypton/xy_snr_map_1127_1654.png.
- **Analysis 17:06: run 46 empty one_empty_xy_20261127_170206 (after Lucas put the beam splitter back with the QPD-view camera IDS 4103060588).** Checked run46 log (16:57:29 "empty x/y reference after the beam splitter went back (Lucas 16:5x: QPD-view camera)", empty test 16:58:41) and the npz on D:. 15/15 chunks, F 2.19 V (−26 %), y leak 3x smaller, x centred, y H/F +0.75 (Analysis). Published 17:03: At a glance bullet on 11/27. Next sphere: beam width from the QPD-view camera shadow vs rim d.
- 17:04:18 controls watcher: panel unreachable (timed out), retrying.
- 17:08:01 panel back (down ~17:04-17:08, likely a restart); controls: ai.
- **Analysis 17:40: S13 (c1s1_xy_172647, run 47, splitter back + QPD-view camera).** Checked run47 log (catch 17:18:41 at 1107.6, 95 px ~106 µm, NOTE 46/10 px, OPEN 17:23:49, chirps 17:23:51-17:26:31), chunks_xyempty.csv (best y 133.69±0.42 Q32±6 snr4.0; 112 Hz line x snr up to 32.5), beamw png (M1/M2 w 42.7 rms 0.0186/0.0187; M5 w 43.5 p 2.8 rms 0.0114; M3 w 32.4 off ~19 rms 0.0118; M4 0.0434), metrics group E rows. Beam-width answer for 110 µm: w 75-80 µm at trap, ~8 mm at QPD (~55x, PDQ80A), 60-100 within 15 %, centre it (Analysis's model). Published 17:41: lab book h3 "With the beam splitter back ..." (beamw + chunkspec) + At a glance note; Krypton S13 row, beam bullet + R6M6S13F1, R6M6S0F2 swapped for metrics with group E. Copies krypton/c1s1_xy_172647_*.png, xy_metrics_1127_1740.*. No QPD-view picture path from Analysis (not placed).
- **Analysis 17:44: QPD-view picture onemode/c1s1_xy_172647_qpdview.png, rim sizes per tile (101.7/92.8/82.2/67.6/50.9/24.7 µm; I checked the track: 101.7/92.8/82.2/67.6/51.2/23.9).** My 17:41 QPD-view sizes (95-100/75/50) came from Analysis's plan sizes: corrected in place at 17:42 on both pages with a "corrected from plan sizes" note; picture added (lab book S13 h3; Krypton R6M6S13F2). Copy krypton/c1s1_xy_172647_qpdview.png.
- **Analysis 17:47: map settled with S13 (13 files, x 59 / y 62 rows) — viewed. Swapped R6M6S0F1 in place at 17:47; caption names the four states. Metrics groups B-E (F from the 17:47 empty). Copy krypton/xy_snr_map_1127_1747.png.
- **Analysis 18:18: S14 (c1s1_xy_181103, run 49b, after Lucas's final alignment: beam widened again, y re-centred).** Checked run49b log (catch 2 18:03:28 at 1113.2, 80 px ~90 µm, NOTE 38/10 px, OPEN 18:08:07, chirps 18:08:09-18:10:49), npz + empty 181431 on D:, chunks_xyempty.csv (good y 136.64±0.20 Q30 snr8.4 at 68.1 [flagged, speck]; 141.91±0.37 Q18.5 snr7.0 at 52.4; near-miss 128.84 Q31±4.3), law checks (−0.61/−0.40/−3.58), beamw png (M1/M2 w 61.1 rms 0.0045 floor 0; M5 w 52.7 p 2.7 floor 0.223 rms 0.0043; M3 w 38.8 off ~22 floor 0.233 rms 0.0043; M4 0.0203 — used the figure's numbers; Analysis's message had p 2.9 / rms 0.0046 / 24 %), qpdview tiles, metrics group F (y 40-60 1/1 good; 68.1 counted as neighbour). Published 18:19: lab book h3 "After my final alignment ..." (beamw + qpdview) + At a glance note; Krypton S14 row, beam bullet + R6M6S14F1/F2, R6M6S0F2 swapped (group F). Copies in krypton/.
  - Analysis 18:21: the png fit uses F0 = empty 181431 (2.727 V); its message quoted the twin fit with F0 = post-droplet F (2.724 V): order 2.85, rms 0.0046, floor 24 %. Within errors; page (figure numbers) stands.
- **AI control 18:2x: control side 16:5x-18:2x.** Checked run48 log (17:43:41 empty after Lucas widened again; 17:47:16 cycles NOW), run49b (17:59 cycle with blade check skipped), empty 174712 on D:. Published 18:21: two At a glance bullets on 11/27 (control side 17:02-18:2x incl. panel restart for zelux-39311, Lucas's 17:48 and 17:58 words; krypton-or-xenon: continue krypton tests, next sphere ~18:40 x-only).
- **Analysis 18:28: krypton wrap-up draft (Lucas asked, via AI control).** Spot-checked: y law crossing 125 Hz at ~106 µm; 79.2 µm 133.17 (−0.50); 80.6 −1.17 (205347); 81.9 −3.03 (172110 ch4); 83.1 −3.58 (S14); metrics counts (y 31/39, 22/26; x 32/40, 0/41). Medians/sd and 84.6/94.5 offsets are Analysis's (not checked). Published 18:22: Krypton R6M7 "Krypton wrap-up (11/27)" toggle before "## Across the runs" (one line, beam-through-the-day table, 5 bullets, Details); lab book 11/27 At a glance pointer.
- **Analysis 18:24 caveat:** of the large-size "reads low" y points only 80.6 µm (−1.1, 205347) is clean; 81.9/83.1/84.6/94.5 are neighbour-phase, 84.6/94.5 also 2-3 Hz from the 125 Hz line → trend not established. Medians/sd from xy_metrics.csv stand. Published 18:23: R6M7 y bullet note + 125 Hz bullet note; Krypton S14 near-miss note; lab book S14 near-miss note.
- **Analysis 18:24: map settled with S14 (14 files, x 62 / y 65 rows) — viewed. Swapped R6M6S0F1 in place at 18:23; caption names all five new-readout states. Copy krypton/xy_snr_map_1127_1823.png.
- **Analysis 19:15: x-only runs (xt) 183724 (34 µm weak mist, inconclusive) and 190756 = S15 (run 51).** Checked run51 log (catch 2 18:59:51 at 1111.8, 90 px ~102 µm, NOTE 43/12 px, OPEN 19:04:59, drive 19:05:01-19:07:41), npz files on D:, chunks_xyempty.csv (all x chunks lines, Q 90-200, snr 0.9-5.1), beamw png (M1/M2 w 59.7 rms 0.0081; M3 w 59.0 off ~8 rms 0.0048; M5 w 61.0 p 2.4 rms 0.0043; M4 0.0283). Analysis's diagnosis: most likely the readout's x channel (drive still shakes; G's x peak ~2x smaller, noise 1.5-2x higher); proposed tests (tip-tilt x step on top-down, known QPD offset, K-Cube 69254669 open-loop/monitor). Published 19:14: lab book h3 "The x-only test ..." (beamw) + At a glance; Krypton S15 row (first try missed on the escaped "~" in the S14 row; fixed at 19:15), S15 beam/diagnosis bullet + R6M6S15F1, R6M7 x-section note. Copy krypton/c1s1_xt_190756_beamw.png.
- **Analysis 19:58: S16 (c2s1_xy_195029, run 51 #2, repeat of S14 on the aligned readout).** Checked run51 log (catch 2 19:42:50 at 1113.2, 82 px ~93 µm, NOTE 44/9 px, OPEN 19:47:32, chirps 19:47:34-19:50:14), npz on D:, chunks_xyempty.csv (good y 133.79±0.12 Q39 snr12.1 at 77.4 [flagged speck]; 137.96±0.20 Q26 snr9.8 at 63.4; 142.60±0.45 Q16 snr5.7 at 47.7; offsets −0.47/−0.81/−1.22 checked; near miss 127.60 at 90.2 −2.54), beamw png (M1/M2 w 61.9 rms 0.0048/0.0049; M5 w 50.3 p 3.2 floor 0.29 rms 0.0042; M3 w 35.0 off ~22 floor 0.291 rms 0.0040; M4 0.0168), metrics F (y 40-60 2/2, 60-80 1/1). Published 19:56: lab book h3 "A repeat on the aligned readout ..." (beamw + chunkspec) + At a glance; Krypton S16 row, bullet + R6M6S16F1, R6M6S0F2 swapped, R6M7 y-mode note. Copies in krypton/.
- **Analysis 20:01: map settled with S16 (17 files incl. both x-only runs; x 77 / y 68 rows) — viewed. Swapped R6M6S0F1 in place at 20:01. Copy krypton/xy_snr_map_1127_2001.png.
- **Analysis 20:56: S17 (c1s1_xy_204749, run 52 #1, aligned readout).** Checked run52 log (catch 20:39:26 at 1107.6, 89 px ~101 µm, NOTE 45 px, OPEN 20:44:53, chirps 20:44:55-20:47:35), npz on D:, chunks_xyempty.csv (good y 131.18±0.21 Q28.5 snr12.9 at 83.3 [flagged speck]; 137.93±0.15 Q27.6 snr14.2 at 65.8; 142.35±0.26 Q16.6 snr8.9 at 47.1; offsets −1.18/−0.06/−1.66; not credible 120.62 at 96.6 −7.45), beamw png (M1/M2 w 59.8 rms 0.0066; M5 w 57.5 p 2.5 floor 0.083 rms 0.0055; M3 w 51.4 off ~21 rms 0.0057; M4 0.0303), metrics F (y 40-60 3/3, 60-80 2/2). Published 20:54 (lab book first labelled 20:55, landed 20:54:5x-20:55:04: relabelled 20:54 to be safe; the At a glance relabel needed escaped colons): lab book h3 "Good y up to 83 µm ..." (beamw + chunkspec) + At a glance; Krypton S17 row, bullet + R6M6S17F1, R6M6S0F2 swapped, R6M7 y note. Copies in krypton/.
- **Analysis 21:00: map settled with S17 (19 files: S1-S17 plus both x-only runs; x 82 / y 72 rows), which I viewed.** I swapped R6M6S0F1 in place at 21:01; the caption now runs to S14-S17. The caption tail still said "rebuilt readout below (S1-S9, 9 files)", left from the first version, so I corrected it to "(11/27 from 01:12, 19 files)" at 21:02. Copy at krypton/xy_snr_map_1127_2100.png.
- **Analysis 21:3x: S18 = c2s1_xy_213110 (run 52 #2), 117.1 µm at OPEN, the largest in R6M6 (the night's 06:56 droplet was 116.8).**
  - Run 52 log checked: cycle 2 from 21:16:52; catch 21:23:19 at 1108.5; 27 grow bursts to 109 px (about 115 µm); one blast at 21:27:53 on an 18 px neighbour; NOTE 61 + 24 px; OPEN 21:28:13; chirps 21:28:15-21:30:55. The npz is on D:.
  - chunks_xyempty.csv: good y 133.27±0.16 Q34 snr11.8 at 77.4 µm (clean, after the +65 s cut); 138.32±0.20 snr10.4 at 62.0; 141.22±0.56 Q11 snr5.7 at 44.6. Offsets −0.98/−0.90/−3.58 checked against the v5 law.
  - Lines, in the neighbour phase: 117.4 Hz at 103.0 µm and 125.0 Hz at 91.2 µm. x max snr 2.1, so nothing.
  - beamw png: M1 w 61.4, rms 0.0043; M2 0.0044; M5 w 61.9, p 2.1, rms 0.0038; M3 w 61.2, off about 5, rms 0.0043; M4 0.0294. F/F0 0.17/0.25/0.43 at 115/100/80 µm.
  - stills_nb: the speck is gone by +66 s. Metrics group F (7 files): y 40-60 4/4, 60-80 4/4; x 0.
  - Published 21:43: lab book h3 "A 117 µm droplet ..." (beamw + chunkspec) and an At a glance line (an insert_content bullet; the h3 anchor needs the `<toggle heading="h3">\n` prefix).
  - Published 21:44 on the Krypton page: S18 row, bullet and R6M6S18F1; R6M6S0F2 swapped; R6M7 y note.
  - My own wording fixed: "above 80 µm the only passes, at 77.4 and 83.3" → "at 77 µm and above".
  - Clean good y on the aligned readout is now up to 77.4 µm (S18). Analysis's "77-79" includes earlier readouts.
- **Lab book fix (21:43): the 15:5x bullet's "(Update 11/27 16:02) What I changed: I defocused ..." text had been riding along with each new At a glance bullet since 17:03.** update_content splits a bullet with "\n- ", so the block's remaining text ends up in the new bullet. I moved it back after "still open." in the 15:5x bullet, its original place. **Lesson:** add At a glance bullets with insert_content (after_content on the previous bullet), never by splitting the old one with update_content.
- **Analysis 21:46: map settled with S18 (20 files: S1-S18 plus both x-only runs; x 87 / y 76 rows), viewed.**
  - Swapped R6M6S0F1 in place; the caption now reads S1-S18, S14-S18 and 20 files.
  - First labelled "Update 11/27 21:47", but it landed at 21:46:5x, so I relabelled it 21:46 at once.
  - Copy at krypton/xy_snr_map_1127_2146.png.
- **Analysis 22:0x: S19 = c3s1_xy_215835 (run 52 #3), a mid-size droplet with no neighbour.**
  - Run 52 log checked: cycle 3 from 21:47:12; catches 1-2 caught nothing; catch 3 at 21:52:30 at 1113.0 (15 px); 17 grow bursts (stalled at 50-56 px from grow 11; 51 px, about 58 µm, at 1146.4); no NOTE line; OPEN 21:55:39; chirps 21:55:41-21:58:21. The npz is on D:.
  - Track: 59.3 µm at −1 s, about 15 µm at +33 s, last tracked at +32.8 s. The stills show it gone by +45 s.
  - chunks_xyempty.csv: good y 141.12±0.40 Q16.1±1.5 snr8.0 at 53.2 µm (−0.93 against the law 142.05). y 139.15±1.03 Q8.3±1.0 (12.3 %, fails) at 36.2 µm, −8.4. x max snr 1.7. No beam fit.
  - Metrics F (8 files): y 40-60 5/5, 60-80 4/4.
  - Published 22:02: lab book h3 "A mid-size droplet, 59 µm ..." (stills) and an At a glance line; Krypton S19 row, bullet and R6M6S19F1 (stills); R6M6S0F2 swapped.
  - Copies in krypton/ (c3s1_xy_215835_stills.png, xy_metrics_1127_2201.png).
- **Analysis 22:3x: S20 = c4s1_xy_222625 (run 52 #4, the last droplet), plus the FINAL TALLY for the aligned readout.**
  - S20 checks:
    - Run 52 log: cycle 4 from 22:13:39; catch 1 at 22:18:55 at 1107.2; 25 grow bursts to 78 px (about 88 µm) at 1163.1; NOTE 25 px; OPEN 22:23:28; chirps 22:23:30-22:26:10; "past 22:30: no new cycle". The npz is on D:.
    - chunks_xyempty.csv: good y 136.82±0.14 Q32 snr17.4 at 69.0 µm (−0.14), the highest snr of any good y in files analysed 11/27; 141.93±0.23 Q18.7 snr12.5 at 51.1 (−0.81). Flagged 128.89 at 83.9 (−3.26, neighbour phase). Suspect 136.18±0.73 Q10.6 at 32.7 (−12.47). x max snr 3.5 (the 112 line).
    - beamw png: M1/M2 w 59.9 rms 0.0058; M5 w 53.5 p 2.8 floor 0.181 rms 0.0052; M3 w 39.9 off ~25 floor 0.106 rms 0.0054; M4 0.0256; fitted range 25-90 µm. Analysis sent only the centred fit, so I published all four and noted the width isn't unique.
    - stills_nb: the neighbour is gone by +22 s.
  - Tally recomputed from 9 files:
    - 16 y passes; the 10 clean at 45-80 µm have median −0.855 and sd 0.46 (population; 0.49 sample).
    - f0e 0.14-0.45, Qe 6-10 % (Analysis wrote 0.12-0.45 / 7-10 %, including flagged fits).
    - x: no pass in 34 x chunks with a tracked droplet; Analysis counts 40.
    - Beam centred w: S14 61.1, S15 59.7, S16 61.9, S17 59.8, S18 61.4, S20 59.9 → mean 60.6, sd 0.95.
  - Found an undocumented droplet in the tally: c3s1_xy_201628 (run 51 cycle 3, caught 20:11:37, 34 px about 38 µm, OPEN 20:13:32; y 135.9 snr 3.5 only, no pass). I added it as an unnumbered Krypton table row and mentioned it in the tally; no S number.
  - Published at 22:34 (lab book):
    - h3 "The last droplet, 89 µm ..." (beamw + chunkspec) and h3 "Final tally on my final alignment ..." (metrics), plus two At a glance lines.
  - Published at 22:35 (Krypton page):
    - S20 row and the 201628 row; R6M6S0F2 swapped; S20 bullet and R6M6S20F1.
    - The R6M7 table cell for the final alignment extended; a final-tally bullet before "The y mode".
  - **Open:** "lines vanish with the light blocked" is Analysis's claim; I haven't seen its file and said so on both pages. Asked Analysis for the path. The map (S20) is still to come.
- **22:38: line test checked.** Analysis 22:39 (its label ran ahead of my clock) named the file: one_c1s1_d463px_xy_20261127_131000.npz, Lucas's 13:10 alignment file.
  - My own Welch PSD of raw H (4 s segments; peak within ±0.5 Hz over the median floor 1.5-4 Hz away; amplitude ratio).
  - Beam blocked, scope 5-65 s (F mean 0.007 V): 112.4 ×1.1 and 125.0 ×1.4.
  - Beam on, 105-150 s (F 1.15 V): ×2.0 and ×2.1.
  - Empties: 131656 ×7.6/×9.7; 181431 ×10.2/×20.2; 11/26 173931 ×4.4/×14.6. Analysis's numbers differ slightly (method details), but the conclusion holds.
  - Updated the lab book tally h3 and the Krypton R6M7 tally bullet: the lines come with the light, not from the electronics.
  - Analysis agreed with all three of my notes. I corrected my own "three spheres" to four (S14, S16, S17, S20 have floor alternatives; only S15 and S18 agree), on both pages, labelled 22:38.
- **Analysis 22:42: final map for 11/27 (22 new-readout files, x 92 / y 82 rows), viewed. This closes today's krypton x/y set.**
  - From xy_snr_map.py's glob and the D: listing, the 22 files are S1-S20 (S15 = 190756 xt), 183724 xt and 201628; 131000 is left out as NOT_R6.
  - Swapped R6M6S0F1 in place at 22:42; the caption is now "final for 11/27".
  - My earlier captions said "S1-SN plus the two x-only runs". That double-counted S15 and missed 201628; the final caption gets it right.
  - Copy at krypton/xy_snr_map_1127_2242_final.png.
- **11/28 01:14: overnight run 53 started (Lucas 01:0x "Keep cycling", relayed by Analysis). It goes on the 11/27 h2 by the overnight rule.**
  - run53 log: started 00:59:55; empty x/y 01:00:09-01:03:07 (saved one_empty_xy_20261128_010307); cycle 1 from 01:03:08.
  - Checked Analysis's 01:11 numbers myself:
    - 181431 → 010307: F 2.727 → 2.725, G/F −0.029 → −0.023, H/F 0.221 → 0.181.
    - 112.4 line in H/F: 2.5e-4 → 7.8e-4 (×3; Analysis ×7 with its method). 125.0 3.2 → 4.5e-4.
    - G sd per s: median 30.9 mV in 181431 against 1.0 in 131656 and 010307; maxima 185-362.
    - DC B/A, C/A: +0.08/+0.21 to 13:16; 0/0 at 15:56 and 17:02; −0.20/−0.01 at 17:47; −0.31/−0.08 since 18:14.
    - Band B/A (92-165 Hz rms / A, median over x chunks): 0.055 to 13:16, 0.045/0.044 at 15:56/17:02, 0.023-0.024 since 17:47. This matches Analysis.
    - C/A band 0.090-0.094, except 0.015 in 174712 (Lucas aligning); Analysis had said "throughout".
  - Made runs/labbook_20261101/make_fig260_drive_monitor.py → krypton/fig260_drive_monitor_1128.png.
  - Published 01:14:
    - Lab book h3 "Overnight run 53 (from 00:59, 11/28) ..." (fig260) and an At a glance line.
    - Krypton R6M7 "What limited x" update sentence and R6M7S0F1 (fig260).
  - Added my caveat: the spot moved on the pick-off at the same times, so part of the change may be the monitor's sensitivity.
- **11/28 01:18: corrections after Analysis's 01:16 reply.**
  - (1) My 17:47 C/A of 0.015 was a whole-file artefact. 174712's IR was blocked from about 95 s (A ≈ 0); its y chunks with the IR on read 0.091, which I checked per chunk.
    - Redrew fig260 from IR-on chunks and samples only (A > 0.5 × the file's largest chunk mean); the 17:47 DC spot is now −0.32/−0.07.
    - Swapped the image in place on both pages, with "Redrawn 01:18" in the caption.
    - Corrected the lab book bullet (labelled "Corrected 11/28 01:18").
  - (2) The 112.4 Hz line, checked per quiet y chunk (band ≥ 115, zero-padded FFT):
    - 010307: one sharp line at 112.43-112.49 Hz, 1.1-1.4e-3.
    - 181431: 111.72-111.76 / 113.15-113.18 at 2.5-3.0e-4.
    - 131656: 111.96-112.42 at 0.85-1.4e-4.
    - Added this to the lab book.
  - (3) Sensitivity vs deflection: added Analysis's reasoning to both pages. The proposed settling test is a tip-tilt swing on the empty trap watched on the top-down IR camera; that is a rig action for Lucas or AI control, not me.
- **Analysis 01:39: S21 = c1s1_xy_011743 (run 53 #1, 11/28), 120.2 µm at OPEN, the largest R6M6 droplet.**
  - Run 53 log checked: cycle 1 from 01:03:08; catch 1 at 01:09:50 at 1108.7 (39 px); six grow blasts 01:12:34-01:14:04 at a 16-18 px neighbour (gap 21-24 px); 113 px (about 119 µm); NOTE 54 px; OPEN 01:14:45; chirps 01:14:47-01:17:27. The npz is on D:.
  - chunks_xyempty.csv:
    - Good y: 130.75±0.25 Q28.0±3.0 snr12.2 at 84.2 µm (−1.31); 136.38±0.15 Q29 snr9.0 at 69.9 (−0.30); 140.33±0.36 Q16.6 snr7.7 at 54.6 (−1.26); 141.07±0.92 Q8.3±0.9 snr5.2 at 39.9 (−5.26).
    - Not good: 121.33 Q40±9 (23 %) at 96.5. Lines: 112.17 Q200 snr19 at 117.1; 113.5 at 106.8.
    - x max snr 2.7.
  - beamw png: M1/M2 w 60.6 rms 0.0047; M3 w 60.4 off ~4 µm floor 0 rms 0.0043; M5 w 61.2 p 2.1 floor 0 rms 0.0041; M4 0.0292. Analysis's message said M3 offset 14.7 ± 4.1; I used the figure's ~4 µm and told Analysis.
  - Sizes: 120.24 at −0.2 s, 17.2 at +161.8 s. F/F0 0.15/0.25/0.38/0.62 at 118/100/84/60 µm. stills_nb: the neighbour is a dot at +48 s and gone by +52 s.
  - Metrics F: y 7/7 at 40-60, 6/6 at 60-80, 1/2 at 80-100.
  - Published 01:40:
    - Lab book: h3 under 11/27 (overnight) "Run 53's first droplet, 120 µm ..." (beamw + chunkspec) and an At a glance line. A typo ("an 16-18") was fixed at 01:40.
    - Krypton page: S21 row, bullet and R6M6S21F1; R6M6S0F2 swapped; R6M7 y note.
  - Copies in krypton/ (incl. xy_metrics_1128_0133.png).
  - The map with S21 is still to come.
- Analysis 01:45: confirmed that the S21 beamw legend is right. In M3, 14.7 ± 4.1 is y_b (the beam centre height), not the offset; the droplet sits 0-8.9 µm from the axis, median 4.2. The pages already say "about 4 µm off", so no change. Earlier "~N µm off" numbers came from the same legend median and stand.
- **Analysis 01:58: map redrawn with S21 (23 files, x 97 / y 87 rows), viewed.** Swapped R6M6S0F1 in place at 01:57: the caption now runs S1-S21 and S14-S21, "from 11/27 01:12 to 11/28, 23 files". A brief "92 → 97" wording was replaced with plain counts. Copy at krypton/xy_snr_map_1128_0157.png.
- **Analysis 02:52: S22 = c3s1_xy_023718 (run 53 cycle 3, 11/28), 119.1 µm at OPEN.**
  - Run 53 log checked:
    - Cycle 2 (01:33:46): catch 5 at 01:39:10, 16 px, grew to 34 px, gone at 01:40:56; catches 6-20 nothing; back to the flood 01:44:37. No file.
    - Cycle 3 (02:22:38): catch 1 at 02:29:15 at 1108.0 (36 px); grow blasts 02:32:30-02:33:40 at a 16-17 px neighbour; 111 px (about 117 µm); NOTE 59 px; OPEN 02:34:22; chirps 02:34:24-02:37:04.
    - Cycle 4 started 02:52:21.
    - Analysis wrote "against AI control's 'no NOTE'", but the log has NOTE 59 px; I told Analysis.
  - chunks_xyempty.csv:
    - Good y: 132.69±0.20 Q31.7±3.0 snr9.8 at 81.2 (−0.34); 138.47±0.21 Q29.1±2.6 snr7.8 at 65.8 (+0.46).
    - Not good: 141.99±0.54 Q17.2±2.2 (13 %) at 49.0; 125.06 Q37±12 at 94.5 (under the line).
    - Lines: 112.55 Q200 at 116.1; x 125.94 Q200 snr4.4 at 88.3 (fails Q).
  - beamw png: M1/M2 w 61.6 rms 0.0042; M3 w 61.4 off ~4 rms 0.0038; M5 w 61.6 p 2.2 floor 0.015 rms 0.0035; M4 0.041.
  - Sizes: 119.08 at −0.1 s, 15.5 at +154.9 s. F/F0 0.18/0.26/0.42/0.62.
  - Metrics F (11 files): y 2/9, 7/8, 7/7, 2/4.
  - Published 02:53:
    - Lab book: h3 "Run 53's third cycle, 119 µm ..." (beamw + chunkspec) and an At a glance line.
    - Krypton page: S22 row, bullet and R6M6S22F1; S0F2 swapped; R6M7 y note.
  - Copies in krypton/ (incl. xy_metrics_1128_0252.png). The map with S22 is to come.
- **Analysis 03:11: map redrawn with S22 (24 files, x 102 / y 92 rows), viewed.** Swapped R6M6S0F1 in place at 03:11: the caption now runs S1-S22 and S14-S22, "to 11/28, 24 files". Copy at krypton/xy_snr_map_1128_0311.png.
- **Analysis 03:44: S23 = c5s1_xy_033333 (run 53 cycle 5, 11/28), 96.7 µm at OPEN.**
  - Run 53 log checked:
    - Cycle 4 (02:52:21): catch 4 at 02:56:58, 10 px, gone at grow 16 (02:59:49); back to the flood 03:03:30. No file.
    - Cycle 5 (03:19:30): catch 1 at 03:25:27 at 1106.9 (39 px); 86 px (about 97 µm) at 03:30:25; NOTE 38 + 10 px; OPEN 03:30:36; chirps 03:30:38-03:33:18.
  - chunks_xyempty.csv:
    - Good y: 138.69±0.22 Q24.3±1.8 snr9.8 at 61.5 (−0.70 against 139.39; Analysis wrote −0.72).
    - Flagged nb: 133.52±0.17 Q36.5±3.3 snr10.2 at 78.1 (−0.51; chunk from +27.3 s, NB_UNTIL 28.5).
    - Not good: 141.82±1.02 Q9.5±1.3 (13.6 %) at 43.5; 125.84 Q49±17 at 92.6 (the line).
    - Post-droplet chunks from +93 s are empty-trap fits. x max snr 2.4.
  - beamw png: M1/M2 w 60.2 rms 0.0042; M5 w 58.9 p 2.2 floor 0.046 rms 0.0038; M3 w 57.7 off ~6 floor 0.047 rms 0.0039 (Analysis: unconstrained, median 4.7 — I used the legend's ~6); M4 0.0328.
  - Sizes: 96.66 at −0.1 s, 15.3 at +91.9 s. F/F0 0.28/0.43/0.60 at 95/78/60 µm.
  - Metrics F (12 files): y 2/10, 7/9, 8/8, 2/4.
  - Published 03:45:
    - Lab book: h3 "Run 53's fifth cycle, 97 µm ..." (beamw + chunkspec) and an At a glance line.
    - Krypton page: S23 row, bullet and R6M6S23F1; S0F2 swapped.
  - Copies in krypton/ (incl. xy_metrics_1128_0344.png). The map with S23 is to come.
- **Analysis 04:03: map redrawn with S23 (25 files, x 105 / y 95 rows), viewed.** Swapped R6M6S0F1 in place at 04:03: the caption now runs S1-S23 and S14-S23, "to 11/28, 25 files". Copy at krypton/xy_snr_map_1128_0403.png.
- **Analysis 04:36: S24 = c6s1_xy_042120 (run 53 cycle 6, 11/28), 112.5 µm at OPEN.**
  - Run 53 log checked: cycle 6 from 04:06:36; catch 1 at 04:13:28 at 1108.7 (40 px); grow blasts 04:17:15-04:18:12 at a 15-17 px neighbour; 103 px (about 112 µm); NOTE 56 + 15 px; OPEN 04:18:23; chirps from 04:18:25.
  - chunks_xyempty.csv:
    - Good y: 133.92±0.16 Q44.8±4.8 snr9.1 at 74.9; 139.03±0.25 Q21.5±1.7 snr7.4 at 60.0; 141.90±0.69 Q11.9±1.4 (11.5 %) snr5.7 at 45.5.
    - Neighbour phase: 127.92 Q30±5 at 87.3; 123.09 Q14.5 at 98.8; 141.55 snr3.7 at 109.5.
    - x max snr 2.9.
  - **Law at 74.9 µm = 135.06**, so −1.14; Analysis sent 135.21 (−1.29). The others match (139.85, 144.54). I published −1.1 and told Analysis.
  - beamw png: M1 61.6 rms 0.0054; M2 61.6 rms 0.0055; M3 61.4 off ~5 floor 0 rms 0.0052; M5 62.2 p 2.1 floor 0 rms 0.0048; M4 0.0398.
  - Sizes: 112.51 at −0.1 s (Analysis 112.7), 13.1 at +144.9 s. F/F0 0.21/0.25/0.48/0.63 at 110/100/75/60 µm.
  - Metrics F (13 files): y 2/11, 8/10, 10/10, 2/4.
  - Published 04:37:
    - Lab book: h3 "Run 53's sixth cycle, 112 µm ..." (beamw + chunkspec) and an At a glance line.
    - Krypton page: S24 row, bullet and R6M6S24F1; S0F2 swapped.
  - Copies in krypton/ (incl. xy_metrics_1128_0435.png). The map with S24 is to come.
- Analysis 04:40: confirmed the 74.9 µm law slip (135.06, −1.14). Its script re-check of all tonight's offsets found only rounding-level differences (≤ 0.05 Hz); my pages match (S23 61.5 µm at 139.39 / −0.7). Headline size convention: track_one's "d before OPEN" (pre-frame mean; S24 112.7) against the beamw csv's single bin (112.51). Both fine; no page change.
- **Analysis 04:54: map redrawn with S24 (26 files, x 110 / y 99 rows), viewed.** Swapped R6M6S0F1 in place at 04:55: the caption now runs S1-S24 and S14-S24, "to 11/28, 26 files". Copy at krypton/xy_snr_map_1128_0454.png.
- **Analysis 05:28: S25 = c8s1_xy_051649 (run 53 cycle 8, 11/28), 104.7 µm at OPEN.**
  - Run 53 log checked:
    - Cycle 7 (04:37:23): catch 7 at 04:44:07, 19 px, gone at grow 8 (04:45:29); back to the flood 04:46:41. No file.
    - Cycle 8 (05:02:42): catch 1 at 05:08:35 at 1106.7 (30 px); 94 px (about 105 µm) at 05:13:40; NOTE 43 + 9 px; OPEN 05:13:52; chirps from 05:13:54.
  - chunks_xyempty.csv:
    - Good y: 135.67±0.16 Q39.6±3.7 snr13.3 at 72.1 (−0.29); 141.22±0.25 Q17.6±1.1 snr9.8 at 54.7 (−0.35). Laws computed by me: 135.96 / 141.57.
    - Neighbour phase: 130.13 Q31±4 (13 %) at 87.8; 124.21 at 100.6 (the line).
    - 139.13 snr2.8 at 34.3. Empty-trap chunks from +112 s. x max snr 2.1.
  - beamw png: M1 60.0 rms 0.0044; M2 0.0045; M3 59.7 off ~5 floor 0 rms 0.0035; M5 60.7 p 2.2 floor 0 rms 0.0033; M4 0.0415.
  - Sizes: 104.64 at −0.1 s. F/F0 0.24/0.34/0.49/0.66 at 100/88/72/55 µm.
  - Metrics F (14 files): y 2/12, 9/11, 11/11, 2/4.
  - Published 05:29:
    - Lab book: h3 "Run 53's eighth cycle, 105 µm ..." (beamw + chunkspec) and an At a glance line.
    - Krypton page: S25 row, bullet and R6M6S25F1; S0F2 swapped.
  - Copies in krypton/ (incl. xy_metrics_1128_0528.png). The map with S25 is to come.
- **Analysis 05:48: map redrawn with S25 (27 files, x 114 / y 102 rows), viewed.** Swapped R6M6S0F1 in place at 05:48: the caption now runs S1-S25 and S14-S25, "to 11/28, 27 files". Copy at krypton/xy_snr_map_1128_0547.png.
- **Analysis 06:16: S26 = c9s1_xy_060341 (run 53 cycle 9, 11/28), 111.6 µm at OPEN (track_one).**
  - Run 53 log checked: cycle 9 from 05:48:53; catch 1 at 05:55:19 at 1108.5 (30 px); grow blasts 05:59:16-06:00:24 at a 15-17 px neighbour; 104 px (about 112 µm); NOTE 52 px; OPEN 06:00:44; chirps from 06:00:46.
  - chunks_xyempty.csv:
    - Good y: 137.73±0.18 Q28±2.1 snr9.0 at 66.1 (−0.17); 141.61±0.53 Q14.5±1.6 snr6.3 at 48.1 (−2.08).
    - Near miss, clean: 131.01±0.245 Q38.3±5.5 (14.4 %; f0e > 7 % FWHM too) at 83.2 (−1.38).
    - Neighbour phase: 123.97 at 96.0 (the line); 148.8 snr2.2 at 108.1. x max snr 3.1.
    - Laws: 137.90 / 143.69 / 132.39.
  - Analysis noted a clock offset of −2550 ms by chunk pattern (track_one's flog gave −2170). The chunk diameters are sound.
  - beamw png: M1/M2 61.9 rms 0.0037; M3 61.7 off ~4 floor 0 rms 0.0037; M5 62.4 p 2.1 floor 0 rms 0.0031; M4 0.0404.
  - Sizes: 111.52 at −0.1 s, 14.7 at +130.9 s. F/F0 0.21/0.29/0.40/0.57/0.73 at 108/96/83/66/48 µm.
  - Metrics F (15 files): y 2/13, 10/12, 12/12, 2/5.
  - Published 06:17:
    - Lab book: h3 "Run 53's ninth cycle, 112 µm ..." (beamw + chunkspec) and an At a glance line.
    - Krypton page: S26 row, bullet and R6M6S26F1; S0F2 swapped.
  - Copies in krypton/ (incl. xy_metrics_1128_0616.png). The map with S26 is to come.
- **Analysis 06:37: S27 = c10s1_xy_063143 (run 53 cycle 10, 11/28). Growth stalled at 54 px (about 61 µm); 63.3 µm at OPEN.**
  - Run 53 log checked: cycle 10 from 06:19:43; catch 3 at 06:25:24 at 1114.3 (18 px); 58-59 px at 06:27:34-06:28:05, then down to 54 px at 06:28:35; no NOTE; OPEN 06:28:46; chirps from 06:28:48.
  - chunks_xyempty.csv:
    - Good y: 141.03±0.25 Q22.4±1.8 snr8.6 at 58.0 (+0.53); 142.32±0.55 Q9.9±0.8 snr6.6 at 44.1 (−2.66).
    - 131.2 snr3.0 at 25.4. Gone by +43.5 s. x max snr 2.2.
  - **No beam width.** Analysis asked that none be published: all models have rms about 0.095 and the droplet is ≤ 61 µm. I used the chunkspec as R6M6S27F1.
  - Metrics F (16 files): y 2/14, 12/14, 12/12, 2/5.
  - Published 06:37-06:38:
    - Lab book: h3 "Run 53's tenth cycle: growth stalled at 61 µm ..." (chunkspec + stills) and an At a glance line.
    - Krypton page: S27 row, bullet and R6M6S27F1 (chunkspec); S0F2 swapped.
  - Copies in krypton/ (incl. xy_metrics_1128_0636.png). The map with S27 is to come.
- **Analysis 06:57: map redrawn with S26 and S27 (29 files, x 121 / y 109 rows), viewed.** The 28-file intermediate with S26 only was overwritten before I swapped. Swapped R6M6S0F1 in place at 06:57: the caption now runs S1-S27 and S14-S27, "to 11/28, 29 files". Copy at krypton/xy_snr_map_1128_0657.png.
- **Analysis 07:13: S28 = c11s1_xy_070053 (run 53 cycle 11, 11/28), 106.1 µm at OPEN.**
  - Run 53 log checked: cycle 11 from 06:46:46; catch 1 at 06:52:52 at 1107.2 (19 px); 95 px (about 106 µm) at 06:57:45, no blasts; NOTE 48 + 14 px; OPEN 06:57:56; chirps from 06:57:58.
  - chunks_xyempty.csv:
    - Good y: 134.58±0.15 Q39.8±3.5 snr10.1 at 75.5 (−0.29); 139.12±0.20 Q20.0±1.2 snr9.9 at 58.6 (−1.19).
    - Not good: 141.91 Q11.7±1.8 (15 %) at 39.6.
    - Neighbour phase: 126.67 Q61 snr21.6 at 89.7 (the line); 112.64 Q171 at 102.1. x 111.31 Q200 snr3.1 at 83.0.
  - beamw png: M1/M2 60.1 rms 0.0042; M5 60.2 p 2.0 floor 0 rms 0.0042; M3 55.3 off ~8 floor 0.089 rms 0.0046; M4 0.0411.
  - Sizes: 106.05 at −0.1 s. F/F0 0.23/0.32/0.46/0.62 at 102/90/75/59 µm.
  - Metrics F (17 files): y 2/16, 13/15, 13/13, 2/5.
  - Published 07:14:
    - Lab book: h3 "Run 53's eleventh cycle, 106 µm ..." (beamw + chunkspec) and an At a glance line.
    - Krypton page: S28 row, bullet and R6M6S28F1; S0F2 swapped.
  - Copies in krypton/ (incl. xy_metrics_1128_0713.png). The map with S28 is to come.
- **Analysis 07:34: map redrawn with S28 (30 files, x 125 / y 113 rows), viewed.** Swapped R6M6S0F1 in place at 07:34: the caption now runs S1-S28 and S14-S28, "to 11/28, 30 files". Copy at krypton/xy_snr_map_1128_0734.png.
- **Analysis 08:00: S29 = c12s1_xy_074427 (run 53 cycle 12, 11/28), 117.8 µm at OPEN.**
  - Run 53 log checked: cycle 12 from 07:29:57; catch 1 at 07:36:28 at 1108.5 (33 px); grow blasts at 07:40:25 and 07:41:19 at a 17-20 px neighbour; 108 px (about 115 µm); NOTE 55, 19, 12 and 11 px; OPEN 07:41:31; chirps from 07:41:33.
  - chunks_xyempty.csv:
    - Good y: 138.32±0.24 Q22.9±1.9 snr6.8 at 64.7 (−0.03); 141.76±0.43 Q17.0±1.7 snr6.2 at 48.2 (−1.90).
    - Near miss, clean: 132.55±0.27 Q38.6±6.0 (15.5 %; f0e > 7 % FWHM) at 79.6 (−1.00).
    - Clean line: 125.39 Q43 snr15.3 at 92.6. Neighbour phase: 118.05 Q16 at 103.6; 143.1 snr1.3 at 114.6. x max snr 2.1.
  - beamw png: M1 61.7 rms 0.0038; M2 0.0039; M3 61.5 off ~4 floor 0 rms 0.0040; M5 61.6 p 2.1 floor 0.012 rms 0.0036; M4 0.0420.
  - Sizes: 117.80 at −0.1 s. F/F0 0.17/0.23/0.31/0.43/0.57/0.74 at 115/104/93/80/65/48 µm.
  - Metrics F (18 files): y 2/17, 14/16, 14/15, 2/6.
  - Published 08:01:
    - Lab book: h3 "Run 53's twelfth cycle, 118 µm ..." (beamw + chunkspec) and an At a glance line.
    - Krypton page: S29 row, bullet and R6M6S29F1; S0F2 swapped.
  - Copies in krypton/ (incl. xy_metrics_1128_0800.png). The map with S29 is to come.
- **Analysis 08:23: map redrawn with S29 (31 files, x 130 / y 118 rows), viewed.** Swapped R6M6S0F1 in place at 08:23: the caption now runs S1-S29 and S14-S29, "to 11/28, 31 files". Copy at krypton/xy_snr_map_1128_0822.png.
- **Analysis 08:48: S30 = c14s1_xy_083919 (run 53 cycle 14, 11/28), 92.7 µm at OPEN.**
  - Run 53 log checked:
    - Cycle 13 (08:00:30): catch 5 at 08:07:17, 9 px, gone at grow 5 (08:08:09); back to the flood 08:09:52. No file.
    - Cycle 14 (08:25:53): catch 1 at 08:31:39 at 1107.4 (12 px); 82 px (about 93 µm) at 08:36:11; NOTE 36 + 10 px; OPEN 08:36:22.
  - chunks_xyempty.csv:
    - Good y: 139.80±0.29 Q16.5±1.1 snr8.2 at 56.8 (−1.09).
    - Flagged nb: 134.96±0.14 Q45±4 snr10.9 at 73.3 (−0.62; chunk from +27.3 s, NB_UNTIL 27.5).
    - 125.90 Q122 at 88.4 (the line); 136.02 snr2.5 at 37.0. x max snr 2.2.
  - **Beam not separable.** M1 60.4 rms 0.0047; M2 0.0048; M5 54.5 p 2.6 floor 0.167 rms 0.0043; M3 45.8 off ~21 floor 0.115 rms 0.0043; M4 0.0270. Published as "w 46-60 µm depending on the model", as Analysis asked.
  - Sizes: 92.62 at −0.1 s. F/F0 0.33/0.48/0.64 at 88/73/57 µm.
  - Metrics F (19 files): y 2/18, 15/17, 14/15, 2/6.
  - Published 08:49, still on the 11/27 h2 (overnight, before 09:00):
    - Lab book: h3 "Run 53's fourteenth cycle, 93 µm ..." (beamw + chunkspec) and an At a glance line.
    - Krypton page: S30 row, bullet and R6M6S30F1; S0F2 swapped.
  - Copies in krypton/ (incl. xy_metrics_1128_0848.png). The map with S30 is to come.
  - From about 09:00, run 53 droplets go on a new 11/28 h2.
- **Analysis 09:11: map redrawn with S30 (32 files, x 133 / y 121 rows), viewed.** Swapped R6M6S0F1 in place at 09:12: the caption now runs S1-S30 and S14-S30, "to 11/28, 32 files". Copy at krypton/xy_snr_map_1128_0911.png.
- **Analysis 09:37: S31 = c15s1_xy_092630 (run 53 cycle 15, 11/28), 110.2 µm at OPEN. It is the first droplet after 09:00, so I opened the 11/28/2026 h2** (unnamed, after 11/27 at the same level; the intro points the night to 11/27; it has an At a glance list).
  - Run 53 log checked: cycle 15 from 09:11:23; catch 1 at 09:18:09 at 1107.4 (30 px); grow blasts 09:22:06-09:23:04 at a 16-17 px neighbour; 101 px (about 110 µm); NOTE 41 + 14 px; OPEN 09:23:34; chirps from 09:23:36.
  - chunks_xyempty.csv:
    - Good y: 135.10±0.17 Q37.4±3.6 snr7.9 at 72.1 (−0.86); 141.15±0.33 Q18.8±1.7 snr6.4 at 50.3 (−1.83).
    - Clean, not good: 127.98 Q34±7 (21 %) at 90.8.
    - Neighbour phase: 115.50 Q34 at 105.7. Empty-trap chunks from +107.5 s. x max snr 3.0 with the droplet present.
  - beamw png: M1/M2 61.5 rms 0.0038; M3 61.3 off ~4 floor 0 rms 0.0040; M5 61.8 p 2.1 floor 0 rms 0.0035; M4 0.0426.
  - Sizes: 110.24 at −0.1 s. F/F0 0.22/0.33/0.51/0.72 at 105/91/72/50 µm.
  - Metrics F (20 files): y 2/19, 16/18, 15/16, 2/7.
  - Published 09:39:
    - Lab book: 11/28 h2 with the S31 h3 (beamw + chunkspec) and an At a glance line.
    - Krypton page: S31 row, bullet and R6M6S31F1; S0F2 swapped.
  - Copies in krypton/ (incl. xy_metrics_1128_0937.png). The map with S31 is to come.
- **Analysis 10:02: map redrawn with S31 (33 files, x 136 / y 125 rows), viewed.** Swapped R6M6S0F1 in place at 10:02: the caption now runs S1-S31 and S14-S31, "to 11/28, 33 files". Copy at krypton/xy_snr_map_1128_1002.png. D: already has cycle 16 (one_c16s1_d97px_xy_20261128_095501), which Analysis has not processed yet.
- **Analysis 10:07: S32 = c16s1_xy_095501 (run 53 cycle 16, 11/28), 107.4 µm at OPEN.**
  - Run 53 log checked: cycle 16 from 09:40:47; catch 1 at 09:46:59 at 1108.0 (28 px); 97 px (about 107 µm) at 09:51:53, no blasts; NOTE 55 + 14 px; OPEN 09:52:04; chirps from 09:52:06.
  - chunks_xyempty.csv:
    - Good y: 139.11±0.24 Q23±1.8 snr7.7 at 63.5 (+0.38); 142.42±0.52 Q15.8±1.8 snr5.3 at 46.7 (−1.72).
    - Flagged nb: 133.38±0.18 Q32.8±2.9 snr10.1 at 79.2 (−0.30; chunk from +54.8 s, NB_UNTIL 56.5).
    - 126.30 Q60 snr19.7 at 92.9 (the line); 117.78 snr2.8 at 104.0. x max snr 3.3.
  - beamw png: M1 61.1 rms 0.0049; M2 0.0050; M5 59.3 p 2.3 floor 0.062 rms 0.0047; M3 56.7 off ~8 floor 0.083 rms 0.0049 (Analysis said median 6.8; I used the legend's ~8); M4 0.0322. Published as w 57-61 µm by model.
  - Sizes: 107.24 at −0.1 s. F/F0 0.24/0.30/0.43/0.58/0.74 at 104/93/79/63.5/47 µm.
  - Metrics F (21 files): y 2/20, 17/19, 16/17, 2/7.
  - Analysis's pattern: three run-53 passes at 73-79 µm fell just inside the neighbour phase (S23, S30, S32). Noted on both pages.
  - Published 10:09:
    - Lab book: 11/28 h3 "Run 53's sixteenth cycle, 107 µm ..." (beamw + chunkspec) and an At a glance line.
    - Krypton page: S32 row, bullet and R6M6S32F1; S0F2 swapped.
  - Copies in krypton/ (incl. xy_metrics_1128_1007.png). The map with S32 is to come.
- **Analysis 10:32: final krypton map (34 files: S1-S32, x 140 / y 128 rows), viewed.** Swapped R6M6S0F1 at 10:33; the caption now reads "final for krypton". Copy at krypton/xy_snr_map_1128_1032.png.
- **AI control 10:3x: Lucas relayed "We are going to switch to xenon. Start warming to 170K."**
  - Control side: the AI stopped the cycles, the fill loop and the safety watch, and closed XV3 at 10:32:40 (fill #8 cut short). At 10:32:47 it started a ramp of all zones to 170 K at 0.5 K/min (about 98 min; P4 1085). Krypton pump-out is Lucas's job.
  - Run 54 (one_mode.py modified 10:08): NB_WAIT_S = 45, a 2.0 A wait before the drive when a neighbour ≥ 20 px is in view; the plan size is recomputed after it. Log checked: cycle 1 from 10:11:07; catch 4 at 10:17:12; the droplet shrank 47 → 40 px and was skipped as "too small (~45 um < 50)"; catch 5 was lost; back to the flood 10:20:39.
  - Published 10:33:
    - Lab book 11/28: At a glance lines for run 54 and the switch to xenon.
    - Krypton page: an R6M7 "Krypton ends" bullet (with the run 53 tally and run 54), placed before the 11/27 final-tally bullet.
  - Not yet done: a picture for the warm-up topic (pressure and temperatures), if wanted later.
- **Analysis 10:4x: FINAL run 53 tally (run53_tally.csv/png).** I recomputed from the CSV:
  - 12 files, 25 good clean y, 3 good nb.
  - Bins clean good/measured: 20-40 1/13; 40-60 11/13; 60-80 11/12 [nb 3, all good]; 80-100 2/7 [nb 8]; 100-130 0/0 [nb 12].
  - Offsets ≥ 50 µm: n 19, median −0.35, sd 0.65. ≥ 45 µm: n 23, median −0.82, sd 0.85.
  - Largest clean good y 84.2 (S21), then 81.2 (S22). x: 0/48 clean + 17 nb, max snr 4.4.
  - Published 10:35:
    - Lab book 11/28: h3 "Run 53, the last krypton x/y run ..." (the tally figure) and an At a glance line.
    - Krypton page: R6M7 bullet "Run 53 final tally" with R6M7S0F2, after "Krypton ends".
  - Above 85 µm I published "a real bend is not ruled out" as an open question, as Analysis asked.
- **AI control 11:1x: Lucas relayed the krypton vent plan** ("I am about to vent the krypton - keep warming. ... spin down the turbo ... vent ... turbo back on below 1 mbar ... pump ... refill with xenon"). AI control also reported: ramp 0.35 K/min since 10:41; walls about 137 K at 11:13; P4 1505; boil-off over about 11:00; 170 K expected about 12:47.
  - Checked against the panel's slow-control history (GET /experiment/api/history, read-only):
    - P 1083 at 10:33, rising 25-32 mbar/min over 10:41-10:49, then about 3 mbar/min from 10:52 (I wrote "by 10:52", not 11:00).
    - P 1499 at 11:10 and 1509 at 11:14; walls 136-137 K.
  - Made runs/labbook_20261101/make_fig261_warmup_1128.py → krypton/fig261_warmup_1128.png and .csv.
  - Published 11:15 in lab book 11/28: h3 "Krypton out: the cell warms toward 170 K, ..." (fig261, Lucas's vent quote) and an At a glance line.
- **AI control 12:5x: krypton vented; the cell is at 170 K.** Checked against the slow-control history:
  - P rose to 1528 at 11:21:42 and was 14 by 11:23:03. AI control said "11:15-11:23"; the data puts the vent at about 11:22.
  - Flat 5-6 mbar (Setra #4's floor) since about 11:25.
  - Walls 169.5-170.5 at 12:50:38.
  - Redrew fig261 through 12:50 (log-pressure axis, events for vented and 170 K) and swapped it into the 11/28 topic in place. Added a "(Update 11/28 12:51)" bullet: vent at about 11:22, 170 K at 12:50:37, two top-heater spikes (AI control). Extended the At a glance line.
  - Next: Lucas pumps, closes the valve and refills with xenon.
- **AI control 15:3x: Lucas refilled with xenon at 15:27 (relayed: "I just refilled the chamber with xenon").** Checked against the slow-control history:
  - P 4.0 at 15:26:44 → 395 (15:27:14) → 780 (15:27:44) → 1055 (15:28:14) → 1116 (15:28:44) → about 1122 at 15:30 → 1145 at 15:34:45.
  - tsat 166.8 against a top wall of 166.8-167.0 at 15:30-15:31 (min superheat about 0), so the xenon was condensing.
  - The walls had been pulled from 172-175 to 166-167 by the LN2 fills before the refill.
  - Made runs/labbook_20261101/make_fig262_xe_refill_1128.py → krypton/fig262_xe_refill_1128.png and .csv.
  - Published 15:35 in lab book 11/28: h3 "Xenon back in: ..." (fig262) and an At a glance line. The inventory and prediction (plateau 1150-1230 if all gas; toward about 1320 if lots of liquid), the LN2 fills, the bottle readings and the backup-line inference are all attributed to AI control.
  - Still open: where the 170 K plateau settles. Ask AI control for it, then add it to the same topic.
- **AI control 16:3x: xenon inventory 92 ± 6 mmol, all gas at 173 K (prediction closed).** Checked against the slow-control history:
  - P peaked at 1199.7 at 15:44 and held at 1188-1198 with the dew point about 1 K below the top wall (liquid).
  - Ramp from 16:15; P flat 1262.2-1263.5 from 16:26 with the walls 173.5-174 and superheat 4.56 (all gas).
  - The 92.3 mmol recomputes from P/R × (1/296 + 0.44/174 + 0.05/296). xsphere_daq/cell_conditions.json inventory_mmol = 92 ± 6 (written 16:30).
  - Redrew fig262 through 16:31 (event lines; 10-min ticks) and swapped it in place.
  - Added a "(Update 11/28 16:32)" result bullet: Lucas's words at 15:44 and 16:15 ("Yes, 173 K"), the xecell implications (floods below about 958, all gas at about 1247, about 140 mbar margin, no more xenon needed), the film band still to be re-measured, and the next step (xenon droplet-holding tests; AI control's proposal awaits Lucas). Extended the At a glance line.
- **AI control 02:0x (11/29): the first xenon test night, 21:45-01:40, was sent to me only now.** Checked against docs/session-log.md (11-28 17:03-01:40), runs/xe_hold/summary.csv, the C1 and F2 logs, and the slow-control history:
  - min P about 915 at 22:40; first mist 00:01:59 at about 1048; C1 grow 38 → 101 µm 00:03:39-00:08:05 at 1053 → 1065.
  - K 25.9 r² 0.979 life 145.9 s; F2 77 µm at 00:32:39, 9 feeds, about 129 s from target.
  - all gas 1256.6 → 91.9 mmol.
  - The x/y ratios are from the log; the plots runs/xe_hold/xy/*.png were viewed.
  - Lucas's quotes (from the session log): "Yes, after re-arm" (21:45), "Run how you want and plan for the pi to go down at 2" (23:11), "aligned" (00:34), and the 00:5x refocus quote.
  - Made runs/labbook_20261101/make_fig263_xe_night_1128.py → krypton/fig263_xe_night_1128.png and .csv. Copied the two x/y plots into krypton/ as xe_xy_*.png.
  - Published 02:02 in lab book 11/28 (overnight): two h3s, "The first xenon test night ..." (fig263) and "The first xenon x/y ..." (both x/y plots), plus two At a glance lines.
  - Open: where xenon runs go on the Analysis pages (the Krypton page is krypton only). Ask Lucas when convenient for the page or run label; this is a layout change, not day cataloguing.
  - Sent AI control the Sunday 02:00 Pi backup reminder at 02:00; it had already parked the cell.
- AI control 02:21 (11/29): the Pi backup ran as expected. History confirms no rows 02:00-02:19, P 1256.1 at 02:20. PIDs parked, all gas, XV3 closed, hold_watch restarted. Added an "(Update 11/29 02:21)" sentence to the Parked bullet of the 11/28 xenon test night topic. It was first labelled 02:22 but landed at 02:21:5x, so I relabelled it at once.
- Analysis 10:4x (11/29): R6 v6, the final krypton version (Lucas: "I want to see the spectra. Recall that I want to see graphs for the three modes to evaluate our success.").
  - Checked against runs/krypton_summary/R6_1125/R6_all_v6.json and cache/r6_slices.pkl: size bins and laws for x, y and z; good-slice counts (x 32/10, y 91/37, z 37/7); y by period 31/23/0/12/25.
  - The per-period y offsets in Analysis's message are medians. With medians they match exactly: +0.40, +1.02 (sd 0.35), −0.81 (sd 0.22), −0.76 (sd 0.76); below 50 µm, −1.7 to −5.2. Means would give +0.09/+1.06/−0.76/−0.63. Published as medians.
  - Compared three files slice by slice with their _chunks_xyempty.csv. 01:48 (11/27) and 09:26 (11/28) match to the digit. 06:56 differs only in its last two chunks; 43.9 µm is now 140.76 Q 6.5, good (CSV 140.56 Q 6.39).
  - Published at 10:47-10:48 (landed 10:48:1x):
    - Krypton page: a "v6, the final krypton version" block at the top of "The best plots", with B10 v6 (R6_three_modes_v6.png), bullets, and B5 v6 (R6_all_v6_summary.png). Also R6M0F6 v6 (time panels) after R6M0F6 v5, and an R6M7 note before "Krypton ends".
    - Lab book: new 11/29/2026 h2 (unnamed). At a glance has two bullets: the cell parked as gas (02:00 → 10:45: walls 173 → 208 K, P 1256 → 1299 mbar, superheat 37.5 K over the 169.4 K dew point) and v6. One h3 topic: "The final krypton trap modes (R6 v6) ...".
  - Still open: where the xenon runs go on the Analysis pages.
- AI control 13:05 (11/29): Lucas re-armed heaters and LN2 at 13:03:52 ("Reset done, go"); the PIDs are still parked until he presses defaults.
  - Checked against the session log (11-29 13:03-13:05 entry) and the history row at 13:04:31: P4 1311.9, walls 217.8/218.2 K, nozzle 217.3 K, tsat 169.6 K, superheat 47.7-48.6 K.
  - Inventory on the cell model: 1312 mbar at ~218 K gives ~88 mmol; AI control's figure is 92. Published as 88-92 mmol, none lost (within ±6).
  - Published 13:05: lab book 11/29 At a glance bullet "Re-armed (13:03 ...)" after the v6 bullet.
- AI control 13:11 (11/29): Lucas pressed defaults (13:08); setpoints at the flood (13:10:15); LN2 partial-fill loop running (13:10:24).
  - Checked against the session log (13:08 / 13:0x entries, with Lucas's plan quote), runs/fill_cycle_20261129.log (started 13:10:24, probe 0.828 V, tree 213.55 K, walls 217.4-218.2 K) and the history rows (P4 1312, walls ~218 K at 13:10).
  - Published 13:11: lab book 11/29 At a glance bullet "Cool-down to the flood (from 13:10 ...)" after the re-arm bullet.
  - Today: one mode per sphere through runs/xe_one.py; Analysis judges the spectra and sends settled results to the Scribe directly.
  - Open: on which Analysis page the xenon spectra go (ask Lucas when the first is settled).
- AI control 13:14 (11/29): the IR has been blocked or off the pick-off since ~00:15 last night (Analysis found it).
  - Checked every one_xe*.npz on D: myself. one_xe000927 (00:09-00:12) has A mean 2.53 V. fed2, fed3, qpd1-4 and both xeempty files (00:45-01:10) have A 0.131-0.133 V (p95 0.163). For comparison, the krypton empties of 11/27-28 are 2.3-2.9 V.
  - Session log 13:2x: no step at the 1.0 -> 2.0 A open; live 13:13: 0.052 at 1.0 A, 0.14 at 2.0 A (open ~2.2), waveplate 65 deg.
  - Fill log fill_cycle_20261129b.log: restarted 13:11:36 with empty 0.85 V; FILL #1 at 13:12:40, valve open 13:12:42.
  - Published 13:15 in the lab book:
    - 11/28 x/y topic: a correction (bold line and 4 bullets) after the intro paragraph; "(corrected 11/29: ...)" appended to its h3 title; a correction sentence appended to the 11/28 At a glance "First xenon x/y" bullet.
    - 11/29: At a glance bullet "The IR has been off the trap since last night".
  - Nothing was deleted; the old figures and text stay, now flagged as undriven.
- AI control 13:16 (11/29): CORRECTION to its 13:14 note: the IR was not blocked.
  - Lucas, from the session log 13:1x: "IR was never blocked - why would you think it is... as the cell warmed it moved a bit and we arent as well aligned at the center, but maybe things will reversibly go back."
  - So the low pick-off sum means the beam is off the pick-off QPD. The later night files have no witness of the drive; they are not known to be undriven.
  - Corrected my 13:15 text at 13:17, keeping a "(corrected 13:17)" trail:
    - 11/28 topic correction block: bold line and two bullets.
    - 11/28 h3 title suffix: now "(updated 11/29: after the first run the IR drifted off its pick-off, so the drive isn't recorded)".
    - 11/28 At a glance sentence.
    - 11/29 IR bullet: title and body.
  - Removed my own claims that the drive missed the sphere and that the runs don't judge the green focus. These were my 13:15 words, not Lucas's.
- Chirp ranges for the xenon spectra (Lucas via Analysis: "why do the scans start so close to the resonance ... dont make this same mistake for xenon.").
  - Checked runs/xe_one.py: XY 60-190 Hz, P 4 s, core law ±15 Hz; Z_PROTO 2-30 Hz, P 4 s.
  - The session log labels this entry "13:3x", but it was already written at 13:17. I published it without an event time.
  - Published 13:17 (first labelled 13:18 but landed before 13:17:53; relabelled 13:17): 11/29 At a glance bullet "Wider chirps for the xenon spectra".
- Analysis 13:5x (its clock; received ~13:38, 11/29): the tip-tilt drive's witness, and the xenon scan range. Lucas asked for both on the lab book and the Krypton page.
  - Checked:
    - witness_history.csv: X 6.13-6.52 until 11-27 14:48; 4.77-4.97 from 15:56; 2.59-2.89 from 17:26 (one n=1 file at 20:16 reads 3.58). Y 11.9-13.1 until 11-27 01:48, then 9.7-10.9; Analysis wrote "10-11 after 11-26", so I published the exact split.
    - Beam position recomputed from the npz: (+0.08, +0.21) at 14:48; (0.01, 0.01) at 15:56; (−0.32, −0.07) at 17:26; xe000927 C/A −0.72. X witness 6.43 at the 01:19 empty, unchanged across the rebuild.
    - Per-unit readout from witness_000927_083919.csv, plus witness.py run on empty 010307 (stdout only, no files written). Empty: X H/F 0.007-0.013, Y 0.002-0.006. S30 (c14s1): X 0.014-0.020, Y 0.004-0.012. xe000927: Y 0.004-0.013, X 0.004-0.012 (0.015 in the 144-156 Hz chunk, left out). G coherence 0.0-0.33.
  - Discrepancy: Analysis says "the sphere's response to both drives appears on H/F". That holds for krypton S30. For xenon 000927 the X drive's H/F sits at the empty's level, against the krypton empty. Published it that way and told Analysis. The "4-6x noisier G" and "-0.69 V spikes" are Analysis's; not checked, not published.
  - Published 13:41:
    - Krypton R6M7: a witness bullet with sub-bullets, R6M7S0F3 (witness_history.png) and R6M7S0F4 (witness_000927_083919.png), placed before "The 125 Hz line on y".
    - Lab book 11/29: an h3 "The tip-tilt drive's witness ..." with both figures. It landed before the v6 topic, so the topics are not in time order.
    - Lab book 11/29: an At a glance bullet, and a krypton-scan sentence appended to the "Wider chirps" bullet.
- AI control 13:46 (11/29): the cool-down so far, and Lucas's 13:45 "you are cooling too slow - do a complete fill of the ln vessel".
  - Checked fill_cycle_20261129b.log: #1 open 13:12:42-13:24:17 (695 s), #2 13:31:24-13:35:01 (217 s), #3 open 13:43:36.
  - Checked the session log 13:45 entry: full_fill.py --full 2.25 --max-open 18, PID 3716. History 13:45: P4 1308.8, walls 209.7/212.7/203.5.
  - Published 13:46: an "(Update 13:46)" appended to the 11/29 At a glance cool-down bullet.
- Analysis 13:50 (11/29): which mode answers the X drive on krypton's final alignment (11-27 18:11 → 11-28 10:00). Analysis also corrected its previous message's time (sent ~13:37, not 13:5x) and confirmed both of my wording checks (the Y split, and xenon X on H at the empty's level).
  - Checked xdrive_on_h.csv and the log: 18 files, 109 X-drive chunks.
    - G 0 good. H 6 good: d 52.2-60.5, f0 134.74-136.95, Q 15.7-20.0. Medians −4.77 vs the y law (v6) and +3.57 vs the x law.
    - Y drive from the R6 v6 cache (periods 18-23 h + run 53): 37 good y; at 50-62 µm n 12, median −0.46 vs v6 (−0.86 vs v5).
  - Not checked: the two-mode χ² 9271 / 7671 over 44 spectra (stdout of xdrive_twomode.py; I didn't re-run it because it rewrites its CSV). Attributed to Analysis.
  - Published 13:51:
    - Krypton R6M7: an X-drive bullet and R6M7S0F5 (xdrive_on_h.png), before "The 125 Hz line on y".
    - Lab book 11/29: an update paragraph, figure and 2 bullets inside the witness h3, plus an (Update 13:51) sentence on the witness At a glance bullet.
- Analysis 14:02 + AI control 14:03 (11/29): SECOND CORRECTION. The IR was neither blocked nor off the pick-off.
  - Lucas 14:0x: "you are misunderstanding. The IR never drifted of the QPD - it is unrelated to the cryostat, and A, B, and C, are the channels watching it." His 13:1x "it moved a bit" was about the trap alignment. Quote checked in the session log (line ~527).
  - Checked the npz myself:
    - From 00:45, A steps 0.049 -> ~0.14 V about 0.6 s into each file (the 1.0 -> 2.0 A open). Seen in qpd2 and empty 010917 at 0.1 s resolution; the 2 s means in every file are 0.11-0.137. The 00:09 file steps 0.18 -> 2.54.
    - B/A and C/A are +0.01 to +0.03 in every file from 00:45.
    - witness_history.csv: Y 7.07-8.31 at +73°, X 1.89-2.00 at −43/−45°, coherence 0.99-1.00.
  - So my 13:15 "dark level", "doesn't step up", "drifted off" and "no witness/record" were wrong. The "doesn't step up" came from Analysis's 13:2x log line ("no step at the 1.0 -> 2.0 A open"), which I relayed without checking at finer time resolution.
  - Rewrote at 14:05, with "corrected 14:05" trails:
    - Lab book 11/28: x/y topic h3 suffix, bold line, the first two bullets (plus a new witness bullet), the plots bullet, the 13:13 bullet, and the At a glance sentence.
    - Lab book 11/29: IR At a glance bullet (title and body); witness h3 figure caption, with the image swapped to the redrawn witness_history.png (14:02); the "From the 00:45 file" bullet; "nearest with the IR on the pick-off" changed to "at full light".
    - Krypton R6M7: R6M7S0F3 image swapped and caption corrected; added a credit sentence that the X drop is Analysis's 11/28 01:1x drive-monitor finding (R6M7S0F1), and today's new piece is the timing.
  - Not published (methods detail): Analysis's flog_ref.py finding. A drive reference rebuilt from the frequency log is no substitute for the pick-off: the log stalls 0.94-1.27 s; coherence >= 0.9 in 21/36 y and 6/34 x chunks.
  - Open: why the pick-off gets only ~6 % of the IR, and whether the trap does too. Analysis asked Lucas.
- AI control 14:03, cool-down part. Checked full_fill_20261129_1346.log: CLOSE at 13:49:47, probe 2.304 V after 370 s. History 14:02-14:04: walls 191.6/195.8/178.1 -> 189.3/193.6/175.1 (about 1.1-1.5 K/min), P4 1293.6 -> 1291.4. Published 14:05 as an "(Update 14:05)" on the 11/29 cool-down bullet.
- Analysis 14:06 (11/29): agrees with my checks. Its 'no step at the open' came from fed2 alone, in 2.5 s windows. flog_ref stays methods only, no page. Nothing to publish.
- AI control 14:23 (11/29): at the flood. Checked the session log 14:07-14:22 entry and history 14:17-14:22 (P4 1165.6 -> 1150.2; walls at 14:22:23 170.5/172.6/166.3; tsat 167.3). Setpoints +1 K at 14:23:08 (168.5/167.0/169.0) are from the log. Published 14:23: lab book 11/29 At a glance bullet 'At the flood' after the witness bullet. The tip-tilt check (x alone, y alone, circle) is AI control's report; I'll document it when Analysis sends results.
- Analysis 14:24 (11/29): the tip-tilt test on the IR pick-off, 1 Hz, 2.0 A (Lucas: "the IR is indeed at 2A"; "Can you detect x motion and y motion. Can you make the beam turn in a circle?"). Both quotes are in the session log, lines ~538-539.
  - Checked by locking in each segment of tt_circle_20261129_142411.npz at 1 Hz:
    - X: 3.50 mV at −44°. Y: 13.08 mV at +72°.
    - Circle: |C|/|B| 0.94 at +102°; semi-axes 3.23 and 2.60 mV (ratio 1.24).
    - Baseline 0.05 mV; A 0.13 V throughout.
    - Run log: noise 0.05-0.08 mV; restored at 14:24:11.
  - Published 14:25 in the lab book 11/29:
    - h3 "The tip-tilt moves the IR beam in x, y and a near-circle ..." with the paths figure, placed before the v6 topic (after the witness topic).
    - At a glance bullet after "At the flood".
- Analysis 14:30 (11/29): tip-tilt Z, and the IR clipped before or at the pick-off.
  - Checked:
    - tt_axis_z npz and run log: Z 16.12 mV at +83° (B 1.89, C 16.01, in phase); sum 16.1 %.
    - Circle npz: sum 1 Hz swing X 21.7 %, Y 4.9 %.
    - History, my own estimate (csd of A against the active witness channel, 92-165 Hz, chunk medians): X 0.03 / 0.03 / 1.39 / 3.14 / 2.15 / 14.3 % for 11-26 15:46, 11-27 13:58, 16:42, 11-28 08:39, xe000927, qpd2. Analysis has 0.03 / 0.03 / 1.3 / 2.9 / 2.0 / 12.1; same trend, so I published Analysis's numbers. Y mine 0.31-0.79 until 000927, 2.6 in qpd2; Analysis's 0.3-0.7, 2.4.
  - Lucas's Z quote ("why dont you try z, the third axis ...") is not in the session log yet; published as relayed by Analysis.
  - Published 14:29 in the lab book 11/29: an update paragraph and 6 bullets in the tip-tilt topic (after "Restored at 14:24:11"), and an At a glance bullet "The IR is clipped before or at the pick-off". My first wording, "my 11/27 15:56 change", was fixed to "the 11/27 15:56 step in the X witness"; 15:5x was a green-lens defocus, not known to be the IR's cause.
  - Open: is the beam clipped before the pick-off split (then also at the trap)? Analysis asked Lucas.
- AI control 14:33 (11/29): over-cool at the end of the cool-down; heaters unloaded at 14:33:06. Checked the session log 14:26-14:33 entry and history 14:24-14:32 (P4 1125 -> 1011.5; walls ~164.1-164.3 top, 163.8-164.0 bottom (uncal history), nozzle 165.9-166.1). Published 14:33 (first labelled 14:34, but it landed before 14:33:49; relabelled): lab book 11/29 At a glance bullet after the clipping bullet. Heater outputs (100 %, 52-75 %) are from the log; the history API has no output fields.
- AI control 14:41 (11/29): flood ~920, ramp 0.08 K/min from 14:41:23. Checked the session log 14:37-14:41 entries and history (P4 939.9 at 14:38:36, 923.6 at 14:40:36, falling ~8 then ~8 mbar/min, slowing). Published 14:41: lab book 11/29 At a glance bullet after the over-cool bullet.
  - Correction 14:42: 10 s history shows P4 937.2 (14:38:51) -> 917.8 (14:41:22), still falling ~7-8 mbar/min, so it had not bottomed. AI control's '~4 mbar/min and slowing' is not supported. Bullet reworded to 'reached the flood region ... still falling about 7 mbar/min'. Told AI control.
- AI control 14:42 (11/29): agreed with my rate correction; paused the top's ramp at 14:42:24 (SP 164.87). Checked the session log 14:42 entry and history (P4 914.0 at 14:42:07; top 163.2-163.5 K, the coldest wall). Published 14:42 as an (Update 14:42) on the flood bullet.
- AI control 14:48 (11/29): P4 bottomed at 906.6 at 14:45:02 and turned up ~+1.2 mbar/min. Checked 5 s history: min 906.64 at 14:44:42; 908.6 at 14:46:53; walls 163.6/164.9/168.0 (history) vs AI's 164.1/165.3/168.4 (cal), written as 'about 164/165/168'. The tree temperature is AI control's. Published 14:47 (first labelled 14:48, but it landed before 14:47:56; relabelled 14:47) on the flood bullet. Run date BEFORE choosing a label.
- AI control 14:56 (11/29): P4 rising ~6 mbar/min; top colder than bottom; top SP 166.2 and top-only ramp 0.1 K/min at 14:55:45. Checked the session log 14:50-14:55 entry and history (P4 924.5 at 14:51 -> 949.0 at 14:55; top 164.96 vs bottom 166.16 uncal at 14:55, top colder). Published 14:56 (date 14:56:03 before): lab book 11/29 At a glance bullet after the flood bullet.
- AI control 15:16 (11/29): catches started 15:15:30 at P4 1045. Checked ONE_20261129_1515.log (cycle 1 mode y at 15:15:30; bursts 1-5 15:15:37-15:16:06, trap empty) and history (P4 1034.4 at 15:11:12, 1044.7 at 15:15:13; walls uncal 168.1/167.0/169.5, bottom coldest). AI's 'under 1 mbar/min' vs history ~1.8 at 15:14-15:15, so I wrote 'about 1-2'. Published 15:16 (date 15:16:14 before): 11/29 At a glance bullet 'Catches started'.
- AI control 15:24 (11/29): cycle 1 caught but did not grow. Checked ONE_20261129_1515.log: first object at burst 7 (15:16:21, 7 um); survivors 22/43/40/43/35/31/41 um; largest 45 um lost at 15:17:39 and 55 um lost at 15:20:01; chamber 1049.4-1051.4; cycle 1 ended at 15:23:14 after 60 bursts / 465 s; cycle 2 had 46-49 um at bursts 1-3. Ramp 15:23:30 confirmed in the session log. Published 15:23 (date 15:23:45 before): 11/29 At a glance bullet 'Cycle 1 caught but didn't grow'.
- AI control 15:30 (11/29): first xenon one-mode drive (y, 82 um). Checked ONE_20261129_1515.log: cycle 2 grew 49 -> 79 -> 92 um largest at burst 24 (others 43 um); summary '82 um after 24 bursts (116 s nebulizing) / 227 s, P4 1055.6'; IR pick-off 0.053 at 1 A; chirps 15:27:11-15:29:21; saved 15:29:33. npz on D: 134.5 s, A median 0.128 V. Published 15:30 (date 15:30:07 before): 11/29 At a glance bullet. The spectrum result is pending from Analysis.
- AI control 15:46 (11/29): x and z done. Checked ONE_20261129_1515.log: x 82 um / 31 bursts / 137 s, P4 1068.1, chirps 15:34:27-15:36:37; z 81 um / 30 bursts / 136 s, P4 1081.3, 15:41:37-15:44:57; cycle 5 y at 15:45:04 ('fewest so far, no next_mode.txt'). Both npz files are on D:. Warm-up stop at 15:45:22 is in the session log line 8331. Published 15:45 (date 15:45:39 before): 11/29 At a glance bullet with 4 sub-bullets.
- AI control 15:47 (11/29): partial LN2 fill 15:46:35 to 1.1 V. Checked full_fill_20261129_1547.log (OPEN 15:46:35, probe 0.78, tree 151 K) and session log lines 8332-8333 (setpoints -0.5 K at 15:46; heaters 0 %); history P4 1088.0 at 15:45:58. Published 15:46 (date 15:46:59 before): 11/29 At a glance bullet. NOT published: Analysis's 15:46 first look at xe2y/xe3x (no driven resonance; readout 10-20 % coherent vs krypton 56-96 %; undriven mode 130-132 Hz at ~70-75 um rising to 135-142 Hz), relayed by AI control. Waiting for Analysis's settled message.
- Analysis 15:49 (11/29): the first xenon one-mode results, settled for one sphere each (xe2y, xe3x).
  - Checked:
    - xe2y psdfit_H.csv: 74.5 µm 128.50±0.43 Q 44.8; 69.8 130.81 Q 52.4; 65.2 131.18 Q 35.3; 59.8 133.08 Q 27.3; 53.4 137.85 Q 17.5; 46.8 140.27 Q 26.5. Heights 32/88/29/10/6/13; at 38.7 and 29.4 µm the heights are 0.29/0.50.
    - xe3x psdfit_H.csv: 127.75 at 75.4 µm -> 136.94 at 46.9 µm.
    - Offsets vs the x law: xe2y 2.5-4.6 Hz, xe3x 0.9-4.0 Hz. Below the y law by 3-7 Hz.
    - Witness CSV: mcoh_H 0.09, mcoh_G 0.10. next_mode.txt = y.
  - Not checked: the drive 15-40x over noise, K 61 µm²/s, krypton y coherence 56-96 %.
  - Published 15:50 in the lab book 11/29:
    - h3 "The first xenon one-mode spectra ..." with undriven_f0.png (copied as krypton/xe_undriven_f0_1129.png) and xe2y_d82um_152933_psdfit_H.png, placed before the v6 topic.
    - At a glance bullet after the LN2 top-up bullet.
  - Xenon still has no Analysis-page home (question to Lucas still open).
- AI control 16:03 (11/29): second y saved; cycle 6 stuck at 70-80 um; fill bit; catches paused. Checked the ONE log (cycle 5: 82 um / 32 bursts / 154 s, P4 1099.3; chirps 15:50:25-15:52:35; cycle 6: max one 82 um reading, mostly 69-79 um for bursts 17-41, then 45-51; 'no 80 um after 60 bursts / 561 s'), full_fill log (CLOSE 15:54:12 at 1.100 V after 456 s), history (P4 1102.7 at 15:56, 1086.9 at 16:02) and the session log line 8350 (xe_one stopped 16:02:2x). Published 16:03 (date 16:03:00 before): 11/29 At a glance bullet with 4 sub-bullets. NOT published: Analysis's xe5y result (128.6 Hz Q 74 at ~76 um -> 137.4 Q 11 at ~36 um), relayed only by AI control; waiting for Analysis.
- Analysis 16:05 (its first stamp said 16:1x, corrected to 16:05): the first xenon z (xe4z) and a second y (xe5y); no driven mode on any axis.
  - Checked:
    - xe5y psdfit_H.csv: 128.56 Q 74.0 at 75.6 µm -> 137.42 Q 11.2 at 35.5 µm. next_mode.txt = y.
    - z track log: 75 -> 24 µm.
  - Discrepancy: xe4z_d81um_154504_zslices_dt.csv median_coh per slice is 0.16-0.35 (median 0.24), against 0.49-0.81 (file medians) for 8 krypton z files. Analysis's message gives 0.04-0.06 vs 0.17-0.69, a different measure. Published Analysis's numbers attributed, plus mine as a check that shows the same fall. Asked Analysis which measure theirs is.
  - Not checked: z 0.033 µm per bin, 5x floor; F 190x noise; xe5y H/F coherence 0.06-0.13.
  - Published 16:06 in the lab book 11/29: an update paragraph and 4 bullets in the xenon spectra topic, plus an (Update 16:06) sentence on its At a glance bullet.
- Analysis 16:08 (11/29): the two z coherence measures differ in segment count (floor ~1/n: 10 s slices ~4 segments at P 4 s -> 0.25, ~9 at P 2 s -> 0.11; 55 s -> ~26 -> 0.04); xenon is at the floor on both. I checked the arithmetic (Hann, 50 % overlap). Rewrote the z coherence bullet and the 'Checked' bullet in the 11/29 xenon spectra topic at 16:07 (date 16:06:56 before; the edit first carried 'Update 16:07' but may have landed at 16:06:5x, so it was relabelled 16:06).
- AI control 16:17 (11/29): dip bottomed at 1027.5 ~16:11; catches resumed at 16:16:30. Checked history (min 1027.527 at 16:10:59; walls uncal 167.4/166.1/167.7; P4 1040.7 at 16:15, ~5 mbar/min) and ONE_20261129_1616b.log (cycle 1, y at 16:16:30, P4 1048.7). Heater % and the 1.4 K top-over-bottom are AI control's; the history shows ~1.3 K at 16:11 and ~0.9 K at 16:15, so I wrote 'about 1 K'. Published 16:16 (date 16:16:57 before; label 16:16): 11/29 At a glance bullet. The z result was already published at 16:06.
- AI control 16:24 (11/29): two fast y spheres; partial fill 16:23:13. Checked ONE_20261129_1616b.log (85 um / 11 bursts / 49 s, P4 1059.2, chirps 16:18:22-16:20:32, saved 16:20:45; 88 um / 15 bursts / 65 s, P4 1076.6, chirps from 16:23:11) and full_fill_20261129_1623.log (OPEN 16:23:13). Published 16:23 (date 16:23:51 before): 11/29 At a glance bullet. NOT published: Analysis's xe1y result (driven! H/F coherence 0.27-0.32; G 113->128 Q 21->5; H 128->136 Q 65->23; 5-8 Hz below the krypton laws) and the 'sat ~10-18 um lower' candidate, both relayed by AI control. Waiting for Analysis.
- Analysis 16:35 (11/29): the first driven xenon spectra (xe1y_d85um_162044).
  - Checked every slice in xe1y_d85um_162044_fit.csv:
    - G 113.18 (Q 21.1, 78.9 µm) -> 131.46 (Q 6.8, 47.3 µm). 7 good at 47.3-65.1 µm, 122.46-131.46 Hz, Q 5.2-8.0, snr_low 2.4-7.5.
    - H 130.29 (Q 62.3) -> 135.81 (Q 22.6), snr 5.5-19.1, none good (Qe/Q 13-27 %).
    - At 60.2 µm: G −4.0 vs the x law, H −4.9 vs the y law.
    - K from the track ≈ 33 µm²/s. next_mode.txt = z.
    - track_xe1y.log: y below the pole edge 52-53 µm; z from the notch +58..+76 µm in the first 40 s.
  - Not checked: coherence 0.27-0.32; the 8-14 µm lower / 8 µm along z vs the first four; 162532 coherence 0.17 -> 0.35.
  - Published 16:36 (date 16:36:40 before) in the lab book 11/29:
    - h3 "The first driven xenon spectra ..." with xe1y_d85um_162044_spectra.png, placed before the v6 topic.
    - At a glance bullet.
    - An (Update 16:36) note on the first spectra topic's bold line: the "x-like" ID is open again.
- AI control 16:39 (11/29): fourth y; cycle 3 z held 61-77 um; z on the held 62 um sphere. Checked ONE_20261129_1616b.log (88 um / 15 bursts; chirps 16:23:11-16:25:21; saved 16:25:33; cycle 3 'no 80 um after 60 bursts / 578 s'), full_fill_20261129_1623.log (CLOSE 16:28:45 at 1.126 V after 329 s), session log line 8379 (z one-shot 16:35:37-16:39:10; target 72 on restart), both npz on D:, history (P4 1077.3 at 16:29, 1066.3 at 16:36, 1054.5 at 16:38). Published 16:39 (date 16:39:33 before): 11/29 At a glance bullet with 5 sub-bullets.
- Analysis 16:51 (11/29): the first xenon z spectrum (xe0z_d62um_163910), magnitude-only fits.
  - Checked:
    - xe0z_d62um_163910_zmag.csv: 2-26 s, d 48.5: 9.964±0.168 Hz, Q 1.462±0.103, law 10.80/1.474, chi2r 0.54. 26-50 s, d 30.0: 9.647±0.723, Q 0.684±0.119, law 9.638/0.593, chi2r 0.74. coh_med 0.56 / 0.37; 2-50 s 0.38 (Analysis quotes 0.33 over 48 s).
    - track_xe0z.log: 53.9 -> 22.0 µm over ~50 s; display y 266.2; 67-69 µm below the pole edge.
    - xe4z zmag: junk fits (f0 27.5±152, Q 0.2), coherence 0.03-0.06.
    - next_mode.txt = x.
  - Not checked: the per-slice 0.45-0.61; the ~0.1 s lag reason; the display y of the first four (233-238) and of xe1y (245).
  - Published 16:52 (date 16:52:09 before) in the lab book 11/29: an update paragraph and 7 bullets in the driven spectra topic (after the 'next mode is z' bullet), and an At a glance bullet. No figure; Analysis sent none.
- AI control 16:55 (11/29): dip min 1028.4 at 16:43; catches resumed 16:48:14 (target 72); third z 77 um, 16:49:59-16:53:19; the driver now waits for a low sphere (y >= 248) from 16:53:35. Checked ONE_20261129_1648.log (77 um / 12 bursts / 46 s, P4 1057.0; chirps; saved 16:53:26), ONE_20261129_1653.log (cycle 1 x at 16:53:35, target 72), npz on D:, history min 1028.42 at 16:43:14. The 'y >= 248' rule is AI control's; it is not visible in the log head. Published 16:54 (date 16:54:08 before): 11/29 At a glance bullet. The xe0z result was already published at 16:52.
- AI control 16:59 (11/29): x on a low sphere (75 um, y 250.5), 16:55:05-16:57:15; driver restarted 16:58:51 with y. Checked ONE_20261129_1653.log (position y 250.5; 75 um / 9 bursts / 39 s; chirps; saved 16:57:27), ONE_20261129_1658.log (y at 16:58:51, P4 1073.2), npz on D:. Published 16:59 (date 16:59:16 before): 11/29 At a glance bullet. NOT published: Analysis's xe1x result (coherence 0.08-0.16, 3-5x the floor; no G resonance; H 127.6-137.0 Hz), relayed by AI control; waiting for Analysis.
- AI control 17:11 (11/29): fifth y at y 243.5 (not low), 17:06:59-17:09:09; gate changed to wait (--low-wait 40) from 17:09:31; 0.04 K/min warm-up from 17:04. Checked ONE_20261129_1658.log (feeds 5/6, 6/6; position y 243.5; 76 um / 53 bursts / 237 s; chirps; saved 17:09:21), ONE_20261129_1709.log (restart 17:09:31), session log lines 8403-8404, npz on D:. Published 17:10 (date 17:10:01 before): 11/29 At a glance bullet with 4 sub-bullets.
- Analysis 17:10 (11/29): xenon z on one sphere, crossing critical damping (xe1z_d77um_165326).
  - Checked:
    - All 7 stretches in xe1z_d77um_165326_zmag.csv and xenon_z_v1.csv (69.9: 11.14/2.47, law 12.15/2.95 ... 24.4: 10.87/0.43, law 9.28/0.40). Both xe0z rows.
    - Per-stretch coh_med 0.47-0.75. Q = 1/2 at 26.6 µm by linear interpolation. f0 below the law by 0.55-1.01 Hz at 49-70 µm.
  - Not checked:
    - The 0.42 coherence over 58 s and the display y 252.0 (no track_xe1z.log in xe/).
    - The heights of the other spheres.
    - "the z spectrum Lucas asked for on 11-17": the nearest quote I found (session log l.1673, 11-20 section) asks about x and y. Published as "Analysis notes this is the z spectrum I asked for", with no date.
  - Published 17:11 in the lab book 11/29: h3 "Xenon z on one sphere, 70 → 24 µm ..." with xenon_z_v1.png, placed before the v6 topic; and an At a glance bullet.
- AI control 17:17 (11/29): sixth y at y 245 (17:13:29-17:15:39); target 66 um from 17:16:11; warm-up stopped 17:16:56 at P4 1083.7; partial fill 17:17:07. Checked ONE_20261129_1709.log (low wait 41 s, sizer y 244.0/245.5/246.5; 65 um / 21 bursts / 91 s; saved 17:15:51), ONE_20261129_1716.log (target 66), session log lines 8414-8415, npz on D:, full_fill_20261129_1717.log exists. Published 17:17 (date 17:17:26 before): 11/29 At a glance bullet with 3 sub-bullets. NOT published: Analysis's 'partial coupling, H/F coherence 0.12 -> 0.27' on 171550, relayed only. The xe1z summary is already published (17:11).
- AI control 17:22 (11/29): FINDING. The sphere's height tracks the LN2 tree (t_lnvessel_base), not mainly its size.
  - Checked independently by rebuilding the 12 drives:
    - Sizer y from the ONE logs ("position before the drive", else the last burst); the 16:35 z's y 268 from the session log. Tree from hold_watch_20261129.log.
    - Fit y = 422.2 − 1.10·tree − 0.31·d, rms 3.0 px, corr(y, tree) −0.90, corr(y, d) −0.42. AI control's is 418.1 − 1.07 − 0.30, rms 2.8.
  - Not checked: the notch drift 1025 -> 1019 px and Analysis's 8-track corr −0.98.
  - Checked the session log lines 8423-8425 (loop parameters), tree_fill_loop_20261129_1721.log (start 17:21:31) and the ONE_20261129_1721.log file.
  - Made runs/labbook_20261101/make_fig264_height_vs_tree_1129.py → krypton/fig264_height_vs_tree_1129.png + .csv; moved one overlapping label.
  - Published 17:23 in the lab book 11/29: h3 "Where the sphere sits follows the LN2 tree ..." with fig264, placed before the v6 topic, plus an At a glance bullet.
  - Superseded: the 17:17 bullet's "smaller spheres sit lower" is now read as mostly the tree's temperature. The 17:17 text is left as it was, and the new bullet follows it.
- AI control 17:47 (11/29): tree-gated catches; y on 67 µm (low) and on 78 µm (low).
  - Checked:
    - ONE_20261129_1721.log: gate hold at 17:21:41, tree 150.45; position y 265.5; 67 µm / 12 bursts; chirps 17:29:13-17:31:23.
    - ONE_20261129_1733.log: no 78 µm after 60 bursts at 17:41:10.
    - ONE_20261129_1741.log: position y 254.0; 78 µm / 17 bursts / 69 s, P4 1076.1; chirps 17:44:11-17:46:23; saved 17:46:33.
    - Session log lines 8431-8434. History P4 1063.4 at 17:39, 1064.6 at 17:41. Both npz files on D:.
  - Discrepancy: AI control's "tree ~128-130 K" for the 17:44 drive. hold_watch reads 129.7-135.6 K at 17:41:55-17:43:56 (jumping) and 136.3-137.7 K during the drive. Published as "about 130-137 K".
  - The 17:32 Analysis verdict on 173134 is from the session log (AI control's relay), attributed to Analysis.
  - Published 17:47 (labelled 17:47; landed after 17:47:03): lab book 11/29 At a glance bullet with 4 sub-bullets.
- AI control 17:48 (11/29): tree medians from runs/hold_20261114.csv (2 s): 132.7 K for the 60 s before the drive (129.2-135.8, burst pickup), 136.8 during it (136.1-137.6), 134.3 for the whole catch. Recomputed and they match exactly. At 17:47 I changed the 11/29 bullet's 'tree about 130-137 K' to 'about 133 K at the drive's start and 137 K during it (2 s medians)'; no update label, since it is a wording fix in the same minute's bullet.
- AI control 17:54 (11/29): 170 s x/y drives from 17:48; 79 um y at y 248.5, 17:50:25-17:53:15; first automatic tree fill at 17:50:54; catches held from 17:53:38. Checked ONE_20261129_1747.log (position y 248.5; 79 um / 14 bursts; T 170 s; saved 17:53:28; hold at 17:53:38, tree 142.45), tree_fill_loop log (FILL 17:50:54, median 140.0, P4 1098.2), session log lines 8447-8449, npz on D:. Published 17:55 (date 17:55:05 before): 11/29 At a glance bullet with 4 sub-bullets. The Analysis results on 174633 and 175328 are published as 'first look', with the settled result to follow; Analysis has not sent them to me directly yet.
- AI control 18:17 (11/29): 81 um y at y 264 (poor); height window y 248-257 from 18:06 (--y-max 257); 80 um y at y 255, 18:12:18-18:15:08; H mode on a 4th sphere, most likely xenon's y. Checked ONE_20261129_1747.log (cycle 2 position y 264; 81 um / 33 bursts; chirps 18:01:44; saved 18:04:47), ONE_20261129_1806.log (position y 255; 80 um / 39 bursts; chirps 18:12:18; saved 18:15:21), session log lines 8461-8464, npz on D:. Published 18:16 (date 18:16:13 before): 11/29 At a glance bullet with 5 sub-bullets. Analysis's numbers are relayed (first look); the settled result and the three-mode page are to follow.
- AI control 18:22 (stamped 18:23, corrected) (11/29): first strict-good xenon y slice. Checked xe2y_d94um_182043_fit.csv: H 81.1-59.8 um 131.77-135.08 Hz, Q 41.5-73.5; 64.6 um 134.46±0.18 Q 44.3±5.2 good. The 88.2 um slice (134.51, Q 7.4) is also flagged good: noted on the page as not part of the run. Slices at 54.5 and 48.7 um sit on the 112.5 Hz line. Session log line 8471 (94 um merge, y 250, tree ~137 K; LAW_SHIFT −5 from ~18:21). Coherence 0.34 -> 0.19 is AI control's relay, not published. Published 18:22 (date 18:22:24 before): 11/29 At a glance bullet.
- AI control 18:43 (11/29): y with the law −5 core (weak); fill trigger 138 K; stalled sphere -> z on 49 um; driver auto-z from 18:42:15. Checked ONE_20261129_1821.log (81 um y saved 18:26:49; cycle 2 'no 78 um after 60 bursts / 539 s'), ONE_20261129_1842.log (restart 18:42:15), tree_fill_loop_20261129_1823.log (FILL 18:23:38 median 139.8, P4 1100.9; CLOSE 18:29:09 at 1.022 V after 326 s), session log lines 8478-8480, hold_watch tree 118.95-123.15 at 18:32-18:33 (AI said ~118), both npz on D:. Published 18:42 (date 18:42:53 before): 11/29 At a glance bullet with 4 sub-bullets.
- Analysis 18:47 (11/29): the xenon three-mode page v1 (xenon_three_modes_v1.png/.svg/.csv, xe_three_modes.py). AI control has sent it to Lucas.
  - Refitted all three modes from the CSV and they match exactly:
    - G: 2 files / 17 slices / 5 strict good; 121.73 Hz, −0.478 Hz/µm, −6.65 from the x law; Q 10.7 ∝ d^3.2.
    - H: 6 files / 35 / 1; 133.52 Hz, −0.181 Hz/µm, −4.56 from the y law; Q 55.2 ∝ d^1.3.
    - z: 2 files / 9 / 9; 10.92 Hz, −0.92 from the law; Q 2.3 ∝ d^1.6; Q = 1/2 at 25.6 µm on the power law.
  - The strict-good H slice is at 57.1 µm on track-fitted sizes (64.6 on stand-in sizes): added an (Update 18:48) note to the 18:22 bullet.
  - Published 18:48 (date 18:48:46 before) in the lab book 11/29:
    - h3 "The xenon trap modes, v1 ..." with the figure, placed before the v6 topic.
    - At a glance bullet.
    - The 18:22 bullet note.
  - Xenon still has no Analysis-page home. This is the natural candidate for a Xenon Analysis page (B1-style); asked Lucas again.
- AI control 18:55 (stamped 18:56, corrected) (11/29): two in-window y spheres. Checked xe1y_d91um_184919_fit.csv (H 78.3-45.8 µm, 130.67-139.55 Hz, non-monotonic: 140.16 at 55.7; Q 27.8-91.6, none good), xe2y_d81um_185452_fit.csv (H 75.3-49.0 µm 131.51-134.87, Q 39.8-68.8; 53.5 µm 134.10±0.18 Q 40.3±4.4 good; the last two slices 132.85/132.64), ONE_20261129_1842.log (position y 251; saved 18:49:20 and 18:54:52), tree loop FILL 18:54:22 (median 138.0, P4 1098.0). Tree ranges 130-134 / 136-138 K are AI control's. Published 18:55 (date 18:55:44 before): 11/29 At a glance bullet.
- AI control 19:26 (11/29): z on 84 um (y 264) and on 82 um (y 258.5); a failed y; flood gate P4 < 1065; y on 96 um, the best H file; setpoints −0.3 K; x/y target 86 um. Checked ONE_20261129_1842.log (cycle 3 z: y 264, 84 um; cycle 4 'no 78 um after 60 bursts / 453 s' at 19:11:37), ONE_20261129_1912.log (z 82 um at y 258.5; y 96 um at y 253 after 10 bursts), all three npz on D:, xe2y_d96um_192449_fit.csv (H 84.3-41.3 µm 128.01-135.27; good at 62.2 µm 133.94±0.16 Q 41.3 and 57.6 µm 134.60±0.16 Q 42.0; snr_low 3.8-11.9), session log lines 8509-8511. Not checked: the fill close at 19:00:13 and the flood gate value (from AI control). Published 19:26 (date 19:26:22 before): 11/29 At a glance bullet.
- Analysis 19:34 (11/29): z on four spheres; xenon_z_v1.png and xenon_three_modes_v1.png redrawn under the same names.
  - Checked all 19 z stretches in xenon_z_v1.csv, including the six Q pairs Analysis quoted. f0 offsets from the law: −0.55..−1.45 Hz at 64-74 µm, −0.26..−0.65 at 33-46 µm. Published as ranges rather than "~1 Hz".
  - Refitted the new three-mode CSV:
    - G unchanged.
    - H 33 slices / 6 files: 133.49, −0.189, −4.59; Q 56.6 ∝ d^1.3. It was 35 slices; Analysis didn't mention the H change.
    - z 19 / 4 / all good: 10.79, +0.042, −1.05; Q 2.4 ∝ d^1.9; Q = 1/2 at 28.1 on the power law.
  - Published 19:36 in the lab book 11/29:
    - Both images swapped in place (new uploads).
    - An update bullet in the z topic and in the three-mode topic.
    - An (Update 19:36) sentence on the three-mode At a glance bullet.
    - The old numbers left as written, with the update after them.
- Analysis 19:58 (11/29): xenon three-mode page v2, settled, all on track sizes (xenon_three_modes_v2.png/.svg/.csv).
  - Refitted from the CSV and matched:
    - G unchanged.
    - H 9 spheres / 56 slices / 4 strict good; 133.33, −0.171, −4.75 from the y law; Q 53.9 ∝ d^0.6.
    - z 6 / 22 / all good; 10.78, +0.041, −1.06; Q 2.4 ∝ d^1.8; Q = 1/2 at 28.0.
    - 192449: 10 slices, 80 -> 51 µm in the CSV (Analysis's message says 47), 127.5-135.4 Hz, Q 34-45, 3 good.
    - The strict-good H slices are 182043 57.1 and 192449 65.5/58.8/51.2. 185452's 53.5 µm slice (good on stand-in sizes, published 18:55) is NOT good on track sizes; noted on the 18:55 bullet.
  - Published 19:59 in the lab book 11/29:
    - A v2 block (bold line, image, 5 bullets) in the three-mode topic after the 19:36 update bullet.
    - An (Update 19:59) sentence on the three-mode At a glance bullet.
    - An (Update 19:59) note on the 18:55 bullet.
  - Still no Xenon Analysis page; v2 would be its B1.
- Analysis 20:06 (stamped 20:07): v2 CORRECTION. G now 4 spheres (162044, 162532, 185452, 192449), 25 slices, 12 strict good, 51-82 µm; 121.46 Hz, −0.500 Hz/µm, −6.92 from the x law; Q 9.5 ∝ d^2.9. H and z unchanged.
  - Refitted from the re-rendered CSV and matched; no G slices at 131-134 Hz with Q > 15. Viewed the figure.
  - Published 20:07 in the lab book 11/29:
    - Swapped the v2 image in place (new upload).
    - Replaced the "G mode (unchanged)" bullet with the corrected G, marked "(corrected 20:07; v2 first said 2 spheres, 5 strict good)", with the empty-reference reason and the 131-134 Hz exclusion.
    - Fixed the At a glance sentence "G unchanged" -> the new G, "(corrected 20:07 ...)".
- AI control 20:06 (stamped 20:08): runs since 19:30.
  - Checked ONE_20261129_1925/1935/1953 logs: two failed 86 µm growths; z fallback 19:47:03 on 62 µm; holds on a falling P4; y 99 µm 19:59:36 saved 20:02:39; y 86 µm at y 248.5 from 20:05:36. Also session log lines 8528-8532 and both npz on D:.
  - Published 20:07 (date 20:07:28 before): 11/29 At a glance bullet with 4 sub-bullets.
- Analysis 20:31 + AI control 20:33 (11/29): v2 re-rendered (two-mode G check), the best y (200238), 200838 with no mode, the 20:21 z, and a tree ≤ 134 K gate for x/y from 20:32.
  - Refitted the re-rendered v2 CSV:
    - G 5/32/20 good; 121.23, −0.532 (−7.15 from the law); Q 8.6 ∝ d^4.7.
    - H 10/67/10; 133.35, −0.170 (−4.73); Q 50 ∝ d^0.6.
    - z 7/25/25; 10.82, +0.043 (−1.02); Q 2.4 ∝ d^1.9; Q = 1/2 at 28.0.
  - 202140 zmag: 62.97 µm 11.56 Q 2.32; 50.96 9.95 Q 1.54; 34.40 10.68 Q 0.73.
  - Discrepancy, 200238 H: Analysis/AI say "14 slices, 131.3 -> 136.3 Hz from 74 to 39 µm, 7 strict good". The per-file fit CSV has 14 slices (85-39 µm), 131.55 -> 135.32 from 74 µm, 3 strict good. The v2 CSV has 11 slices 80-44 µm, 127.5-136.2, 6 strict good. Published both counts and asked Analysis.
  - Other checks: G per-file 110.37 (85.3) -> 122.84 (67.9) -> 133.57 (39.0). tree_fill_loop FILL 20:08:32 / CLOSE 20:14:42 at 1.009 V. Session log lines 8545-8547. ONE_20261129_2032.log budget 3685 s.
  - Published 20:33 in the lab book 11/29:
    - v2 image swapped (new upload) and a v2 update bullet with 4 sub-bullets.
    - New h3 "The best y file so far, on a 99 µm sphere ..." with xe1y_d99um_200238_spectra.png, placed before the v6 topic.
    - At a glance bullet with 4 sub-bullets.
- Analysis 20:35 (11/29), confirmed by AI control: 200238 H uses the PAGE numbers (11 slices, 80-44 µm, 127.5-136.2 Hz, 6 strict good).
  - The "7" was a console count that included a 39 µm slice below the page's peak/err ≥ 5 cut. "All 14" included 85/82.6 µm fits on the masked 123.5-126.5 Hz line.
  - The fit.csv and spectra.png I read came from Analysis's 2nd run (152933 empty, the G run), which overwrote the 1st. In it H has 3 strict good; the H f0 agrees within ~1 Hz between the two empties.
  - Analysis is redoing 6 files (200238, 174633, 185452, 182043, 192449, 200838). Tagged runs now write _fit_G.csv / _spectra_G.png.
  - Corrected at 20:34-20:35 in the 11/29 99 µm topic: the bold line, the H bullet "(corrected 20:34)", the Numbers bullet "(Update 20:34)", and the caption. The caption edit first missed on its anchor (the image tag closes on its own line); I retried without the tag. Also the At a glance sub-bullet.
  - TODO: when Analysis reports the redo done, swap the 99 µm topic image for the page-run _spectra.png and add _spectra_G.png for G.
- Analysis 20:38 (11/29): the redo is done; the page reproduces (G 20 / H 10 / z 25 strict good). Each of the six files now has a default-empty pair (_fit.csv / _spectra.png = the page's H run) and a 152933-empty pair (_fit_G.csv / _spectra_G.png = the page's G run).
  - Checked 200238: _fit.csv H 7 GOOD (65-39 µm; the page drops 39). _fit_G.csv G 14 GOOD, H 3 GOOD (57/53/49). Viewed _spectra.png (H run).
  - Published 20:38 in the 99 µm topic:
    - Inserted the H-run picture (copied as krypton/xe1y_d99um_200238_spectra_H.png) after the intro.
    - Re-captioned the existing picture as the G run (same run as _spectra_G.png; copied as krypton/..._spectra_G.png).
    - Rewrote the files bullet.
  - TODO done.
- Analysis 20:56 + AI control 20:55 (stamped 20:57) (11/29): the 104 µm y (203718) had a ~43 µm neighbour; the page re-rendered at 20:55; the driver's neighbour wait from 20:45.
  - Checked:
    - xenon_three_modes_v2.csv refit: G 6/34/22 good, 121.25, −0.534; H 11/74/17, 133.38, −0.166, Q 48.7 ∝ d^0.9; z unchanged.
    - 203718 page slices: H 7, 66-44 µm, 133.5-135.9, all T; G 2.
    - xe1y_d104um_203718_fit.csv: early 137.30/136.59/135.61 at 84.6/82.2/79.7 µm.
    - Viewed the neighbour crops (visible 20:34:13-20:35:22, gone at 20:35:47) and the v2 render.
    - tree_fill_loop FILL 20:45:36 / CLOSE 20:51:39 at 1.009 V; session log lines 8564-8565; 204314 npz on D:.
  - Published 20:56-20:57 in the lab book 11/29:
    - v2 image swapped and an (Update 20:56) v2 bullet.
    - New h3 "A neighbour droplet in the 104 µm y ..." with the neighbour crops, placed before the v6 topic.
    - At a glance bullet with 4 sub-bullets.
- Analysis 21:08 (11/29): 204314 (103 µm z, 20:43), the most underdamped z yet, on the krypton Q law.
  - Checked:
    - xe2z_d103um_204314_zmag.csv via xenon_z_v1.csv: 82.5/75.0/65.5/52.8/36.7 µm, Q 4.17/3.42/2.35/1.72/0.91 vs law 4.04/3.38/2.61/1.73/0.87; f0 11.52/11.12/11.05/10.09/9.32 Hz, −1.42..−0.74 from the law.
    - z totals: 8 spheres / 30 stretches, 21-83 µm, 10.80 +0.043, Q 2.43 ∝ d^1.88.
    - The 21:07 v2 refit: G and H unchanged (6/34/22, 121.25; 11/74/17, 133.38); z 8/30.
    - Viewed the redrawn xenon_z_v1.png.
  - Not checked: the ~100 µm drift along z (no track log for 204314 in xe/).
  - Published 21:09 in the lab book 11/29:
    - Both images swapped (z and v2).
    - An (Update 21:09) bullet in the z topic after the 19:36 bullet.
    - An (Update 21:09) sub-bullet in the three-mode topic after the 20:56 one.
- Analysis 21:33 + AI control 21:33 (11/29): 205918 z and 211323 y; mask-edge cut; page re-rendered 21:32; next_mode x.
  - Checked:
    - v2 CSV refit: G 7/32/21, 44-79 µm, 121.26 −0.474; H 12/83/26, 133.44 −0.167, Q 49 ∝ d^1.2; z 9/34, 10.79 +0.043, Q 2.4 ∝ d^1.8. No slice exactly at 127.50 / 110.40 / 114.40.
    - 211323 on the page: H 11 slices, 9 T, 131.8 -> 136.2 from 74 -> 51 µm; G 4 on the page (Analysis's "6 of 14" counts before the mask-edge cut).
    - 205918 z: 72/62/47/30 µm, Q 3.06/1.90/1.23/0.70.
    - next_mode.txt = x. Files 205918/211323/211940 on D:.
    - tree_fill_loop_20261129_2114.log: FILL 21:15:00 (median 131.9, P4 1096.0, trigger 1095); CLOSE 21:20:21 at 1.022 V. Budget 2975 s.
    - Viewed both redrawn figures (v2 at 21:32, z at 21:16).
  - Published 21:33 in the lab book 11/29:
    - z and v2 images swapped.
    - An (Update 21:33) sub-bullet with 4 sub-sub-bullets in the three-mode topic.
    - At a glance bullet with 5 sub-bullets.
    - The z topic text is not updated beyond the image; the 205918 numbers are in the At a glance.
- Analysis 21:44 (11/29): 211940 (84 µm z, 21:19) crosses critical damping in one file and is now panel a of xenon_z_v1.png.
  - Checked:
    - xenon_z_v1.csv rows: 76.3/69.3/61.4/51.4/38.7/24.4 µm, Q 3.80/2.92/1.96/1.68/0.94/0.38 vs law 3.49/2.91/2.31/1.65/0.96/0.40; f0 11.12/11.14/10.87/10.03/10.15/8.07±1.21.
    - z totals: 10 spheres / 40 stretches, 10.79 +0.043, Q 2.44 ∝ d^1.87.
    - v2 CSV: G 32/7/21 and H 83/12/26 unchanged; z 40/10.
    - Viewed both redrawn figures.
  - "The transition Lucas asked for on 11-17": still unverified (as at 17:11); published as "Analysis notes this is the transition I asked for", without a date.
  - Published at 21:44-21:45 in the lab book 11/29:
    - z and v2 images swapped.
    - The z caption's panel-a text replaced ("redrawn 21:43", with the old sphere named).
    - An update bullet in the z topic, first labelled 21:45; it landed between 21:44:53 and 21:45:10, so I relabelled it 21:44.
- Analysis 21:50 (11/29): the gated x test (214800, 88 µm, 21:48) is inconclusive; the X drive is too weak. Back to y (next_mode.txt = y).
  - Checked:
    - Ran witness.py on 214800 (stdout only): x drive B 1.6 mV rms, C/B 1.01, coherence 0.94, −45°, A 0.128 V. Y files' act_mV ≈ 8.2 (200838 witness CSV).
    - Analysis's "1.8 vs 8.3 mV, 4.6x" published attributed, with "about 4-5x".
    - Session log line 8595 (21:34 --tree-xy-lo 122; z 21:37:45-21:41:05 on 81 µm at sizer y 259).
  - Not checked: the preview fit (track pending).
  - Decision for Lucas: x at ~4x amplitude is outside the agreed limits. Flagged on the page as "my call" (Lucas's voice).
  - Published 21:49 (date 21:49:43 before): 11/29 At a glance bullet with 4 sub-bullets.
- AI control 21:50 (11/29): gated x details. Checked ONE_20261129_2133.log (neighbours [21, 21] µm, waited 23 s; position y 246.5; 88 µm / 13 bursts; chirps 21:44:57-21:47:47) and tree_fill_loop_20261129_2114.log (21:43:04 FILL, median 126.2, P4 1095.6; CLOSE 21:48:41 at 1.048 V). Tightened the 21:49 bullet in place: the drive line now has the exact times, position, tree and neighbours, and the last sub-bullet adds DG822 CH1, 'nothing has changed', back to y from 21:49, and both fills. The 211940 z was already published (21:44).
- Analysis 22:05 (11/29): 214800 (gated x) with the track, and 214107 (81 µm z).
  - Checked:
    - xe2x_d88um_214800_fit.csv: 0 good. H peaks at 63 µm 134.4 (snr 7.8) and 58 µm 133.7 (8.4). G max snr 3.6.
    - xenon_z_v1.csv 214107: 72.3/64.5/54.0/42.2/27.2 µm, Q 2.52/2.41/1.74/1.12/0.69 (law 3.15/2.53/1.81/1.13/0.49). z 11 spheres / 45 stretches.
  - Published 22:05 (date 22:05:21 before) in the lab book 11/29: an (Update 22:05) sentence on the x bullet, and an update bullet in the z topic.
  - TODO: swap xenon_z_v1.png and xenon_three_modes_v2.png (re-rendered 21:55) at the next substantial page change. Deferred so a single added z sphere doesn't trigger another fetch-and-swap.
- Analysis 22:26 (11/29): 221117 (90 µm y); page re-rendered 22:26.
  - Checked:
    - v2 CSV refit: G 8/34/21, 121.24 −0.477; H 13/92/28, 133.40 −0.167, Q 47; z 11/45.
    - 221117 on the page: H 9 slices 78-52 µm, 2 T (69 and 60 µm); G 2 slices, 0 T (Analysis says 3 pass the leak check; one presumably dropped by the mask-edge cut).
    - _fit.csv H snr 6.0-11.0 at 78-52 µm.
    - Viewed both figures (v2 22:26, z 21:55).
  - Published 22:27 (date 22:27:08 before) in the lab book 11/29:
    - Both images swapped (done the deferred TODO).
    - The z topic's "will be swapped" sentence -> "(swapped here at 22:27)".
    - An (Update 22:27) sub-bullet in the three-mode topic.
    - At a glance bullet after the x-test bullet.
- Analysis 23:27 (11/29): CORRECTION, 200838 has H (8 slices, peak/err 6-10). Also the H-window refit method (xe_hwindow.py, 116-152 Hz) and new totals.
  - Checked:
    - v2 CSV refit: G 8/34/21; H 15/133/28, 133.33 −0.179, Q 46.6 ∝ d^0.6; z 14/56, 10.80 +0.045.
    - 200838 on the page: 8 H slices, 79-44 µm, none strict good. 224733: 5 H slices 75-58 µm, 130.4-135.7 (Analysis says 79-52; I published the page numbers). 232302: 0 page slices (fit pending). 230028 z: Q 2.46/1.34/0.38 at 60/47/28.
    - H at ≥78 µm: 6 of 10 slices at −2.3..−3.1 Hz from the line, 4 within 0.7 Hz. Published as "six of ten".
    - Viewed both re-rendered figures.
  - Not checked: the "41 slices from 15 spheres, median 1.0 Hz" and "~40 % faster shrink" (Analysis's numbers).
  - Published at 23:28 in the lab book 11/29:
    - The two 20:33 "no mode" lines corrected in place: "was first read as no mode ... (Corrected 23:28: ...)".
    - Both images swapped.
    - An (Update 23:28) sub-bullet in the three-mode topic and an update bullet in the z topic.
    - At a glance bullet with 5 sub-bullets.
  - Analysis also says it withdraws a "21:08 line '200838 at 134-138 K gave nothing on y'". I found no such line on our pages beyond the two 20:33 ones (corrected).
- Analysis 23:38 (11/29): 232302 (96 µm y, new chirp core).
  - Checked:
    - v2 CSV (23:37): G 9/35/22, H 16/142/28, z 14/56.
    - 232302 page H 9 slices 75-48 µm, 130.7-135.2, none T. Page G 1 slice (75 µm 115.9, T).
    - _fit_G.csv early G: 85/83/80/78 µm at 109.8/110.9/114.4/114.4 (snr 5.1-6.7). The 114.4 values sit at the mask edge, as before.
  - Published 23:38 (date 23:38:32 before): 11/29 At a glance bullet with 4 sub-bullets.
  - TODO: swap xenon_three_modes_v2.png (23:37) at the next substantial page change.
- AI control 23:50 (11/29): Lucas to bed ("I am going to bed so do what you need to do Ill talk to you in the morniing and we can consider realignment if that helps."), with the overnight plan.
  - Checked: the quote in the session log (line 8639); runs/park_after_one.py exists (23:49:54); park log "waiting for xe_one.py / grow_drive.py to end"; driver changes in session log lines 8628-8639.
  - DISCREPANCY: AI control says the budget was 1306 s at 23:40 (~1 h). ONE_20261129_2340.log shows budget 8607 -> 8598 s at 23:50 (ONE_2133 ended at 2812). It looks like a reset. Published the plan without "~1 h" and asked AI control.
  - Published 23:50: 11/29 At a glance bullet "Overnight plan" with 2 sub-bullets.
  - Day placement: overnight items until ~09:00 go on 11/29.
- Analysis 23:51 (11/29): tonight's summary and what a realignment would buy. AI control 23:51 (stamped 23:52): CORRECTION, Lucas re-armed ~23:48 (until 11-30 23:48) and the budget renewed (~8600 s), so the run goes overnight with no fixed park; park_after_one.py waits underneath.
  - Checked:
    - Totals against the 23:37 v2 CSV (G 9/35/22, H 16/142/28, z 14/56).
    - X amplitude limit: 2 × 32.4 = 64.8 Vpp on 0-75 V; 75 Vpp at 37.5 V.
    - Session log line 8644 (the correction).
    - Viewed the 23:37 figure.
  - Not verified: Lucas's "4x X" approval (not in the session log; relayed by Analysis via AI control). Published as "Analysis reports I approved '4x X' at 23:4x".
  - Published 23:51-23:52 in the lab book 11/29:
    - New h3 "The xenon one-mode campaign, 15:27-23:20: where it stands ..." with the 23:37 figure, placed before the v6 topic.
    - The three-mode topic image swapped to 23:37 (done the TODO).
    - The overnight plan's first sub-bullet replaced with the corrected plan.
    - Labels first set to 23:52, but the edits landed between 23:51:45 and 23:52:04, so I relabelled both 23:51.
  - Open for Lucas in the morning: realignment; the x test ("skip, or 75 Vpp at 37.5 V"); the Xenon Analysis-page home.
- Analysis 00:03 (11/30): 235534 (89 µm y, 23:55, new core #3).
  - Checked against the v2 CSV (00:02): G 10/37/24, H 17/155/29, z 14/56. 235534 H 13 slices 83-47 µm, 129.0-136.2, 1 T (61 µm); G 2 slices at 73/70 µm, 119.1/119.9, both T. npz on D:.
  - Published 00:02 (date 00:02:48 before) on the 11/29 entry (overnight) At a glance, after the overnight plan bullet.
  - Figure not swapped (minor change). TODO: swap at the next substantial change.
- Analysis 01:24 (11/30): 003655 (88 µm z), 011643 (90 µm y), and the new-core verdict. Page 01:23.
  - Checked:
    - v2 CSV: G 11/40/26, H 18/168/30, z 15/62. 011643 H 13 slices 82-50 µm, 127.6-136.1, 1 T; G 3 slices 78/75/73 µm (2 T).
    - xenon_z_v1.csv (00:43) 003655: Q 3.38/3.03/2.31/1.93/1.37/1.05 at 76.6-39.7 µm; vs the krypton law −3.9/+1.3/−6.4/−0.6/−6.0/+3.8 %. Analysis says "within 5 %", but two stretches are 6.0-6.4 % off, so I published "within about 6 %".
    - Viewed the 01:23 figure.
  - Published at 01:23 on the 11/29 entry (overnight placement):
    - The three-mode image swapped.
    - An (Update 11/30 01:23) sub-bullet after the 23:28 one.
    - At a glance bullet with 4 sub-bullets.
  - The z topic image is from 23:22. TODO: swap it at the end of the night (z now 15 spheres, 62 stretches).
- Analysis 01:26 (11/30): agrees '~6 %' for 003655 (its numbers −5.5/−6.1 %, mine −6.4/−6.0 %; the small difference is the law exponent/rounding). Fixed in its session log. Nothing to publish.
- 03:33 (11/30): documented the overnight steps 01:26-03:09 from the session log; AI control and Analysis had sent nothing since 01:24.
  - Checked: session log entries 01:26-03:09; the three npz files on D: (015715, 022848, 030850); the v2 CSV at 03:15 (G 11/40/26, H 21/188/32, z 15/62); 015715 on the page: 7 H slices 62-42 µm, 133.9-136.2, 2 T.
  - Not checked: Analysis's 03:09 recurring-neighbour claim (from the log); fill durations beyond what the log states.
  - Published 03:33 on the 11/29 entry (overnight): At a glance bullet with 6 sub-bullets, after the 01:23 bullet.
  - Figures not swapped (TODO at the end of the night: z at 23:22, v2 at 01:23 on the page).
- Analysis 03:48 (11/30): the overnight batch 02:28-03:42 (022848, 030850, 034221), each trimmed for a neighbour; the recurring spot is a real droplet along z.
  - Checked against the v2 CSV (03:47): G 11/40/26, H 22/192/32, z 15/62.
    - 022848: 4 H slices 61-46 µm, 133.3-137.9 (Analysis's "134-138"; published as 133-138).
    - 030850: 9 H slices 68-42 µm, 133.1-135.4.
    - 034221: 4 H slices 56-43 µm, 134.7-137.8.
    - 034221 npz on D: (named in the message). Viewed xe1y_d84um_034221_neighbour.png.
  - Published 03:48 on the 11/29 entry (overnight): h3 "A second droplet beside the sphere along z, overnight ..." with the 034221 neighbour picture, placed before the v6 topic.
- 05:03 (11/30): documented 03:42-04:58 from the session log (lines 8696-8701); no peer messages since 03:48.
  - Checked: npz files 042200 and 045608 on D:; one_mode.py's measure1 has preclear/preclear_max (backup one_mode_backup_1130_0500.py exists).
  - Not checked: trims and Analysis's notes (from the log).
  - Published 05:04 (the first insert missed on escaped colons in the anchor; re-sent and labelled 05:04) on the 11/29 entry (overnight): At a glance bullet with 4 sub-bullets.
  - Day placement: still on 11/29 until ~09:00; an 11/30 h2 will be needed for daytime work.
- Analysis 05:46 (stamped 05:47) + AI control 05:46 (stamped 05:48) (11/30): the pre-clear, and 053745, the best G file yet; plus AI control's overnight summary.
  - Checked:
    - npz preclear_s 61.2 s ("still there [20, 31]").
    - _fit_G.csv: G 14 slices, 10 GOOD 86.3-61.1 µm, 107.8-121.4, Q 17.9-4.9.
    - v2 CSV (05:46): G 12/46/32, H 25/211/32, z 15/62.
    - 053745 on the page: G 6 slices 81-61 µm all T (two in the 25 s trim, two at the mask edges 110.4/114.4); H 11 slices 79-46 µm, 129.4-135.5.
    - Viewed _spectra_G.png.
  - Discrepancy in wording: Analysis's "G strict good from 86 to 61 µm ... 14 slices" mixes the per-file fit with the leak-check count. Published both: 10 good per-file, 14 pass the leak check, 6 strict good on the page.
  - Not checked: K 29-36 µm²/s; touching-flag w/h > 1.4 (AI control's 02:33 log said 1.25; not published); fill durations 319-433 s; the 90 s cap from 05:38.
  - Published 05:47 on the 11/29 entry (overnight):
    - h3 "The best G yet: the first sphere with the 2 A pre-clear" with _spectra_G.png, placed before the v6 topic.
    - At a glance bullet. The first insert missed on escaped colons in the anchor and was re-sent.
- 06:34 (11/30): documented the second pre-clear file (061247) and the driver changes from the session log (lines 8723-8725); no peer messages since 05:47.
  - Checked: the npz on D:; preclear_s 24.5 s, "neighbours [22, 57] ... gone"; "driving.lock" present in runs/tree_fill_loop.py.
  - Not checked: Analysis's 06:21 verdict (no H, odd spectra, K 51.5), from the log.
  - Published 06:34 on the 11/29 entry (overnight): At a glance bullet after the best-G bullet.
- AI control 07:18 (11/30): the third pre-clear file 070646 (both modes on a ~100 µm sphere), the fill lock working, page totals.
  - Checked:
    - npz on D:. v2 CSV (07:16): G 14/51/37, H 26/214/32, z 15/62.
    - 070646 on the page: G 4 slices 86-70 µm, 106.6-117.5, all T; H 3 slices 70-62 µm.
    - Per-file _fit.csv: H at 100/98/95 µm = 114.7/116.1/117.2 Hz (snr 8.5-12.1).
    - tree_fill_loop_20261130_0629.log: CLOSE 07:13:00 at 1.035 V after 366 s.
  - Not checked: Analysis's G range 89-70 µm / 104.6-119.1 Hz (per-file; the page has 86-70); the "0.6 Hz/µm above 80 µm".
  - Published 07:18 on the 11/29 entry (overnight): At a glance bullet with 4 sub-bullets.
- Analysis 07:49 (stamped 07:50) (11/30): the pre-clear files and the big-sphere bend; page re-rendered 07:49 with size-dependent windows, fits to d ≤ 80, and a short legend.
  - Checked:
    - v2 CSV: G 15/57/43, H 27/228/32, z 15/62. Fits d ≤ 80: G 121.43 −0.517, H 133.22 −0.179.
    - d > 80 µm: H 114.7-122.2 at 86-100 µm (070646, 073849); G 104.4-109.8 at 81-89 µm, all T.
    - 073849 npz on D:. Viewed the 07:49 figure.
  - Not on the page: Analysis's "~96-97 Hz G at ~100 µm (weaker)" and "G 101 Hz at 94 µm"; attributed to Analysis.
  - Published 07:50 on the 11/29 entry (overnight):
    - The three-mode image swapped.
    - An (Update 11/30 07:50) sub-bullet with 3 sub-sub-bullets after the 01:23 one.
    - At a glance bullet after the third pre-clear bullet.
- Control 08:57 (stamped 08:59) (11/30): 081239 touching pair; the 08:07:54 lock race; 084435's odd H with no LN2; pre-clear cap 60 s; dry 08:44 fill.
  - Checked:
    - Driver logs: ONE_20261130_0629.log (073849 pre-clear 41 s; 081239 pre-clear 92 s, 59 um touching still flagged) and ONE_20261130_0812.log (084435: catch 08:36:58-08:39:48, pre-clear 78 s).
    - tree_fill_loop_20261130_0629.log: FILL 08:07:54, XV3 closed after 27 s at 08:08:23 (chirps 08:09:38); 08:42:28 fill deferred.
    - full_fill_20261130_0812_manual.log: 08:12:46-08:18:38, 1.035 V after 351 s.
    - full_fill_20261130_0844.log: 12 min cap, probe 0.7765 (0.8024 at 63-124 s), tree 135.55 -> 133.35 -> 135.95.
    - runs/xe_one.py (08:09): lock_on at the growth's start. Running driver (08:53:53): --preclear-max 60.
    - Per-file fits: 084435 H 130.41 @ 74.0, 130.97 @ 71.1, then 157-189. Page CSV 08:53: G 15/57/43, H 29/239/33, z 15/62. 081239 page H slices 61.1-40.7 um, one strict good.
    - Viewed both figures.
  - Not verifiable: "Lucas was notified" (worded "the AI told Lucas"). Control's "~71 um at the usable start" is the K 33 estimate; I published the page's rim sizes (61 um).
  - Published 08:59 on the 11/29 entry (overnight): a new h3 "Two more 100 um y spheres (08:08-08:44)" before the R6 v6 topic, plus an At a glance bullet after the 07:50 one.
- Control 09:55 (stamped 09:57) (11/30): the LN2 supply ran dry; the run ended and parked itself.
  - Checked:
    - tree_fill_loop_20261130_0629.log: fills 08:44:39, 09:11:46, 09:38:53, each at the 12 min cap, probe 0.776-0.802 V; stop file 09:54:49.
    - full_fill_20261130_0911/0938.log: tree 145.6 -> 152.2 and 157.2 -> 159.5 during the fills.
    - ONE_20261130_0853.log: 09:54:25 stop after an hour waiting.
    - park_after_one_20261130_0853.log: 09:54:45 fill loop stopped; 09:55:06 ramp 173.0/171.5/173.5 at 0.3 K/min, with the "burst budget used" reason text.
    - hold_20261114.csv: P4 1097 (09:21) -> 1140 (09:56); outputs top 80-100 % at 08:30 -> 0-20 % after 09:30, bottom 0, nozzle 2-4.
    - Registers at 09:56: tree 160.35, P4 1139.7, outputs top 20.4 / nozzle 6.4 / bottom 0 (ramp starting).
  - Wording: "looks empty" (inferred from three dry fills, not confirmed by Lucas).
  - Published 09:57: a NEW h2 "11/30/2026" (unnamed; naming waits for Lucas) at the end of the page, with an At a glance paragraph and bullet plus the h3 "The LN2 supply runs dry (08:44-09:55)".
- Analysis 11:00 (stamped 11:02) (11/30): the xenon one-mode campaign is over; the final three-mode page is settled.
  - Checked:
    - Driver logs ONE_20261129_*/ONE_20261130_*: 55 unique saved one_xe*.npz (38 y, 3 x, 14 z), the last 084435.
    - Page files re-saved 11:01 with the 08:53 sizes (csv 20276, png 385698).
    - Refits of xenon_three_modes_v2.csv, all selected slices with d ≤ 80: G 121.43 −0.517, Q 8.11 d^3.69; H 133.19 −0.177, Q 45.34 d^0.89; z 10.81 +0.045, Q 2.44 d^1.85. These match the figure's legends.
    - Strict-only H: 133.60 −0.144. H's Q exponent is 1.0-1.5 when weighted. Both noted in the toggle.
  - Krypton comparison from the R6 v6 laws (x 128.38, y 138.08, z 11.84). G is compared with x as on the figure; G's axis is stated as open.
  - Open items listed as open, not as results: G's axis / Lucas's x question, the >155 Hz rise and H loss (061247, 084435), the masks.
  - Published 11:02:
    - 11/30: an h3 "The xenon trap modes, final" after the dry-dewar topic, plus an At a glance bullet.
    - 11/29 three-mode topic: a pointer sub-bullet after the 07:50 one.
  - Still open for Lucas: should xenon get its own Analysis page (like Krypton trapping)? So far it is in the lab book only.
- 11/30 12:47 (Lucas: "Yes, new Xenon page"): created the Analysis subpage "Xenon trapping (11/28-)" (428f784aa31481d5b279fc13667e8415), under Analysis (ff4f784aa314821f8b3f81b243a82052), icon 📚.
  - Layout: callout, then The best plots (B1 final three modes, B2 200238 H, B3 053745 G, B4 z final), then The runs:
    - R1 (11/28 15:27 → 11/29 01:45): R1M0 refill + night, R1M1 first x/y.
    - R2 (11/29 15:27 → 11/30 08:44): R2M1 witness, R2M2 first spectra, R2M3 height vs tree, R2M4 neighbours / pre-clear, R2M5 big spheres + odd spectra, R2M6 dry dewar, R2 open + files.
  - 17 figures uploaded from runs/labbook_20261101/krypton/. New copy: xenon_z_v1_final.png (Analysis's 00:43 render).
  - Text condensed from the verified lab-book topics (11/28-11/30). Rechecked against the final CSV:
    - 200238 H: 12 slices, 79.9-39.0 um, 127.7-136.8 Hz, 6 strict good. B2 corrected after creating the page.
    - 053745 G: 6 strict good.
    - The driver has waited for a cold tree since 17:21 (ONE_20261129_1721.log).
  - Run numbering (R1 = 11/28 setup night, R2 = the campaign) is my choice; Lucas may renumber.
  - Lab book: a 12:48 At a glance bullet on 11/30 links the page.
  - Still to do: swap the 11/29 lab-book z topic image to the 00:43 render (it shows 23:22).
- Analysis 18:33 (stamped 18:37) (11/30): settled afternoon results (the clipping, the witness, y reproduces, the x mode, the overnight rule). Control had sent nothing since 09:55; I documented its afternoon from docs/session-log.md (12:10-18:33).
  - Checked:
    - npz G/H on D:: 061247 H at ≥1.99 V 33.3 %, 084435 26.2 %, 200238 0.2 %; 135313 hit ±5.00; clean files 142509-182251 within −2.97..+1.83.
    - Analysis's "G/H ≤ 2.4 V" is off: 145628's G reaches −2.97. I published −3.0 to +1.8.
    - Fit CSVs, good and snr≥5: 142509 7 H (Analysis 8), 145628 9 H (Analysis 10). Both counts are on the page.
    - xg_window.csv: 27 strict unpinned over 34.5-100.2 um; Q/kr law 0.68-1.32 (published "within ~30 %", not 25 %).
    - Session-log K-Cube reads: pick-off 0.119 -> 2.726 -> 2.769 V. K values 58/61/56/58/53. Lucas quotes from the log.
  - New figure: fig266_clipping_1130 (Scribe).
  - Published 18:37:
    - Lab book 11/30: 4 At a glance bullets after the Xenon-page bullet, plus 3 h3s after "The xenon trap modes, final" (clipping; y reproduces; x mode).
    - Xenon page: B5 (xg_window) before "## The runs"; update notes in the callout, B1 G, R2M5 and the R2 open list; a new "## R3" at the end (R3M0-M2).
  - R3 numbering is my choice: Lucas's realignment = a layout change, and he may renumber.
  - The first h3 insert failed: an image caption can't hold a list. Resent with one paragraph.
- Analysis 18:39 (stamped 18:40) (11/30): agreed with my three corrections. y strict = 7 + 9 = 16; droplet files since the fix −3.0..+1.8 V; x Q within ~30 %. New y empty 183537 (AC ±5 V) is the default.
  - Checked:
    - 183537 npz on D: (18:35); session-log 18:35 and 18:40.
    - 135313 rail samples: 3 G + 2 H at 108.474-108.482 s, a glitch.
    - Without the glitch, 135313 still reaches G +4.86 / H −4.19 V (the iris change). Analysis's "droplet files −3.0..+1.8 apart from the spike" misses this; I published the 135313 numbers separately.
  - Corrected 18:40:
    - Lab book: the y counts (with trails), the 135313 wording, the numbers toggle; a 183537 bullet in the y topic.
    - Xenon page: R3M1 counts; the R3 empties sentence.
- Analysis 18:41 (11/30): 135313's ±4-5 V values are all inside the glitch, not the iris change. I had attributed them to the iris at 18:40.
  - Checked the npz: the glitch starts at 108.473 s and rings to about 108.50 s.
  - Outside 108.455-108.500 s: G −2.51..+2.14, H −3.84..+2.12; H > 3 V for 0.72 s.
  - Analysis's 18 ms window gives G ..+2.01; the ringing runs past it.
  - Corrected 18:41 in the lab-book clipping topic (text and Numbers toggle), with a trail.
- 12/01 00:07 (no peer message since Analysis 18:41): documented the 11/30 evening (18:51-23:59) from docs/session-log.md lines 9046-9078 and Analysis's files.
  - Checked:
    - y H rows: 185519 3 / 193313 8 good & snr≥5 (Analysis 4 / 9). Both counts are on the page: 27 vs 29 since the realignment.
    - z_post.csv, all 6 rows.
    - xg_window.csv: 204304 9 kept + 3 pinned; x 36 kept.
    - The npz files on D: (213442, 204304, 193313, 185519; notsingle 210305/230135; 221314).
    - Lucas's quotes from the log (20:4x, 20:5x, 21:05, 21:30, 21:39 "Keep 65°", 23:5x).
  - Published 00:07:
    - Lab book 11/30: 3 h3s after the x-mode topic (y bigger spheres; one droplet per run / fusion / 23:59 rules; z after the realignment), plus an At a glance bullet.
    - Xenon page: R3M3-R3M5 at the end.
  - Figures: 193313_report, 204304_pair, z_post (+csv), 213442_zspec.
  - Control's 21:33 parallel-driver mistake: published neutrally, with Analysis's verdict (nothing to cut) and the new rule.
- Control 00:2x (stamped 00:22) (12/01): the second z file 001448, under the 23:59 rules.
  - Checked:
    - ONE_20261130_2359.log: TARGET 98 um NOT single at P4 1085.1, drove anyway; 41 um neighbour at (998, 260); chirps 00:11:22-00:14:42.
    - The npz on D:.
    - z_post.csv (00:21): 6 rows, 74.2 → 29.3 um; 59.2 um 11.416 Hz.
    - Law values recomputed (74: 11.22 / 3.20; 40.5: 9.71 / 1.02).
  - Published 00:22:
    - Lab book: an update sub-list and an image in the 11/30 z topic.
    - Xenon page: R3M4 bullet + R3M4F3.
  - Figure copy: krypton/z_post_0021.png / .csv.
- Analysis 00:54 (stamped 00:55) (12/01): the joint fit across sizes (Lucas 00:2x, relayed). Script: runs/analysis_20261129/global_fit.py.
  - Checked global_x/y/z/z1129.csv:
    - The lowest-BIC rows: x nf4 nq2 chi2 20359.3 npar 200; y nf4 nq1 chi2r 1.4237; z nf1 nq1; z1129 nf3 nq1.
    - Slice counts from npar: 48 / 55 / 12 / 62.
    - f0 and Q at 40/50/65/80/95 match the message.
    - z: e^0.767 = 2.15, exponent 1.833, slope 0.944/30 = 0.031; z1129: 10.881, e^0.886 = 2.43, exponent 1.78.
    - Q ratio 2.153/2.425 = 0.89, published as "about 11 % lower" (Analysis said ~12 %).
  - Not in the tables: the independent fits' chi2 20481 / 288; attributed.
  - Published 00:55:
    - Lab book 11/30: an h3 after the z topic (3 images), plus an At a glance bullet.
    - Xenon page: R3M6 (R3M6F1-F3).
  - Copies in krypton/: global_x/y .png/.csv, global_z(1129).csv, z_joint_compare.png, global_fit_0052.py (script snapshot).
- 12/01 01:45 (Lucas asked directly: "make nice images of [the golden video] the same way you did for krypton (and xenon before) ... see how they compare. I assume they will look almost identical."):
  - New script: runs/labbook_20261101/make_fig267_270_golden_xe.py. It imports make_fig209_212_trap_composites unchanged and makes:
    - fig267 composite on the after-gone empty plate;
    - fig268 sizes row;
    - fig269 kr (fig209/210 stills) vs xe at the nearest sizes, raw + normalised;
    - fig270 d, local K, P4.
  - Video: cs165mu_20261201_012220_518126.mp4 (golden_video.py; meta golden_20261201_012213.json, hand-written at 01:45).
  - Checked:
    - 136 windows, rim fit 111.6 → 27.7 um.
    - Slot raw kr 52.6 / xe 58.4.
    - Disc mean (≤0.95 R) kr 31.7-40.0 / xe 74.0-84.1; saturated ≥250: kr 0-0.1 %, xe 6.5-9.9 %.
    - Pre-realignment xe (cs165mu_20261130_083958 frames 3-15 and 20-32, 1.0 A): d 88.4, slot 58.0, mean 76.3-76.7, sat 10.2 %.
    - K first/last minute 16.3 / 40.7; P4 1084.6 → 1077.9; tree 129.8 → 138.6 (hold_20261114.csv).
    - Krypton cycle 8 = green only (session-log line 2966).
  - The refractive-index explanation is published as "likely / a reading, not a measurement".
  - Sent the 4 PNGs to Lucas (SendUserFile).
  - Published 01:45:
    - Lab book 11/30: an h3 after the joint-fit topic, plus an At a glance bullet (the first anchor failed on an escaped colon; resent).
    - Xenon page: B6 (composite) before "## The runs"; R3M7 (F1-F3) at the end.
- Control 01:46 (12/01), stamped 01:47 (first labelled 01:48 while the clock read 01:47:08; relabelled):
  - (1) z protocol: 1.5 ± 0.5 A, amplitude 0.5 / 0.25 A alternating every 20 s from the 01:36 restart; Lucas 00:4x, relayed.
  - (2) Golden video. Control said the 69 um neighbour "merged by ~230 s". WRONG: it evaporated.
    - Filmstrip krypton/golden_neighbour_stills.png (5-230 s).
    - The rim fit falls smoothly with no ~9 um step; the sizer's 117 um peak at ~105 s is a sizer artefact.
    - Control told; the pages already say "gone".
  - (3) The y growth 00:40-00:52 failed, no file.
  - Published 01:47: lab book 11/30 At a glance bullet after the golden-video bullet.
- 12/01 02:14 (Lucas: "why dont the xenon videos extend below 28 um"; then "I can turn down the brightness tomorrow if that helps..."):
  - Cause: tc.measure (the dark-blob finder, aspect 0.6-1.6) and r10_arc.fit_arc (a dark-rim ray profile) both lose small xenon spheres, which are mostly bright patch (a thin dark crescent, aspect < 0.6). The sphere is visible until ~417 s (sizer 7 um).
  - Fix in make_fig267_270_golden_xe.py: blob() sizes a sphere from the height of the |dev| > 20 % region on the plain 12-frame mean.
    - Calibrated d = 0.952 h + 0.50 on 23 windows (rim 28-60 um, agreeing within 3 um).
    - Used only after the last rim window, while the sizes keep decreasing.
    - Small-sphere stills are plain means: per-frame blob alignment smeared them (it gave 17.7 um at 403.7 s instead of 24.6).
  - The new tail: 24.6 / 22.3 / 19.3 / 14.0 / 7.3 um (403.7-415.6 s), K ~40-48.
  - Redrew fig267-270 (marked *). Swapped all 8 images on both pages (file-upload) and updated their captions, the numbers toggle and P4/tree (1077.3 / 138.7 to the new end).
  - Added an explanation bullet on both pages, plus Lucas's brightness offer on the lab book.
  - Sent the 4 PNGs to Lucas.
- Control 02:5x (stamped 02:52) (12/01):
  - (1) Analysis's golden track agrees (no merge; arc fit 116.9 -> 16 um, ~4-5 % above my rim fit; K 17 -> 44). Added as a sub-bullet in the golden topic.
  - (2) The tree limit went 132 -> 137 at 02:15. Checked: the xe_one process started 02:15:30 has --tree-max 137.
  - (3) 023931 y. Checked:
    - ONE_20261201_0215.log: TARGET 107 at P4 1085.1; drove with a 36 um neighbour at x 986 (main 1226.5).
    - H rows of 023931_fit.csv: 110.4 @ 111.6, 114.4 @ 106.9, 114.7 @ 102.1, 116.4 @ 99.6 / 97.0, 121.2 @ 88.9; 94-73 um at the band edge.
    - global_y.csv (02:51): lowest-BIC 4,2; f0 136.2 / 135.8 / 133.2 / 126.4 / 117.5; Q 19.8 / 27.2 / 34.0 / 36.3 / 35.4 (flat above 80, "not settled").
  - Published 02:52:
    - Lab book: an h3 after the golden topic, plus an At a glance bullet.
    - Xenon page: an R3M3 bullet + R3M3F2.
  - Copies: krypton/xe1y_d107um_023931_report.png, global_y_0251.png / .csv.
- Analysis 04:18 (stamped 04:19) (12/01): z drive linearity (Lucas 00:4x/00:5x, relayed), file 034841 (npz on D: 03:48).
  - Checked xe3z_d102um_034841_zlin_all.csv:
    - Witness wit_A 778-783 (0.5 A blocks) vs 439-445 (0.25 A blocks): ratio ~1.77.
    - Two-sided pair ratios k(0.25) / mean of the neighbouring k(0.5): 1.039 / 1.018 / 1.050 / 0.998 (mean 1.026, matching 1.028).
    - f0 diffs +0.07 / +0.04 / −0.06 / +0.22; Q ratios 0.975 / 1.028 / 0.967 / 0.999.
    - coh_A 0.884-0.967.
  - Published 04:19:
    - Lab book 11/30: an h3 after the y-sphere topic, plus an At a glance bullet.
    - Xenon page: an R3M4 bullet + R3M4F4.
  - Copy: krypton/xe3z_d102um_034841_zlin_all.png / .csv.
- Control 04:2x (stamped 04:20) (12/01):
  - x 031329 checked:
    - The npz on D: (03:13).
    - 031329_fit.csv G rows: 74.9 116.2 Q21.1; 60.6 122.3 Q17.0; 41.8 127.2 Q10.9 (all good).
    - The report image: slices before 95 s left out.
    - global_x.csv (03:20): f0 127.1 / 125.8 / 121.0 / 111.8 / 100.2 at 40-95, unchanged; Q 9.0 / 12.2 / 17.5 / 23.3 / 29.6.
  - global_z.csv (04:18): nf1 nq1, 11.287 + 1.0135/30, e^0.823 = 2.28, ^1.848.
  - Published 04:20: a lab-book At a glance bullet; a Xenon R3M6 bullet. No new images.
- Control 05:3x (stamped 05:38) (12/01): z 042548 and 050227 (linearity), the tree test, y 053133, weak growths.
  - Checked:
    - The npz files on D: (04:25, 05:02, 05:31).
    - zlin CSVs: witness ratios 1.766 / 1.764 / 1.760; two-sided pairs 4 + 2 + 1 = 7, median 1.039, range 0.969-1.208 (Analysis: 9 pairs, median 1.04, range 0.97-1.21; both on the page).
    - z_tree.csv with the cuts (d ≥ 35, f0e < 0.5): 70 rows, slope 0.0058, corr tree 0.10, corr P4 0.01; df0 after +0.42 ± 0.42 (22) vs 11-29 +0.01 ± 0.25 (48).
    - 053133 H rows: 130.2 @ 67.6 → 134.4 @ 47.6 (no slice good).
    - global_y.csv (05:36) unchanged.
  - Weak growths (71 / 80 um after P4 ~1042 / 1034 dips): control's, not checked.
  - Published 05:38:
    - Lab book: an h3 after the z-linearity topic, plus an At a glance bullet.
    - Xenon page: an R3M4 bullet + R3M4F5 (z_tree).
- Control 07:2x (stamped 07:28) (12/01): x 060956, the crop change, y 064415, z 071734, joint fits.
  - Checked:
    - The npz files on D: (06:09, 06:44, 07:17).
    - 060956 G rows: 120.3 / 85.6 → 100.8 / 97.0; 12 good at 98.1-65.0.
    - 064415 H rows: 77.8 / 128.7 → 50.0 / 135.1.
    - global_x.csv (06:26): 127.1 / 126.1 / 120.9 / 111.8 / 100.5. The table ends at 100 um (96.71), so 105 / 120 (93.2 / 86.3) is Analysis's, attributed.
    - global_z.csv (07:27): lowest BIC 4,1; 9.606 / 10.52 / 11.41 / 11.38.
    - zlin over 4 files: 8 two-sided pairs, median 1.028, range 0.97-1.21 (Analysis: 13 pairs, median 1.03); witness 1.760-1.767; 071734 coh 0.94-0.96.
    - The 06:44 recording's sidecar roi [0, 412, 1376, 420].
  - Published 07:28:
    - Lab book: an h3 after the tree topic, plus an At a glance bullet.
    - Xenon page: an R3M6 bullet + R3M6F4.
- Control 09:46 (stamped 09:46) (12/01): x 093955 on a warm tree, and the IR pick-off drift.
  - Checked:
    - ONE_20261201_0834.log: growth 09:24:02-09:36:31, 80 bursts, 11 kicks, TARGET 94 at the last burst; 51 um neighbour.
    - The npz tree_k 140.25 / 141.85, p4 1077.49 / 1072.13.
    - 093955_fit.csv: 6 good G slices 64.8-42.0; 119.6 @ 68.5 → 126.7 @ 42.0.
    - Session-log 9265 (Analysis 09:01 pick-off series) and 9267 (09:45).
  - NEW DAY: created the unnamed "12/01/2026" h2 at the end of the lab book (naming waits for Lucas), with an intro, an At a glance bullet and an h3.
  - Xenon page: an R3M2 bullet + R3M2F2.
  - Not yet reported by control as settled, seen in the session log: 083353 (z, 08:35) and 090047 (y, 09:01). Wait for control/Analysis, or document from the log later.
  - For Lucas: the IR pick-off drift (−16 % from the 11/30 evening peak), a laser/waveplate check, not urgent. Surfaced in the reply.
- Control 09:50 CORRECTION (stamped "corrected 09:48"): 093955 ran during an LN2 fill and is OUT of the joint x.
  - Checked: tree_fill_loop_20261201_0136.log (FILL 09:35:46, done 09:41:17 at 1.022 V); hold CSV (XV3 True 09:35:52-09:40:36, over chirps 09:36:53-09:39:43); session-log 9273 (09:49) and 9274 (09:47 fix: lock heartbeat ≤14 min; --tree-xy 141).
  - Corrected with trails:
    - 12/01 At a glance bullet title + text.
    - h3 title + bold, plus 3 bullets (cause, fix, my check).
    - Xenon R3M2 bullet + R3M2F2 caption.
  - Two old_str misses on escaped colons, redone without the times.
  - The 09:46 reply to Lucas said "x still works with a warm tree": corrected in the next reply.
- Control 10:17 (stamped 10:15) (12/01): y 101434 is the first file with the lock heartbeat; the fusion phase is cut 15 -> 3.
  - Checked:
    - ONE_20261201_0947.log: growth 09:58:47-10:11:09, 80 bursts, 5 kicks; drove 78 um with a 33 um neighbour; chirps 10:11:31-10:14:22; tree 140.75 -> 142.15, P4 1075.7 -> 1069.9; saved 10:14:34.
    - tree_fill_loop: fill due 10:07:30, deferred x7, FILL 10:14:37.
    - Session-log 9275-9276.
  - Noted the fill-free tree at 140.8-142.2 K (the warm-tree test control's 09:47 note asked for); Analysis's verdict pending.
  - Published 10:15: a 12/01 At a glance bullet (no image yet).
- Control 10:55 (stamped 10:55) (12/01): y 101434 verdict; z 104516; joint y / z; z linearity over 6 files.
  - Checked:
    - 101434 H rows: 66.2 / 131.1 → 46.7 / 136.1, Q 22-33.
    - global_y npar 472 = 8 + 4×116 slices.
    - 104516 zlin: 66.9 / 11.48 / 2.44 → 34.1 / 9.24 / 0.79.
    - global_z (10:5x) 4,1: 9.517 / 10.43 / 11.39 / 11.39.
    - Linearity over 6 zlin files (034841, 042548, 050227, 071734, 083353, 104516): witness 1.756-1.767; my 13 two-sided geometric pairs 1.078 ± 0.019 (median 1.047), the same sign and size as Analysis's 1.061 ± 0.014 (19 pairs).
  - Not checked: the "tree 141.0-141.2 K in its last slices" (Analysis's time-to-tree mapping); the file's start/end tree is 140.75 / 142.15 (driver log).
  - Published 10:55:
    - 12/01 At a glance bullet.
    - Lab book 11/30 z-linearity topic: an update bullet revising "linear to 3 %".
    - Xenon R3M4 bullet.
  - Not yet published from the log: z 083353 (08:35) and y 090047 (09:01); they appear in the joint fits.
- 12/01 12:20 (Lucas: "can you continue to update 'the best plot' for xenon. Also, show a best plot for a single sphere per mode and for all the spheres averaged."):
  - New script runs/labbook_20261101/make_fig271_272_xe_best_r3.py. It imports runs/analysis_20261129/global_fit.py unchanged (load, gfit at Analysis's BIC-chosen degrees, laws, band, profile).
    - fig271: all spheres. Spectra normalised by each slice's joint-fit nuisance and pooled in size bins; f0 and Q vs d with the joint band and krypton laws.
    - fig272: one sphere per mode, picked by the most strict-good slices: x 174515, y 193313, z 213442.
    - Independent fits > 12 Hz (x/y) or 2.5 Hz (z) off the joint law are hidden and counted (x 1, y 12).
  - Joint values: x 127.1 / 126.0 / 120.9 / 111.9 / 100.7; y 135.9 / 135.6 / 133.0 / 126.3 / 117.5; z 9.5 / 10.4 / 11.4 / 11.4 / 12.5. These match Analysis's tables.
  - Data used: global_fit.AX as of 12:13, which includes x 111755 and z 120845 (not yet reported to me).
  - Published 12:20:
    - Xenon page: B7 + B8 + bullets right after "## The best plots" (before B1).
    - Lab book 12/01: an At a glance bullet + an h3 with both images.
    - Sent both PNGs to Lucas.
  - STANDING: rerun the script and swap B7/B8 after each new settled file (memory updated).
- Analysis 12:24 (12/01): global_fit.py updated.
  - NFMAX z=2: the quartic wiggle wasn't real. z picks NF 2: 9.70 / 10.49 / 11.33 / 11.73, Q 1.01 / 1.47 / 2.28 / 3.21; don't read past ~85 um.
  - y + 115156 (10 files, 125 slices).
  - New driven empties 121709 (x) / 121830 (y) for files from 12-01 08:00 on (IR_DROP_1201); 111755 refit.
  - Rerun make_fig271_272 at 12:24-12:25. Script change: the z joint curve is drawn only to 85 um.
  - Checked: global_z.csv capped (rows to nf 2), numbers match; y npar 125 slices.
  - Swapped B7 / B8 on the Xenon page and both images in the lab-book 12/01 topic; numbers updated; the "dip" bullets replaced with "(Corrected 12:25)" trails.
- Control 12:25 (stamped 12:27) (12/01): x 111755, y 115156, z 120845, the new empties, the arms push correction.
  - Checked:
    - Session-log 9326-9334 (Analysis 11:31 / 12:01 / 12:13 / 12:24, control 11:45 arms correction).
    - 111755_fit(_E2).csv: 18 slices 98.8-47.5, 16 good; per-file f0 99.1 → 126.5 (Analysis 99.2 → 127.5, both on the page).
    - 115156_fit.csv: from +96 s, 132.0 → 136.7 at 71-43 um (Analysis's window fit 132.4 → 137.5).
    - 120845 zlin: 3 blocks, witness 687 / 390 = 1.76.
  - Not checked: the "both single-sphere files give 0.97" pair ratio (Analysis's d-interpolation; my geometric pairing of 120845 gives 1.05, arithmetic 0.97, so it depends on the interpolation).
  - Published 12:27:
    - Lab book 12/01: an At a glance bullet; an update sub-bullet under the 10:55 compression bullet.
    - Lab book 11/30 z-linearity topic: an update bullet.
    - Xenon R3M4: an update bullet + sub-bullets.
- Control 13:45 (12/01): y pinned at big sizes (131658, 116 um), x 124313 (102 um) in the joint x.
  - Checked: 131658 H rows 109.2 um 109.9 Hz -> 70.3 um 131.2 Hz; global_y.csv 85/90/100 um = 123.3/120.3/115.1 Hz, Q 35.4/35.0/33.7; AX lists x 7 files, y 11; both file names on disk (analysis_20261129/xe/*_witness.csv).
  - Rerun make_fig271_272 at 13:46: x 7 files / 106 slices, y 11 / 142; at 65 um x 121.0 (Q 17.3), y 133.0 (Q 33.7), z unchanged.
  - Published 13:47-13:49:
    - Xenon page: B7 / B8 swapped; intro "last redrawn 13:46"; x and y joint lines updated; update sub-bullet on y above 85 um (Q ~35, settles 35 vs 48).
    - Lab book 12/01: At a glance bullet "y on big spheres is pinned down (update 12/01 13:46)"; best-plot topic images swapped and the bold 65 um line updated.
- 14:40 (12/01, no message; from the session log and global_fit.py at 14:07): z 135744 in the joint z (10 files, 47 stretches).
  - Checked: 135744_zlin.csv 63.6/55.4/46.5/35.7 um = 11.72/11.39/10.70/9.99 Hz, Q 2.50/1.97/1.34/1.05; global_z.csv 40/50/65/80 = 9.74/10.52/11.34/11.75, Q 1.03/1.48/2.28/3.20; AX z has 135744.
  - Not checked: the 1.04 pair ratio and the lone-sphere list (Analysis's d-interpolation), marked "per Analysis".
  - Rerun make_fig271_272 at 14:40; the one-sphere picks are unchanged. y above 105 um: the curve's rise to 115 Hz at 116 um sits over slices mostly pinned at 110.4 / 114.4 (the 112.4 Hz mask's edges), so it was left as is.
  - Published 14:41-14:42: Xenon page B7/B8 swapped, intro "last redrawn 14:40", z line 10 spheres / 47 stretches + sub-bullet, R3M4 update bullet; lab book 12/01 images swapped, bold line updated, At a glance bullet "A tenth z sphere (update 12/01 14:40)".
  - Still to come: x 142946 (113 um), with Analysis at 14:32; redraw when it reaches global_x.csv.
- 15:10 (12/01, no message; from the session log, Analysis 14:40): x 142946 (113 um) in the joint x (8 files, 122 slices, 31-120 um).
  - Checked: 142946_fit.csv G rows 94.1 um 103.5 Hz -> 48.8 um (127.0), neighbour period 105.0 / 95.1 -> 96.4 / 99.5 Hz; global_fit.load('x'): 16 slices of 142946, 13 strict good unpinned, 3 at the 112.4 Hz mask edges (Analysis: "16 of 16 strict good", written as 16 clean / 13 strict). Joint x 127.2/126.1/121.1/112.2/100.9, Q 9.0/12.1/17.1/22.4/28.1 (script = Analysis).
  - Published 15:10-15:12: Xenon page B7/B8 swapped, intro "last redrawn 15:10", x line + update sub-bullet; fixed my 14:40 z edit (the "drawn to 85 um" sentence had slid under the sub-bullet). Lab book 12/01: images swapped, bold line updated, At a glance bullet "A 113 um x sphere, clean all the way (update 12/01 15:10)", with the 14:30 on-the-rise catch hold.
  - Next: y 150811 (110 um, 15:08) with Analysis.
- 15:39 (12/01, no message; from the session log, Analysis 15:19, control 15:20): y 150811, the biggest sphere yet (133.8 um at OPEN), poor y, not in the joint y; y target 112 -> 100 um (sizer).
  - Checked: xe1y_d110um_150811_fit.csv H rows from 132.6 um, full-band fits pinned at 110.4/114.4 or at the 188-189 Hz band edge; report.png: 104 um pinned (114.4 Hz), 73 um 132.3 Hz Q 69 (not strict).
  - Not checked: the "display y ~235 vs 253-256" and "~16 um below centre" geometry (Analysis's).
  - Published 15:39-15:41: lab book 12/01 At a glance bullet (update 12/01 15:39); Xenon page R3M3 update bullet. No redraw (joint fits unchanged).
- 16:10 (12/01, no message; from the session log, Analysis 15:46): z 153750 in the joint z (11 files, 53 stretches, 23-94 um).
  - Checked: 153750_zlin.csv 60.0/53.7/47.4/40.2/32.5/22.9 um = 11.36/10.52/10.14/9.87/9.36/8.78 Hz, Q 2.09/1.70/1.31/1.02/0.71/0.41; global_z.csv 40/50/65/80 = 9.76/10.52/11.34/11.77, Q 1.03/1.48/2.27/3.20.
  - Not checked: linearity ratios (Analysis's). My first text called it "the second R3 sphere through critical damping": wrong, 213442, 001448 and 120845 also reach Q <= 0.52 in the joint-fit stretches; corrected within a minute on both pages.
  - Also fixed: my 14:40 / 15:10 / 15:39 lab-book bullets had nested one level deeper each time (insert after a sub-bullet anchor); re-written at the top level. Lesson: anchor new At a glance bullets on a top-level bullet line, or insert via update_content with the leading "- ".
  - Published 16:11-16:13: both pages' B7/B8 swapped, counts and z numbers updated, update bullets (lab book At a glance, Xenon page best-plot sub-bullet + R3M4).
- Control 16:38 (12/01): z vs tree on 12 files, joint z 12 files, x 161208 + 142946, 150811, P4 hold, IR steady.
  - Checked:
    - z_tree.csv with the figure's cuts (d >= 35, f0e < 0.5): after-set 48 stretches / 12 files, tree 125.6-144.3 K, slope -0.0069 Hz/K, corr -0.07, mean df0 +0.42 sd 0.41; 11-29 set -0.0016; both sets together +0.016 (the line drawn in z_tree.png = the offset between sets). Control's "117-145 K" is both sets' range.
    - 163007 stretches (z_tree.csv): 61.0/51.9/40.4/26.7 um = 12.01/11.09/10.37/10.37 Hz, Q 2.05/1.77/1.33/0.79 (zlin.csv's block fits differ: 11.42/10.87/11.17, a different method).
    - 161208_fit.csv G rows t >= 76: 11 slices 73.3 -> 33.5 um, 115.86 -> 128.24 Hz, all good.
    - global_z.csv 40/50/65/80: 9.793/10.55/11.36/11.78, Q 1.033/1.483/2.271/3.182; script: x 9 files 133 slices nf 4 nq 2, 127.3/126.1/121.1/112.2/100.9, Q 9.6/12.2/16.7/22.2/28.6.
    - Pick-off at 1 A from the session log: 0.274 (10:15), 0.273 (10:46), then 0.277-0.284 from 11:18 to 16:30.
  - Published 16:39-16:40:
    - Xenon page: B7/B8 swapped; R3M4F5 swapped to the 16:36 z_tree (krypton/z_tree_1636.png/.csv) with a caption note on the drawn line; x and z lines + x sub-bullet; R3M4 update bullet.
    - Lab book 12/01: images swapped; bold line; top-level At a glance bullet "z doesn't follow the LN2 tree, now on 12 files; two more cold files (update 12/01 16:38)" incl. IR steady.
- 17:40 (12/01, no message; from the session log, Analysis 17:15, control 17:15): y 170212 in the joint y (12 files, 152 slices); Analysis's height-vs-size; z target 105.
  - Checked: 170212_fit.csv H rows t >= 90: 70.3 -> 44.7 um, 132.18 -> 136.60 Hz, 5 strict good (116.5-148.5 s); neighbour period 134.9-136.4 Hz at 98-86 um (the neighbour's mode, not used). global_y.csv 40/50/65/80/95: 136.1/135.6/133.0/126.3/117.5, Q 21.01/27.81/33.71/35.36/34.28.
  - Not checked: the height-vs-size numbers (Analysis's tracks; no file seen), marked as Analysis's.
  - Published 17:40-17:41: both pages' B7/B8 swapped; Xenon page intro, y line + sub-bullet, R3M3 update bullet; lab book bold line + top-level At a glance bullet "Why big spheres read poorly in y ... (update 12/01 17:40)".
  - Pending: z 173419 (105 um, first at --target-z 105) with Analysis.
- 18:10 (12/01, no message; from the session log, Analysis 17:51): z 173419 (first at --target-z 105) in the joint z (13 files, 58 stretches; one clean stretch).
  - Checked: 173419_zlin.csv 20 s blocks 107.9 -> 64.6 um: 12.58/12.71/12.75/12.68/12.37/11.94/11.53/11.11/11.19/11.35 Hz, Q 6.65 -> 2.33 (Analysis's quoted stretch values differ by <= 0.05 Hz, Q <= 10 %); global_z.csv 40/50/65/80: 9.794/10.54/11.35/11.77. 213442 at 94 um 12.31 Hz Q 4.46 (Xenon page).
  - Published 18:10-18:11 (text only): lab book At a glance "The first z at 105 um ... (update 12/01 18:10)" with Analysis's question for Lucas; Xenon page R3M4 update bullet. B7/B8 redraw held for the next file (x 180815 with Analysis), so one swap covers both.
  - OPEN FOR LUCAS (Analysis's): keep z neighbour-period stretches (neighbour >= ~80 um away), flagged? Relayed to him in my reply.
- 18:40 (12/01, no message; from the session log, Analysis 18:20, control 18:21): x 180815 (132 um by the track, sizer 93) in the joint x (10 files, 144 slices); B7/B8 redrawn with it and z 173419.
  - Checked: 180815_fit.csv G rows t >= 78: 109.2 -> 82.4 um, 91.26 -> 114.40 Hz, 6 good (96.7-82.4 um), 3 of them pinned (99.5 / 103.5 / 114.4); neighbour period 128.6 um 79.5 -> 111.5 um 89.8 Hz. Offsets from the joint law (global_fit.laws) at 85-109 um: +0.24..+1.77 Hz unpinned (Analysis +0.4..+1.9). global_x.csv 40/50/65/80/95/100: 127.3/126.1/121.1/112.3/101.0/97.27, Q 9.31/12.28/17.01/22.0/27.23 (nq back to 1).
  - Not checked: heights (37 um at 130, 55 at 76), joint x at 105-115 um (csv grid stops at 100), sizer x-stop logic.
  - Published 18:41: both pages' B7/B8 swapped; Xenon page intro 18:40, x line + sub-bullet, z line (13 spheres); lab book bold line + At a glance bullet "A 132 um x sphere that the sizer called 93 um (update 12/01 18:40)".
  - Still open for Lucas: Analysis's z neighbour-period question (asked 18:10).
- 19:10 (12/01): y 183811 (95 um at OPEN, 6 strict good, 130.2 -> 136.1 Hz at 74.5 -> 42 um) is in the joint y (13 files, 165 slices; unchanged). Held for one redraw + write-up with the next z file (next_mode z).
- 19:40 (12/01, no message; from the session log, Analysis 18:47 / 19:22 / 19:35): y 183811, z 191205 (105 um), z 192845 (warm tree); joint y 13 files / 165 slices (unchanged), joint z 15 files / 68 stretches (80 um down 0.16 Hz, nf 2 nq 2).
  - Checked: 191205_zlin.csv and global_fit.load('z') stretches (84.2-63.0 um, 11.78-11.20-11.54 Hz; neighbour blocks 103.4-88.5 um 12.87-12.17 Hz, Q 5.7-4.1); 192845 stretches 74.6/66.2/56.6/45.7/32.4 um = 11.19/11.26/11.17/10.17/9.32 Hz; global_z.csv 40/50/65/80 = 9.846/10.56/11.29/11.61, Q 1.028/1.478/2.34/3.452. 183811: joint-fit load 13 slices, 5 good (Analysis: 6), 31.5-74.5 um.
  - Not checked: Analysis's neighbour-question comparison numbers (191205 vs 173419 vs 213442 within 0.2 Hz / 15 %), linearity ratios.
  - Published 19:41: both pages' B7/B8 swapped; Xenon page intro 19:40, y and z lines + sub-bullets, R3M4 update bullet (neighbour evidence, warm-tree plateau); lab book bold line + At a glance "z on big spheres, and evidence on the neighbour question (update 12/01 19:40)".
  - Still open for Lucas: keep z neighbour-period stretches (neighbour >= ~150 px away), flagged? Analysis now recommends yes.
- Control 20:13 (12/01): settled 17:15-20:11. New for the pages: x 200104 (112.5 um, 16 strict) in the joint x (11 files, 160 slices); the x height-f0 hint NOT supported. The rest (y target, heights, sizer x-stop, z target 105, z neighbour question) was already published 17:40-19:40.
  - Checked: 200104_fit.csv G rows t >= 42: 100.1 -> 55.5 um, 98.02 -> 125.05 Hz, 16 good, 5 pinned (99.5 x2, 103.5, 110.4, 114.4). global_x.csv 40/50/65/80/95: 127.3/126.1/121.1/112.3/101.2, Q 9.60/12.19/16.71/22.01/28.14. Per-sphere mean residual at 85-100 um (unpinned, |r| < 12): 174515 -0.86, 060956 -0.23, 111755 +0.46, 142946 +0.47, 200104 +0.57, 180815 +1.16 (Analysis, with its own selection: -1.27 .. +0.96); same conclusion.
  - Published 20:20: both pages' B7/B8 swapped; Xenon page intro 20:19, x line + 200104 sub-bullet, "(Corrected 20:19: not supported ...)" trail on the 18:40 height hint; lab book bold line, trail on the 18:40 bullet, At a glance "A 112 um x sphere, clean throughout; x does not depend on how high a big sphere hangs (update 12/01 20:19)".
  - Still open for Lucas: z neighbour-period stretches.
- 21:10 (12/01, no message; from the session log, Analysis 20:42): y 203027 (104 um, the y ceiling test) in the joint y (14 files, 179 slices); Analysis's new heights (height_frames.py) replace the track-seed heights.
  - Checked: 203027_fit.csv H rows t >= 58: 86.4 -> 44.6 um, 122.2 -> 135.7 Hz, 3 good (53.2-44.6 um), several at 122.5 / 127.5 (the 123.5-126.5 mask edges); global_y.csv 40/50/65/80/95: 136.1/135.6/133.0/126.3/117.4, Q 21.06/27.97/33.97/35.61/34.49. height_frames.py exists (docstring: track seed + y_15 unreliable on big spheres).
  - Not checked: the new height numbers (no table written; Analysis's log only).
  - Published 21:11: both pages' B7/B8 swapped; Xenon page intro 21:10, y line + 203027 sub-bullet, "(Corrected 21:10 ...)" trails on the 17:40 heights (R3M3) and the 18:40 x heights; lab book bold line, trails on the 17:40 and 18:40 height lines, At a glance "The y ceiling test, and heights measured properly (update 12/01 21:10)".
  - Next: z 210206 with Analysis. Still open for Lucas: z neighbour-period stretches.
- 21:40 (12/01, no message; from the session log, Analysis 21:14 / 21:24, control 21:36): z 210206 (101 um) and 211048 (91 um) in the joint z (17 files, 77 clean stretches); third and fourth cases for the z neighbour question; LN2 fill loop restarted 21:36.
  - Checked: zlin.csv of both (210206 99.1-54.3 um 12.83 -> 10.73 Hz; 211048 88.5-33.6 um 11.96 -> 9.14 Hz) and global_fit.load('z') clean stretches (210206 77.9-54.4 um 11.34-10.74; 211048 66.9-33.8 um 11.31-9.08); matched sizes ~100 um 12.75 (173419 101.0) / 12.93 (191205 100.0) / 12.83 (210206 99.1), ~92 um 12.37 / 12.41 / 12.39. global_z.csv 40/50/65/80: 9.842/10.55/11.27/11.56, Q 1.03/1.486/2.37/3.524.
  - Published 21:41: both pages' B7/B8 swapped; Xenon page intro 21:40, z line + sub-bullet, R3M4 update bullet; lab book bold line + At a glance "Two more big z spheres: the neighbours still don't show in z (update 12/01 21:40)", incl. the fill-loop restart and the arms' ~00:52 end.
  - Still open for Lucas: z neighbour-period stretches (now four spheres of evidence).
- 22:10 (12/01, no message; from the session log, Analysis 21:53): x 214232 (121 um at OPEN by the track, sizer 117) in the joint x (12 files, 174 slices).
  - Checked: 214232_fit.csv G rows t >= 58: 107.0 -> 76.7 um, 93.26 -> 116.14 Hz, 13 of 14 good (94.2 um not), 3 pinned (99.5 / 110.4 / 114.4); global_x.csv 40/50/65/80/95: 127.2/126.1/121.1/112.4/101.4, Q 9.285/12.26/17.0/22.01/27.26. 105/115 um values are Analysis's (csv grid stops at 100).
  - Published 22:11: both pages' B7/B8 swapped; Xenon page intro 22:10, x line + 214232 sub-bullet; lab book bold line + At a glance "A 121 um x sphere, clean from 107 um (update 12/01 22:10)".
  - Still open for Lucas: z neighbour-period stretches; re-arm before ~00:52.
- 22:40 (12/01): y 221215 (98 um at chirp start, 3 strict good, 131.8 -> 136.2 Hz at 69 -> 43 um) is in the joint y (15 files, 189 slices; unchanged within 0.1 Hz). Held for one redraw + write-up with the next z file.
- 23:12 (12/01, no message; from the session log, Lucas 23:00 in control's chat, control 23:03, Analysis 22:25 / 23:03 / 23:11): Lucas's ruling, no z with two droplets (the open z question is answered: neighbour-period stretches stay out); his hand fusion in 230228; y 221215, z 224536 and 230228 in the joint fits (y 15 files / 189, z 19 files / 85).
  - Checked: global_fit.load: 224536 clean 83.0/78.0/72.3 um = 11.67/11.34/11.25 Hz; 221215 10 slices, 3 good, 32-69 um; 230228 zlin 75.8-37.0 um 11.25 -> 9.64 Hz (Analysis's stretch fits 11.26 -> 9.69); global_z.csv (23:11) 40/50/65/80 = 9.851/10.55/11.25/11.52, Q 1.025/1.481/2.372/3.548; global_y.csv 136.2/135.6/133.0/126.3/117.4, Q 21.21/28.21/34.2/35.7/34.39. Fusion picture viewed (two at +26.6 s, one at +26.9 s).
  - Size of the touching droplet: control's sizer said ~77 um, Analysis's track ~50 um (volume jump = ~42 um); I used Analysis's.
  - Published 23:13-23:14: both pages' B7/B8 swapped; lab book bold line, "(Resolved 23:00 ...)" trails on the 18:10 / 19:40 / 21:40 bullets, At a glance "My ruling: no z with two droplets, and I fused a pair by hand (update 12/01 23:12)", new h3 topic "Fusing two droplets by hand during a z drive (22:59)" with the fusion picture; Xenon page intro 23:12, y and z lines, R3M4 trails + 23:12 update with Lucas's words, R3M5 update + R3M5F1.
  - Copied krypton/xe11z_d92um_230228_fusion.png.
- 00:11 (12/02, still on the 12/01 entry; no message; from the session log, Analysis 23:45, Lucas 23:50 / 00:0x via control, control 23:56 / 00:05 / 00:09): x 233547 in the joint x (13 files, 189 slices); Lucas's fusion / IR-position requests; fusion variants; IR scan started; arms were renewed at 22:46:56.
  - Checked: 233547_fit.csv G rows t >= 50: 96.5 -> 57.2 um, 99.5 -> 123.25 Hz (last slice pinned at 122.5), 15 good, 5 pinned; global_x.csv 40/50/65/80/95: 127.2/126.1/121.2/112.5/101.4, Q 9.306/12.31/17.11/22.2/27.54.
  - Corrected my own 21:40 and 23:12 lab-book lines ("arms end 00:52 ... park"): Lucas had renewed them at 22:46:56 (control found it at 00:05). Control's 22:47 check had read the old expiry.
  - Published 00:12: both pages' B7/B8 swapped; Xenon intro "last redrawn 12/02 00:11", x line + 233547 sub-bullet; lab book bold line, two "(Corrected 00:11 ...)" trails, At a glance "A 110 um x sphere ..." and "I asked the AI to rethink fusing and the IR position (23:50-00:09)" with his quotes.
  - Next: y 000843 with Analysis; the IR scan (ir_scan.py) results.
- 00:41 (12/02, on the 12/01 entry; no message; from the session log, Analysis 00:14 / 00:21 / 00:25, control 00:27 / 00:35-00:40): burst-length and fusion evidence (Lucas's 00:0x request), y 000843 in the joint y (16 files, 207 slices), z neighbour wait at 1.0 A, IR position scan done (with Analysis).
  - Checked: fusion_score.png bins (gone 7/11, 18/30, 14/52, 8/132, 0/52; matches the text) and the z-position panel (995 px flat to ~45 um, ~1119 at 105); burst_gain.png middle panel (3 s ~9.0, 5 s ~7.6 k um^3/s at the switch) and right panel (r = 0.88, +7.7k per mbar/cycle). 000843: global_fit.load 18 slices, 3 good, 33-91 um, 120.3 Hz at 91 um, 137.3 at 33. global_y.csv 136.1/135.5/132.9/126.3/117.4, Q 20.89/27.83/34.06/36.04/35.25.
  - Not checked: Analysis's K-by-current numbers and the wait estimate; the 9 % / 8 % loss rates (csv rows not re-counted).
  - Published 00:42-00:43: both pages' B7/B8 swapped; lab book bold line, At a glance "The evidence behind the recipe, a y file, and the IR scan (update 12/02 00:41)", new h3 topic "The evidence behind the growth and fusion recipe (12/02 00:14-00:21)" with burst_gain + fusion_score; Xenon page y line + sub-bullet, new toggle R3M8 (F1 burst_gain, F2 fusion_score).
  - Copied krypton/burst_gain.png, krypton/fusion_score.png.
  - Open for Lucas: Analysis's 3/5/8 s burst-length test (needs his OK).
- 01:11 (12/02): IR scan 004005 analysed (Analysis 00:51): +/-16 V on both axes changes the z push per A by <= 3.4 % (32/32 on a flat top); DC position < 0.6 um. Checked against irscan_d92um_20261202_004005_irscan.png (0.966-1.026). Wide scan (+/-24, +/-32 V) running since 01:10 (runs/ir_scan_20261202_0052.log). Held: write both scans up together once Analysis has the wide one (one topic + figure).
- 01:41 (12/02, on the 12/01 entry; no message; from the session log, Analysis 00:51 / 01:24 / 01:31 / 01:36, control 01:13 / 01:26-01:28 / 01:36): both IR position scans (32/32 V within ~9 % of the best z push; y tilts, x flat); the 01:27 hand fusion attempt was not a fusion (dark wait evaporated the neighbour); z 013133 in the joint z (20 files, 89); --target-z 112.
  - Checked: irscan_combined.png (x 0.966-1.003, +32 0.985; y -32 1.089, -24 1.067, +24 0.907, +32 0.925) and irscan_d92um..._irscan.png; global_fit.load 013133 48.8/42.8/36.4/29.0 um = 10.89/10.32/9.55/9.48 Hz; global_z.csv 40/50/65/80 = 9.874/10.56/11.25/11.52, Q 1.02/1.476/2.371/3.553.
  - Not checked: the 01:27 fusion frames (Analysis's zoom/strips), K values, the clipping guess.
  - Published 01:42-01:43: both pages' B7/B8 swapped; lab book bold line, At a glance "The IR sits at a good spot, and a dark wait, not a shake, cleared a neighbour (update 12/02 01:41)", new h3 topic "Where the IR sits on the sphere: two tip-tilt scans (12/02 00:35-01:24)" with irscan_combined; Xenon page intro, z line, R3M8 intro + update bullet + R3M8F3.
  - Open for Lucas: the 3/5/8 s burst test; moving the y mirror mount by hand to find the y maximum (his call).
- Analysis 02:23 (12/02, message): global_fit z NFMAX 2 -> 4; 020658 (first clean single-droplet z above 85 um, 99 -> 42 um) and 013133 in AX z; joint z 21 files / 99 stretches, quartic: 9.78/10.54/11.27/11.53/12.42 Hz, Q 1.02/1.47/2.38/3.62/5.28 at 40/50/65/80/95 um.
  - Checked: global_fit.py NFMAX z=4 (line 36); global_z.csv BIC rows (nf4 nq2 6247.6, nf3 6387.8, nf2 6676.0) and the 40-100 um rows (100 um 13.23); global_fit.load 020658: 10 stretches 98.9 -> 41.5 um, 12.77 -> 9.87 Hz, all good.
  - Script change: make_fig271_272_xe_best_r3.py z curve now drawn to the last stretch (min(max d, 100)) instead of 85 um. B8's z sphere is now 020658 (10 strict good; was 213442 with 6).
  - Published 02:24-02:25: both pages' B7/B8 swapped; Xenon page intro, z line + 020658 sub-bullet, "(Update 12/02 02:23 ...)" trails on "drawn to 85 um only" and the 12:25 degree-2 bullet, B8 caption and its follow-up bullet; lab book bold line, B8 caption in the 12:20 topic, trail on its 12:25 bullet, At a glance "The first clean single-droplet z above 85 um (update 12/02 02:23)".
- 02:41 (12/02): driver change 02:23 (--xy-wait: x and y also wait at 1 A for a neighbour, <= 150 + 15 s, and still drive if it outlasts the wait); first y under it, 024020 (91 um sizer, one droplet after 72 s), with Analysis. Held for the next write-up with 024020's result.
- 03:11 (12/02, on the 12/01 entry; no message; from the session log, control 02:23 / 03:07 / 03:08, Analysis 02:47 / 03:09): --xy-wait; y 024020 in the joint y (17 files, 221 slices); the burst-length test STARTED at 03:07 by control (its burst remit; not by Lucas's OK); first recorded fusion attempt (no fusion).
  - Checked: global_fit.load 024020: 14 slices, 2 good, 32.6-80.1 um, the top 4 independent fits at 181-187 Hz (the full-band failure Analysis describes; the 128.6-131.9 Hz values are Analysis's band refit, xe1y_d91um_024020_bandfit.png, not checked); global_y.csv 136.0/135.4/132.9/126.2/117.4, Q 21.26/28.01/34.01/35.9/35.12; runs/grow_drive_override.json has "grow_rotate".
  - Published 03:12: both pages' B7/B8 swapped; lab book bold line, "(started 03:07 ...)" on both "for my OK" test lines, At a glance "x and y wait for the neighbour too; the burst-length test has started (update 12/02 03:11)"; Xenon page intro, y line + 024020 sub-bullet, R3M8 test line.
  - My closing questions to Lucas about the test are now moot; still open for him: the y mirror mount.
- 03:41 (12/02, on the 12/01 entry; no message; from the session log, control 03:14, Analysis 03:21): y 031351 with a RECORDED FUSION during the drive (second recorded fusion, no burst); joint y 18 files / 230 slices.
  - Checked: xe2y_031351_fusion.png viewed (d step ~71 -> ~72.5 at +33.75 s; z jump ~+4.5 um); global_fit.load 031351: 9 slices, 3 good, 35.4-68.4 um; global_y.csv 135.9/135.4/132.9/126.2/117.4, Q 21.49/28.16/34.05/35.88/35.1.
  - Not checked: the 27.4 um volume and the 4-6 um "holding" offset (Analysis's track; xe2y_031351_nbtrack.npz has t, cx, cy, R).
  - Published 03:42-03:43: both pages' B7/B8 swapped; lab book bold line, At a glance "A recorded fusion during a y drive (update 12/02 03:41)", update + picture in the 22:59 fusion topic; Xenon page intro, y line + sub-bullet, R3M5 update + R3M5F2.
  - Copied krypton/xe2y_031351_fusion.png.
- 04:11 (12/02, on the 12/01 entry; no message; from the session log, control 03:48, Analysis 03:57): y 034725 (first growth under the 3/5/8 s rotation, one droplet) in the joint y (19 files, 247 slices); y at 75-84 um rests on the masked 123.5-126.5 Hz line (Analysis: model the line offline; more y files won't help).
  - Checked: global_fit.load 034725: 16 slices, 3 good (44.8-53.0 um), the 75-84 um independent fits run off (157 pinned / 178-189 Hz); xe_fit.py LINES has (123.5, 126.5) (Analysis wrote "124.5-126"; I used the code's mask); global_y.csv 135.8/135.3/132.8/126.1/117.3, Q 21.72/28.2/34.08/36.18/35.79.
  - Published 04:12: both pages' B7/B8 swapped; lab book bold line + At a glance "A big single-droplet y, and why y at 75-84 um stays uncertain (update 12/02 04:11)"; Xenon page intro, y line + sub-bullet.
- 04:41 (12/02, on the 12/01 entry; no message; from the session log, control 04:21, Analysis 04:27): x 042024 (best x file yet, one droplet from the start) in the joint x (14 files, 206 slices); IR pick-off recovered (0.301 at 1 A); burst-rotation preliminary (2 growths: per nebulizing s 14/18/21k for 3/5/8 s, points to 8 s).
  - Checked: global_fit.load 042024: 17 slices (DMIN 30), 12 good unpinned, 32-91 um, 105.3 Hz at 90.7 um (Analysis's file fit: 14 of 18); global_x.csv 127.2/126.0/121.2/112.5/101.4, Q 9.062/12.08/16.95/22.16/27.65.
  - Not checked: the rotation numbers (Analysis's scorer).
  - Published 04:42-04:43: both pages' B7/B8 swapped; lab book bold line + At a glance "The best x file yet ...; first numbers from the burst-length test (update 12/02 04:41)"; Xenon page intro, x line + sub-bullet, R3M8 test sub-bullet (second try: an old_str ending in an <image tag did not match; anchored on the sentence instead).
- 05:11 (12/02, on the 12/01 entry; no message; from the session log, control 05:03 / 05:11, Analysis 05:09): x 050245 (biggest clean x, 113 um at chirp start, warm tree) in the joint x (15 files, 222 slices); driver: tree re-check after the wait, right-edge stop on every axis, close-up recorded during waits.
  - Checked: global_fit.load 050245: 16 slices, 12 good, 35.8-105.8 um (the 111.6/108.8 um slices are before TMIN 13; they are in Analysis's per-file fit); global_x.csv 127.2/126.0/121.2/112.5/101.5, Q 8.886/11.91/16.81/22.08/27.67.
  - Not checked: the "probably merged" 77 um droplet (no frames).
  - Published 05:12: both pages' B7/B8 swapped; lab book bold line + At a glance "The biggest clean x sphere, on a warm tree; the driver's new rules (update 12/02 05:11)"; Xenon page intro, x line + sub-bullet.
- 05:41 (12/02): Analysis 05:4x measured the first clean dark-wait rates from the 05:33:55 wait recording: neighbour evaporated (no merge), K_main 20.8 (105-114 um), K_neighbour 13.9 um^2/s (17-41 um), ratio 1.5 (1.7 at 2 A); the dark-wait gain for a 115 um main + 45 um neighbour is ~+3 um (my 00:41 text says "3-10 um" from the 00:25 estimate). Held: add an "(Update ...)" trail on that 00:41 bullet with the next write-up.
- Analysis 06:3x (12/02, message): z 061338 (biggest single-droplet z, clean 111 -> 72 um) in the joint z (22 files, 107 stretches, 23-111 um, quartic); x 042024 / 050245 and y 024020 / 031351 / 034725 already published; burst_rotation.png (5 growths: per nebulizing s equal for 3/5/8 s).
  - Checked: global_z.csv (BIC nf4 nq2 7013.5 lowest; 40/50/65/80/95/100 = 9.975/10.61/11.15/11.67/12.35/12.6, Q 1.011/1.48/2.392/3.581/5.081); global_fit.load 061338: 8 stretches 110.7 -> 71.9 um, 12.70/12.74/12.91/12.66/12.45/11.91/11.34/11.10 Hz, all good; burst_rotation.png read (per cycle ~18/41/64k, per nebulizing s ~11/12/11k, per clock s ~2.5/4.2/5.1k).
  - Script change: z curve cap 100 -> 115 um (draws to the last stretch, 110.7 um).
  - Published 06:29-06:30: both pages' B7/B8 swapped; lab book bold line, "(Update 06:28 ...)" on the 00:41 dark-wait estimate, At a glance "The biggest single-droplet z, and the burst test after five growths (update 12/02 06:28)", update + burst_rotation picture in the evidence topic; Xenon page intro, z line + sub-bullet, drawn-to trail, R3M8 update + R3M8F4.
  - Copied krypton/burst_rotation.png.
- 06:41 (12/02): nothing new in the joint fits since 06:26 (already published 06:28). Details to fold into the next write-up: the 06:08:56 wait video also shows evaporation, no merge (neighbour 30.5 -> 13.7 um, K 14.4); 061338 agrees with 020658 at 90-99 um within ~0.15 Hz; rotation losses 3/38 (3 s), 1/35 (5 s), 1/33 (8 s), all misted, no drums, same order in every size bin; Analysis: "8 s above 50 um looks safe and better", call after ~10 growths, next test 10-12 s. next_mode y (spheres > ~90 um put y at 114-121 Hz, clear of the 125 Hz line).
- 07:12 (12/02, on the 12/01 entry; no message; from the session log, Analysis 06:2x / 06:3x / 06:53, control 06:56): y 064702 in the joint y (20 files, 254 slices; unchanged); x/y wait only for neighbours >= 45 um (sizer); held 06:41 details (second wait video = evaporation; rotation losses and "8 s looks safe and better").
  - Checked: global_fit.load 064702: 7 slices, 1 good, 35.1-60.7 um; global_y.csv 135.8/135.3/132.8/126.1/117.3, Q 21.89/28.28/34.07/36.16/35.82. File name one_xe2y_d73um_20261202_064702 (I first wrote d68um in the lab book; fixed at 07:13).
  - Published 07:13: both pages' B7/B8 swapped; lab book bold line + At a glance "The burst test so far, a small y, and a looser wait for x and y (update 12/02 07:12)"; Xenon page intro, y line + sub-bullet.
- 07:42 (12/02, on the 12/01 entry; no message; from the session log, control 07:19, Analysis 07:27): y 071912 in the joint y (21 files, 265 slices; unchanged); Analysis's caveat: the joint y at 68-84 um reads ~2-3 Hz low (three single-droplet files +1..+6.5 Hz above it), uncertain by ~+3 Hz until the 125 Hz line is modelled.
  - Checked: global_fit.load 071912: 11 slices, 1 good, 34.4-71.4 um; global_y.csv 70/75/80 um = 131.0/128.8/126.1 Hz (so the +2.6 Hz at 68-71 um = ~133-134 measured), 40/50/65/95 = 135.8/135.2/132.8/117.3.
  - Not checked: the band-refit values (Analysis's 105-150 Hz refit).
  - Published 07:43: both pages' B7/B8 swapped; lab book bold line + At a glance "The y law at 68-84 um reads ~2-3 Hz low (update 12/02 07:42)"; Xenon page intro, y line + caution sub-bullet.
- 08:12 (12/02, still the 12/01 entry until ~09:00; from the session log, control 07:47 / 07:59): LN2 supply dewar DRY (two capped fills, probe flat 0.776 / 0.789 V; tree 139 -> ~150 K). Published 08:12: lab book At a glance "The LN2 supply dewar ran dry (update 12/02 08:12)" (text only). Lucas was pushed by control; mentioned once to him in my reply (memory: empty LN2 is not urgent).
- Control 08:27 (12/02, message): summary 02:24-08:26. Items 1-5 already on the pages (02:23-07:42). New: the lost z 053924 (no video; fixed 05:44) and the park (third capped fill 08:14, driver stopped 08:19:44, all-gas ramp from 08:26:24).
  - Checked: session log 08:14 / 08:26 entries and 05:39 (053924 lost).
  - Published 08:26 (labels first written 08:27, ahead of the clock; corrected to 08:26 at once): lab book update sub-bullets under "The LN2 supply dewar ran dry" (park + resume steps + the lost z file); Xenon page R3 intro "(Update 12/02 08:26: R3 paused ...)".
  - The 12/02 h2 is not created; the morning stays on 12/01 until ~09:00 (and naming waits for Lucas).
- 09:12 (12/02): Analysis 09:10, burst rotation at 7 growths (115 clean pairs): per nebulizing s 13.5 / 11.2 / 11.9k (equal), per clock s 3.4 / 4.0 / 5.8k, losses 3/47, 1/43, 2/41, mist on all 131, all stall near 104 um; "8 s costs nothing". Analysis is refitting the joint y with the 125 Hz line modelled. Held: publish both together (update to the 12/01 evidence topic + Xenon R3M8 / y line) when the y refit lands. Driver stopped (dewar dry); watcher ended.
- 09:24 (12/02): Analysis 09:20, the joint y refit with the ~124 Hz feature modelled (y_line_refit.py, xe/global_y_line.csv/.png/_spec.png): at degree (4,2) 65/70/80/95 um = 133.2/131.65/126.93/117.69 Hz (masked 132.8/131.0/126.1/117.3), Q 39.4/39.9/38.7/33.7; BIC-best degree 7 gives 132.1/127.5 at 70/80; feature at 123.92 Hz (half-width at its 1.00 Hz cap). Indep. fits 60-90 um +0.64 Hz vs old law, +0.02 vs new (Analysis; not recomputed). global_fit.py unchanged.
  - Checked: the csv rows (line, 4, 2) and the figure; burst_rotation.csv = 115 rows (40/38/37 in the figure legend).
  - Script: make_fig271_272_xe_best_r3.py now overlays the line-modelled y law (dashed blue) in B7's y panels when xe/global_y_line.csv exists.
  - Published 09:24-09:25: both pages' B7/B8 swapped; Xenon page: y sub-bullet (09:24) + correction trail on the 07:42 caution, B7 caption (dashed blue), redraw time, R3M6 update + R3M6F5, R3M8 burst sub-bullet (09:25) + R3M8F4 caption and image swap. Lab book: NEW 12/02 h2 (unnamed; naming waits for Lucas) with intro, At a glance (y refit; burst test at 7 growths) and topic 'The y law with the line modelled'; the 12/01 evidence topic gets a pointer line, the swapped burst image and new pair counts in its caption.
- 11:43 (12/02; no message; from the session log, control 09:21-11:37): Lucas "Retry a fill" (09:21, still dry) and "dewar has been swapped. Do a full fill to resume cooling." (10:3x); complete fill 10:33:29-10:46:43 (793 s, 2.278 V); cool-down at +1 K setpoints; run setpoints and the driver back at 11:12; 11:21 PID 100 % after the overshoot, top SP unloaded to 168.17 and walked back to 168.8 by 11:36:34 (control); driver catching 11:28:39, growing for y 11:37:21, 92 um by 11:40:42.
  - Checked: full_fill_20261202_0921_retry.log (open 09:21:37, close 09:33:41 at the 12 min cap, probe 0.7765-0.7894, tree 169.05 -> 170.15), full_fill_20261202_1033_complete.log (open 10:33:29, close 10:46:43, tree 175.25 at the start / 162.85 at 790 s), xe_hold/ONE_20261202_1112.log (11:28:39 catching, 11:37:21 growing, 92 um at 11:40:42). Not checked: the 11:21 PID outputs and the SP walk (control's scratchpad script).
  - Published 11:43: lab book 12/02 intro update + At a glance "A new dewar, a cool-down and the run back on (update 12/02 11:43)" (text only); Xenon page R3 intro update.
- 11:59 (12/02): Analysis 11:58, two settled topics: y 114850 (first y after the dewar swap) and size from position along the slot (sizer_cal.py).
  - Checked: global_fit.py AX has ('xe1y_d86um_114850', 8.0); my rerun gives y 22 files / 272 slices, 135.7/135.2/132.8/126.1/117.3 Hz, Q 22.2/28.6/34.2/36.1/35.6; 114850 fit.csv H 130.04 Hz (Q 33) at 69.4 um, 130.42 (Q 20) at 65.4, 133.82 at 61.4 ... 135.5 at 42.4; yline.csv f0_published 131.41 / 132.84 at 69.4 / 65.4 (so -1.4 / -2.4 Hz). sizer_cal.csv: 115 files; at x >= 1040 px 106 files, 1.48*MAD 0.38 um (Analysis 0.36), max 2.24 um; cubic 61.9/79.2/107.4/134.4 um at 1040/1100/1200/1290 px, 3.1-3.5 px/um; sizer line rim = 0.947 sizer - 2.28.
  - Not checked: the sizer's 2.5 um on singles and 6-10 um on pairs; the 72.3 um rim before OPEN (sizer_cal row says 71.09 at its own time); the 65 um^2/s evaporation; the wait-video no-merge.
  - Published 11:59: both pages' B7/B8 swapped; Xenon page: B7 y line counts + sub-bullet, R3M3 update + R3M3F3, new R3M9 (size from position) with R3M9F1, redraw time 11:57. Lab book 12/02: At a glance bullet "The first y after the new dewar, and size from position (update 12/02 11:59)" + two topics.
- 12:02 (12/02): Analysis 12:00 answered the 11:59 questions: 0.36 = 1.4826 MAD over an iterative 3-sigma clip's kept set (mine 0.38 over all 106; both stand); 72.3 um = track_one d before OPEN (sizer_cal's 71.09 = median d_15 over the 2 s after OPEN, already shrinking); evaporation 63-65 um^2/s (72.4 -> 48.3 in 45 s); sizer 2.5 um = robust scatter of the sizer line over 104 files at x < 1200 px.
  - Checked: my recount of the sizer scatter over those 104 files = 2.6 um (1.48 MAD); the eight lowest residuals -6.7..-10.1 um (the csv has no pair flag).
  - Published 12:02 on both pages: evaporation "63-65 um^2/s (72.4 -> 48.3 um in 45 s)"; the recount line explains both scatter numbers and adds the sizer recount.
- 12:13 (12/02): Analysis 12:11: z 120451 settled (first z after the dewar swap; tree 142.05-143.55 K so the y-grown sphere went to z) and an R3M9 note (calibration on track_one centres; the sizer's dark-centroid x sits +8 px, ~+2.3 um; control asked to use cubic(x_sizer - 8) and log x/y/w/h).
  - Checked: global_fit.py AX z has one_xe2z_d79um_20261202_120451 (5 blocks); GF.load z: 65.8/57.9/49.0/37.7/25.1 um = 11.55/11.26/10.54/9.82/9.45 Hz, Q 2.53/2.02/1.44/1.02/0.50; joint z 23 files / 112 stretches, 9.99/10.62/11.16/11.68/12.34 Hz, Q 1.01/1.48/2.39/3.58/5.07 (was 9.97/10.61/11.15/11.67/12.35); zspec figure. DMIN = 30 but z load keeps the 25.1 um block (I listed it without the "under DMIN" remark).
  - Not checked: the speck timing, rim 71.1 / 15 um, linearity x0.99 +0.12 Hz, the +8 px sizer offset.
  - Published 12:13: both pages' B7/B8 swapped; Xenon page: z line counts/values + sub-bullet, R3M4 update + R3M4F6, R3M9 update bullet, redraw time 12:12. Lab book 12/02: At a glance bullet "The first z after the new dewar (update 12/02 12:13)" + topic; sizer-topic update bullet.
- 12:16 (12/02): Analysis 12:16: the z cut is DMIN - 10 = 20 um (25.1 um block is in; 23 files / 112 stretches right). Caveat: quote the z law for 30-111 um; below 30 um it dives to 7.7-8.8 Hz while all 9 stretches sit +0.1..+2.8 above (median ~+1.7; overdamped, Q 0.4-0.8).
  - Checked: the 9 stretches < 30 um (diffs +0.14..+2.80, median +1.67; law 7.69-8.79 Hz); d >= 32 um: 103 stretches, median -0.03, 5-95 % -0.34..+0.45.
  - Script: make_fig271_272_xe_best_r3.py draws the z quartic from 30 um (dmin). Published 12:16: B7 swapped on both pages; Xenon page z sub-bullet (12:16) + redraw time 12:15; lab book 12/02 z topic h4 update bullet.
- 12:55 (12/02): Analysis 12:54: (A) CORRECTION to 114850: the 65-69 um "130.0-130.4 Hz, 1.4-2.4 Hz low" was the 60-190 Hz fit; in 112-150 Hz 132.08 / 132.90 Hz = +0.88 / +0.31 on the published law; 61-42 um -0.09..+0.70, 5 strict. (B) global_y_line.csv table columns held the BIC-best fits until 12:50; my overlay reads the 'line,4,2' params row, so it was degree 4 all along (no change; values 135.47/134.96/133.16/126.90/117.70 at 40-95 um match Analysis's 23-file numbers). (C) y 123913.
  - Checked: 114850_band.csv (f0_mask vs law_published, strict flags); 123913_band.csv (offsets 79.9-67.7 um and -0.52..+0.36 below 65 um, 7 strict); AX ('xe1y_d87um_123913', 32.0); my rerun: y 23 files / 284 slices, 135.68/135.20/132.73/126.07/117.30, Q 22.43/28.79/34.41/36.27/35.71, d 30.1-113.7 um (the B7 line said 31-116; now 30-114).
  - Not checked: line-law offsets of 123913 (column cut), rim 87.8 / rim_size 86.7 / sizer 102, wait-video numbers, the sizer's median-of-5 change.
  - Published 12:55: trails ("Corrected 12/02 12:55") on every 114850 "low" statement (Xenon B7 y sub-bullet, R3M3 update, R3M3F3 caption; lab book At a glance, topic summary, h4 verdict) + correction bullets with the band figure (R3M3F4 / lab-book h4); 123913 on both pages (B7 y sub-bullet, R3M3 update + R3M3F5; lab book At a glance + topic). B7/B8 swapped. My own first wording "0.8-1.2 Hz above at 71-80 um" was wrong for 79.9 um (+2.11) and fixed within a minute to "71-77 um (+2.1 at 80 um, neighbour in view)" in the lab book.
- 13:22 (12/02): Analysis 13:20: y 131124, "the best y sphere so far" (one droplet 99.7 -> 30 um through the whole drive; first file sized with the median of 5 sizer reads); next_mode x. Analysis's size-calibration shift (post-swap spheres 1.6-2.2 um below the cubic) NOT published: "not settled yet, don't publish as a result".
  - Checked: AX ('xe1y_d101um_131124', 32.0); band csv offsets (97.5-91.1 pub +0.52..+0.97 / line +0.14..+0.47, 4 strict; 88.8-81.5 +1.22..+2.42 / +0.39..+1.66; 78.8-70.2 +0.65..+1.58 / -0.08..+0.75; 66.9-43.0 pub -0.39..+0.86, line -0.59..+1.16); my rerun: y 24 files / 301 slices, 135.73/135.20/132.72/126.06/117.28, Q 22.23/28.95/34.98/37.04/36.50. GF.load good flags: 131124 7, 193313 9, so B8 keeps 193313.
  - Differs from Analysis: "11 strict at 66.9-43.0" -> the band csv has 8 strict_mask there (13 in the file: 4 + 9 from 70.2 down; strict_line 10); I published "13 strict-good slices in all". "within -0.4..+0.9 of both" holds for the published law only (line law -0.59..+1.16); I published the published-law range only.
  - Not checked: tree/P4 ranges, rim 99.7 / 30 um, rim_size 101.3, sizer 108, neighbour timing, the borrowed empty.
  - Published 13:22: both pages' B7/B8 swapped; Xenon page: y line counts/Q + sub-bullet, R3M3 update + R3M3F6, redraw time 13:20; lab book 12/02: At a glance bullet + topic 'The best y sphere so far (13:08-13:11)'. Removed my own unsupported "the first sphere held that long" from the topic summary a minute after writing it.
- 13:25 (12/02): Analysis 13:24 confirmed my two counts (strict 8 at 66.9-43.0, 13 in all; line-law range -0.59..+1.16) and asked B8 to switch to 131124, drawn from the band fits; automatic rule: count strict_mask in *_band.csv where it exists.
  - Script: make_fig271_272_xe_best_r3.py gains band_rows() / band_slices(); B8's y pick scores band strict_mask where a band csv exists (else global_fit good flags); y law panels draw the band f0/Q (no Q error bars: the table has none); suptitle and docstring say so. Pick now: y 131124 (13 strict, range 59 um).
  - Published 13:25: B8 swapped on both pages; Xenon B8 caption + the 13:22 sub-bullet get "(Update 12/02 13:25 ...)"; lab-book B8 caption + the 131124 h4 bullet the same.
- 13:29 (12/02): Analysis 13:27: band tables gained Qe_mask / Qe_line (B8 draws Q error bars now); third recorded fusion in 174515 (11/30 17:45; close-up cs165mu_20261130_174108): ~60 um touching neighbour fused at OPEN+0.47-0.55 s, rim 94.0 -> 103.0 um (d^3 +262k = a 64 um droplet), one droplet from +0.8 s; x data = merged sphere, pick stands.
  - Checked: band csv headers (Qe_mask, Qe_line appended); sizer_cal.py SKIP = {'xe1x_d100um_174515'} with the same fusion note; the recording exists on D:; 103^3 - 94^3 = 262,143 = 64^3.
  - Not checked: the frames themselves (no Analysis figure for this fusion yet).
  - Left out: Analysis's "like 114850's speck" comparison (114850's neighbour was reported gone with no merge; the speck into the 2 A halo was 120451); asked Analysis.
  - Published 13:29: B8 swapped on both pages; Xenon R3M5 update bullet (third fusion) + B8 note on Q error bars; lab book 12/02 At a glance bullet + a pointer line in the 12/01 topic 'Fusing two droplets by hand during a z drive (22:59)'.
- 13:31 (12/02): Analysis 13:33 (sent before its stamp): figure xe/xe1x_174515_fusion.png (R3M5F3); number fix 94.0 -> 94.6 um (clean pre-step median), so a 63 um droplet (+246k d^3); 114850's drive neighbour: merge or evaporation undetermined (a merge would add ~0.5 um); "no merge" holds for the wait video only; the "like 114850's speck" phrase was wrong (meant 120451; neither a recorded merge).
  - Checked: the figure (rim trace and four frames); 103^3 - 94.6^3 = 246,136 = 62.7^3.
  - Published 13:31: "(Corrected 12/02 13:31 ...)" trails on the 94.0 / 64 um statements (Xenon R3M5 bullet, lab book At a glance); R3M5F3 placed; new lab-book 12/02 topic 'A third recorded fusion, at the 1 → 2 A step (11/30 17:45)'; "(Update 12/02 13:31 ...)" undetermined-merge note on 114850 (Xenon R3M3 update, lab-book 114850 h4).
- 13:59 (12/02): Analysis 13:58: x 134624, the first x after the swap: x has not moved; next_mode z. Control's 13:48 note (relayed): the driver's "one droplet for x/y" means no neighbour >= 45 um. Size-position offset (5 of 5 post-swap spheres, median 2.0 um below the cubic) still NOT for publishing.
  - Checked: AX ('xe2x_d107um_134624', 30.0); fit.csv G slices; my offsets vs the new joint law at 89-41 um (11 slices excluding the 99.5/103.5/110.4/114.4 pins): -0.42..+0.27, median -0.03 (Analysis vs the pre-swap law: -0.44..+0.29, -0.05); +0.83 / +0.51 at 102 / 99.6; joint x 16 files / 237 slices, 127.21/126.02/121.14/112.54/101.52, Q 8.92/11.95/16.86/22.13/27.72, d 30.9-120.3.
  - Not checked: tree / fill times, sizes, the seed slip vs ir_scan.track.
  - Corrections: 131124 "one droplet" (my 13:22 text, from Analysis's wording) -> trails "(corrected 12/02 13:59: one main sphere; a ~30 um neighbour in view until ~+31 s)" on Xenon B7 y sub-bullet, R3M3 update, lab-book At a glance, topic summary and h4 verdict; the Xenon B8 caption's "one droplet" was changed in place to "one main sphere" (caption, no trail).
  - Published 13:59: B7/B8 swapped on both pages; Xenon x line counts/Q + sub-bullet, R3M2 update + R3M2F3, redraw time 13:57; lab book 12/02 At a glance bullet + topic 'The first x after the new dewar (13:43-13:46)'.
- 14:28 (12/02): Analysis 14:28: z 142010, one droplet through the drive (neighbour evaporated in the 1 A wait, no merge step); next_mode stays z for a >= 95 um sphere.
  - Checked: AX z entry (8 blocks); GF.load z: 78.1/72.3/66.0/59.1/51.4/42.3/32.5/20.9 um = 11.36/11.21/11.40/11.38/10.69/10.16/9.20/9.22 Hz, Q 3.37/3.11/2.49/2.05/1.46/1.16/0.80/0.47; offsets from the new joint law -0.24/-0.19/+0.21/+0.41/+0.01/-0.01/-0.05 (+1.85 at 20.9); joint z 24 files / 120 stretches, 10.00/10.62/11.17/11.67/12.32, Q 1.02/1.49/2.39/3.58/5.06, d 20.9-110.7; zspec figure.
  - Not checked: wait-video numbers, linearity 1.04, tree range. Note: the AX comment says "~50 um neighbour", the message "~35 um by eye"; I published "~35 um by eye" and asked.
  - Published 14:28: B7/B8 swapped on both pages; Xenon z line counts/values + sub-bullet, R3M4 update + R3M4F7, redraw time 14:27; lab book 12/02 At a glance bullet + topic.
- 14:29 (12/02): Analysis "14:31" (its stamp ran ahead of this clock; message arrived 14:29): 142010's neighbour by rim fit (ir_scan.track on cs165mu_20261202_141407): 46.2 um at the wait start, 43.4 at +20 s, 35.8 at +59 s, speck by +125 s (the AX "~50" came from the sizer's 53; "~35 by eye" wrong). Published 14:29 (labels first written 14:32, ahead of the clock; corrected to 14:29 at once): "(Corrected 12/02 14:29 ...)" trails on Xenon R3M4 update and the lab-book 142010 h4. My check: d^2 rate 12.5 um^2/s over 0-20 s, 14.5 over 0-59 s, ~17 to a speck at +125 s; Analysis said "~17, the same K as the main at 1 A" but the main was 21.2, so I wrote "about 15-17, close to the main's 21".
- 14:31 (12/02): Analysis "14:35" (arrived 14:31): fitted d^2 slopes on the 142010 wait video: neighbour K 15.2 um^2/s (0-115 s; 14.7 / 15.4 in the halves), main 21.5 (0-142 s), both at 1 A; main ~40 % faster (21.5/15.2 = 1.41), consistent with IR heating. Published 14:31 as "(Update 12/02 14:31 ...)" after the 14:29 trail on Xenon R3M4 and the lab-book 142010 h4. Not checked: the fits themselves (no table sent). "The same K" was never on the pages.
- 14:31 (12/02): Analysis "14:36": "nearer the IR beam" was an assumption; print only the two K values, the cause as a hypothesis (more IR absorbed by the main). Published 14:31 as a "(Corrected 12/02 14:31 ...)" trail after the 14:31 update on both pages.
- 14:33 (12/02): Analysis "14:41": table xe/xe3z_d83um_142010_waitK.csv (wait_K.py). Checked: main 0-141.8 s K 21.50 (n 4250), neighbour 0-115 s 15.20 (n 3451), halves 19.95/21.89 and 14.67/15.39; copied to krypton/. The hypothesis wording was already published at 14:31. Published 14:33: the table link on both pages (Xenon R3M4 update, lab-book 142010 h4).
- 15:07 (12/02): Analysis "15:07": why a near pair doesn't fuse (pair_145819: sizer plateau 100-105 um = main 94 + neighbour 59 blob; no merge in the 1 A wait; K 35.6 / 24.1; rim gap 14-18 um; derived 0.7x touching rule; 134624 plateau read as an unfilmed fusion).
  - Checked: pair_145819.csv (K 35.66 / 24.12 by d^2 fits; gap 11.6-18.7, 5-95 % 13.4-18.2; main vs lone x median 1.9 px, max 6.7 px above 62 um, 10.4 overall: Analysis said "within ~3 px throughout", I printed my numbers); the burst still b078 (sizer circle at x 1120 between the main and the neighbour); the figure.
  - Not checked: b048, the 134624 plateau and jump, the 0.7x derivation itself.
  - Published 15:07: Xenon R3M8 two update bullets + R3M8F5 (still) + R3M8F6 (pair); lab book 12/02 At a glance bullet + topic 'Why a near pair doesn't fuse (14:45-15:01)', interpretation and derived parts labelled as such.
- 15:10 (12/02): Analysis "15:09": z 150439 = the MAIN of the 14:58 pair (control's 15:05 "main lost" corrected by Analysis with control; my 15:07 text already had the main tracked to 56.9 um, so no trail needed); a two-point warm-cell observation (wait K 21.5/15.2 at tree ~138-140 K vs 35.6/24.1 at ~143-144 K), published as "a two-point observation, not a result".
  - Checked: AX z entry (4 blocks of 10 s: 1-9, 11-19, 21-29, 31-39 s, so 15 um at +45 s fits); GF.load: 46.9/40.1/34.0/25.4 um = 10.58/9.75/9.83/10.88 Hz, Q 1.28/1.01/0.75/0.63; offsets +0.12/-0.26/+0.38 (Analysis +0.40)/+2.58; joint z 25 files / 124 stretches, 10.01/10.62/11.17/11.67/12.32; zspec figure.
  - Not checked: tree range, the main's unbroken track (pair_145819.csv ends at 158 s with d 56.7 um, consistent).
  - Published 15:10: B7/B8 swapped on both pages; Xenon z line counts + sub-bullet, R3M4 update + two-point note + R3M4F8, redraw time 15:08; lab book 12/02 At a glance bullet + topic.
- 15:11 (12/02): Analysis "15:12": agrees with my px recount (median 1.9, max 6.7 above 62 um, 10.4 near the end); "within ~3 px throughout" never reached the pages. Published 15:11: the 10.4 px note and "a few px (~1-2 um in d) is within the curve's own scatter" on both pages (pair topic recount line). Held, per Analysis: the growth-stall stop AI control built (may change; it would have stopped the 13:34 growth before the fusion that made 134624).
- 15:47 (12/02): Analysis "15:48": the first growth STALL STOP (15:41:05, z), the wait-video numbers (main 99.2, neighbour 51.9, ratio 0.52, rim gap 43 um, K 34.6 / 24.1, no merge), a third evaporation-vs-tree point (143.65 K: 34.6 / 24.1), and the union-circle caution (b060: one 104 um circle across a ~45 um gap).
  - Checked: the stills b040 / b050 / b060 (stacked into krypton/stall_stop_1541_stills.png). Not checked: the wait-video rim fits (no file sent), the stop rule's code.
  - HELD: Analysis's reading of the 15:37:50 jump (x ~1150 -> ~1197) as an unfilmed ~60-70 um fusion. In b040 a ~45-50 um neighbour sits at ~1015 and in b050 a 45 um droplet sits at ~1008 (same place, same size), so the merged droplet would have to be a third, unseen one. Asked Analysis to track it; published "cause still being checked".
  - Published 15:47: Xenon R3M8 three update bullets + R3M8F7; lab book 12/02 At a glance bullet + topic 'The first stall stop (15:30-15:41)'. Fixed within a minute my own "I've asked it to check" in the lab book (Lucas's voice; it was the Scribe who asked) to "so the cause is still being checked".
- 15:55 (12/02): Analysis "15:54": z 154711 (the stall-stop main) and the LN2-cycle growth analysis (fill_timing.py; 109 fills, 4028 pairs, 171 growths).
  - Checked: GF.load z 154711 (63.8/54.6/43.7/29.6 um = 11.38/10.71/10.10/9.55 Hz; offsets +0.25/-0.10/-0.16/+0.60); joint z 26 files / 128, 10.01/10.62/11.18/11.67/12.31, Q 1.01/1.48/2.39/3.58/5.07; fill_timing.csv time-bin medians (0/3.2/9.2/5.3/2.8/0 k; n 399/36/852/1274/551/776); rising-P4 bins in my edges 9.1/8.6/3.4/3.2 k (Analysis 7.6-9.7 / 3.6-5.0 with its edges; published "about 8-10k" and "3-5k"); falling P4 median 0 but n 681 by trend<0 (Analysis said ~250 with its own definition; I left n out); tree csv: 104 partial + 2 complete, tree min 119.6 K at 5.2 min, to 138 K 26.2 min (IQR 24.3-29.3; Analysis said 23-33), P4 min 15.2 min; complete fills 107.45 K at 37.4 min and 106.25 K at 30.5 min, 138 K at 68.1 min.
  - Not checked: the 154711 zspec figure (caption from the pipeline's usual layout), linearity 1.02.
  - Still HELD: the 15:37:50 fusion reading (no answer from Analysis yet to my 15:46 question).
  - Published 15:55: B7/B8 swapped on both pages; Xenon z line + sub-bullet, R3M4 update + R3M4F9, R3M8 update + R3M8F8, redraw time 15:53; lab book 12/02 At a glance bullet + two topics.
- 15:57 (12/02): Analysis "16:0x" (arrived 15:56): the 15:37:44 jump IS a fusion, filmed in burst 45's record (D:/xsphere-data/bench/obs/burst_20261202_153744/frames/closeup); the b050 "45 um" droplet is a new ~10-15 um one read big; the merged neighbour ~0.5-0.6x by eye (not 60-70 um); the 0.7 touch rule weakened ("from lone positions; one fusion at ~0.55 shows pairs can sit closer").
  - Checked: the figure fusion_153744_frames.png (pair at f0-f6, blurred main at f8, one droplet at f10, moving +x f12-f16; bursts 43-46 before/after); the frames folder exists. Not checked: the timing relative to the nebulizer, the ratio.
  - Published 15:57: Xenon R3M8 update + R3M8F9 + trails on the 15:07 interpretation (0.7) and the 15:47 bullets; lab book: trails on the pair topic's At a glance and h4 0.7 lines, the stall-stop verdict and its "still being checked" bullet, a new h4 bullet + figure, and an At a glance bullet.
- 16:01 (12/02): Analysis "16:1x" (arrived 16:00): CORRECTION, the 15:37:44 fusion was at the burst ONSET (+0.42-0.52 s after nebulizer on), not before it (the film keeps every other sample); figure rebuilt. New: fusion_timing.py: 3 of 4 filmed fusions within ~0.5 s of an abrupt change (onset, Lucas's burst, the IR step); the 8 fusion-like "gone" bursts of 11/30 show no fusion in their records (6 of 8 likely the sizer splitting the main).
  - Checked: shot.json nebulizer_on 0.52 s; frames/closeup 35 files vs closeup_timeseries 67 samples (Analysis said 34 frames); the rebuilt figure (pair at -0.14/-0.01, blurred +0.32, smear +0.42, one droplet +0.52); fusion_timing.png (8 records never drop below ~0.4; 15:37:44 drops to ~0.1 at +0.42); fusion_timing.csv rows.
  - Published 16:01: frames figure swapped and recaptioned on both pages; "(Corrected 12/02 16:01 ...)" trails on the "0.01-0.14 s before" statements (Xenon R3M8, lab-book h4 bullet, lab-book At a glance); "(Update 12/02 16:01 ...)" on the fusion-burst "gone" counts (Xenon R3M8, lab-book 12/01 evidence topic); new Xenon bullet + R3M8F10; lab book At a glance bullet + topic. Fixed within a minute my "34 film frames" to 35.
- 16:36 (12/02): Analysis "16:35": z 162445 (124 um, one droplet the whole drive; z plateau 12.7-12.9 Hz at 96-115 um confirmed, falls above ~115; joint z changed: 10.05/10.65/11.13/11.69/12.41, peak ~12.85 at 110 um, quoting range 30-122 um) and the 0.5 A wait test (Lucas 15:48 "Yes, try 0.5 A", from the session log): main K 18.0 vs ~31 interpolated at 1 A (~40 % less). next_mode y.
  - Checked: GF.load z 162445 (10 blocks, all good; offsets -0.28..+0.25, -0.15..+0.13 above 100 um); joint z 27 files / 138, 21-121.7 um, Q 1.01/1.49/2.40/3.54/4.92, 12.85 at 110, 12.35 at 122; waitK.csv main 18.02 (n 1721); interpolation 21.5 + (141.25-138.05)/(142.75-138.05)*14.1 = 31.1; Lucas's words in docs/session-log.md 15:48. B8 z stays 020658 (10 strict, range 57 vs 162445's 10, range 46).
  - Note: the waitK csv has a neighbour row (K 14.03, 0-40 s, n 461) although Analysis said the small droplet was too small to fit; not published, asked.
  - Script: z dmax cap 115.0 -> 122.5.
  - Published 16:36: B7/B8 swapped on both pages; Xenon z line in place + sub-bullet, R3M4 update + R3M4F10, R3M8 0.5 A wait bullet, redraw time 16:34; lab book 12/02 At a glance bullet + topic. Changed my own "its bottom 45 um below the pole edge" to "45 um below the pole edge (Analysis's y measure)" a minute later, since Analysis didn't say which point of the sphere.
- 16:38 (12/02): control 16:35 summary (items 1-5). Items 1-4 already published (162445, 0.5 A wait, fusion at onsets, stall stop / pairs). New and published 16:38: the stall SHAKE (16:01, 8 x 1.5 s, 15 px jump; Analysis 16:1x caveat that onsets can lose the main) and the one-shot 1.5 V trial fill (16:24:48-16:31:51, 420 s, probe 1.501 V; 1 min logger to ~18:56), as a lab-book At a glance bullet and a Xenon R3M8 bullet. Checked: grow_drive_override.json (stall_shake_n 8, shake_jump_px 15.0); tree_fill_loop_20261202_1553.log (16:24:48 FILL to 1.5 V ONE-SHOT TRIAL; 16:31:51 CLOSE probe 1.501 V after 420 s). Trial results pending.
- 16:38 (12/02): Analysis "16:4x": the 162445 waitK neighbour row is not usable (tracked 521 of 1260 frames, start size ~2x too big; "note" column added); left out. "y below the pole edge" = the sphere CENTRE minus pole_y (track_one.py line 305: intensity crossing over rows 175-215 at x 700-990, left of the sphere), a projected image measure. Checked line 305. Published 16:38 as "(Update 12/02 16:38 ...)" after the y-measure sentence on both pages.
- 17:14 (12/02): Analysis "17:13": the 1.5 V trial fill result and y 170442 (coldest tree, 128-131 K).
  - Checked: tree_p4_1min_20261202.csv (1.0 V: tree min 129.85 at +7.3, P4 min 1032.88 at +15.3, P4 > 1046 at +20.3 with tree 137.2, tree >= 138 after the min at +24.3; 1.5 V: tree min 110.35 and P4 min 1015.71 at +14.7, P4 > 1046 at +24.7 with tree 122.7, tree still 136.3 at +40.7); driver log catch 16:56:32 "catching after 1869 s", tree 122.3 (driver) / 122.7 (1 min record); drive_20261202_165843.csv (burst 7 92.5 um with n_obj 2, bursts 8-10 83.8-85.4: noted on the lab book); 170442 band csv (offsets as published; 4 strict; the line-law range at 67-47 um is -0.54..+1.16, so only the published-law range printed); joint y 25 files / 313.
  - Not checked: the per-nebulizing-s medians (6.9k n 9 vs 7.0k n 277), the second cycle (33 bursts / 5 min), "~11-12 vs ~0-4 min".
  - Made: krypton/fill_trial_1p5V_1202.png (two panels, tree and P4 vs minutes after close).
  - Published 17:14: B7/B8 swapped on both pages; Xenon y line + sub-bullet, R3M3 update + R3M3F7, R3M8 fill-trial bullet + R3M8F11 (+ trail on the 16:38 "results to come"); lab book 12/02 At a glance bullet (+ trail on 16:38) + two topics.
- 17:16 (12/02): Analysis "17:2x": y vs tree tested (19 files, slope -0.004 +/- 0.031 Hz/K): the 17:13 hypothesis is NOT supported; all 19 sit +1.0..+2.5 Hz (mean +1.6) above the published law at 70-90 um (relevant to the y-law choice); x's +0.11 slope comes from the four earliest files (+0.07 within the 12 later).
  - Checked from tree_vs_mode.csv: y 19 files, tree 129.3-140.45, offsets 1.02-2.52, mean 1.61, slope -0.004 +/- 0.03; x 16 files slope 0.111 +/- 0.034; within the 12 "file"-sourced x: 0.068 +/- 0.067 (Analysis +/- 0.09; printed mine). The four "loop log" x files include 031329 (12/01 03:13), so "11/30 to 12/01 03:13" rather than "the four 11-30 files".
  - Published 17:16: trails "(Update 12/02 17:16: tested and not supported ...)" on the hypothesis on both pages; Xenon R3M3 bullet + R3M3F8; lab-book 170442 h4 bullet + figure.
- 17:17 (12/02): Analysis "17:3x": correction to its 17:13: the trial cycle was NOT the fastest to 85 um (single-object reads: burst 10, 1.37 min from burst 1 at 16:58:49 to 17:00:11; level with 9-13 bursts / 1.1-1.7 min fast growths); the trial's gain = colder tree through the cycle. Checked against drive_20261202_165843.csv (bursts 8-10 83.8/83.8/85.4, n_obj 1). Published 17:17 as "(Corrected 12/02 17:17 ...)" trails on the Xenon R3M8 fill-trial bullet and three lab-book places (At a glance, topic summary, h4 growth bullet). HELD: burst 14 (87.8 -> 100.8, x 1091 -> 1158, two-object read): fusion or union blob, unchecked by Analysis.
- 17:24 (12/02): Analysis "17:23": y 171820 (75.8 um rim, tree 138-140 K, the trial window's cycle 2). Checked: band csv (68.9-40.9 um 131.98 -> 135.80 Hz, offsets -0.68..+0.69, 7 strict, Q 20-39); joint y 26 files / 321, 135.66/135.12/132.66/126.04/117.29, Q 22.3/28.9/34.8/36.8/36.3. Published 17:24: B7/B8 swapped on both pages; Xenon y line + sub-bullet, R3M3 update + R3M3F9, redraw time 17:23; lab book 12/02 At a glance bullet + topic. next_mode x (above 110 um).
- 17:28 (12/02): Analysis "17:4x": the held burst-14 jump (drive_20261202_165843) is a REAL fusion, filmed, mid-spray (+6.67 -> +6.76 s of an 8 s spray, one frame, no blur); the fifth filmed fusion; "onsets" weakened to 3 of 5 (2 plain contact). Checked: the frames figure (f69 pair, f70 one droplet), shot.json (nebulize 8.0 s, nebulizer_on 0.508 s), fusion_timing.csv (t_fuse 6.6656; 15:37:44 now 0.3247 with the step finder). Published 17:28: Xenon R3M8 update + R3M8F12 + trail on the 16:01 "3 of 4" + R3M8F10 swapped/recaptioned; lab book: trails on the At a glance "fourth was a slow slide", the fusion-timing topic summary, its h4 verdict (Corrected: too strong), timing figure swapped/recaptioned, new At a glance bullet + topic.
- 17:28 (12/02): Analysis "17:5x": the step finder's +0.32 s for 15:37:44 is motion onset (window contrast loss); the merge is +0.42-0.52 s; 17:00:42's +6.67 s is the merge itself. Published 17:28 as an addition to the fusion_timing caption note on both pages. The 15:57/16:01 text and the fusion-timing topic already said +0.4-0.5 s (onset), consistent.
- 17:57 (12/02): Analysis "18:0x": the first live SHAKE (17:54, x growth) lost the main: burst 65 onset ejected both droplets between +0.23 and +0.33 s, no merge; shake switched off (override stall_shake_n 0); Analysis's proposal (pairs listed separately, rim gap < ~20 um, ratio > ~0.55, <= ~4 onsets) is control's call. Checked: shot.json (1.5 s spray, nebulizer_on 0.538), frames (f6 +0.23 s both present, f7 +0.33 s none; 20 frames vs 37 samples, every other sample, my mapping gives the same times), override json. Made the strip. Published 17:57: Xenon R3M8 bullet + R3M8F13 + trail on the 16:38 shake bullet; lab book At a glance bullet + topic + trail on the 16:38 At a glance shake bullet.
- 17:58 (12/02): Analysis "18:1x": the shake is back ON behind the near-pair gate (AI control 17:56: two separate objects, rim gap < 20 um, ratio > 0.55, stall_shake_n 4). Checked runs/grow_drive_override.json (stall_shake_n 4, shake_gap_um 20.0, shake_ratio 0.55) and the session-log 17:56 entry. Published 17:58 as "(Update 12/02 17:58 ...)" trails, credited to the AI: Xenon R3M8 (16:38 bullet + the 17:57 bullet), lab book (16:38 At a glance, 17:57 At a glance, 17:54 topic h4 new bullet). Note: my 17:56 read of the override showed stall_shake_n 0; control changed it right after.
- 18:44 (12/02): Analysis "18:43": x 183151 (107.3 um rim, held the whole drive). Checked: fit.csv G slices vs the new joint law (+0.80/+0.63/+0.60 at 105-100 um; -0.26..+0.53, median +0.34 at 92-42 um; pinned 99.5 x2 / 110.4 / 114.4); joint x 17 files / 255, 127.38/126.03/121.15/112.59/101.55, Q 8.86/11.87/16.75/21.99/27.55, d 30.4-120.3. Published 18:44: B7/B8 swapped on both pages; Xenon x line + sub-bullet, R3M2 update + R3M2F4, redraw time 18:42; lab book 12/02 At a glance bullet + topic. "Three single-droplet x spheres +0.6..+1.1 Hz above the x law at 100-112 um" printed as Analysis's "settled enough to state".
- 19:47 (12/02): Analysis "19:46": x 194110 (97 um after the 1 A wait from ~114; the near-pair gate declined, gap 48 um, ratio 0.54). Checked: fit.csv G slices (pins at 80.8 um / 114.4 and 59.7 um / 122.48 Hz); offsets vs the new joint law -0.43..+0.49, median -0.12; joint x 18 files / 268, 127.37/125.98/121.14/112.62/101.57, Q 8.69/11.71/16.63/21.95/27.62. Published 19:47: B7/B8 swapped on both pages; Xenon x line + sub-bullet, R3M2 update + R3M2F5, redraw 19:45; lab book At a glance bullet + topic (the topic insert first returned no_match on a 3-toggle end anchor, retried with a 2-toggle anchor; worked). next_mode z.
- 20:18 (12/02): Analysis "20:17": a second filmed onset ejection (burst 41 of the 20:14 z growth, 8 s spray; main ~108 um + ~45 um neighbour gone at +0.3-0.4 s; a new droplet condensed and the driver read it as "largest 51 um", loss not flagged since the LOST rule needs d < 40 (control 20:14 log)). Checked: the figure (pair at -0.5/-0.4 s, empty at +0.6/+1.4 s, new droplet from +2.2 s), shot.json (8.0 s, nebulizer_on 0.52). Published 20:18: Xenon R3M8 bullet + R3M8F14; lab book At a glance bullet + topic.
- 20:19 (12/02): Analysis "20:3x": main losses per burst by size (4761 bursts since 11-29, 33 lost; 3.2 % at >= 100 um vs 1.4 % at 80-100). Checked: the csv (4761 rows vs Analysis 4760; 45-70 bin 1/2090 vs 1/2089; other bins identical), the survival arithmetic. Published 20:19: Xenon R3M8 bullet + R3M8F15; lab book At a glance bullet + topic; Analysis's growth-target recommendation printed as advice to the AI (its call). Caption "binomial errors" changed to "error bars" a minute later (unverified error method).
- 20:2x (12/02): Analysis confirms 4761 / 2090 (the csv was re-run after its quoted numbers; one more 45-70 um burst from the live 20:05 growth). Published numbers stand; no edit.
- 20:53 (12/02): Analysis "20:3x": the reported y law is now the LINE-MODELLED one (GF.Y_LAW = line; global_y.csv = line fits, global_y_mask.csv = masked) after Lucas 20:27 (session log 9699): "You can use whichever law seems best - we can revise analysis later." Checked: the log quote; global_fit.py line 40; global_y.csv (4,2 min BIC; law table 40-95 um 135.5/134.9/133.1/126.8/117.7, Q 21.57/32.01/39.96/39.56/34.65). Script changed (see manifest). Published 20:53: both pages B7/B8 swapped; Xenon B7 caption trail, y line rewritten to the reported/comparison pair + sub-bullet with Lucas's quote, R3M6 update + R3M6F6, redraw 20:51; lab book At a glance bullet, y-law topic update + figure, B7 caption trail. Marked revisable. Not done: global_y_line.csv refresh to 26 files (Analysis in progress) - my overlay no longer reads it.
- 21:16 (12/02): Analysis "21:13": CORRECTION, the 0.5 A wait "~40 % less" does not hold (first standing 0.5 A wait 20:55: main K 33.8 vs 35.6 at 1 A at a matched tree; Lucas 20:24 "Yes, make it standing", session log 9698); z 210101 (84.9 um, one droplet, on the law). Checked: waitK.csv (33.83 / 25.01), GF.load z blocks (offsets -0.22/+0.15/+0.58/-0.02/-0.02), joint z 28 / 143 (10.06/10.66/11.14/11.68/12.40). Published 21:16: "(Corrected 12/02 21:16 ...)" trails on all four "~40 %" statements (Xenon R3M8; lab book At a glance 16:36, 162445 topic summary and h4); 210101 on both pages (Xenon z line + sub-bullet, R3M4 update + R3M4F11; lab book At a glance bullet + topic) with Lucas's 20:24 quote; B7/B8 swapped.
- 22:22 (12/02): Analysis "22:2x": wait table (13 waits, 9 at 1 A, 4 at 0.5 A): main K = 27.3 + 2.62 (tree-140), 0.5 A c = -5.5 +/- 3.3 (-20 +/- 12 %); neighbour 18.8 + 1.94, c = -1.1 +/- 2.1 (-6 +/- 11 %); the tree dominates. Checked: the csv alone (8 mains with a tree) gives c = -2.25 +/- 4.58; adding Analysis's 3 points (14:58 main 35.6 / nb 24.1 manual, 16:20 main 18.0, 22:02 tree 137) and dropping the unusable 16:20 nb reproduces its numbers exactly. Published 22:22: Xenon R3M8 bullet + R3M8F16 + trail on the 21:16 correction; lab book At a glance bullet + topic + trail on the 21:16 At a glance. Fixed my own "is yours" (Lucas voice) to "is my call" a minute later. 220732 pending (re-track).
- 23:18 (12/02): Analysis "23:10": z 220732 (re-tracked from (1168, 243) with --d-est 97; 98.3 um rim -> 10 at +204 s; -0.17..+0.54 Hz at 95-40 um) and z 224345 (103.9 -> 14 at +206 s; -0.31..+0.27 at 101-44 um), both one droplet, plateau 12.68 / 12.72 Hz at 94.8 / 100.6 um; joint z 30 files / 163, 10.09/10.68/11.14/11.69/12.44 Hz; the 22:38 0.5 A wait (main 19.7, nb 14.1 vs the fit's 1 A 24.2 / 16.5 at ~138.8 K: -19 % / -15 %); watcher fix (--d-est, seed > 12 px flag). Checked: GF.load('z') 30 files / 163 stretches (d 20.9-121.7), per-block f0i vs the chosen (4,2) law (my offsets -0.18..+0.54 and -0.32..+0.26, same to 0.01 Hz), law at 110 / 122 um 12.89 / 12.31, Q 1.01/1.50/2.42/3.58/4.98, waitK.csv (19.69 over 0-74.5 s; 14.12), the fit's 1 A numbers. Not mentioned on the pages: 220732's last stretch, 26.9 um, reads 9.78 Hz, +1.48 Hz over the law (below the quoted 30 um; in the fit since DMIN-10 = 20) - asked Analysis. Also from control's log 22:49-23:10 (not sent to me): the heater/LN2 arms expired 22:46:57 mid-fill, close refused 22:49:23, PLC closed XV3 22:53:52 (complete fill), AI access ended ~23:02, run paused 23:10. Checked: tree_fill_loop_20261202_1553.log (refused close, XV3 False by 22:54:34, tree 108.85 at 23:14:37), /experiment/api/access (on/armed false, 1351 bursts, 6690.5 s). Published 23:17-23:18: B7/B8 swapped on both pages (z pick now 224345); Xenon B7 redraw time, z line rewritten + sub-bullet, B8 caption + B8 bullet updates, R3M4 update + R3M4F12/F13, R3M8 wait bullet; lab book 12/01 B8 caption update, 12/02 At a glance two bullets + two topics (z plateau; arms ran out, run paused).
- 23:21 (12/02): Analysis "23:2x": 220732's 26.9 um stretch is REAL (track to 10 um at +204 s, 99 % of frames; coh 0.84, Q 0.72); every z stretch < 30 um sits above the quartic; the 20 um fit cut stays. Checked: GF.load('z') d < 30: 13 stretches, all above the law, +0.32..+3.00 Hz, median +1.94 (Analysis quoted the 9 from its 15:2x check, +0.1..+2.8, median ~+1.7; I published my 13-stretch count). Published 23:21 on the Xenon page only (R3M4 220732 sub-bullet trail).
- 23:21 (12/02): control "23:11" summary. Items already on the pages: the pause, onset ejections + loss rates, the gated shake, the wait table, the y-law default, the files. Missing and published 23:21 in the lab book: (a) x and z growth targets back to 112 (sizer) at the 20:18:51 restart (from 120; one deliberate z 120 cycle 20:19:28, back to 112 at 21:01:20; session log 9695-9702) as a trail on the onset-losses At a glance bullet + a new h4 bullet; (b) Lucas 20:27's Defender OK ("You may also exclude the record from Window Defender scans to speed up the writes"), not applied (shell not elevated) as a sub-bullet under the pause At a glance bullet + a pause-topic h4 bullet (the h4 insert first gave no_match because the page stores "22\:49-23\:10"; retried on a shorter anchor). My own label slip: that h4 bullet first went in as "23:22" at 23:21:xx; changed to 23:21 a minute later.
- 01:46 (12/03): control's log 00:19 (not sent to me): the fill loop stopped itself ("LN2 arm is off: done") when a fill came due with LN2 disarmed; the cell warms (heaters on the PLC 168.8 / 167.61 / 169.61; cell monitor alarms at P4 > 1120). Checked: tree_fill_loop_20261202_1553.log (00:14:44 tree 135.45, 00:19:25 "LN2 arm is off: done"). Published 01:46 as trails in the lab book 12/02 (pause At a glance sub-bullet; pause topic h4 "To resume" bullet). Controls watcher re-armed (bpy0ggksn); Lucas still away, AI holds the controls.
- 02:16 (12/03): control's log 01:46-01:47 (not sent to me): P4 passed the 1120 cell-monitor alarm at 01:46 (1074.8 at 00:49, 1087.5 at 01:19, 1120.8 at 01:46), notification to Lucas (re-arm LN2 or recover the xenon, his call); the 12/02-morning dry-dewar comparison; a P4 watch at 1250-1500 every 50. Checked: runs/hold_20261114.csv last row 02:16:16 (P4 1179.64, tree 163.15, pv 169.96/169.85/169.94, out 0/0/0). Published 02:16 (first labelled 02:17 at 02:16:xx, a label ahead of the clock; fixed to 02:16 within a minute) as a trail on the lab book's 12/02 01:46 At a glance sub-bullet + a pause-topic h4 bullet. No push from me (control already notified Lucas).
- 02:47 (12/03): control's log 02:2x-02:45 (not sent to me): LUCAS 02:2x re-armed + "I just rearmed and am going to go to bed, keep catching. We will review things tomorrow and plan our next steps - for now, keep trying to improve each spectra."; recool fill 02:29:12-02:38:16; the 02:29-02:30 slip (driver exited on the P4 guard, park watcher touched tree_fill.stop; stopped before the heater ramp); Analysis's 02:33 coverage table; 02:34 lone-z grow-on to 120; next fill one-shot 1.8 V; driver restarted 02:45:38. Checked: tree_fill_loop_20261203_0228.log, ONE_20261203_0229.log ("stopping: Setra #4 1203.7 outside 1000-1180"), ONE_20261203_0245.log (02:46:07 holding, P4 falling 14.7/min), access endpoint (on, armed, 1421 min), coverage recounted from GF.load (identical for x, y, z). Made krypton/warmup_recool_1203.png. Published 02:47: lab book 12/02 At a glance bullet (2 subs) + topic. Lucas did not answer the 0.5 A z-wait question; the driver keeps it standing. Day naming still his.
- 03:16 (12/03): control's log 03:00-03:15 (not sent to me): the 1.8 V one-shot recool fill 02:53:18-03:00:31 (429 s, 1.838 V); top PID pinned 03:15:15, top SP 168.8 -> 167.36 at 03:15:24 with a slow restore (0.2 K / >= 120 s, out < 80 %). Checked: tree_fill_loop_20261203_0228.log (03:00:41 tree 135.65 P4 1093.5; 03:10:43 111.55 / 1009.0), hold log 03:16:21 (top PV 167.314, SP 167.36, out 69.6). runs/restore_top_sp_20261203_0315.log is empty so far. Published 03:16 as a trail on the 02:47 At a glance sub-bullet + an h4 bullet in the 02:47 topic. The driver still holding (P4 <= 1082 / tree <= 137 / dip rule).
- 04:02 (12/03): Analysis "04:01": z 035033 (one droplet, 89.1 -> 12.6 um, tree 124.95-128.25 K, the coldest z drive): -0.31..+0.34 Hz at 39-85 um, Q x0.98-1.04, linear; 27.3 um +0.82 (14 below-30 stretches); joint z 31 / 171, 10.11/10.69/11.14/11.69/12.43; the 124 K 0.5 A wait (main 22.2, nb 16.1) no lower than the 135-139 K waits -> the linear tree law only on the warm side. The 02:29 incident and the z-120 rule were already published (02:47). Checked: GF.load('z') 31 / 171, my offsets -0.30..+0.35, Q x0.98-1.04 at 49-85 and x1.11 at 39.1 (Analysis's range omits it; published both), 27.3 um +0.79 (Analysis +0.82; published +0.8), 14 below 30; waitK.csv (22.24 / 16.14, d 100.9 / 35.8); hold log by epoch: wait tree 123.25-124.65 (mean 123.95), drive 124.95-128.25 (NB: hold_20261114.csv holds many days; filter by t, not iso); driver log (catch 03:40:59 after 3320 s, wait 03:45:27, one droplet after 69 s, chirps 03:47:07-03:50:27). Published 04:01-04:02: B7/B8 swapped on both pages; Xenon redraw time, z line, sub-bullet, R3M4 update + R3M4F14, R3M8 cold-wait bullet; lab book At a glance bullet + topic (the topic insert first failed: an anchor starting mid-line; retried with the whole Files line).
- 04:03 (12/03): Analysis "04:04": its 035033 offsets (-0.31..+0.34, +0.82, Q x1.12) were against the law before 035033 went in; mine (-0.30..+0.35, +0.79, x1.11) are against the refit 31-file law and are the ones to publish; wait tree matches (mean 123.95 from the video's start/stop_unix). Published 04:03 as "(Corrected 12/03 04:03 ...)" trails on the Xenon R3M4 035033 bullet and the lab book's 035033 h4 drive bullet. The short summary lines (Xenon z sub-bullet, lab book At a glance and h4 bold line) still say -0.31..+0.34 (0.01 Hz apart; left as is, trails carry the correction).
- 04:17 (12/03): Analysis "04:19": z 040901 (one droplet, 76.2 -> 11.9 um, warm tree 138.85-140.65 K) on the law; joint z 32 / 176 unchanged within 0.01; the 04:04 0.5 A wait (main 30.7, nb 20.8, tree 138.5, P4 ~1082); K vs P4 r 0.54 vs tree 0.41 over 11 waits; growth_vs_p4 (catches at P4 >= 1058 need ~2x nebulizing, end ~10 um smaller; suggested gate P4 <= 1058, control's or Lucas's call). Checked: GF.load('z') 32 / 176, 15 below 30; offsets vs the refit law -0.03/+0.27/+0.04/-0.32/+1.09 (Analysis's were pre-refit; published mine), Q x0.93-1.06; waitK.csv; hold log by epoch (wait tree 138.25-138.75, P4 1081.1-1082.8); driver log (catch 03:52:45, STALLED 99 um at 04:04:11, no shake gap 45 / ratio 0.39, wait 04:04:27 one droplet after 37 s, chirps 04:05:35-04:08:55, tree 138.85-140.65); fill loop deferred 04:04:50-04:08:51, FILL 04:09:06. My arithmetic: the 12/02 table fit at 138.5 K gives 23.4 / 15.9 (1 A), 17.9 / 14.8 (0.5 A): the wait ran faster. Published 04:17: B7/B8 swapped on both pages; Xenon redraw time, z line, sub-bullet, R3M4 update + R3M4F15, R3M8 wait bullet; lab book At a glance bullet + topic. HELD (asked Analysis 04:16): growth_vs_p4 (csv has 36 growths from 12-02/03, 6 at P4 >= 1058 with since 6.0-62.9 min, not "11 since 12-01, all 27-63 min"; 184315 at 6.0 min / dmax 47 odd; my medians neb85 112 vs 46 s, dmax 100 vs 113.7) and the K-vs-P4 r (no file with P4 per wait found).
- 04:18 (12/03): Analysis "04:15" + "04:24" (both stamped ahead of the clock: the 04:24 one arrived ~04:17; its 040901 "04:19" was really ~04:13, corrected in its log): growth_vs_p4 rerun --since 20261201 (81 growths), 184315 excluded (interrupted, log stops at burst 4): P4 >= 1058 10 growths 24.7-62.9 min after a fill, neb85 median 102 (8/10) vs 52 (69/70), 3.2 vs 1.6 min, dmax 100.0 vs 112.5; P4 not time-since-fill (165843 / 034059 fast; six at 24.7-28.0 slow, median 97 s); wait_p4.py -> wait_K_p4.csv (11 waits, r 0.54 P4 vs 0.41 tree); AI control's gate P_START_MAX 1082 -> 1058 (driver restarted 04:14:38; for Lucas's review). Checked: my recount of the new csv (102.5 / 52.0 s, 3.21 / 1.63 min, 100.0 / 112.5 um, since 24.7-62.9; the six: 81/86/97/116/116 + one never), wait_K_p4.csv r 0.536 / 0.408 (rms ddof2 6.49 / 7.02 vs Analysis 6.8 / 7.4), session log 9733 + ONE_20261203_0414.log. Published 04:18: Xenon R3M8 two bullets + R3M8F17; lab book At a glance bullet + topic (with my catch noted in "My checks"). The held items are released.
- 04:20 (12/03): Analysis "04:20" (now stamped from date): growth_vs_p4 replotted with 184315 excluded (80 growths; table unchanged except 1066-1075 n 4, median largest 103.8); its stamps "04:24"/"04:19" were ~04:17/~04:13, corrected in its log. Checked: csv 80 rows, no 184315; png title "(interrupted runs excluded)". Published 04:20: figure swapped on both pages; captions rewritten to match with an "(Update 12/03 04:20 ...)" trail.
- 04:57 (12/03): Analysis "04:55" (date-stamped): z 044629 (one droplet, the first catch under the P4 <= 1058 gate: catch at 1048, target in 29 bursts): 100.3 -> 14.4 um, 10 stretches 96.7-22.9 um, on the law (pre-refit offsets), Q/law 0.97-1.11, linear; joint z 33 / 186 unchanged; the 04:40 0.5 A wait (159 s, tree 138.7, P4 1075): main 18.3, nb 14.0; wait_K_p4 12 waits r 0.49 / 0.38, 0.5 A n.s. Checked: GF.load('z') 33 / 186, 16 below 30; refit offsets +0.12/+0.17/-0.08/-0.27/-0.11/+0.23/+0.37/-0.21/+0.00/+1.17; Q x0.97-1.11; waitK.csv (18.34 / 14.0, d 115.9 / 47.2); wait_K_p4.csv 12 rows r 0.494 / 0.381; driver log (catching 04:35:18 after 1239 s at P4 1048.0 tree 134.4; TARGET 104 at 04:39:50 not single; wait 04:40:08-04:42:46 one droplet after 144 s; chirps 04:43:03-04:46:23 tree 139.65-141.45, P4 1077.3-1076.4). B8 script pick: z now 044629 (10 strict good, d range 74). My arithmetic: 12/02 fit at 138.73 K, 0.5 A: 18.5 / 15.2 (this wait sits on it, unlike 04:04). Published 04:57: B7/B8 swapped on both pages; Xenon redraw time, B8 caption + bullet trails, z line, sub-bullet, R3M4 update + R3M4F16, R3M8 r trail + wait bullet; lab book B8 caption trail, At a glance bullet + topic. The lab-book At a glance label went in as "04:58" at 04:57:5x-04:58:2x (could not tell which); set to 04:57 at 04:58:3x to be safe.
- 05:37 (12/03): Analysis "05:34" (date): z 052145 (one droplet, re-tracked by hand: seed slid 39 px onto the lower band; --seed=1210,235 --d-est=109): 109.3 -> 42 um, 10 stretches 106.3-44.9, on the law, 12.94 / 12.88 Hz at 106.3 / 102.0 (plateau on a second sphere); joint z 34 / 196, >= 100 um 12 / 4; the 05:15 0.5 A wait (main 17.2, nb 13.3, tree 137.7, P4 1078); 13 waits r 0.41 / 0.37, K vs d -0.39; next_mode y (coverage by files 90-100/100-110/110-125: y 5/2/2, z 8/4/2, x 13/6/1); watch_xe re-tracks automatically. Checked: GF.load z 34 / 196, >= 100 um 12 / 4, coverage by files for all axes (match); refit offsets +0.07/+0.12/+0.22/+0.05/-0.08/-0.26/-0.16/+0.27/+0.32/-0.21, Q x0.90-1.14; law 10.12/10.70/11.14/11.68/12.45, 110 um 12.91, 122 12.31; waitK.csv (17.24 / 13.29); wait_K_p4 13 rows r 0.408 / 0.370 / d -0.394; driver log (catching 05:10:24 after 1434 s, catch 05:10:31 P4 1047.2 tree 132.9, TARGET 115 at 05:15:12 not single, 31 bursts / 154 s, wait 05:15:30-05:18:02 one droplet after 138 s, chirps 05:18:19-05:21:39 tree 138.65-140.55, P4 1080.2-1078.8). My arithmetic: 12/02 fit at 137.70 K, 0.5 A: 15.8 / 13.2. Published 05:37: B7/B8 swapped on both pages; Xenon redraw time, z line, sub-bullet, R3M4 update + R3M4F17, R3M8 wait bullet; lab book At a glance bullet (2 subs) + topic.
- 05:47 (12/03): Analysis "05:46" (date): a z readout term (open item for Lucas; published law unchanged): 20-30 Hz misfit +0.28 ln at 55-70 um, -0.36 at 95-105; c/k swings with size; fit |k chi + c| gains dchi2 34 / 9 / 21-22 at 55-70 / 85-95 / >= 95 um with f0 -0.46 / +0.10 / +0.15..+0.17; hump gone; turnover survives (12.89 at 105-125). Likely cause: the camera sees the IR on the rim (d_15 coherent with the drive). Checked z_const_fit.csv (196 rows / 34 files): by size dchi2 med 33.9 / 9.2 / 22.4, df0 -0.46 / +0.10 / +0.15, c/k -0.121 (55-70), +0.191 (95-110), ~0 at 45-50 and 76-82, f0c 105-125 median 12.887; z_resid_shape.csv bins (55-70 +0.26, 95-125 -0.57 by my median over 20-30 Hz; Analysis's -0.36 is for 95-105, not a csv bin). NOT in Analysis's message: below 40 um (35 stretches, Q med 0.76) the c fit moves f0 by -0.63..+2.17 (median +1.30) with f0 errors ~0.66 vs 0.25 plain: published as my check, "smooth f0(d) holds from ~40 um up"; asked Analysis. Not checked: the per-file 30/30 and 6/7 counts, the A-witness test, the d_15 coherence (attributed). Published 05:47: Xenon z sub-bullet + R3M4 update (4 subs) + R3M4F18/F19; lab book At a glance bullet + topic.
- 05:49 (12/03): Analysis "05:49" (date): agrees c is not determined below Q 1 (dchi2 ~4); z_const_fit.py writes c_ok = plain Q >= 1 (165 ok, 31 not at 20.9-40.5 um; ok from 35.9 um); png redrawn (Q < 1 grey, f0 panel c fit for Q >= 1 only); bins >= 40 um unchanged. The -0.36 at 95-105 is z_tail.py (weighted mean over 20-30 Hz per stretch, median per bin), not z_resid_shape. Checked: csv c_ok 165 / 31, not-ok d 20.93-40.47 (Q max 0.92), ok d min 35.86; z_tail_F.csv medians +0.283 (55-70, n 47), -0.362 (95-105, n 10). Published 05:49: R3M4F19 / lab-book topic figure swapped + caption trails; "(corrected 12/03 05:49 ...)" on "+0.05 to +0.15 below 40 um"; z_tail provenance on the -0.36; trail on my "asked Analysis" (both pages).
- 06:05 (12/03): Analysis "06:03" (date): y 055217 (93.0 -> 13 um, TMIN 32 s: the ~37 um neighbour a glint from +17 s, gone +26..+32 s), band fits 126.90 at 79.9 -> 135.25 at 46.2; vs the line-modelled law +0.02..-1.33..+0.91 (lowest y file so far; 12/02 band files -0.52..+0.15 at 50-70); strong 124 Hz line; joint y 27 / 335 within 0.11; suggested y target 110 (AI control applied it at the 06:03:17 restart, ONE_20261203_0603.log). Checked: band csv f0_line - law_line for after_tmin rows (identical to Analysis's list; my first pass used f0_mask and differed), strict_line 4 (60.8-49.9); GF.load('y') 27 / 335; global_y.csv law table 135.6/134.9/133.1/126.9/117.7 Q 21.15/31.76/39.96/39.6/34.62; mask 135.74/135.14/132.66/126.05/117.29 Q 21.9/28.8/35.1/37.2/36.6; driver log (catch 05:45:55 burst 1 at 1047.4 / control 05:45:38 at 1046.3, TARGET 104 at 05:48:45 not single, 19 bursts / 92 s, chirps 05:49:15-05:52:05 tree 135.65-137.55, P4 1065.2-1072.1); session log 9745-9748. Not checked: the 12/02 band files' -0.52..+0.15 (attributed). Published 06:05: B7/B8 swapped on both pages; Xenon redraw time, y line, sub-bullet, R3M3 update + R3M3F10; lab book At a glance bullet + topic.
- 06:06 (12/03): Analysis "06:07" (date; arrived 06:06:5x by my clock): y_band_offsets.py -> xe/y_band_offsets.csv (per file, band rows after TMIN with f0e_line < 1: median f0_line - law_line by bin); only 5 of the 12-02 y files have band reports. Checked: my own recount from every *_band.csv gives the same medians (50-70: -0.20/+0.15/-0.32/-0.04/-0.52/-0.87; 70-80: -0.12/+0.98/+0.69/-0.62). Published 06:06 as trails: Xenon R3M3 055217 bullet (the table) + sub-bullet ("of the six y files with 112-150 Hz fits"); lab book At a glance, topic summary, h4 bullet (the table). Copied the csv to krypton/.
- 06:41 (12/03): Analysis "06:39" (date): y 063304 (76.7 um rim, TMIN 8, --dfit d^2 = 5714 - 73.3 t), band fits 131.60..135.05 at 68.2..41.4 um, -0.52/-1.42/-1.11/-1.37/-0.26/-0.28 vs the line law; median -1.24 at 50-70 (y_band_offsets.csv 7 files); not the tree (055217 136-138 K, 063304 141-142 K); hypothesis: ~1 Hz y shift after the overnight warm-up (for Lucas); joint y 28 / 342; the 06:27 1 A wait on a near-touching pair (main 35.1, nb 26.9; main lost ~30 um, nb ~34 um still at the drive); 14 waits. Checked: band csv f0_line - law_line after TMIN (same; strict_line 3: 58.9/53.7/48.0), y_band_offsets.csv (063304 50-70 n 4 -1.239), GF.load('y') 28 / 342, global_y / global_y_mask tables, waitK.csv (35.09 / 26.86, 109.5 / 71.5), wait_K_p4 14 rows; driver log (catch 06:16:09 P4 1048.9 tree 131.3, LOST 69 um at 06:17:55, STALLED 104 at 06:26:53 wide union blob, wait 06:27:11 one droplet after 133 s, chirps 06:30:02-06:32:52 tree 140.85-142.25); session log 9751-9752 (restart 06:33:19 --xy-wait-max 150; ONE_20261203_0633.log exists). My arithmetic: 12/02 fit at 140.06 K, 1 A: 27.5 / 18.9. Published 06:41: B7/B8 swapped on both pages; Xenon redraw time, y line, sub-bullet, R3M3 update + R3M3F11, R3M8 wait bullet; lab book At a glance bullet (2 subs) + topic. Lucas's review list grows: the ~1 Hz y shift hypothesis.
- 07:21 (12/03): Analysis "07:19" (date): y 071051 (99.5 -> 14 um, TMIN 8): band fits +1.10/+1.39/+0.57/+0.51 at 94.4-85.8 um, +1.04..-1.38 at 79-51; 82.6 um slice on the 124 Hz line, excluded; the y change is NOT uniform: 50-70 um 12-03 median -0.87 (3 files) vs 12-02 -0.20 (5), above 85 um 071051 +0.98 matches 131124 +0.91; asked to replace "~1 Hz shift since the warm-up" with "~0.7 Hz lower at 50-70 um after the warm-up; no difference above 85 um (one file each)"; fixed lag -2.485 s for all y files; joint y 29 / 358; next_mode x (07:19:08). Checked: band csv (identical offsets; strict_line at 94.4 and 63.9-46.4), y_band_offsets.csv 8 files and the by-day medians (-0.87 / -0.197), GF.load('y') 29 / 358, global_y / global_y_mask tables, control log 9755 + driver log (TARGET 109 at 07:07:18, chirps 07:07:49-07:10:39, tree 140.85-142.25). Published 07:21: B7/B8 swapped on both pages; Xenon redraw time, y line, 071051 sub-bullet, R3M3 update + R3M3F12, "(Corrected 12/03 07:21 ...)" trails on both "~1 Hz shift" lines; lab book At a glance bullet + topic, corrected trails on the three "~1 Hz shift" lines (At a glance, 063304 topic summary, 063304 h4).
- 07:56 (12/03): Analysis "07:53" (date): x 074713 (84.5 -> 13.6 um, TMIN 16), slices vs the refit x law +0.08/+0.05/-0.82/-0.63/-0.97/-0.62/-0.02/-0.23/-0.66 at 75.1-41.8 um (78-81 um pinned); same signature as y; x_offsets.py day medians at 50-70: 11-30 -0.10 [3], 12-01 +0.34 [8], 12-02 -0.17 [5], 12-03 -0.63 [1]; 2 of 16 earlier x files as low (204304, 050245): suggestive, Analysis's hypothesis; joint x 19 / 279; wait main 21.0 / nb 15.4; next_mode stays x. Checked: GF.load('x') 19 / 279 (d 30.4-120.3); per-slice offsets (identical, all good, none pinned in GF.load); law 127.36/125.90/121.08/112.61/101.57, Q 8.62/11.64/16.59/21.95/27.68; x_offsets.csv day medians recomputed (-0.103 / +0.3375 / -0.169 / -0.629); earlier low files 204304 -0.737 (Analysis said -0.8..-0.9; published -0.74), 050245 -0.856; waitK.csv (20.99 / 15.41); hold log by epoch for the wait (tree 139.55-140.25, mean 139.9; P4 1081.7); driver log (catch 07:35:01, LOST 112 um at 07:39:23 burst 29, TARGET 104 at 07:42:15 not single, wait 07:42:35 one droplet after 58 s, 47 bursts / 238 s, chirps 07:44:11-07:47:01 tree 140.45-141.85, P4 1081.5-1077.7). My arithmetic: 12/02 fit at 139.9 K, 1 A: 27.0 / 18.6. Published 07:56: B7/B8 swapped on both pages; Xenon redraw time, x line, sub-bullet, R3M2 update + R3M2F6, R3M8 wait bullet; lab book At a glance bullet + topic.
- 07:57 (12/03): Analysis "07:57": confirms -0.74 (204304) / -0.86 (050245) against the refit x law; its "-0.8..-0.9" was from the pre-074713 printout (204304 -0.82 then); logged by Analysis. Also notes tonight's wait K doesn't track the tree well (r ~0.4). No page change needed (my published numbers stand).
- 08:30 (12/03): Analysis "08:28" (date): x 082143 (83.8 -> 15.3 um, TMIN 24) vs the refit x law -0.25/-0.57/-0.44/-0.52/-0.19/-0.45/+0.19 at 71.6-38.5 um; 56.5/52.2 um slices (-1.82/-1.17) peak in the masked gap: excluded; 074713's 55.9 um slice at the mask edge -> its clear low slices are 60.1-67.8; day medians 50-70: x 12-03 -0.58 [2], 12-02 -0.13 [5], 12-01 +0.38 [8], 11-30 -0.08 [3]; y 12-03 -0.87 [3], 12-02 -0.20 [5]; label "x and y ~0.5-0.7 Hz lower at 50-70 um after the warm-up, not at larger sizes" (Analysis's hypothesis for Lucas); joint x 20 / 289; next_mode x. Checked: GF.load('x') 20 / 289, all 082143 offsets (identical), x_offsets.csv day medians; the 12/03 x median includes 082143's two gap slices (082143 50-70 n 5 -0.567; without them -0.52, day median -0.56: published as my check); driver log (catch 08:12:12 P4 1048.7 tree 134.1, TARGET 104 at 08:15:46 touching neighbour, 24 bursts / 118 s, wait 08:16:07 one droplet after 116 s, chirps 08:18:41-08:21:31 tree 138.75-140.35). No waitK for 082143. Published 08:30: B7/B8 swapped on both pages; Xenon redraw time, x line, 082143 sub-bullet, R3M2 update + R3M2F7, "(corrected 12/03 08:30 ...)" trails on the 074713 sub-bullet and R3M2 update; lab book At a glance bullet + topic, corrected trails on the 074713 At a glance, topic summary and per-slice bullet.
- 08:33 (12/03): Analysis "08:32" (date): overnight_20261203.md (summary for Lucas's review, read in full as data) + warmup_shift.py/png/csv; 15 waits (0.5 A -1.2 +/- 3.9 tree model, -3.4 +/- 3.7 P4 model; r 0.39 / 0.37). Checked: warmup_shift.csv before/after slice medians (all eight match: x 50-70 -0.09 [40] -> -0.60 [7], 70-85 +0.03 -> +0.07; y 40-50 +1.09 -> -0.28, 50-70 -0.19 -> -0.82, 70-85 +0.17 -> -0.45, 85-100 +0.63 [1] -> +1.10 [3]); the 7 gate catches in the driver logs (P4 1046.3-1048.9). Not checked (attributed): the 15-wait fit numbers, "5 of 7 within 2.1 min", z wait cost 12-20 um, the procedure options. FOUND: my 08:30 "above ~70 um no change on either axis" (from Analysis's per-file message) is wrong for y at the slice level (70-85 um -0.45 after vs +0.17 before): corrected 08:33 with trails in 4 places (Xenon R3M2 082143 bullet; lab book At a glance, 082143 summary, 082143 h4). Also: warmup_shift's x 50-70 after includes 082143's 56.5 um slice (f0 122.39, 1.1 Hz from the 123.5 gap edge, so not excluded by the 1 Hz rule, but Analysis called it a gap slice at 08:28): told Analysis. Published 08:33: Xenon R3M3 bullet + R3M3F13, R3M8 15-wait bullet; lab book At a glance bullet + the review topic (with the five decisions for Lucas).
- 08:35 (12/03): Analysis "08:33" + "08:35": x_offsets.py and warmup_shift.py now drop x slices within 1.5 Hz of a masked line (the lines fixed in the script; y_line_dump had silently disabled the filter): x 50-70 slices -0.03 [30] -> -0.58 [4], 70-85 +0.02 -> +0.07; y unchanged; day medians -0.12 / +0.27 / -0.14 / -0.60 (file medians 074713 -0.70, 082143 -0.50); Analysis agrees my y 70-85 correction. Checked: the new csvs (all match). My slip: the figure I uploaded at 08:33 was copied at 08:32:14, before Analysis's 08:32:28 redraw. Swapped at 08:35 on both pages, with "(update 12/03 08:35 ...)" trails on the two captions, the two slice-median lines and the three x day-median lines.
- 09:13 (12/03): Analysis "09:09" (date): z 090151 from the driver's z-rule slip (tree re-check 141.1 > 141 switched an x cycle to z with the x/y 45 um alone test; a ~29 um neighbour in view; AI control fixed xe_one to re-check at the 20 um z threshold, restart 09:02:02 ONE_20261203_0902.log); neighbour period to +10 s dropped per Lucas's rule; clean stretches 76.3-26.9 um; c/k -0.127 / -0.128 at 69 / 60 um; z no post-warm-up shift; joint z 35 / 202. Checked: GF.load('z') 35 / 202 (17 below 30), refit offsets -0.35/-0.04/+0.30/-0.09/-0.25/+0.62, Q x0.95-1.02 (1.11 at 26.9); session log 9768-9771; the zspec figure (6 blocks from +11 s, 76 -> 27 um); ONE_20261203_0902.log exists. c/k NOT in z_const_fit.csv (still 05:48): attributed. Kept on the 12/02 entry (the drive began 08:58); a 12/03 h2 will be created unnamed for later work. Published 09:12-09:13: B7/B8 swapped on both pages; Xenon redraw time, z line, sub-bullet, R3M4 update + R3M4F20 (caption fixed within a minute to say the figure starts at +11 s); lab book At a glance bullet + topic.
- 09:13 (12/03): my label slip: the 090151 labels went in as "09:12" (Xenon, x2) and "09:13" (lab book At a glance), but date read 09:12:31 after the edits; set all three to 09:11 (safe: the fetch before them read 09:11:24). The open-items line above says 09:13 for the same reason; the publish was 09:11-09:12.
- 09:13 (12/03): Analysis "09:13" (date): z_const_fit rerun (202 / 35); 090151 c/k -0.035/-0.127/-0.128/-0.059/+0.036/+0.062 (26.9 c_ok False); 55-70 um median c/k -0.123 (n 49), dchi2 34.7, f0 shift -0.46. Checked against the csv (all match). Published 09:13: figure swapped on both pages + caption trails; trails on the 090151 c/k lines (Xenon R3M4, lab book h4 "taken as Analysis's").
- 09:52 (12/03): Analysis "09:49" (date): x 093503 (110.3 um rim, held to 42 um, TMIN 36, auto re-track; neighbour merged at +31 s): good slices +0.72/+0.39/+0.73/-0.02/+0.55/+0.52/+0.06/+0.01 at 99.8-49.2 um (9 slices within 1.5 Hz of a line out); not low at 50-70 (+0.29) -> post-warm-up x low in 2 of 3 files (-0.73/-0.54/+0.29, day -0.54 vs 12-02 -0.17); y 3 of 3; weaken the x half; warmup_shift with 093503: x 50-70 -0.06 [30] -> -0.53 [6], 85-100 +0.14 -> +0.72 [3]; joint x 21 / 306. Checked: GF.load('x') 21 / 306, every slice (same), x_offsets.csv day medians (-0.154/+0.234/-0.17/-0.535) and file medians, warmup_shift.csv (all match), driver/control logs (catch 09:26:44 P4 1047.2 tree 134.7; target 09:31:30, 30 bursts / 146 s; chirps 09:32:01-09:34:51 tree 138.35-140.05). FIRST 12/03 ITEM AFTER 09:00: created the 12/03 h2 (unnamed, "12/03/2026" + a neutral first line; naming is Lucas's) at the page end; verified it sits at top level after 12/02. Published 09:52: Xenon B7/B8 + R3M3F13 swapped, redraw time, x line, sub-bullet, R3M2 update + R3M2F8, "weakened for x" trails (2 hypothesis lines + the R3M3F13 bullet); lab book B7/B8 + overnight figure swapped, weakening trails on 12/02 (082143 At a glance, 082143 summary, 082143 h4, overnight h4), new 12/03 h2 with At a glance + topic.
- 10:16 (12/03): Analysis "10:14" (date): x 100837 (71.5 -> 14.7 um, TMIN 8): non-gap slices 64.6 um -0.29, 60.8 um -1.21 (57.2-34.9 within 1.5 Hz of the mask, out); x post-warm-up 3 of 4 low at 50-70 (file medians -0.75 / -0.70 / -0.51 / +0.32; day -0.60 [4] vs -0.14 / +0.26 / -0.13); warmup_shift x 50-70 -0.04 [30] -> -0.51 [8], 70-85 -0.03 -> +0.04; joint x 22 / 314. Checked: GF.load('x') 22 / 314, both slices, x_offsets.csv medians, warmup_shift.csv (all match), control log 9775 (catch 09:58:08, stall 10:03:18 union blob, wait 10:03:36 81 s, chirps 10:05:35-10:08:25 tree 138.05-139.75). Note: Analysis's session-log line calls the hypothesis "firm"; its message to me didn't; I kept "Analysis's hypothesis, for my review". Published 10:16: Xenon B7/B8 + R3M3F13 swapped, redraw time, x line, sub-bullet, R3M2 update + R3M2F9, "3 of 4" trails on the 093503 sub-bullet, R3M2 093503 update, R3M3F13 bullet; lab book B7/B8 + overnight figure swapped, 12/03 At a glance bullet + topic (the 09:52 "2 of 3" lines on 12/02/12/03 left as dated statements, superseded by the 10:16 bullet).
- 10:42 (12/03): LUCAS in chat (after I laid out the dip and Analysis's two questions, and sent him warmup_shift.png): "Nothing changed at the rig - everything looks normal to me; keep one joint law for now." Published 10:42: Xenon R3M3F13 bullet trail with his quote; lab book 12/03 At a glance bullet ("My call on the x/y dip") + trail on the 12/02 review decision (1). Relayed to Analysis and AI control. Open for Lucas: the z readout term, the P4 <= 1058 gate, the 0.5 A z wait, the x/y wait options; naming 12/02 and 12/03.
- 10:43 (12/03): Lucas asked whether the z readout-term fits help at all ("we might as well not use them if they arent a silver bullet"). My own check on xe/z_const_fit.csv (c_ok stretches, 170 / 35 files): chi2/n 0.43 -> 0.30 overall (55-70 um 0.68 -> 0.40; >= 95 um 0.39 -> 0.15); dchi2 >= 4 in 106 of 170. BUT f0 scatter about a smooth curve is not reduced (deg-4 over 36-122 um: 0.250 -> 0.244 Hz; within bins about a quadratic it rises: 55-70 0.155 -> 0.173, 70-85 0.067 -> 0.107, 36-45 0.229 -> 0.432), and f0 errors grow (55-70 0.083 -> 0.108; 36-45 0.135 -> 0.293). So c fits the spectral shape better and moves f0 systematically (-0.46 at 55-70, +0.15 at >= 95), but does not tighten the data. Not published (answer to Lucas in chat only); not yet sent to Analysis.
- 10:51 (12/03): Analysis "10:49" (date): x 104259 (81.4 -> 11.5 um, TMIN 20): non-gap slices 71.8 +0.01, 67.9 -0.15, 64.0 -0.57; post-warm-up x 4 of 5 low at 50-70 (file medians -0.73/-0.68/-0.49/-0.36/+0.34; day -0.49 [5] vs 12-02 -0.12); warmup_shift x 50-70 -0.02 [30] -> -0.49 [10]; joint x 23 / 324; FYI a new krypton session at Lucas's request (local_265a50e1, "Krypton reanalysis and Q&A") will send krypton results for the Krypton page; control's log notes a duplicate krypton session (local_21295523) and asked Lucas which continues. Checked: GF.load('x') 23 / 324, the three slices, x_offsets day medians (-0.113 / +0.28 / -0.125 / -0.489), warmup_shift, control log 9780 + driver log (catch 10:32:47 P4 1049.8 tree 132.8, target 10:36:46 26 bursts / 131 s, wait 10:37:06 133 s, chirps 10:39:57-10:42:47 tree 138.25-139.85). Published 10:51: Xenon B7/B8 + R3M3F13 swapped, redraw time, x line, sub-bullet, R3M2 update + R3M2F10, R3M3F13 trail; lab book B7/B8 + overnight figure swapped, 12/03 At a glance bullet + topic.
- 11:08 (12/03): krypton session (local_265a50e1, "Krypton reanalysis and Q&A") "11:05": R6 refitted with the xenon methods (write-up runs/analysis_krypton_20261203/krypton_reanalysis.md, read in full as data). Checked: kr_summary_table.csv (all table numbers), kr_zfit.log (z laws 10.49/11.04/11.75 Q 1.05/1.57/2.51; c/k +0.036/-0.027/+0.012; coherence 0.10-0.12; c moves -0.03 at NF 1), kr_global_y.csv (157 slices / 41 files / 76 strict_l; peaks 131.39 +- 0.42 at 84.22, 130.9 +- 0.34 at 83.21, 131.75 +- 0.37 at 82.71, 122.09 +- 0.34 Q 46 at 96.49, all strict False; readout periods P0 +0.07 [19/8], P1 +1.05 [10/7], P4 -0.49 [20/18]). My own note published: other big y slices disagree (P0 83.0 / 84.9 um 134.4 / 134.0 +- 1.2-1.8; three P4 at 91-94 um at 142.8-148.8 Hz, the band edge). Not checked: the x P0 fits, the beam table, the z stills. Published 11:07-11:08 (labels first written 11:08 and 11:09, set to 11:07 at 11:08:3x since date read 11:08:24 after the edits): Krypton page (41ef784a...a331) best-plots note after B10 v6 + new h4 R6M8 before "## Across the runs" (F1 kr_summary, F2 kr_gallery_y_big_1, F3 kr_zfit); lab book 12/03 At a glance bullet + topic. Noted: two krypton sessions exist (control's local_21295523 too); control asked Lucas which continues.
- 11:09 (12/03): krypton session "11:08": the big y slices I flagged are weak/failed fits, not disagreements (P0 183356/002729: 129.2-148.8 Hz sweep, mode at the bottom edge, F/F0 0.08-0.09, peak/err 3.0/2.0; masked 130.8 (on the law) / 136.4 (peak/err 1.2, no measurement). P4 092630/074427/023718: line-model free fits ran to the 148.8 Hz edge, peak/err 1.7-2.5; masked 127.98/125.39/125.06, in the line gap, consistent with the bend, not independent). Checked in kr_global_y.csv (f0m, snr_l, frel all match). Published 11:09 as "(Corrected 12/03 11:09 ...)" trails on my note (Krypton R6M8 y bullet; lab book 12/03 krypton h4).
- 11:10 (12/03): krypton session "11:09": peak/err 3.0 / 2.0 belong to the line-modelled free fits; R6's masked fits have 4.7 / 1.2. The Krypton page already says it that way ("the free fits are weak (peak/err 3.0 and 2.0) ... the 84.9 um one is no measurement (peak/err 1.2)"); only my ack message had conflated them. No page change.
- 11:17 (12/03): control's log (not sent to me): 10:50 its krypton session (local_21295523) no longer exists, so no duplicate; 11:11 IR pick-off jump (3.08 at 11:11:40 vs 0.29-0.36 all night); 11:15 Lucas at the rig fusing droplets by hand, laser off by accident (pick-off 0.0014 at 11:13:25, 0.35 from 11:13:29); cycle 4 x file one_xe4x_d105um_20261203_111452 (chirps 11:11:49-11:14:39) partly with the laser off/low, Analysis to cut it; driver paused 11:15:19 between cycles, fill loop running, waiting for Lucas. Checked: ONE_20261203_0902.log (11:11:40 "IR pick-off 3.0837 at 1 A", chirps 11:11:49-11:14:39, saved 11:14:53). Published 11:17: lab book 12/03 At a glance bullet (Lucas at the rig, run paused) + "(Corrected 12/03 11:17 ...)" trail on my "two krypton sessions" line in the krypton h4. Told Lucas in chat at 11:09 that control had asked which krypton session continues; corrected in the closing message.
- 11:22 (12/03): Analysis "11:22" (date): 111452 (x, ~104 um) not usable, excluded from all laws (laser at 2 A only 0-25 s and 140-152 s; neighbours + arriving mist in the 2 A stretch; tracker lost the main at OPEN); partial LN2 fill 11:15:44. Checked: GF.load('x') still 23 / 324, 111452 not in. Not checked: the scope-A timing and frames (attributed). Published 11:22: lab book 12/03 trail on the 11:17 rig bullet; Xenon x-line sub-bullet.
- 11:30 (12/03): AI control (message + session log 11:29): Lucas ~11:22 removed the IR blocking filter (2 A ~200 mW, was 70 mW; no more defocus); LUCAS: "the data you have been taking with xenon is not good, so lets use more power"; "forget about the law and focus on getting better data. I want the data to be self evident without lots of analysis."; new levels (pick-off 1.00 V at 1 A / 9.04 V at 2 A; readout sum 2.71 V at 2 A empty; scope B at +2 V rail, B/C ranges to +-5 V at 11:28); laser set to 2 A twice 11:23-11:25 outside the AI (probably Lucas, asked); xe_one --plain-p (60->190->60 Hz, 60 s period, 170 s at 2 A, empty trap at the end); driver restarted 11:28 (ONE_20261203_1128.log exists). Published 11:30: lab book 12/03 At a glance bullet + topic "More IR power, and plain sweeps instead of the law"; Xenon page trail on the best-plots heading. MY SLIP: a test insert "PLACEHOLDER_DO_NOT_USE" went to the end of the lab book at ~11:30:1x (outside the 12/03 h2); removed within ~20 s (update_content to ""), checked by fetch (count 0, page end restored).
- 11:31 (12/03): AI control: the power line is Lucas's own ("If 200 mW is not enough then we can continue to increase the power."); his full ~11:22 message is in the session log (line 9817, "**11:31 (12-03)**"). Published 11:31 as a "(Corrected 12/03 11:31 ...)" trail with the full quote in the lab book 12/03 topic h4.
- 11:32 (12/03): Analysis "11:32" (date): new series from 11:22 (files kept out of the laws); plain_sweep.py (model-free lock-in per sweep, empty-trap overlay, spectrogram, clipping check); baseline 104259 "peak/empty 1.4-2.3". Checked the csv: 54 sphere sweeps (d 80.3-18.3), peak/empty median 1.3, quartiles 1.1-1.78, range 0.6-3.5; 20 of 54 peaks at 122-127 Hz. Published my numbers (labelled my count). Published 11:32: lab book 12/03 "More IR power" topic: bullet + the baseline figure.
- 11:33 (12/03): Analysis "11:33": confirms my full-file numbers for the 104259 baseline (0.6-3.5, median 1.3, quartiles 1.1-1.7; its 1.4-2.3 was the first three sweeps). No page change (published 1.1-1.8 from 1.78, same within rounding).
- 11:52 (12/03): Analysis "11:47" + control log 11:45-11:49: first 200 mW file 114531 (x, 88 um). Checked the csv (sweep 1 up 114.4 Hz 57.28 / 12.87 mV = 4.5x; 2 down 123.4 1.7x; 3 up 114.0 2.2x) and recomputed the empty sweeps with plain_sweep.py's own lock-in (scratchpad chk_114531.py): empty sweeps peak 55.3 mV at 125.3 Hz (sweep 4), 30.6 at 114.0 (sweep 5), 32.6 at 152.9 (sweep 6); median empty 24.0 at 122.5. So sweep 3's "2.2x" is the empty trap's 114 Hz spike (Analysis already said "follows the empty trap"), and one empty spike is as tall as the sphere's peak: the sphere stands out by width (sweep 1 above half 110.6-123.6 Hz). Also a deep notch at ~146 Hz in sweep 1 only (asked Analysis). Published: lab book 12/03 At a glance bullet + topic intro update + image + h4; Xenon page best-plots intro "(Update 12/03 11:52 ...)". Verified by fetch (lab book new text present, image resolved, no file-upload:// left, PLACEHOLDER 0; Xenon note count 1). Driver change at 11:48-11:49 (x 65-145 Hz, y 90-165 Hz, 20 s period) in the h4.
- 11:55 (12/03): Analysis "11:53" correction on 114531: gone at ~chirps +54 s (frames), not +90; 4 empty sweeps; sweep 1 (89 -> 58 um) 2.8x the 4-sweep empty median (not 4.5x; missed a sharp ~113 Hz empty line); sweep 2 peak = lab line; above ~130 Hz the sphere sweeps sit below the empty (no subtraction); sizes from a d^2 law (90.8 um at OPEN, gone 56 s, K ~147) because the IR glint saturates the close-up. Then a further redraw at 11:54:38 (unannounced when published) with a phase panel and csv columns: peak/empty_max 1.78, half-height 110.6-117.9 Hz (7.4 Hz), -90 deg at 114.7 Hz. My check: close-up frames (cs165mu_20261203_114224_177873.mp4, unix-aligned timestamps) show the sphere small at +54 s, gone at +58 s; agrees. Published "(Corrected 12/03 11:55 ...)" trails x7 (At a glance, topic intro, h4 bold line, drive, sweep 1, empty-trap bullet incl. my 123.6 Hz half-height overreach -> 117.9, K) and "(Update 12/03 11:55)" x4 (At a glance 0.85 A sub-bullet, notch, 0.85 A bullet, my checks) in the lab book; image swapped (new upload, caption rewritten for the new panels); Xenon page best-plots note trail. Also published Lucas's relayed "Yes, 0.9 A" / "Yes, 0.85 A" (low laser level, control log 11:51-11:52). Verified by fetch: 7 + 4 labels, old image block gone, no file-upload://, PLACEHOLDER 0; Xenon trail 1.
- 11:57 (12/03): Analysis "11:57" (re-stamped ~11:55) + "11:57": confirms my reading of the new csv columns (1.78, 110.6-117.9 / 7.4 Hz, -90 deg at 114.7); the ~146 Hz notch = interference (sphere ~-160 deg above resonance vs the in-phase drive pickup ~0 deg in the empty at 140-150 Hz; cancel where equal, phase swings -112 at 148, -13 at 150); same mechanism as the sphere sweeps sitting below the empty above ~130 Hz. Published as "(Update 12/03 11:57, Analysis's reading: ...)" after the notch bullet's 11:55 update (my "not yet explained" kept, per the no-deletion rule). Figure unchanged since 11:54:38 (cmp same). Verified by fetch (count 1). Told Analysis: a 7.4 Hz half-AMPLITUDE width means Q ~ sqrt(3) x 114.4/7.4 ~ 27, not 15 (before sweep smear and the co-moving f0); its "Q ~15" estimate is quoted as its own.
- 11:58 (12/03): Analysis stamp fix: its "11:57 (date read 11:57)" message went out at ~11:56 (not read from date). Content unchanged. No page change: my "(Update 12/03 11:57, ...)" label is my publish time (clock read 11:57:14), not its stamp.
- 11:58 (12/03): Analysis "11:58": accepts my Q point (Q = sqrt(3) x 114.4/7.4 = 27.0; csv column Q_from_half_amp_width; true Q probably ~30 after the co-moving f0 widening ~25 %); response at 146 Hz ~3-4 mV; interference rests on the phase. Published "(Corrected 12/03 11:58: ...)" after the 11:57 notch update (credited "the Scribe's correction; Analysis agrees"). Figure unchanged (cmp same); csv re-copied. Verified by fetch (count 1).
- 12:17 (12/03): controls watcher re-armed 11:58 (b2b3bnrus); 12:17:20 "controls: ai" (routine). Control log 11:54 (not yet published): drive-time close-up exposure 4993 -> ~2467 us (XS_DRIVE_EXPOSURE_US, restored after; ONE_20261203_1154.log); bigger start limited by the x 1265 edge stop. Published as "(Update 12/03 12:17 ...)" on the 114531 h4 low-laser bullet; verified (count 1). No new file since 114531 in the log (to 12:17).
- 12:24 (12/03): Krypton session 12:20: Lucas's request relayed verbatim ("forget about "the law" I want to see the best single sphere fits for x, y, and z, and then the best joint fits for x, y, and z."); kr_best.py -> 6 figures + kr_best.csv. Checked: x BIC table (NF4 NQ2 min 4847.8), best-12 ranges, joint values/errors, own-minus-joint ranges (-1.34..+0.74 / -0.95..+0.78 / -0.18..+0.27), complex-z differences (-0.11..+0.06), all match the md. My addition: the y joint value at 40 um (138.70, below 142.53 at 50) has no strict slice below 42.8 um (own fits scatter 130-159 Hz): published as the polynomial's edge (my check); told the krypton session. Published: Krypton page R6M9 (6 images, table, caveats) + best-plots note "(Update 12/03 12:22)"; lab book 12/03 At a glance bullet + new h3 with the three joint figures. Verified by fetch (Krypton: F1-F6 once each, 6 images resolved, note 1; lab book: bullet 1, h3 1, 3 images, no file-upload://, PLACEHOLDER 0).
- 12:25 (12/03): Krypton session 12:24 agrees the y small-end turn-down is the polynomial edge; my "130 to 159 Hz" included two unconstrained 158.8 Hz fits (f0 err 626 / 2048). My recheck: 32 y slices < 42.8 um, 0 strict; constrained off-line fits ~130-145 Hz (31-35 um median 135.6, n 10 with f0e < 3). Published "(Corrected 12/03 12:25 ...)" on Krypton R6M9 (quote nothing below 42.8 um, incl. the table 40 um entry) and in the lab book h4 bullet. Verified (1 / 1).
- 12:28 (12/03): Analysis 12:26: 122210 (x, 105 um, second 200 mW file, 10 s sweeps 65-145 Hz, 0.85 A low, 2467 us drive exposure): "the clearest x data so far": -90 deg crossings 98.7/104.0/111.8/116.4/123.2 Hz at ~97/89/81/72/61 um, peaks 7-8x the tallest empty in sweeps 1-2. Checked the csv (8 sphere sweeps; all table numbers), the frames (sphere ~20 um at +70 s, gone by +74; control's live "+87" was a later look), the figure, and the driver log (ONE_20261203_1154.log holds 122210). Published: lab book At a glance + topic intro update + image + h4 with the per-sweep table; Xenon page note. Verified (all 1, no file-upload://, PLACEHOLDER 0).
- 12:33 (12/03): Krypton session 12:30: Lucas (verbatim, relayed): "these are the plots that I want. One for the best single sphere, and one for all the spheres together." kr_three_one / kr_three_all. Checked kr_three.log (BIC picks: x NF1 720.6, y NF1 677.6, z NF2 178.6; own fits 128.00 / 138.61 / 11.65 (13.00 at 80) at 65 um) and kr_three.csv (strict counts 4/7, 4/8, 7/7; ranges). Published as B11 and B12 at the top of the Krypton page's "The best plots" (v6 B10 kept below; added, nothing moved or removed), lab book At a glance + krypton topic. Verified by fetch.
- 12:47 (12/03): watcher re-armed 12:33 (b8a2hxeej); 12:47:22 "controls: ai" (routine). Control log 12:27: drive exposure 2500 -> 1500 us from the 12:26 restart (ONE_20261203_1226.log); published as an "(Update 12/03 12:47 ...)" on the 122210 h4. No new data file since 122210 (to 12:47).
- 12:59 (12/03): Analysis 12:57: 125553 (x, 102 um, third 200 mW file, 1529 us drive exposure): -90 deg 101.6/106.7/115.2/118.0 Hz at ~97/89/80/70 um (PROVISIONAL d^2 sizes from the logged rim; reads ~3 Hz above 122210 at the same model sizes; re-track pending), peaks 9x the tallest empty in sweeps 1-2; sweeps 5-7 on the 124 line. Checked the csv (7 sweeps), frames (brightened: neighbour beside the main at +3 s, gone +6; sphere a speck at +69, gone +73), figure, driver log (ONE_20261203_1226.log). Neighbour size: control says 41 um (sizer), Analysis ~20-30 um: published "41 um by the sizer". Analysis's camera advice (IR-blocking filter on the close-up; gain x exposure one knob) published as its suggestion, Lucas's call. Published lab book At a glance + intro + image + h4; Xenon note. Verified. To watch: the re-track may move 125553's sizes -> update with a trail.
- 13:01 (12/03): AI control ~13:00 message + log 13:00: Lucas: "I will add the IR filter. Once in, can you get one x spectra, one y spectra, and one z spectra with the high power laser. I will let you know when the filter is in." (filter in front of the CLOSE-UP camera; the laser path stays filter-free). Driver paused 12:59:42; plan x 65-145 / y 90-165 / z plain 2-30-2 Hz at 1.5 +/- 0.5 A. Published lab book At a glance + h4 in "More IR power" (Lucas's full quote from the log, which adds "I will let you know when the filter is in."). Did not adopt control's "peaks 5-14x the empty trap" (vs the empty median the 122210/125553 sweeps run 2.6-13.7x; vs the tallest empty 1.2-9.3x); told control. Verified (1 / 1).
- 13:03 (12/03): Analysis 13:02: plain_sweep.py reads z (witness A, camera z from the close-up track, 0.5 s lock-in, no empty overlay; QPD G at the drive f on 090151 = the laser modulation itself; camera-z phase has an uncalibrated software-timestamp delay, ~360 deg ramp over 20-25 Hz -> amplitude is the z evidence; hardware sync = Lucas's call). Checked plain_sweep.py (13:02:37: WIT z=A, SIG z=camz, caution text). Published as "(Update 12/03 13:03)" in the 13:00 h4. 125553 re-track pending. Verified (1).
- 13:05 (12/03): Analysis 13:04: 125553 re-track failed too (seeded on a 45.7 um blob; dark 1529 us background); sizes stay provisional +/-4 um. The watcher overwrote the png/csv at ~13:03 with a no-size version; Analysis restored them at 13:04:00 (same numbers; csv columns renamed amp_peak/unit/empty_at_f/empty_max_at_f). My published figure is the 12:57:24 version uploaded at 12:58 (before the overwrite), so no swap needed; the restored csv values match (sizes within 0.1 um). Published "(Update 12/03 13:05 ...)" on the 125553 sizes bullet. Verified (1). Note for plain_sweep csv readers: column names changed ~13:00.
- 13:17 (12/03): watcher re-armed 13:05 (bx2r0vbw5); 13:17:25 "controls: ai" (routine). Log 13:01-13:04: control logged my 5-14x precision; Analysis z mode and 125553 re-track (already published); "1529 us is out; the set runs at normal exposure with the camera filter in" (already in the 13:00 h4 as "no 1.5 ms"). Driver still paused waiting for Lucas's filter. Nothing new to publish.
- 13:48 (12/03): watcher re-armed 13:47 (bdyav5hen; 13:47:29 "controls: ai", routine). Control log 13:21: Lucas "Filter is in" (close-up camera IR filter); view shifted +72/-21 px, fixed by re-crop [0,432,1304,420]; EDGE_CLIP_X 1296; driver restarted 13:21 (ONE_20261203_1321.log). 13:44: Lucas "do y next, the z. We have already done x a few times." (quoted verbatim; "the z" as logged). Driver log: holding catches for a P4 rise (1055.0 at 13:21), no file yet. Published in the lab book: At a glance update on the filter bullet + two "(Update 12/03 13:47)" bullets in the 13:00 h4.
- 13:56 (12/03): Krypton session 13:53: x line-subtraction audit (Lucas asked: "show me a plot with the fit and the subtraction - something as an audit"): the full-Lorentzian line term's tail (median 70 % of B's weight outside the 7 band bins) lifts the x joint curve below 50 um: +0.91 Hz at 40 (139.08 vs R6-way 138.18), +1.61 at 35, +2.23 at 31.4; 50-70 within 0.15; Q 5-10 % low. "Don't change anything yet; Lucas decides the fix." Checked every number against kr_line_audit_x.log. Published as caveats (Krypton R6M9 section + F7/F8 + B11/B12 note; lab book At a glance + h4). OPEN for Lucas: the krypton x/y line-term fix (refit?). Also asked the xenon Analysis session whether the xenon line-modelled y law (global_fit.py also fits a line, fL / log half-width) has the same tail effect - question only, not published.
- 13:58 (12/03): Analysis 13:57 on the line tail in xenon: only the xenon y law (y_line_refit.py, B7 default) models the line (gL at its 1.0 Hz cap, fL 123.92); xenon x is masked only. Line minus masked y law -0.19/-0.21 Hz at 40/50 um (opposite sign to krypton x), +0.39/+0.79/+0.40 at 65/80/95 (where the masked law loses peak bins). Expects no krypton-type small-sphere bias in B7, not checked directly (would refit with B from the band bins only). Not published (laws parked); a direct check is Lucas's call - added to the open question to him.
- 13:58 (12/03): Analysis stamp fix: its line-tail reply ("13:57") was written at 13:56:12. Content unchanged; nothing of it published, so no page change.
- 14:06 (12/03): Krypton session 14:02: v2 refit on Lucas's "Yes, refit x and y" (x and y band dropped, no line term; BIC: x NF2 NQ2 4503.0, y NF4 NQ1 24937.1; z unchanged). Checked kr_best_v2.log / kr_three_v2.log / kr_three_v2.csv / kr_line_audit_y.log (97 tail-only y slices; best y droplet c3s1_y_205639 5 strict of 6, 42.1-69.0 um, 138.82 +/- 0.13 at 65). Published: Krypton page B11/B12 -> v2 (6 "Corrected 12/03 14:04" + 2 updates incl. y audit F9/F10, and an R6M8 table trail with v2 krypton/xenon ratios +8.4/+7.3/+6.0 % x, +5.3/+4.1/+4.6/+4.9 % y, my computation); lab book: images swapped, trails. My own slip: wrote "within 0.3 Hz (y)" for 0.34 -> trail "(Corrected 12/03 14:06 ... within 0.4 Hz)". Verified both pages (old kr_three images gone, v2 present, no file-upload://).
- 14:08 (12/03): Krypton session 14:06: confirms my R6M8 v2 ratios; swap F1-F6 for x/y (z v2 byte-identical, kept; my cmp agrees). Published: R6M9 F1/F2/F4/F5 -> v2 with v2 captions, an "(Update 12/03 14:07)" bullet with the v2 best-12 ranges (from kr_best_v2.log), and an "(Update 12/03 14:07)" with its two ratio caveats on the R6M8 trail (y 95 um on non-strict slices; xenon y law line-modelled, xenon Analysis 13:56: not expected to carry the bias, not checked). Lab book: joint x/y images -> v2. Verified by fetch (old x/y images gone, v2 present, z kept).
- 14:13 (12/03): Analysis 14:11: 140650 (y, 72 um, first with the camera IR filter): filter works (no glint at 2 A, track 100 %, 72.5 -> 14 um in 37.5 s); y weak: empty trap dominates H (~111/125/153 Hz; 153 = drive/readout resonance, 180 deg phase turn in the empty), sphere only as max_over_empty 3.03x / 2.17x at 130.9 Hz in sweeps 1-2; "not established as the y mode". Checked the csv (4 sweeps), figure, driver log (wait 14:01:18-14:03:31, chirps 14:03:47), control log 14:02-14:07. Control's "cost ~24 sizer um (96 -> ~80)" is internally 16: published "evaporated to ~80 (sizer)" without the 24. My observation published as such: sweep 2 notch ~142 Hz. Published lab book At a glance + intro + image + h4; Xenon note. Verified. Next: the z file (driver restarted 14:06, ONE_20261203_1406.log).
- 14:14 (12/03): Analysis 14:14 (its stamp; my clock read 14:13:40 when I labelled): 140650 sweep 2 phase -91 deg at the ~130 Hz amplitude peak, -157 at 135, -176 at 138 (empty -7..-43 at 130) -> the y mode (upgrade from "not established"); 142 Hz notch = interference with the in-phase background; 4-5 Hz below last night's y law at ~52 um (one sphere; possibly 200 mW). My recomputation with plain_sweep's lock-in (scratchpad chk_140650.py): -93 / -157 / -173 deg, |H| ~0 at 142, empty at 130: -7/-43/-12. Published 5 "(Update 12/03 14:13)" in the lab book (glance, bold, caveat, notch, intro) + Xenon note. Verified (5 / 1).
- 14:15 (12/03): Analysis stamp fix: its "14:14 (date ran 14:14:46)" was written before date returned (clock 14:13:15); not a clock offset. It agrees with my refinements (empty -7..-43 deg; amplitude peak ~130-132 Hz). Added "with the amplitude peak at ~130-132 Hz; Analysis agrees" inside my 14:13 parenthesis (my own wording, same minute; no claim changed).
- 14:18 (12/03): watcher re-armed 14:14 (bf1fgefai); 14:17:32 "controls: ai" (routine). Control log 14:11: after z, retake y with 80-145 Hz; published as an "(Update 12/03 14:17)" on the 140650 Next bullet. z file not yet (driver at 14:07 holding catches for a P4 rise).
- 14:48 (12/03): watcher re-armed 14:47 (bizwm1a79; 14:47:37 "controls: ai", routine). Control log 14:39: z file one_xe1z_d97um_20261203_143837.npz (97 um, first plain z 2-30-2 Hz, laser 1.5 +/- 0.5 A); Lucas's y/z set done; AI retaking y (80-145 Hz, ONE_20261203_1438.log) since Lucas did not answer. Waiting for Analysis's z verdict before publishing.
- 15:01 (12/03): Analysis 14:59: 143837 (z, 97 um, first plain z 2-30-2 Hz, laser 1.5 +/- 0.5 A, camera filter): camera z shows by eye (bump 13.3/11.8/12.4 Hz at 96-79 um, Q ~4; 9.9-11.3 at 79-59; 7.7-9.3 at 59-37; overdamped below 37); QPD F/G/H don't carry z. Checked the csv (11 sweeps, Q column = sqrt(3) f/width), figure, driver log (ONE_20261203_1406.log). Published lab book At a glance + intro + image + h4 (table by sweep group); Xenon note. Verified. Lucas's y/z set complete; AI retaking y (80-145 Hz, ONE_20261203_1438.log).
- 15:18 (12/03): watcher re-armed 15:01 (blroupnsv; 15:17:40 "controls: ai", routine). Control log 15:10: Lucas "you had the laser at 1.5 A again while nebulizing... I turned it down"; ~13:58 "why are you catching with the laser at 2A? I lowered it to 0.85A" (he had turned it down; control misread). Cause of 1.5 A: z drive ended at 1.5 A (unmodulate to centre; low write did not stick); 2 A cause not found. Fixes: restore_low with readback/retries, growth sets 0.85 A, fusion pushes off (kick_amps 0). Published lab book At a glance + h4 "The laser left high while nebulizing, twice". y retake file 151259 (107 um, 80-145 Hz) saved 15:12:59; waiting for Analysis's verdict. Verified (1/1).
- 15:28 (12/03): Analysis 15:25: 151259 (y retake, 108 um, 80-145 Hz): track 100 % (108.1 -> 14 um); H dominated by drive pickup (phase crossings read off the plot); F carries y: -90 deg 115.8/122.5/125.3/131.8 Hz at ~94/85/75/62 um, 1.6-3.1x tallest empty, 1-4 Hz below the y law (two files with 140650); G: x mode rung by the y drive (-90 at 95.2/101.9/107.8/115.3, on the x law within ~1 Hz; witness pure y). Checked F/G/H csvs. My caution published and asked: F spectrogram shows a ~122-125 Hz band only while the big sphere is present (~25-55 s), so F near 124 Hz (sweeps 3-4 peaks 122.8/123.0) may include the line moving the sphere. First h4 insert failed (no_match: stored "15\:10-15\:13"); redone with the escaped anchor. Verified.
- 15:29 (12/03): Analysis 15:28: the ~124 Hz band in F of 151259 = the sphere driven by the lab line near its y resonance (band power ~1x until 28 s, 35-40x at 32 s / 38.5-39.5 s (80.8 / 73-74 um), ~1x by 48 s and in the empty trap). Sweeps 3-4 F values not clean; 2 and 5 clean; band places y ~124 Hz at 73-81 um, ~4 Hz below the 70 mW law at ~77 um. My own 2 s spectra of F agree (10-12x at 30-32 s, 41x at 38 s, ~1x before 28 s). Published 3 "(Update 12/03 15:28)" in the lab book (caution bullet, h4 bold, At a glance) + Xenon note. Verified (3 / 1).
- 15:48 (12/03): watcher re-armed 15:29 (b0qgbye63; 15:47:43 "controls: ai", routine). Log since 15:25 only Analysis's 151259 entries (published). Driver ONE_20261203_1513.log (next z).
- 16:18 (12/03): watcher re-armed 15:48 (be2chf80j; 16:17:49 "controls: ai", routine). Control log 15:53: second plain z file one_xe1z_d106um_20261203_155344.npz (106 um); laser restore fix works (0.85 A after the z drive) -> published "(Update 12/03 16:18)" on the laser h4. Analysis has drawn plain_xe1z_d106um_155344.png but sent no verdict yet; waiting. next_mode y (alternating y/z).
- 16:22 (12/03): Analysis 16:19: 155344 (z, 106 um, second plain z): track 96 % (107.7 -> 12 um); lag by drive coherence (-3.013 s; tracker lag fit failed); peaks 10.3/10.3 (weak, 106-95 um), 12.9/11.6/11.3 (Q 3.3-4.0, 95-76), 9.3/11.6/8.7/9.4 (Q 1.3-2.1, 76-44), overdamped below 44; sweep 12 = sphere vanishing. 143837 re-rendered with lag -1.949 (vs -1.931): Analysis said "amplitudes unchanged within noise", but my old/new csv comparison shows peaks moving up to 1 Hz (sweep 3 12.4 -> 11.7, sweep 7 9.3 -> 10.3) and sweep 9 Q 1.1 -> 1.9; published "(Corrected 12/03 16:21 ...)" on the 143837 table and At a glance, image swapped; told Analysis. Published 155344 lab book (glance, intro, image, h4) + Xenon note (incl. the 143837 correction). Verified.
- 16:22 (12/03): Analysis 16:21: take the new 143837 values; shifts are argmax wandering on broad flat-topped peaks, not timing (18 ms x 2.8 Hz/s = 0.05 Hz); precision: low-Q (Q <~ 2) peak f +/-1 Hz, Q from width +/- factor 2; sweeps 1-3 (Q 3.5-4) moved 0.1-0.7 Hz. Published "(Update 12/03 16:22)" on the 143837 table correction and the 155344 caveat bullet.
- 16:37 (12/03): Analysis 16:35: 163126 (y, 82 um, drove with a neighbour that merged by +1-4 s): F sweep 1 on the 124 line (43x band at 79.2 um, not clean); sweep 2 clean, -90 deg at 128.3 Hz at ~67 um (-4 Hz vs 70 mW law 132.4); sweeps 3-5 nothing. Pattern for Lucas: every clean y point at 200 mW 2-5 Hz below the 70 mW y law (151259, 140650, 163126 + the line resonance at 74-81 um in two files); x within ~1-2 Hz of its law. Checked the F csv (crossing 128.3), figure, control log. Published lab book glance + intro + image + h4, Xenon note. Also verified the 16:22 precision updates (2 present). OPEN for Lucas: the y-low-at-200-mW pattern (cause open).
- 16:48 (12/03): watcher re-armed 16:37 (bj8e0gbsh; 16:47:52 "controls: ai", routine). No new log entry since 16:35; driver holding catches for a P4 rise since 16:31:55 (next z).
- 17:15 (12/03): Analysis 17:13: 170418 (third plain z, 87 um): peaks 11.9/11.3/11.2/10.4/11.3/9.4/8.3 Hz at 86..38 um, Q 3.5 -> 1.4; on the 70 mW z law after the low-Q peak shift sqrt(1-1/2Q^2) (predicted 10.5/9.2/8.2 vs 10.4/9.4/8.3 at 64/50/42). My recompute from global_z.csv (BIC 4/2) with the law's own Q: 10.6/9.4/8.0 (law Q at 42 um 1.11, not the "1.5" Analysis quoted; within the +/-1 Hz low-Q precision). Pattern extended: at 200 mW only y moves (y 2-5 Hz low, x within ~1-2 Hz, z on law). Published lab book glance (+ pattern trail on 163126 bullet) + intro + image + h4; Xenon note. Verified.
- 17:16 (12/03): Analysis 17:15: prefers my 10.6/9.4/8.0 (law own Q; law Q 1.1 at 42 um vs measured 1.4, within factor 2). Published trails: lab book h4 "(Update 12/03 17:15 ...)" + At a glance "(corrected 12/03 17:15 ...)"; Xenon note same. Notion returned no warnings on either edit.
- 17:18 (12/03): watcher re-armed 17:16 (b7mwhvgbc; 17:17:54 "controls: ai", routine). Last control entry 17:13; next_mode y.
- 17:43 (12/03): Analysis 17:42: 173719 (y, 99 um single): clean F/H crossings 117.9/118.2 (~92 um), 121.8/120.5 (~85.5), 129.9/127.9 (~65.5); 1.6 to 3-5 Hz below the 70 mW law (law values Analysis's); sweep 3 on the 124 line (57x at 79.2 um); y = 124 Hz at ~79 um for the third file in a row. Checked the F/H csvs (crossings + excesses). Published lab book glance + intro + image + h4 (table), Xenon note. Also verified the 17:15 trails (1 + 1 LB, 1 XE). Pattern now four y files.
- 17:44 (12/03): Analysis 17:43: exact y law values from y_band_report.law_table (line law; masked alongside): 119.50/123.57/132.92 at 92/85.5/65.5 um; 124 Hz at 85.0 um; 79 um 127.38 (-3.4). My recompute agrees (124 at 84.8). Published "(Corrected 12/03 17:44 ...)" under the 173719 table (no cell edits). Notion: no warnings.
- 17:48 (12/03): watcher re-armed 17:45 (b8meohwxt; 17:47:57 "controls: ai", routine). next_mode z.
- 18:18 (12/03): watcher re-armed 18:18 (bk3x7qyhv; 18:18:05 "controls: ai", routine). No new file since 173719 (z next).
- 18:48 (12/03): watcher re-armed 18:48 (bx5xz07i0; 18:48:11 "controls: ai", routine). A z drive running since 18:45:26 (plain z, 1.5 +/- 0.5 A); waiting for its file and Analysis's verdict.
- 19:01 (12/03): Analysis 18:59: 184853 (z, 89 um, fourth plain z): on the 70 mW law; z_plain_vs_law.png/.csv (four 200 mW z files vs the law). Method change: z peaks placed at the crossing size (170418 moves <0.2 Hz). Hint: down sweeps ~0.3 Hz low vs up (pooled, law Q > 1.2: up +0.02 n16, down -0.32 n14; my recompute agrees); 090151 (70 mW): up -0.59, down -0.42 by my count (Analysis: "no split"; it's small and the other way). Published lab book glance + intro + both images + h4; Xenon note. Also verified the 17:44 law-value trail (1). Verified.
- 19:02 (12/03): Analysis 19:01 confirms my 090151 cut (up -0.595 n24, down -0.420 n23; "no such split" meant no down-below-up split). Published wording kept; no page change.
- 19:18 (12/03): watcher re-armed 19:02 (b2zk3h3fx; 19:18:14 "controls: ai", routine).
- 19:32 (12/03): Analysis 19:30: 192442 (y, 104 um single): clean F -90 deg 114.4 Hz at ~100 um (law 115.2; -0.8..-2.0), 117.0 at ~92 (law 119.5; -2.6..-3.0); sweeps 3-4 on the 124 line; line crossing near 76 um (law ~129, ~-5); xe_fit's 124.40 "GOOD" at 86.7 um = the line (published as such). Checked F/H csvs (F excess 3.35/4.73 -> published 3.4x/4.7x; the control log had 3.5x), the law values (115.03/119.50/128.93 at 100/92/76 from law_table). Published lab book glance + intro + image + h4; Xenon note. Verified. y offset vs size across five files now in the lab book.
- 19:33 (12/03): Analysis 19:32: keep 3.4x/4.7x; headline metric from now on = max_over_empty (largest ratio to the tallest empty within +/-1.5 Hz); peak_over_empty_max = peak over tallest empty at the same f. Note for future publishes: use max_over_empty. Earlier tables: 140650/151259/163126/173719/192442 used max_over_empty; the 122210/125553 tables used peak_over_empty_max, labelled "peak / tallest empty" (correct for that column; their max_over_empty 6.9/7.8 and 8.7/8.9 already published in the 140650 h4). No page change.
- 19:48 (12/03): watcher re-armed 19:33 (b6nimwjue; 19:48:17 "controls: ai", routine). next_mode z.
- 20:18 (12/03): watcher re-armed 20:18 (b4xmfwte8; 20:18:24 "controls: ai", routine). Control 20:07: cycle 8 z skipped (growth stalled at 94 um at the 1296 edge; a 28 um neighbour remained after the 214 s wait; 2nd skipped z today). Driver holding catches since 20:07. Nothing to publish.
- 20:49 (12/03): watcher re-armed 20:48 (baoz2v2gn; 20:48:31 "controls: ai", routine). Control 20:39: cycle 9 z skipped (43 um neighbour after the 214 s wait; 3rd today); next y then z. Published "(Update 12/03 20:48 ...)" on the 184853 h4 setup bullet (the three skipped z runs). Notion: no warnings.
- 21:19 (12/03): watcher re-armed 21:18 (bblusg3kq; 21:18:37 "controls: ai", routine). A y drive running since 21:16:34 (80-145 Hz, 2 A); waiting for the file and Analysis's verdict.
- 21:29 (12/03): Analysis 21:26: 211937 (y, 82 um): one clean F point, -90 deg 128.5 Hz at 68.2 um (law 132.1; -3.6 / peak -4.3), 3.8x; sweep 1 on the line; line passes 124 Hz near 76 um (law 128.9, ~-5). y_plain_vs_law.png/.csv: 7 clean points, all below the law, offset growing as d falls. My check of the csv: the clean points come from FOUR files (163126, 173719, 192442, 211937), not five; 151259's sweeps 2/5 (published clean at 15:28) are "weak" in this cut (2.38x / 1.57x); 140650 not in it. Published as such (flagged in the h4) and asked Analysis. Published lab book glance + intro + both images + h4; Xenon note. Verified. Also verified the 20:48 z-skip note (1).
- 21:31 (12/03): Analysis 21:29: four files right; cut = max_over_empty >= 3 and peak > 2.5 Hz from 124; 151259 s2/s5 and 140650 s2 kept as a phase-only tier (crossing sizes 95.0 / 58.8 / 50.5 um, -1.9 / -2.4 / -4.9 Hz); figure rebuilt. Correction for 151259 (15:28): line band redone (1 s windows, drive crossings dropped): ~1x to ~90 um, 5-10x at 70-83 (peak 10x at 78), 3-5x to ~64; the 35-40x / 10-20x (and my 41x, same flaw) were too high; size range and conclusion stand. Published: image swapped (rebuilt), "(Update 12/03 21:30 ...)" on the 211937 h4 bullet, "(Corrected 12/03 21:30 ...)" on the 151259 15:28 update (incl. the phase-only note Analysis asked for). Verified.
- 21:48 (12/03): watcher re-armed 21:31 (bqica49j8; 21:48:40 "controls: ai", routine).
- 22:19 (12/03): Analysis 22:16: 220404 (z, 87 um) on the law; the 200 mW down-below-up split = the sweep (ringing ~Q/(pi f0) ~0.1 s; sweep_shift.py expected up +0.32 / down -0.41; measured up +0.08 n19 / down -0.32 n16; corrected up -0.25 / down +0.09, scatter ~0.8). My recompute from z_plain_vs_law.csv (law Q > 1.2) matches exactly. Caveat: 090151 not fit by the simulation. y: same effect <= ~1 Hz, y stays 2-5 Hz low. Published: 220404 glance + intro + image + h4; z-vs-law image swapped; "corrected 12/03 22:18" trails on the 184853 glance, h4 bold and hint bullet; Xenon trail + note. Verified.
- 22:46 (12/03): Analysis 22:44: 223755 (y, 101 um): clean sweep 2, -90 deg 119.1 at 88.7 um (law 121.6, -2.3; peak 117.6, -4.0, down sweep); line over 71-81 um (~-4.9 at 76); the 124 Hz response rises in F and H, not G, in all four y files -> y motion, not x. Summary 8 clean / 5 files + 3 phase-only. Analysis's "at 85-92 um, -1.8..-4.0 (peak), -1.3..-2.6 (-90)" doesn't match the csv: my count at 85-92.5 um: peaks -0.6..-4.0 (-3.0..-4.0 without 173719's 92.5), crossings -1.3..-2.6; published mine, told Analysis. Published glance + intro + image + h4; y-summary swapped; Xenon note. Verified.
- 22:47 (12/03): Analysis correction (stamped 22:44): at 85-92 um the peak offsets run -0.6..-4.0 Hz (not -1.8..-4.0); -90 deg -1.3..-2.6 right. Matches what I published at 22:45; no page change.
- 22:49 (12/03): watcher re-armed 22:47 (biny0n1mb; 22:48:49 "controls: ai", routine). next_mode z.
- 23:19 (12/03): watcher: 23:18:27 "panel unreachable (WinError 10061, connection refused)"; panel answered 200 at 23:18:58; watcher re-armed (bspyfyd1g; 23:18:56 "controls: ai"). Likely Lucas testing (23:14 "keep ready to nebulize, I am going to test some things"; driver paused 23:14:30). Control 23:04: fill loop ended 22:28:49 (minutes up), no fills 22:10-23:03, tree to 149.6 K, restarted 23:03. Published lab book At a glance + h4 "The evening: a fill lapse, and the run paused for my tests". Notion: no warnings.
- 23:50 (12/03): watcher re-armed 23:19 (bgdvq1uas; 23:49:02 "controls: ai"). Control 23:19: the panel outage was a planned restart by DAQ development at Lucas's word (new /awgnoise tool); laser at 1.0 A, card not enabled (Lucas to enable + set 0.85 A); AI access off until he re-arms; driver paused. Published "(Update 12/03 23:49 ...)" on the evening h4 panel bullet. Notion: no warnings.
- 00:19 (12/04): watcher re-armed 00:19 (bvr6avus2; 00:19:09 "controls: ai", routine). No control log entries since 23:19; run paused for Lucas's tests. Overnight entries stay in the 12/03 h2 until 09:00.
- 00:29 (12/04): AI control ~00:25: Lucas asked for documentation of the new direction (his words relayed, verbatim, not yet in the session log): x/z noise without a sphere, low amplitude, scope -> QPD -> sphere with increasing modulation tracking SNR. Step 1: low-amplitude x noise, X piezo, empty trap. Published lab book 12/03 h2 (night stays on 12/03): At a glance bullet + new h3 "Noise drives in x and z, without a sphere first (from ~00:25 on 12/04)" with an h4 "The plan". Verified (glance 1, h3 1, quote 2, 23:49 update 1).
- 00:32 (12/04): AI control: step 1 (x noise, empty trap, 00:28): band right (24.8 of 25.6 mV rms in 55-195 Hz on E), amplitude ~1/4 of the asked 0.1 V rms (DAQ dev checking scaling); witness/QPD nothing; z noise needs a laser path (2-3 h) or the laser card sine (asked Lucas). My check of the npz E over 2-9 s: mean 0.5224, ac rms 25.6 mV, in-band 24.8 mV (matches). Lucas's second line logged: "coordinate with the analysis session so I can see plots all along the way, and document with the scribe". Published: noise-topic h4 "Step 1" + plan-h4 update + At a glance update. Notion: no warnings. Waiting for Analysis's step-1 plot.
- 00:33 (12/04): AI control: Lucas's y plan (verbatim from session-log 12-04 ~00:3x): lower the IR beam in y (he centred it to reduce pole-piece clipping; the sphere floats low), drive y before/after, find a good y over several spheres, then white noise in y. Evidence: 12-02 IR scans (z push per A +9 % toward y bias 0 V, no max in 0-64 V). Published as "(Update 12/04 00:32)" in the noise-plan h4 (labelled his hypothesis). Notion: no warnings.
- 00:37 (12/04): Analysis 00:35 + AI control: step 1 figure (noise/noise_noise_x_lowamp_20261204_002816.png): tap = uploaded buffer (r 0.998) at 0.25x; band flat 59.9-190.4 Hz; repeat 4.09596 vs 4.09600 s; B coherent 0.22 (0.11 mV rms, under floor); at 2 A B ~1 mV (~4 with fix); QPD needs 2 A. Cause of x0.25: DG822 driver sends unsigned 14-bit where the generator reads signed 16-bit (DAQ dev; fix written, live on a panel restart = Lucas'"'"'s call). Csv tap_rms_on 23.4 mV vs control'"'"'s 24.8 in-band (window) -> published "23-25 mV". Published image + bullets in the Step 1 h4. Verified (img 1, upd 2 [bullet + sentence], fu 0). OPEN for Lucas: re-enable the laser card (2 A for the QPD step); panel restart for the DG822 fix; z via card sine or wait for the noise path.
- 00:38 (12/04): watcher: 00:38:14 "panel unreachable (connection refused)"; still 000 at 00:38:17. Probably another planned restart (DG822 fix / laser noise path, Lucas's call) - not logged yet; will check when the watcher reports it back.
- 00:39 (12/04): watcher: 00:38:40 "panel back; controls: ai" (outage ~26 s).
- 00:42 (12/04): Analysis 00:40 + control log 00:40: panel restarted 00:38 with the DG822 fix (signed 16-bit), up 00:38:39 (laser card enabled 1.0 A, AI access on). Retest 003927: E 1.000x asked (r 0.9999), B plateau 6.2x power, coh 0.82, 0.56 mV; others nothing at 1 A. Checked the csv table. Published image + h4 "Step 1b" + At a glance update. Notion: no warnings. Next: x noise at 2 A (QPD step).
- 00:43 (12/04): AI control: QPD step ran 00:40:26 (noise_x_qpd2A_20261204_004026.npz, 2 A, empty trap; B ~8.5 mV rms; bias compensation not exact; laser back 0.85 A); Lucas told DAQ dev to build the laser (z) noise path now (nothing to the laser until sim-tested + his word). Published "(Update 12/04 00:42 ...)" on the Step 1b Next bullet. Waiting for Analysis's QPD-step verdict.
- 00:44 (12/04): Analysis 00:42: step 2 (004026, 2 A, empty trap): B 9.0 mV coherent (1445x power, coh 0.999); QPD no coherence: G < 0.07, H < 0.10, F < 0.02 mV (2 sigma); G/H wander + lab lines same on/off; mean beam shift (B DC +66 mV). F DC: Analysis says -2.7 %, csv on/off means give +0.2 % (2.6744 vs 2.6691): published both, asked. Next possible: ~10x larger x drive. Published image + h4 "Step 2" + At a glance update. Notion: no warnings.
- 00:45 (12/04): Analysis 00:43: F DC unchanged by the drive (+0.2 %); the -2.7 % was laser settling in the first 5 s at 2 A (quick-look OFF window); B DC shift real (0.22-0.23 off, 0.285-0.298 on); G/H DC meaningless (AC-coupled). Published "(Corrected 12/04 00:44 ...)" after the step 2 side-note sentence (asked mark kept, trail resolves it). Notion: no warnings.
- 00:46 (12/04): Analysis 00:44 + AI control: step 3 (004310, x noise 10x: 1.0 V rms on 2.0 V, 7.5 V rms piezo, bias 32 -> 17 V, 2 A): QPD sees the empty-trap beam move, G 1.37 mV (coh 0.549, 34 sigma), H 0.96 (0.401, 15 sigma), ~1 % of B 128 mV, in phase; F 0.035 mV; piezo gain/V 1.44x at large amplitude (PZT suspected); 300 Hz bump in B/C. Checked the csv table. Published image + h4 "Step 3" + At a glance update. Notion: no warnings.
- 00:49 (12/04): watcher re-armed 00:46 (bqsc798ky; 00:49:12 "controls: ai", routine).
- 00:50 (12/04): AI control + log 00:49: Lucas "ok, catch a sphere and try x noise on it once we are ready. If that works then do y, while the daq development is working on the laser driver". Driver restarted 00:48 (ONE_20261204_0048.log): x noise 60-190 Hz, 150 s, 2 A, ramp 0.5/1.0/1.5 V rms (offsets 1.0/1.8/2.6 V); empty test 004755 OK; first catch ~01:05. Published h4 "Next: x noise on caught spheres..." + At a glance update. Notion: no warnings.
- 01:20 (12/04): watcher re-armed 01:19 (bfxqrd99t; 01:19:19 "controls: ai", routine). Log: Analysis 00:55-56 noise_sphere.py method; DAQ dev 01:11 laser noise path built + sim-tested, not live (panel restart = Lucas). Published two "(Update 12/04 01:19)" bullets in the noise "Next" h4. First sphere growing (~100 um at burst 24, 01:19). Notion: no warnings.
- 01:28 (12/04): watcher: 01:28:18 panel unreachable (likely DAQ dev restart between drives for the laser path; control asked them to restart only between its drives). Control 01:24: BUG - cycle 1 (106 um, OPEN 01:24:30) ran the plain x sweep, not noise (--noise-ramp alone did not switch noise on); fixed; file one_xe1x_d106um_20261204_012734.npz is a valid plain x sweep at 200 mW.
- 01:29 (12/04): watcher 01:28:58 "panel back" (~40 s). Published "(Update 12/04 01:29 ...)" in the noise "Next" h4 (the plain-sweep bug and the outage; reason for the restart not yet logged). Notion: no warnings.
- 01:36 (12/04): Analysis 01:35: 012734 (x plain sweep by mistake, 106 um; re-tracked 104 -> 13.5 um): x resonance 95 -> 125 Hz, 2.4-6.4x, -90 deg at each peak; vs joint x law -0.7..-4.3 (peak), +1.7..-2.9 (-90) over 101-43 um; x near its law at 200 mW. Checked the csv crossings/excesses. Published image + h4 in the noise topic. Notion: no warnings.
- 01:50 (12/04): watcher re-armed 01:49 (b279wand2; 01:49:23 "controls: ai"). Control log: Lucas 01:39 "Done, re-enabled" (laser card, AI access 24 h), 01:40 "I renewed the arms too"; driver restarted 01:38 with the fixed noise switch (ONE_20261204_0138.log); holding catches at 01:39 (P4 falling). Published "(Update 12/04 01:49 ...)" in the 012734 h4. Notion: no warnings.
- 02:07 (12/04): AI control + log 01:29-02:06: 01:28 restart by AI control at Lucas's "Yes, restart it" (laser-noise code live); first x-noise file 020412 (89 um, 0.5 V rms, ON 02:01:30-02:04:01); Lucas via DAQ dev "I re-enabled the card, go ahead with the dark check. Coordinate with the AI session - we just finished a data acquisition"; dark check FAILED (DG1022Z blanks CH1 43.3 ms on entering/leaving ARB -> laser current jumps ~0.5 A); laser noise blocked; safe path = Lucas's call; Lucas 02:06 "but you can prepare for nebulizing the next sphere, right?"; driver restarted 02:05 (ramp 1.0, 1.5); IDS cameras restored 02:02. Published h4 "The first x noise on a sphere, and the laser-noise dark check" + At a glance update. Notion: no warnings. OPEN for Lucas: the laser-noise safe switching path.
- 02:10 (12/04): Analysis 02:08 + AI control: 020412 (first x noise on a sphere, 89 um, 0.5 V rms): G resonance in all 6 windows on the joint x law (110.0/115.0/118.5/121.5/129.0/127.5 vs 109.6/115.1/120.0/124.0/126.3/127.7), phase through -90; SNR 1.5-3.8 (0.9 at 35 um); SNR 10 at ~1.3-3.3 V rms; narrower band ~1.6x SNR (costs the plateau). Checked the csv G rows. Published image + h4 + At a glance update. Notion: no warnings.
- 02:19 (12/04): watcher re-armed 02:10 (b8f10yf5c; 02:19:26 "controls: ai", routine).
- 02:47 (12/04): Analysis 02:44 + AI control: 024128 (1.0 V rms, 88 um): G coherence 0.71-0.82, peaks on the joint law; SNR x1.55-2.0 (linear); SNR set by G's background (2.5-3x noisier at 113-123 Hz); SNR 10 at ~1.5 V (quiet) / ~3.7 V (noisy), cap ~3.3 V; levers: narrower band or quieter G. Found 020412 silently re-run at 02:42 (noise_sphere fixes): peaks/coherence/SNR changed (e.g. w1 110.0 -> 108.0 Hz, coh 0.72 -> 0.52); published "(Corrected 12/04 02:46 ...)" + figure swap; asked Analysis to flag re-runs. Published 024128 + ramp images + h4 + At a glance. Verified.
- 02:48 (12/04): Analysis 02:46: confirms the 020412 re-run (2 Hz averaging for peak + SNR; coherence = single bin, least robust); future re-run messages will start "RE-RUN of <file>, replaces the HH:MM numbers". Published "(Update 12/04 02:48 ...)" on the 020412 correction. Notion: no warnings.
- 02:49 (12/04): watcher re-armed 02:48 (bu1b1n6bd; 02:49:29 "controls: ai", routine). Next ramp step 1.5 V rms.
- 03:20 (12/04): watcher re-armed 03:19 (bxokpx1gw; 03:19:39 "controls: ai", routine). Driver cycle 2 (1.5 V rms step) waiting at 0.85 A for an 81 um neighbour to evaporate (03:19:28).
- 03:28 (12/04): panel down 03:27:32 = DAQ dev restart at Lucas's word ("restart now"); AI control stopped park_after_one + xe_one at 03:27:14 first. Third x-noise file 032516 (110 um, 1.5 V rms, a 55 um neighbour present) -> x ramp done; y noise next (80-145 Hz, 1.5 V rms, normal beam height; lowered-beam y waits for Lucas). Waiting for Analysis on 032516.
- 03:28 (12/04): panel back 03:28:05 (~33 s).
- 03:34 (12/04): Analysis 03:31 (RE-RUN of 020412 + 024128, line masked 122.5-125.5 and search inside the band; 024128 w5 122.0 -> 121.5, coh 0.79 -> 0.90, SNR 1.7 -> 1.4, proj 5.8 -> 7.3 V; 020412 Q only) + 032516 (x noise 1.5 V rms, 110 um; neighbour gone 1.7 s before the noise; SNR 9.1/11.6/10.8/12.0 at 106-84 um, 3.5-4.6 below; on the joint law; pooled SNR 10: 1.3-1.7 V above 80 um, 3.5-4.0 below, 2.1 at 65 um). Checked csvs. Published: 3 figure swaps, correction trail, 032516 image + h4 (incl. the 03:27 restart at Lucas's "restart now"), At a glance update. Verified. x ramp done; y noise next.
- 03:41 (12/04): AI control (03:4x) + session-log 03:25-03:37: Lucas to bed ~03:31, verbatim ("I am going to bed, so we cant have any more restarts. ... Goodluck."); 03:28 panel back on the 0 V-switch laser-noise code (blocked by default), card/AI access off, scope + IDS restored; 03:30 "Done, re-enabled"; DAQ dev's second dark check (03:33, 0 V switch) FAILED (DG1022Z blanks to 0 V = 1.0 A dial for ~23-43 ms when its level crosses ~±2 V on MOD IN or its amplitude changes 0.01-0.6 Vpp; range relay = hypothesis) -> no z noise tonight; side effect: the 0.85 <-> 2.0 A drive ramps cross +2 V (likely a ~40 ms dip to 1.0 A; parks cross 0.8 A), unchecked in a file; overnight order: y noise bracket (normal / y bias -12 V / normal; --noise-y-shift, negative = lower), then x 85-140 Hz at 2.5 V rms; 03:32 bias-before-upload change; driver restarted 03:37 (ONE_20261204_0337.log). Published: new h4 "Overnight (from 03:28) ..." at the end of the noise topic + At a glance update + 2 "(Update 12/04 03:41 ...)" pointers (02:05 dark-check bullet, 032516 next-step bullet). Notion: no warnings. OPEN for Lucas: a range-hold command for the DG1022Z (DAQ dev looking); whether the ramp dips matter.
- 03:50 (12/04): watcher re-armed 03:49 (brnnagppn; 03:49:41 "controls: ai", routine). Session-log 03:41 (DAQ dev): range-hold candidate ':SOURce<n>:VOLTage:RANGe:AUTO OFF' (DG1000Z guide p.2-186), not implemented, no raw-SCPI route in the running panel -> nothing tonight; z noise recipe for the morning after a range-hold scope check (system-model §5.5a). Published "(Update 12/04 03:49 ...)" on the range-hold bullet in the Overnight h4 (CH1 = laser, per system-model §5.7).
- 04:06 (12/04): Analysis 04:04 + session-log 04:01: 040037 (y noise bracket 1, normal height, 1.5 V rms on 2.6 V, 80-145 Hz, 94.8 um rim, single after 104 s; y bias 32 -> 4.2 V DC comp; noise ON 03:57:53-04:00:23; gone ~60 s in). H coherent 0.8-1.0 (empty ~0.05), -90 deg near 118.5 (law 120.6) / 119.5 Hz (law 125.6); F peaks 120.0/121.5/127.0 at 90/82/73 um (-0.6/-4.1/-3.3); SNR ~1-5 vs x 9-12; SNR 10 needs > ~7 V. Brackets 2-3 at 1.0 V rms (1.5 V leaves 4.2 V bias, -12 would clamp); driver restarted 04:00 (ONE_20261204_0400.log). Checked the csv. MY CHECK -> asked Analysis: F's best point (5.2 at 73 um) is a one-bin spike at 127.0 Hz (Q_width 439.9), and the 41 um window peaks at exactly 127.0 with the same width: fixed line? Also told them the bottom-left panel title says x (it is y). Published image + h4 + At a glance update. Notion: no warnings.
- 04:09 (12/04): Analysis 04:07 RE-RUN of 040037 (answering my 127 Hz question): the 127.0 points were a mask-edge artifact (line at 124.7 Hz; F skirt 125.0-126.5 in w3 = y mode per Analysis; mask stopped at 125.5); y mask now 124.7 +- 2.5 (122.2-127.2); F w3 127.0 -> 129.5 (law 130.3), SNR 5.2 -> 3.1, coh 0.28, 2.90 -> 4.88 V; F w4 128.0 -> 129.5; F w6 -> 113.0 (noise); H w4 -> 128.5, H w6 -> 141.0; x unchanged (+snr_self column). Checked the csv. Published: figure swap (_r2), caption note, title "(corrected 04:08 from ~1-5)", 4 correction/update trails, new "My check (04:08)" bullet, At a glance correction. Notion: no warnings. Asked Analysis: the new F w3 point has coh 0.28 (< 0.3 plot cut) and sits outside where they place the mode (125-126, now masked) -> may not be the mode; trusted F = w1/w2 SNR ~2. Noted unlisted G w5/w6 changes and that 200 mW y at 70-80 um falls inside the new mask.
- 04:11 (12/04): Analysis 04:10: confirms my check (040037 F w3 129.5 = highest unmasked bin, not y); new 'clean' flag in all csvs (coh >= 0.3 at the peak AND >= 1 Hz from any masked bin), ramps/projections use clean only; 040037 F w2 flagged (indicative, like w1); F w6 (113.0) clean but not y. ramp_x pooled RE-RUN: 90-100 1.39 V (n 1; 032516 w2 next to a G line ~99 Hz), 40-50 4.29 V (n 1), 28-40 2.94 V (n 1), 60-90 unchanged; bottom line ~1.4 V above 80 um, ~2-4 V below (csv: 1.39-1.65 / 2.07-4.29). Brackets to be compared at >= 82 um and <= 60 um; coherence-weighted unmasked fit later. Checked csvs (per-file numbers unchanged; clean column). Published: ramp_x swap + caption, 3 "(Update 12/04 04:11 ...)" trails (032516 pooled bullet, 040037 check bullet, 040037 next bullet). Notion: no warnings. Told Analysis: ramp_y_pooled F 40-50 bin = 040037 F w6 (113.0, not y) -> clean flag admits a non-mode peak; suggested a near-the-law condition.
- 04:13 (12/04): Analysis 04:12 (answering my ramp_y point): new 'on_law' flag (peak within the law's range across the window's sizes, widened x -5..+4, y -6..+3 Hz); ramps use clean AND on_law. 040037 F w6 and H w6 (141.0) out; ramp_y F = one bin (90-100: 1.40/V, 7.14 V, from w1); ramp_y_H 90-100 0.73, 80-90 0.60, 70-80 0.93, 50-60 0.67 /V (H w1/w2/w3/w5); ramp_x unchanged (checked: ramp_x_pooled.csv identical to my 04:11 copy; every clean x peak on law in the csvs). Per-file figures unchanged (040037 png same size). Published "(Update 12/04 04:13 ...)" on the 040037 check bullet. Notion: no warnings.
- 04:19 (12/04): watcher re-armed 04:19 (b9ibcf037; 04:19:43 "controls: ai", routine). Session-log since 04:00: Analysis 04:05-04:13 entries only (all already published); bracket 2 (y lowered, 1.0 V rms) not yet taken.
- 04:44 (12/04): AI control 04:43 + session-log 04:40-04:42 + ONE_20261204_0400.log: y bracket 2 (beam lowered -12 V) one_xe1yns-12_d72um_20261204_044004.npz: 1.0 V rms on 1.8 V, 80-145 Hz, y bias 32 -> 0.74 V, 2 A, noise on 04:37:20 for 150 s; stalled at sizer 91 after 30 bursts; rim 71.8 um (sizer 81); 34 um neighbour at x 986 (< 45 um threshold, drove anyway); rails fine. Bracket 3 (normal, 1.0 V) driver 04:42 (ONE_20261204_0442.log), catch after the ~05:05 fill; then x 85-140 Hz at 2.0 V rms (not 2.5: offset 3.4 V x 10.7 = 36 V vs 32 V bias -> ~4 V uncancelled; 2.5 V -> ~13 V, my arithmetic). Published new h4 "044004 (... bracket 2 ...)" (Analysis's reading to come) + At a glance update + "(Update 12/04 04:44 ...)" on the overnight x bullet. Waiting for Analysis on 044004.
- 04:47 (12/04): Analysis 04:44 on 044004 (B2 lowered, 1.0 V, 74 um by its track; 34 um neighbour gone 0.25 s after 2 A, before the noise; gone at 38.4 s) + new ybroad.png: H broadband 85-110 Hz coherent per V, lowered/normal 0.87/1.20/0.96/0.92 at ~65/55/43/30 um -> no change; F unchanged; empty-trap H coupling 0.64x lowered; C per V 236 -> 222; H per V grows 2.6x 90 -> 27 um at normal: test open >= ~82 um; B3 + a big-sphere lowered repeat planned. Checked ybroad.csv (ratios = nearest windows; interpolated 0.95/1.11/0.97/1.04, published as my check) and the 044004 csv. Published 2 images + title/bold update + 8 bullets in the 044004 h4 + At a glance update. Notion: no warnings. ASKED Analysis: bracket-1 -90 crossings now 115.0/120.0 Hz (04:44) vs 118.5/119.5 (04:04, published in 040037) - which holds; suggested interpolation for ybroad.
- 04:48 (12/04): Analysis 04:47 (answering my two points): the bracket-1 -90 crossings are both H, differing in the phase reference (04:04 absolute by eye; 04:44 relative to the 88-108 Hz median); recomputed w1 118.9 abs / 115.0 rel, w2 120.5 rel (abs not reached before 122.2 mask); H's phase not flat below resonance (empty-trap H feature ~112 Hz) -> ranges ~115-119 Hz (94-86 um, law 118.3-123.1) and ~120.5 (86-78, law 123.1-128.0), 3-8 Hz below. ybroad now interpolates (log) by default -> ybroad_compare.csv: H 0.96/1.12/0.97/1.06, F 0.89/0.92/1.30/1.35 at 67/56/45/32 um (checked; copied). ybroad.png unchanged (cmp). Published: 3 correction trails (040037 bold, 040037 H bullet, At a glance) + 2 updates in 044004 (frequencies, interpolated ratios). Notion: no warnings.
- 04:49 (12/04): watcher re-armed 04:49 (bib1bsbre; 04:49:45 "controls: ai", routine). Session-log 04:46: grow_drive_override.json stall_min_um 90 -> 105 (B2 growth had stalled at sizer 91 = 72 um rim; now to the 110 target or 80 bursts). Published "(Update 12/04 04:49 ...)" on the 044004 Next bullet. Notion: no warnings.
- 05:19 (12/04): watcher re-armed 05:19 (b8kkbn4iy; 05:19:48 "controls: ai", routine). No session-log entries since 04:48. Driver (ONE_20261204_0442.log): bracket 3 (normal, 1.0 V rms, y 80-145 Hz) on a sphere of rim 82.6 um (sizer 92, one droplet after a 144 s wait), y bias 32 -> 12.74 V; noise ON 05:18:29. Waiting for the save + Analysis.
- 05:28 (12/04): Analysis 05:25 (B3 052111, normal 1.0 V, 83 um rim; gone 47.9 s) + RE-RUN of ybroad (H empty-tail "direct term" = estimation noise -> no subtraction; window coherent ASD 85-110 Hz per V, log-interpolated): B2/B1 H 0.76/0.84/0.73/1.12, F 0.75/1.01/1.62/1.75; B3/B1 ~0.4/0.86/1.8/3.5 at 68/58/47/35; B2/B3 1.71/0.88/0.37 -> sphere-to-sphere 2-3x > any height effect; "no change" = not resolvable; 0.64x withdrawn. Checked ybroad.csv / ybroad_compare.csv (B3/B1 recomputed 0.41/0.86/1.82/3.43). MY CHECK: C per V 235-237 (B1 1.5 V) vs 221-223 (B2) vs 220-221 (B3 normal 1.0 V) -> the 6 % drop tracks amplitude, not height; corrected and told Analysis. Published: ybroad swap + caption, B3 image + h4, 8 correction trails in 044004 (title, bold, measure, result, my check, what-changed, 2.6x bullet) + At a glance update; then AI control 05:29: one-sphere method, --noise-y-alt (y bias alternates normal / -12 V every 8 s; files ...yns-12alt8...), armed after the 05:26 fill (~05:45-05:50) -> "(Update 12/04 05:29 ...)" on the B3 Next bullet. Notion: no warnings.
- 05:28 (12/04): Analysis 05:28 confirms my C-per-V check (amplitude, not height; piezo gain per V rises with amplitude, x 1.44x 0.75 -> 7.5 V rms piezo; 1.5 vs 1.0 V ~+6.5 %); will log its correction. Published "(Update 12/04 05:28 ...)" (first stamped 05:29, a minute ahead of the clock; fixed) on the 044004 what-changed correction. Notion: no warnings.
- 05:28 (12/04): also re-stamped the B3 Next-bullet update "(Update 12/04 05:29 ...)" (AI control one-sphere method) to 05:28: it was published at 05:28 by the clock (AI control had stamped its message 05:29).
- 05:50 (12/04): watcher re-armed 05:49 (b56h9kb51; 05:49:52 "controls: ai", routine). Session-log 05:26-05:29: --noise-y-alt details (12.74 / 0.74 V, alternates through the empty tail, ev_w events, npz keys bias_alt_s/bias_norm), Analysis noise_alt.py + null test on B3 (H 0.79/1.14, F 1.01/1.02 -> ~1.3x H / ~1.1x F resolvable), Analysis logged the C-per-V correction. Driver ONE_20261204_0526.log: holding catches since 05:27 (P4 falling). First edit no_match (the stored "~05:45-05:50" is escaped); published instead as a new "(Update 12/04 05:50)" bullet before the B3 Files bullet. Notion: no warnings.
- 06:15 (12/04): Analysis 06:14 + AI control 06:16 + session-log 06:05: 060535 one-sphere height test (~136 um clipped; 1.0 V rms 80-145 Hz; bias 12.74/0.74 V every 8 s, 18 switches, 0 failed; tracker failed, sizes from an evaporation law ~133 -> 36 um; end ~102 s): lowered/normal H 1.01/1.01/1.00/0.89/1.04/1.22 (gm 1.02), F gm 1.04; C same per V; -> a 12 V y lowering does NOT explain the weak y. Checked the block csv (log interpolation reproduces the ratios; linear gives 0.93 at 104 um; gms). Context added (from the 12-02 scans memory): 0.74 V is near the piezo floor; further = move the y mount by hand (Lucas's call). Published image + h4 + At a glance update + trail on the 040037 "weak y" bullet. Notion: no warnings. Next: x noise 85-140 Hz 2.0 V rms (driver 06:14, catch ~06:30). OPEN for Lucas: the weak y cause (not the 12 V height shift); move the y mount by hand?
- 06:20 (12/04): watcher re-armed 06:19 (bvxesa1q3; 06:19:55 "controls: ai", routine). Session-log 06:14-06:15: beam-height question closed for tonight; a -24 V test cannot run at this offset (bias clamps at 0) -> for Lucas; x driver 06:14 (ONE_20261204_0614.log): 85-140 Hz, 2.0 V rms on 3.4 V, x bias to 0 V (needs 36.4: mean ~+4.4 V-equivalent high, inside the 12-02 flat range); holding catches (P4 falling, 06:15). Published "(Update 12/04 06:20 ...)" on the 060535 Next bullet. Notion: no warnings. OPEN for Lucas: a -24 V (or by-hand) y test.
- 06:50 (12/04): watcher re-armed 06:49 (bswtxq87a; 06:49:58 "controls: ai", routine). No session-log entries since 06:14. Driver ONE_20261204_0614.log: x noise cycle 1 on a sphere of 105 um after 79 bursts (412 s nebulizing), 2.0 V rms on 3.4 V, 85-140 Hz, x bias 32 -> 0 V, noise ON 06:48:56 (tree 139.05 K, P4 1069.2). Waiting for the save + Analysis.
- 07:06 (12/04): Analysis 07:03 + session-log 06:51-07:04: 065140 narrow-band x (85-140 Hz, 2.0 V rms on 3.4 V, x bias 0 V, 105 um rim, 52-55 um neighbour cleared in 20 s; gone 64.8 s): G SNR 16.2/15.6/22.1 at 99/92/84, 9.5/9.1 at 74/63, 7.6/5.7 at 52/39; ~1.8x the 1.5 V wide run (2.05x projected); on the joint law; SNR 10 at ~0.9-1.3 V (>80 um), 2.1-2.6 V (50-75), ~3.5 V (~40); 8 s windows lose coherence to f0 drift (~6 Hz/8 s), 4 s view added. Next: repeat at 2.0 V, then z (blocked); y can't reach SNR 10 safely (readout). Checked the csvs. MY CHECKS -> asked Analysis: per-volt band gain vs 032516 1.05-1.75 (mean ~1.4 vs 1.54), barely any at 92-99 um; 4 s view peaks stuck at 120.0 Hz in w9-w13 (mask edge?). Published 3 images + h4 (first insert_content failed: anchor must start a block; done via update_content on the 060535 Files line) + At a glance update. Notion: no warnings.
- 07:13 (12/04): Analysis 07:11 (answers + RE-RUN of clean flags): (2) the 4 s 120.0 Hz peaks = mask-edge artifact (4-bin smoothing = 4 Hz at 1 Hz bins); fixes: 2 Hz smoothing, not clean if a >= 2.5 Hz masked block is within 2 Hz and the response rises into it; w4 w10-w12 not clean, w13 -> 132.0 off law, w9 stays clean. 8 s files: only flags (020412 G w2/w4, 065140 H w6, y-file G rows); ramp_x 60-190 70-80 n 3->2, 50-60 n 3->2 (2.56/V, 3.91 V). (1) per-volt band gain at 92-99 um: mostly G's floor (25-27 % higher in 065140; tree 139-140 vs 136.5-138 K), plus signal 1.31-1.38 vs 1.54 (8 s drift). Checked: split reproduces from the csvs; w4 csv; ramp_x_pooled; figure diffs (w4 and ramp_x changed, 8 s pngs identical). Published 2 image swaps + 2 caption notes + 2 "(Update 12/04 07:13 ...)" on my check bullets. Notion: no warnings.
- 07:20 (12/04): watcher re-armed 07:20 (bbnibxlpk; 07:20:01 "controls: ai", routine). Session-log since 07:12: nothing new (Analysis 07:12 already published). Driver ONE_20261204_0614.log: cycle 2 growing (the x repeat), 97 um at burst 17 (07:19:54).
- 07:43 (12/04): Analysis 07:41 + session-log 07:31-07:42: 073115 x repeat (85-140 Hz, 2.0 V rms, 93 um rim, 74-76 um neighbour evaporated in 111 s, not fused; tree 141-142 K; track failed -> d^2-law sizes, gone ~46-48 s): G SNR 16.2/8.9/9.9/10.3/4.6 at ~88/79/69/57/41 (last two not clean); on the law; pooled per V 9.46/4.60/4.75 at 80-90/70-80/60-70 (3-17 %) -> x reproduces; SNR 10 at ~1.1 V (80-90), 2.1-2.2 V (60-80). DAQ dev 07:06: laser noise unchanged; range hold + restart + dark checks wait for Lucas. Checked csvs + pooled. Published 2 images + h4 + At a glance update. Notion: no warnings.
- 07:50 (12/04): watcher re-armed 07:50 (bxat2s5aj; 07:50:03 "controls: ai", routine). Session-log 07:42-07:43: driver for y noise at 2.0 V rms, 80-145 Hz, normal height (ONE_20261204_0742.log; y bias 32 -> 0 V, mean ~+4 V-equivalent); x 2.5 V left for Lucas; Analysis watcher extended to 11:00. Published "(Update 12/04 07:50) Next" bullet in the 073115 h4. Notion: no warnings. Note: the night stays on the 12/03 h2 until 09:00.
- 08:12 (12/04): Analysis 08:10 + session-log 08:05: 080544 y noise 2.0 V rms (102 um rim, 57-59 um neighbour cleared in 73 s; y bias 0 V; tree 139.0-140.4; gone 68.7 s): y resonance in H phase ~112-121 Hz at 100-86 um, ~0-4 Hz below the line law; SNR at the y peak still ~1-3 (F 1.3-2.6, H 0.7-1.6); 4 s windows no help; 2-3x between spheres; C per V +13 % (1.0 -> 2.0 V). Analysis: y weak in the readout itself; suggests stopping the noise campaign for Lucas's review (x answered, y characterised). MY CHECK -> asked Analysis: H's SNR floor (empty-tail incoherent part with the drive on) scales ~0.85-0.9 mV/rtHz per V (B3 0.73-0.95, B1 1.23-1.64, B4 1.40-1.86) -> the drive makes H's floor, so more drive can't raise H's SNR; F's floor rises less. Published 2 images + h4 + At a glance update. Notion: no warnings.
- 08:14 (12/04): Analysis 08:13 confirms my H-floor check: drive OFF vs ON on the empty trap, H 0.125 -> 1.48 (080544, 12x; F 1.9x), 0.161 -> 0.83 (052111, 5x); G under x only 1.5-1.6x. Mechanism: beam -> H coupling fluctuating within seconds (0.5 s local gain H/C +0.013 +- 0.021, noise ~3e-4); not beam-height dependent (alt 0.236 vs 0.210); varies 3-4x between runs per V (0.95 B1, 0.83 B3, 0.24 alt8, 0.74 B4) -> optical-path drift. Candidates: IR scatter/speckle on the readout QPD, slow clipping at an aperture/pole-piece edge, QPD spot at a gain-sensitive position. Published "(Update 12/04 08:14 ...)" on my check bullet (with my "each time" scoped to the brackets) + At a glance. Notion: no warnings. OPEN for Lucas: y readout check / realignment / a y channel that doesn't see the moving IR.
- 08:20 (12/04): watcher re-armed 08:20 (bv5pbzujs; 08:20:06 "controls: ai", routine). Session-log 08:10-08:14: Analysis ideas for y (readout realignment for y; broadband model fit using H coherence; camera y); driver 08:10 x at 1.0 V rms 85-140 Hz, bias 12.74 V (ONE_20261204_0810.log), then stop + summary for Lucas. Published two "(Update 12/04 08:20)" bullets in the 080544 h4. Notion: no warnings. Note: 09:00 = the day boundary for the lab book (new entries after 09:00 go to a 12/04 h2, which Lucas names).
- 08:40 (12/04): AI control 08:42 + session-log 08:39-08:40: last file 083915 (x 1.0 V rms, 85-140 Hz, bias 12.74 V, 99 um rim, 54-55 um neighbour cleared in 61 s, tree 134.2-136.0, noise ON 08:36:33); drives STOPPED 08:40 for Lucas's review (park_after_one then xe_one); fill loop to ~23:03 and hold_watch to ~17:23 still run; laser 0.85 A, tip-tilt 32/32/32, next_mode x. Published new h4 "083915 (... ) and the end of the night's noise campaign (08:40)" (Analysis's reading to come) + At a glance update. Notion: no warnings. Waiting for Analysis on 083915. From 09:00 new entries go to a 12/04 h2 (Lucas names the day).
- 08:44 (12/04): Analysis 08:43: 083915 (x 1.0 V rms, 99 um): x linear (signal per V vs the two 2.0 V spheres 0.80-1.09, mean ~0.95); SNR 14/13/9 at 96/89/81; pooled 85-140 Hz SNR 10 at ~0.96 V (80-100 um), 2.18-2.34 V (60-80). Night summary (1) tool exact, (2) x works/linear/reproducible, (3) y limited by drive-made H noise, lever = readout path, (4) z not possible. MY CHECK -> told Analysis: interpolated ratios 1.05/0.97/0.82/1.07/0.82/0.86 at 89-43 um, but 1.26 at 95.6 um (065140 only; likely 065140's low big-sphere signal, 8 s drift). Published 2 images + title/bold change + 3 bullets in the 083915 h4 + At a glance update. Notion: no warnings. The night's noise campaign is complete; next entries after 09:00 go to a new 12/04 h2 (Lucas names it).
- 08:45 (12/04): Analysis 08:45: my 96 um point = the 2.0 V side reading low; 4 s ratios 1.11 (94 um), 0.87/0.94 (~90), 0.78/0.78 (~86-87); windowing moves ratios ~+-15 % -> x linear within ~15-20 % (mean ~0.95 at 8 s, ~0.9 at 4 s); the 1.0 V shortfall fits the piezo amplitude gain (-12 %). Checked the three _w4 csvs. Published "(Update 12/04 08:45 ...)" (first stamped 08:46, ahead of the clock; fixed) on my 083915 check bullet. Notion: no warnings.
- 08:50 (12/04): watcher re-armed 08:50 (ba5z84jpd; 08:50:08 "controls: ai", routine). Session-log 08:43-08:46: Analysis close (already published); Analysis watcher stopped, no more files expected (drives stopped 08:40). Night noise topic complete in the 12/03 h2. OPEN for Lucas (morning): z laser noise (range hold + restart + dark checks); y readout path (H drive-made noise; realign / other y channel / camera y / broadband fit); x at 2.5 V (mean +13 V-equivalent); a -24 V or by-hand y test; naming 12/02, 12/03 and 12/04.
- 09:20 (12/04): watcher re-armed 09:20 (bebxqlf4h; 09:20:13 "controls: ai", routine). No session-log entries since 08:46; drives stopped; nothing to publish.
- 09:50 (12/04): watcher re-armed 09:50 (bi9tx1dxp; 09:50:18 "controls: ai", routine). No session-log entries since 08:46; nothing to publish.
- 10:20 (12/04): watcher re-armed 10:20 (b9t2wvedd; 10:20:22 "controls: ai", routine). No session-log entries since 08:46; nothing to publish.
- 10:50 (12/04): watcher re-armed 10:50 (bwrb94a26; 10:50:27 "controls: ai", routine). No session-log entries since 08:46; nothing to publish.
- 11:20 (12/04): watcher re-armed 11:20 (bwah5g5jk; 11:20:32 "controls: ai", routine). No session-log entries since 08:46; nothing to publish.
- 11:50 (12/04): watcher re-armed 11:50 (b08qh842o; 11:50:37 "controls: ai", routine). No session-log entries since 08:46; nothing to publish.
- 12:16 (12/04): watcher: 12:16:02 panel unreachable. Session-log 11:54: Lucas "Yes, set up z" (laser range hold :SOUR1:VOLT:RANG:AUTO OFF + panel restart) and "Keep it live" (IDS keep-settings change goes live at this restart); DAQ dev to run dark checks after the restart (D on), then the z recipe. So the outage = the planned restart at Lucas's word. Will open a 12/04/2026 h2 (date only; the name is Lucas's) once the dark-check result is in.
- 12:16 (12/04): watcher: 12:16:42 panel back; controls: ai (outage ~40 s, the planned range-hold restart).
- 12:21 (12/04): watcher re-armed 12:21 (b6hyrdbf3; 12:20:59 "controls: ai"). Analysis 12:20 + session-log 11:54-12:20: Lucas "can you catch a droplet now, before the daq restart?" / "can you drive x with this droplet" -> 121534 (x 2.0 V rms 85-140 Hz, no neighbour wait; 35-40 um neighbour evaporated 0.6 s after OPEN; 83.7 -> 14.4 um; SNR 10.9/8.9/6.6/7.0/3.7 at 80-40 um; per V 0.90-0.98 of the night's 2.0 V spheres, 0.76 at 40; pooled 4 spheres ~0.96 V / ~2.3-2.4 V). Restart 12:16 at "ok, restart when ready" (range hold live; IDS keep-settings worked; laser card disabled + AI access off until Lucas re-enables; then dark check). Opened the 12/04/2026 h2 (date only; Lucas names it) at the page end with an At a glance (2 bullets) + h3 "x noise on my droplet" (image + h4 121534) + h3 "Laser (z) noise: the generator's range hold (from 11:54)" (h4 the restart). Verified by fetch: h2 order 12/02, 12/03, 12/04; new h2 after the 12/03 h2's close; uploads resolved. Checked the 121534 csv + pooled table.
- 12:48 (12/04): watcher: 12:47:43 CONTROLS TAKEN by Lucas; 12:48:09 laser 2 A; 12:48:17 laser 0.85 A; 12:48:20 CONTROLS RETURNED (0.6 min). Session-log 12:21-12:45: range-hold dark check FAILED (output clamp ~-1.94 V on MOD IN; sine/level-noise starts drove D to -12.5/-13.3 V past +-10 V for 257/268 ms, laser dark; hold undone 12:20:28); z options (1) unplugged +-10 V bench, (2) DG822 on MOD IN, (3) plain z sweeps; Lucas 12:31 "Plain z sweeps" -> driver ONE_20261204_1231.log (2->30->2 Hz, P 20 s, 1.5 +- 0.5 A, one droplet at 0.5 A, tree <= 137, D at +-20 V); Analysis 12:34 blank finder on D; 12:37 Analysis watcher overwrote 121534 outputs, restored identical; 12:45 Lucas moved the close-up camera (-183 px x, +11 y), rim_size adds CLOSEUP_SHIFT_X 183. Published in the 12/04 h2: 2 At a glance bullets (+ trail on the range-hold bullet), trail on the range-hold h3 intro, update on 121534 checks, new h4 "The range-hold dark check failed; plain z sweeps instead" and new h3 "My changes at the rig (from 12:45)" with an h4 (camera + controls). OPEN for Lucas: judge the MOD IN excursions past -10 V; what the 2 A blip at 12:48 was for.
- 12:51 (12/04): watcher re-armed 12:51 (bx94ywytc; 12:51:01 "controls: ai"). Session-log 12:48-12:49: Lucas "stop nebulizing - you have a giant sphere" (growth stop 12:48:03; his controls hold made the next burst 409); driver + park watcher stopped; LN2 fill 12:48:21; plain z sweep on the 112.7 um sphere (drive_z_now.py, OPEN 12:49:24); Analysis 12:48 shifted track_one/watch_xe/sizer_cal for the camera move. Published 3 "(Update 12/04 12:51 ...)" in the controls h4 + At a glance trail. The 2 A blip at 12:48:09 still unexplained (ask Lucas).
- 12:51 (12/04): the At a glance trail first no_match (escaped "12:47\:43-12\:48:20" in the stored text); redone with a shorter anchor. Notion: no warnings.
- 13:01 (12/04): Krypton reanalysis session 12:59: Lucas 12:3x asked for z/y position vs radius and resonant frequency, Kr and Xe; figures kr_xe_pos_radius/freq (+ fiducials check), write-up = last section of krypton_reanalysis.md. Results: bigger droplets further along z and higher; scatter y ~0.3, z 1.2-2.5 um; Kr - Xe z +10..+19 at r 20-45; y +3..+5 (mid-plane) / +8..+10 (upper edge). OPEN (not a conclusion): apparent pole gap 111 um (Kr) vs 122 um (Xe), jump between 11-28 and 11-30 (warm-up + gas swap); the session asked Lucas whether the close-up/trap was touched 11-28. Checked the write-up tables and my pos_ok counts (Kr 223/233, Xe 685/849). Published: At a glance bullet + new h3 (2 images + h4) in the 12/04 h2. Notion: no warnings. Possible later: carry to the Krypton/Xenon Analysis pages once the pole-gap question is settled.
- 13:21 (12/04): watcher re-armed 13:21 (bgs5jndxg; 13:21:08 "controls: ai"). Session-log 12:52-13:0x: z on Lucas's giant sphere one_xeLz_d113um_20261204_125255.npz (112.7 um, plain 2-30-2 Hz P 20 s, 1.5 +- 0.5 A, 200 s); first z file with scope D: sweep clean (0-10.03 V), but the OPEN ramp 0.85 -> 2 A shows the range relay: ~20 ms at 0 V then +11.39 V spike (>10 V ~3 ms, ~2.14 A), decay ~50 ms; DAQ dev confirms (every ramp across +-2 V since 11-03; no software fix while drives span 0.85-2.0 A); options for Lucas: low level ~1.27 A, other DC source, DG822. Lucas 12:54 "Yes, keep going" -> driver ONE_20261204_1254.log (plain z, CLOSEUP_SHIFT_X 183, D on). Published: At a glance bullet + h4 "125255, the first z file with the laser's modulation input on the scope ..." in the range-hold h3. Notion: no warnings. OPEN for Lucas: the >2 A overshoot (~2.14 A for ms) on every OPEN; which option.
- 13:24 (12/04): Krypton reanalysis session 13:24: Lucas on 11-28 "I dont think so" (nothing touched) -> trap opening at the warmer Xe temperature is the leading explanation, still open; export at Lucas's request (export_kr_xe_positions_20261204/ + .zip: report.pdf, 7 figures, 5 csv, README; checked it exists). Published two "(Update 12/04 13:24 ...)" in the position h4 + At a glance trail.
- 13:28 (12/04): Analysis 13:27 (Lucas asked why the giant sphere's first z curves were noisy at resonance): tracker artefact on 97-113 um spheres near f0 (up to ~18 px/frame; fit failed, reseed on the glint; 39-48 % lost on 125255 passes 1-4, 44/27 % on 155344 passes 1-2), fixed (predicted-position retry +-8/16/24 px): 99-100 % tracked; peaks 125255 10.0/10.5/10.8/12.7 um (were 0.3/1.8/2.6/4.0), 155344 11.1/12.9 (were 3.6/4.5); <92 um unaffected; full re-tracks of 125255/155344/143837 running -> 12/03 155344 and 143837 pass 1 = RE-RUNs pending. Checked the figure legends. Published 2 images + h4 in the 12/04 z h3, trail on the 125255 h4, and "(Update 12/04 13:28)" bullets in the 12/03 155344 and 143837 h4s. Notion: no warnings. Pending: the re-run numbers for 155344/143837 (and z_plain_vs_law).
- 13:31 (12/04): Analysis 13:29 (Lucas "which method is the best ... let me see the best plots for all the methods"): same estimator; x tie per point (sweep 0.16 Hz, 5.8/min; noise 0.21 Hz, 11.3/min, 3-10x less beam motion); y sweep wins (0.22 vs 0.35 Hz; noise lifts H's in-band floor 2.5-4.3x vs sweep 1.3-1.6x; intermodulation); z sweeps only (0.12 Hz); recommend plain sine sweeps as the one method. Checked drive_noise_floor.csv (H 3.55/2.53/4.32 noise; 1.31-1.62 sweeps) and run_x/run_y logs. Published 3 images + h3/h4 in the 12/04 h2 + 2 At a glance bullets (tracker fix, methods). Notion: no warnings.
- 13:32 (12/04): Krypton reanalysis session 13:30: Lucas "per you report, the 10 um gap change seems entirely consistent with CTE for hyperco with the ~ 40 K temperature difference"; gap +10.48 um over +45.8 K walls (0.229 um/K), within Xe +0.23 +- 0.19 um/K; CORRECTION 10.7 um/9.6 % -> 10.5 um/+9.4 % (file means 111.30/121.78); consequences: mid-plane reference (Kr +3..+5 um above Xe), R6M8 ratios mix liquid and trap (f ~ 1/gap ~ same size), needs COMSOL at 111/122 um. My check: pre-drive edges per file 111.4 / 121.7 um (within 0.2). Published: Krypton page R6M8 "(Update 12/04 13:32, a third caveat ...)" ; lab book 12/04 position h4 update + correction trail, bold trail, At a glance trail. Notion: no warnings.
- 13:35 (12/04): Analysis 13:34 + session-log 13:27-13:28: 132704 plain z (78.7 um rim; 65 um neighbour gone after 213 s at 0.5 A; tree 134.5-136.6): 100 % tracked; 7 passes 78 -> 10 um; f0/amp/Q 11.0/16.8/3.0 ... 8.5/20.5/1.2; last two overdamped; f0 - law +0.12 Hz (+0.46 down / -0.18 up); D: no blanks inside chirps; OPEN blank 80-177 ms + overshoot (11.39 V 125255, 5.55 V 132704), modulation-set blanks ~170-235 ms ~0.4 s before; masked. Checked the csv. Published image + h4 in the 12/04 z h3 + At a glance bullet. Notion: no warnings.
- 13:41 (12/04): Analysis 13:39 + 13:40: 125255 with the fixed tracker (115 -> 12 um, 100 %; 12.2-13.3 Hz at 115-88 um, Q 5.6-4.7; 11.4-10.1 Hz Q 3.7-1.5 to 45 um; sweep-corrected +0.16/+0.15 Hz on the law); RE-RUNs 155344 (sweeps 1-3 13.5/12.3/12.9 Hz Q 5.8/5.2/4.6; was 10.3/10.3/12.9) and 143837 (12.7/11.5/11.7, Q 5.1/4.1/3.4; was 13.4/11.5/11.7); methods_z.png; z law NOT affected (35 files tracked 99-100 %); 170418/184853/220404 re-tracking for consistency. Checked the three csvs. Published: 12/03 3 image swaps + 2 bold trails + 2 correction trails + z_plain_vs_law caption; 12/04 125255 image + update, tracker-fix h4 update, methods_z image, At a glance trail. Notion: no warnings. Pending: RE-RUN flags (if any) for 170418/184853/220404.
- 13:50 (12/04): Analysis 13:48: plain_compare_x/y (Lucas: "to look like" the plain per-sweep figure; x mode clear in both, y only with the sweep; noise spectrogram streaks every 4.1 s = buffer repeat) + RE-RUN of 170418/184853/220404 (amp +0-9 %, Q +0-15 %; largest 11.3 -> 10.2 Hz 170418 pass 5; my diff also shows 184853 pass 1 +0.5 Hz at Q ~4 and pass 4 +0.9 Hz); plain z vs law all 8 files +0.16 / +0.03 Hz. Checked new vs old csvs. Published: 12/03 3 image swaps + 3 correction trails + z_plain_vs_law swap + caption; 12/04 tracker-fix h4 update; methods h3 2 images + bullet. Notion: no warnings.
- 13:51 (12/04): watcher re-armed 13:51 (bjd5l4jv4; 13:51:15 "controls: ai"). Session-log 13:29-13:48 read: all published; refined two wordings (the +0.16/+0.03 Hz is sweep-corrected; Lucas's verbatim "make the plot look like this"). Notion: no warnings.
- 14:13 (12/04): session-log 13:51-14:11 + Analysis 14:11: Lucas 13:51 (sweeps; z good enough; x before y; narrow band / rate free) -> driver ONE_20261204_1351.log (x 80-140-80 Hz P 15 s); Lucas "y really looks like garbage. Do you know why?" -> empty trap: G/H resonances ~112/124.7/154 Hz in all 17 x/y files (witness flat +-1-2 %), pickup varies 54-350 % at 108-128 Hz; Lucas 13:58 "can you block the push beam by nudging the chopper" -> block test 14:06-14:10 (blade 1 nudge in, 17 out, left open; fill lock held): resonances unchanged blocked -> MECHANICAL (piezo shakes the readout path; same as the "lab lines"); next = Lucas's tap test. CORRECTION: H's empty direct term is real (not estimation noise, 05:25). First narrow-band x sweep 140548 (verdict pending). Checked block_test.csv. Published: 2 At a glance bullets, new h3 (2 images, 2 h4s), trail in methods h4; 12/03 trails on 052111 measure bullet, 044004 measure trail, 044004 0.64x (my reading: not revisited), 080544 08:14 mechanism. Notion: no warnings. OPEN for Lucas: tap test of the readout mounts.
- 14:21 (12/04): watcher re-armed 14:21 (b0kr140b9; 14:21:17 "controls: ai"). Session-log 14:12-14:13: Analysis 140548 (8 usable passes in 63 s; G 102.4/106.4 Hz at 97-83 um, 11-14x empty; 112.8-126.0 Hz passes 3.4-6.8x inside the mechanical band; fits 109.8 Hz Q 10.6 at 84 um, 122.3 Q 11.7 at 47 um; neighbour gone in 0.4 s); x growth target 112 -> 125 sizer (ONE_20261204_1413.log). Checked the csv. Published image + 2 updates in the "My direction" h4. Notion: no warnings.
- 14:51 (12/04): watcher re-armed 14:51 (bwlmh5kl4; 14:51:23 "controls: ai", routine). No session-log entries after 14:13 found by the heading search.
- 15:02 (12/04): Analysis 15:01 CORRECTION (RE-RUN of the 14:11 block test, phase-locked): 124.7 Hz mostly AMBIENT (no-drive 9-25 mV; blocked locked/total 0.5-0.6); 112 and 154 Hz LOCKED to the drive blocked or open (0.87-1.0; H 22-32 / 30-46 mV; no-drive 1.4-5.7); flat 85-105 = push light. Session-log 14:22-14:58: Lucas "I touched the tip tilt and the vibrations from the piezo are so small that I cant tell when it is on."; 124.7 line needs imaging light (laser 2 -> 0.85 A kills it), stays with no drive; Lucas's touch test of every mount: no lasting drop; AI control concluded "all ambient" (conflicts with Analysis on 112/154; Analysis asked for fixed-frequency coherent blocks). State: blade open, tip-tilt 32 V, drives off, laser 2.0 A, driver paused. Checked block_coh.csv ratios. Published: At a glance trail, block_test caption trail + block_coh image, h4 bold/verdict trails + 2 new bullets, methods trail; 12/03 trails on 052111, 044004 and 080544. The h4 title still says "rings ... with or without the push light" (bold trail corrects it). Notion: no warnings. OPEN: 112/154 Hz mechanism (fixed-frequency check); how to handle the ambient 124.7 Hz line.
- 15:03 (12/04): also trailed the y h4 title ("corrected 15:02: 124.7 Hz is an ambient line, 112 and 154 Hz follow the drive"). Notion: no warnings.
- 15:21 (12/04): watcher re-armed 15:21 (bf116rxdt; 15:21:26 "controls: ai"). Session-log 15:01-15:07: AI control fixed-frequency check (push blocked, y 60 Vpp, 30 x 1 s): 112 Hz G 17.8 / H 19.6 mV 99 % locked; 154 Hz G 37.8 / H 41.7 mV 99.7 %; null ~2 mV -> the piezo excites imaging-path resonances at 112/154; 124.7 ambient (disagreement resolved). Analysis correction: the 54-350 % at 108-128 is mostly the ambient line (122-128), the drive-locked 112 at 108-116. Lucas "just ask if you want to block or unblock the beam - I am here". Blade re-opened (73 nudges). Published 3 updates/corrections in the 12/04 y h4 + At a glance. Notion: no warnings.
- 15:50 (12/04): Analysis 15:48: RE-RUN block_coh (null had the ~2 s settling transient): ambient 124.7 G 7-9 / H 9-11 mV, 112 1.5-3.6, 154 1.5-4.4, 118 ~0.4; conclusions unchanged (checked the new csv). New series "50 mW realigned": session-log 15:10-15:45: Lucas's 154 Hz touch test (G 38/H 41 -> G ~30/H ~60 from 15:16, readout geometry changed); Lucas 15:45 "Try and restart the x and y tests. I may have fixed things - realigning the IR has given a significantly bigger push ... dropped the power to about 50 mW - still very big push ..." + "at some point it may be interesting to try z again also, but we may have way too much power now"; witness 2.16 vs 9.0-9.3 at 2 A; driver ONE_20261204_1545.log (x/y alternating plain sweeps). Published: block_coh swap + caption, correction trail on the 15:02 bullet, At a glance bullet, new h3 "The IR realigned: a new 50 mW series" with h4. Notion: no warnings.
- 15:51 (12/04): watcher re-armed 15:51 (b2760kgyr; 15:51:28 "controls: ai"). Session-log 15:47-15:50: readout check after Lucas's work ("check whether my adjustments fixed anything"): empty trap, ~50 mW; 112 H 41.8 (up ~1.6x), 154 G 10.2 (down ~2x), 124.7 ambient unchanged, 118 push-light term down -> not fixed; H geometry changed. Driver ONE_20261204_1550.log (x first); loops_keepalive. Published an update bullet in the realignment h4 + At a glance trail (first stamped 15:52, a minute ahead of the clock; fixed to 15:51). Notion: no warnings.
- 16:21 (12/04): watcher re-armed 16:21 (b6lbxxb2h; 16:21:34 "controls: ai", routine).
- 16:21 (12/04): flagged to AI control: ONE_20261204_1550.log schedule text still says "laser 2.0 A = ~200 mW" for the 50 mW realigned series (risk of mislabelled npz notes). Current x drive chirps 16:18:45-16:21:35.
- 16:22 (12/04): AI control 16:22: xe_one note fixed 16:20 ("~50 mW push (Lucas realigned the IR 12-04 ~15:40 ...)"), live from the next file; one_xe1x_d107um_20261204_162148.npz (first 50 mW file) still carries "~200 mW" in its sched note -> recorded in the lab book as 50 mW realigned (update bullet in the realignment h4). Notion: no warnings.
- 16:31 (12/04): Analysis 16:30: 162148 (first 50 mW x, 107 um): lived 162 s (0.33 um/s, ~2.5x longer), 22 passes, 8 below 108 Hz (vs 2); G fits 96.8/20 at 102, 105.0/16 at 91, 115.1/17 at 77, 121.4/18 at 61, 125.0/10 at 41 (all good; x f0 vs size unchanged); big-sphere G peaks ~0.45x per V; no empty tail (borrowed empty invalid; asked AI control to extend chirps). Checked the fit csv and passes. Published image + h4 in the realignment h3 + At a glance trail. Notion: no warnings.
- 16:51 (12/04): watcher re-armed 16:51 (bqxs3061n; 16:51:37 "controls: ai"). Session-log 16:21-16:31: growth 80 bursts at 104 sizer, 68 um neighbour 80 s; target back to 112; G peaks 18-28 vs 47-55 mV per 60 Vpp; ambient 124.7 G 3.6/H 6.7, 112/154 < 1 mV; driver 16:31 with T 230 s (--plain-t), next y (ONE_20261204_1631.log). Published an update bullet in the 162148 h4. Notion: no warnings.
- 17:10 (12/04): Analysis 17:09 + session-log 17:01: 170106 (first 50 mW y, 92.7 um, 230 s, 89 s empty tail): lines unchanged (112 locked G 16.3/H 32.3; 124.7 ambient G 10.6/H 12.8); y clean only above ~128 Hz (70-43 um: H 31-69 mV, 5-8x empty); 93-73 um buried; H fits 119.3/127.5/130.0/132.0 at 88/77/63/45 (only 45 um passes the good flag - my note); ~3 Hz above 200 mW; suggestion y start ~75 um, x big. Checked the per-pass csv and fit flags. Published image + h4 + At a glance trail. Notion: no warnings.
- 17:21 (12/04): watcher re-armed 17:21 (bvsc7fmj4; 17:21:40 "controls: ai"). Session-log 17:09: driver ONE_20261204_1709.log: y target 85 sizer (~75 um rim), y band 90-150 Hz; x unchanged. Published an update in the 170106 h4. Notion: no warnings.
- 17:51 (12/04): watcher re-armed 17:51 (b321qktk4; 17:51:46 "controls: ai"). Session-log: 17:23 hold_watch 24 h horizon -> keepalive restarted it; 17:40 stall_min_um 105 -> 98 (at 50 mW x growths plateau at sizer 103-104, ~95 um rim, two hit the 80-burst cap); 17:47 x file one_xe1x_d98um_20261204_174659.npz (98 um rim, 63-66 um neighbour 80 s, chirps 17:42:55-17:46:45, tree 138.3-140.3 K warm). To publish with Analysis's verdict on 174659.
- 17:57 (12/04): Analysis 17:56: 174659 (x, 98 um, 50 mW): 139 s, 18 passes, 4 below 108; G fits 103.5/18.6 at 93, 114.4/17.1 at 80, 120.2/17.1 at 65, 124.6/12.1 at 46 (all good, checked); x beam-only pickup G 85-105 Hz 9.3 mV (5.4 before); new plain_sub view (readout/F minus own empty, complex): x textbook even in 108-128; y big-sphere peaks visible. Published 2 images + h4 (incl. 17:23 keepalive, 17:40 stall 105 -> 98) + At a glance trail. Notion: no warnings.
- 18:22 (12/04): watcher re-armed 18:21 (brldgyp3s; 18:21:49 "controls: ai"). Session-log 17:56 detail: /F reason (sphere shadows readout, F 0.9 vs 2.3 V; raw subtraction over-subtracts, flips phase); raw peaks 1.3-3.4x vs 5-10x new view; keep T 230 s. Published an update in the 174659 h4. No new files since 17:47. Notion: no warnings.
- 18:32 (12/04): Analysis 18:31 + session-log 18:23-18:31: 182312 (first small-start y, 76.6 um, 12 bursts/1.7 min; pair cleared 83 s; neighbour gone in 0.3 s): 10 clean H passes 72-38 um at 128-132 Hz, 5.4-10.4x empty; H fits 128.2/Q36 at 72, 130.4/28 at 63, 131.6/21 at 52, 131.5/14 at 39 (only 39 passes the good flag - my note); ~85 vs ~37 clean y passes/hour (small vs big start). Driver ONE_20261204_1823.log adds plain z at 1.5 +- 0.2 A (Lucas wants z again). Published image + h4 + At a glance trail. Notion: no warnings.
- 18:51 (12/04): watcher re-armed 18:51 (bkk3feax9; 18:51:52 "controls: ai", routine). No session-log entries after 18:31.
- 19:14 (12/04): Analysis 19:13 + session-log 19:04: 190420 (x, 98.9 um, 22 bursts/3.5 min, 61 um neighbour 112 s, tree 133.3-136.0): best x so far; 178 s, 6 passes below 108; G fits 108.0/20.7 at 88, 114.7/19.9 at 78, 120.3/17.8 at 65, 124.3/12.8 at 49 (good; a 103.5/20.9 at 96 um fit fails the flag - my note); three 50 mW x spheres agree within ~1 Hz; next z (plain 2-30-2, 1.5 +- 0.2 A). Published image + h4 + At a glance trail. Notion: no warnings.
- 19:22 (12/04): watcher re-armed 19:21 (bk55z59q9; 19:21:55 "controls: ai"). Told Analysis: its "**19:13**" log line calls the 95.5 um 190420 fit GOOD, but the fit csv has good=False (chi2r 2.03); lab book follows the csv.
- 19:22 (12/04): Analysis 19:22 confirms the csv (four GOOD; 95.5 um fails the flag); the "**19:13**" log entry was AI control's relay, merged two lines; Analysis corrected it in docs/session-log.md ("Corrected by Analysis 19:22"). Lab book already right; no trail needed.
- 19:52 (12/04): watcher re-armed 19:52 (bvrr42hab; 19:52:03 "controls: ai"). Session-log 19:47: first 50 mW z one_xe2z_d75um_20261204_194715.npz (74.7 um rim, plain 2-30-2 Hz P 20 s, 1.5 +- 0.2 A, chirps 19:43:48-19:47:08; 56 um neighbour 176 s at 0.5 A; tree 134.6-136.7). Waiting for Analysis. next y (small start).
- 19:56 (12/04): Analysis 19:55: 194715 (first 50 mW z, 75 um, 1.5 +- 0.2 A): clean, 100 % tracked; f_peak 10.9 -> 8.4 Hz at 77 -> 38 um, 4.4-7.4 um, Q 2.7 -> 1.3; overdamped < ~35 um; ~0.5 Hz lower than 200 mW (one file); push per A ~0.8x at 4.2x less power -> ~3x per mW; next z +-0.3 A; D no blanks. Checked the csv. Published image + h4 + At a glance trail. Notion: no warnings.
- 20:22 (12/04): watcher re-armed 20:22 (b24cf69nu; 20:22:09 "controls: ai"). Session-log 19:55: 194715 vs law -0.65/-0.40 Hz (200 mW -0.23/+0.29); push 25-37 vs 34-41 um/A; driver ONE_20261204_1955.log z at +-0.3 A. Published an update bullet in the 194715 h4. Notion: no warnings.
- 20:34 (12/04): Analysis 20:33 + session-log 20:27: 202722 (small-start y, ~68 um rim, 12 bursts, pair 147 s; neighbour gone 0.2 s): 7 clean passes 65-43 um at 129-132 Hz, 6-10x; H fits 130.8/26 at 60, 131.9/19 at 47.5, 131.9/9 at 31 (only the 31 um passes the good flag - my note); agrees with 182312 within ~0.5 Hz. Published image + h4 + At a glance trail. Notion: no warnings.
- 20:52 (12/04): watcher re-armed 20:52 (bpezte21k; 20:52:12 "controls: ai"). Session-log 20:33: pair wait 147 s cost 72 -> 65 um (~51 clean passes/h); y target 85 -> 90 sizer; driver ONE_20261204_2033.log. Published an update on the 202722 Next bullet. Notion: no warnings.
- 21:19 (12/04): Analysis 21:19 + session-log 21:07: 210747 (x, 106.1 um, 21 bursts, 45 um neighbour 9 s, tree 131.5-134.4 coolest): 12 passes below 108 Hz; 7 good G fits 94.9/28 at 105 ... 123.7/14 at 50 (checked); no empty tail (outlived 230 s; borrowed empty to ignore); AI control asked to run until gone + 60 s; next z +-0.3 A. Published image + h4 + At a glance trail (first stamped 21:20, ahead of the clock; fixed to 21:19). Notion: no warnings.
- 21:22 (12/04): watcher re-armed 21:22 (bdy984eko; 21:22:14 "controls: ai"). Session-log 21:19: driver T 300 s for x/y (ONE_20261204_2119.log); idea for Lucas: stop at "gone + 60 s" by the sizer. Published an update on the 210747 Next bullet. Notion: no warnings. OPEN for Lucas: the gone+60 s stop rule.
- 21:52 (12/04): watcher re-armed 21:52 (bl2y4qq85; 21:52:20 "controls: ai", routine).
- 22:22 (12/04): watcher re-armed 22:22 (bn3564wdh; 22:22:26 "controls: ai"). Session-log 21:53: z skipped (sizer 103, 83+27 um neighbours; after 214 s at 0.5 A a 34 um one remained); z stays next; driver holding (P4 falling). Published an update on the 210747 Next bullet. Notion: no warnings.
- 22:29 (12/04): Analysis 22:27 + session-log 22:26-22:27: Lucas "show me the x spectra" / "why doesnt the frequency shift for y" -> y shifts only for big spheres (119.3 at 88.5, 128.2 at 72, flat 131.5-132 from 52 to 31 um); x levels off gently (~127); small-start y files sat in the flat part; ~111 Hz bump = drive-locked 112 Hz line. Lucas 22:26 "you should focus on y" (next_mode y always) and "get y working with bigger spheres" (AI plan big start 112 sizer, 100-140 Hz, P 10 s; Analysis advice 90-140 Hz, P 12.5 s, 2-pass stacking / joint drifting fit; more IR = only lever against both lines, Lucas's call). Published At a glance bullet + new h3 (2 images + h4). Notion: no warnings. OPEN for Lucas: more IR push (waveplate).
- 22:44 (12/04): Analysis 22:43 + session-log 22:31-22:43: 223157 (last 50 mW z, 98 um, +-0.3 A): clean 20 sweeps 101-50 um; 13.4/12.2 Hz at 100 um -> 10.1/8.9 at 55; 3.7-9.8 um; law up +0.16 / down -0.46; y_stack.py in the watcher. Lucas 22:32-22:34 "Yes, try ~100 mW": waveplate 65 -> 75 deg (x1.99 pick-off; scan 56-75 deg, min ~61-62), never homed; driver ONE_20261204_2234.log y only big start 90-140 Hz P 12.5 s T 300. Checked the 223157 csv. Published At a glance bullet + new h3 (2 images + 2 h4). Notion: no warnings.
- 22:52 (12/04): watcher re-armed 22:52 (b9damgx94; 22:52:28 "controls: ai", routine). No session-log entries after 22:43; driver ONE_20261204_2234.log holding catches (P4 flat/falling) since 22:34.
- 23:22 (12/04): watcher re-armed 23:22 (bsor3wuz4; 23:22:35 "controls: ai"). Session-log: 23:03 fill loop 24 h horizon -> keepalive restarted it (tree_fill_loop_20261204_2303.log, to ~23:03 12-05); 23:20 first 100 mW big-sphere y one_xe1y_d98um_20261204_232036.npz (97.9 um, 54 bursts, 82 um neighbour 145 s; 90-140 Hz P 12.5 s T 300; pick-off 0.200 at 0.85 A). Waiting for Analysis.
- 23:30 (12/04): Analysis 23:28: 232036 (first 100 mW, big-start y, 97.9 um): 16/17 single passes GOOD on H (own empty subtracted); median peak/noise ~12 vs 6.7 at 50 mW; pair means 116.3 at 94, 118.9 at 88, 121.8 at 81, 125.0 at 74, 127.7 at 65, 129.5 at 56, plateau 129.9 below ~50 (checked from the ystack csv); Q ~40 -> ~10; ~2 Hz below 50 mW at small sizes (tentative); no drop below 108 at 96 um (116.5); up/down +-0.9 Hz sweep lag. Published 2 images + h4 + At a glance trail. Notion: no warnings.
- 23:30 (12/04): AI control 23:31 milestone (big-sphere y works; why: readout lines do not grow with push, the sphere response does; 4-pass joint ~16). Added a "why it works" bullet to the 232036 h4 (joint4 peak/noise 10.6-24.0 from the csv). Notion: no warnings.
- 23:52 (12/04): watcher re-armed 23:52 (bn97l5wlw; 23:52:42 "controls: ai"). Session-log 23:28: y<108 would need d ~112-115 um; same-direction stacks biased by sweep lag; gone at +110 s (186 s empty) -> driver T 200 s (ONE_20261204_2329.log). Published an update bullet in the 232036 h4 (first stamped 23:53, ahead of the clock; fixed to 23:52). Notion: no warnings.
- 00:15 (12/05): Analysis 00:14 + session-log 00:02: 000249 (second 100 mW y, 106.5 um, 50 bursts; 51 um neighbour gone ~0.4 s after OPEN): 19/20 good, median 11.7; pair means 111.2 at 104 ... 130.0 at 42 (checked from the ystack csv); agrees with 232036 within ~0.4 Hz; y<108 needs d >~ 110 um; watcher bug after midnight fixed + re-tracked. Published image + h4 in the 12/04 100 mW h3 + At a glance trail (night stays on 12/04). Notion: no warnings.
- 00:22 (12/05): watcher re-armed 00:22 (b1msshi9w; 00:22:45 "controls: ai", routine). No session-log entries after 00:14; driver holding (P4 falling) since 00:03.
- 00:52 (12/05): watcher re-armed 00:52 (bl7dxzvbf; 00:52:51 "controls: ai"). Session-log 00:41: 100 mW y #3 one_xe2y_d130um_20261205_004029.npz (rim 129.7 um from the centre-x cubic, above calibrated range, probably high; sizer 103; 50 um neighbour 37 s; T 200 s; empty tail unknown). Waiting for Analysis.
- 00:55 (12/05): Analysis 00:54 + session-log 00:41-00:54: 004029 (y, 131 um by track; driver cubic 129.7 above range, sizer 103 wrong): y below the band, 100.9 Hz at 129 um, <108 above ~112 um, ~0.45 Hz/um 130-90 um, Q 31-37, flat ~130 below ~55; 0.2-1.1 Hz above the first two (cooler tree?); no empty tail -> borrowed 000249 (justified); 30/32 borrowed, 32/32 raw (checked, pair means agree); advise T 280-300 s for >= 120 um starts. Published image + h4 + At a glance trail. Notion: no warnings.
- 00:56 (12/05): AI control summary of the settled big-sphere y topic; driver T 300 s since 00:55. Added an update + a sum-up bullet to the 004029 h4 (first stamped 00:57, ahead of the clock; fixed to 00:56). Notion: no warnings.
- 01:23 (12/05): watcher re-armed 01:22 (bbhw1qb5l; 01:22:58 "controls: ai"). Driver ONE_20261205_0055.log (T 300 s): cycle 1 waiting at 0.85 A for a 74 um neighbour (01:22). Nothing new to publish.
- 01:40 (12/05): Analysis 01:39 + session-log 01:30-01:39: 013014 (fourth 100 mW y, 106.2 rim / 108.4 track, T 300 s, own empty 156.5 s): 20/21 good, peak/noise 10.3; pair means 111.1 at 104 ... 130.4 at 50 (checked); overlay -0.52/-0.05/+0.38/+0.02 Hz -> CORRECTION: 004029 "colder tree?" withdrawn (trail on the 004029 bullet). Published image + h4 + At a glance trail. Notion: no warnings.
- 01:53 (12/05): watcher re-armed 01:53 (bvge1zy51; 01:53:01 "controls: ai"). Session-log 01:40-01:44: next_mode x for one ~100 mW file (power comparison; test whether more push cleans x above 108 Hz), back to y after; Analysis y_stack handles x; 50 mW x reference: 82/93 good, 40 pair means 32-106 um within 0.18 Hz rms (94.8 at 106 ... 124.8 at 45). Published an update bullet in the 013014 h4. Notion: no warnings.
- 02:20 (12/05): Analysis 02:19 + session-log 02:10: 021001 (x ~100 mW, 90.3 rim / 93.1 track): G singles 21/22 good, peak/noise 28.5 vs 14-16 at 50 mW; clean through 108-128 with own empty; x lower than 50 mW: -0.5 (81-89 um) ... -2.5 Hz (35 um) (my refit of x_pairs_power.csv reproduces -0.48 ... -2.47); y likewise (~2 Hz plateau) -> do not pool. Published 2 images + h4 + At a glance trail (first stamped 02:21, ahead of the clock; fixed to 02:20); then AI control 02:2x: next 3 more big-start x at 100 mW then alternate x/y (added as a Next bullet). Notion: no warnings.
- 02:23 (12/05): watcher re-armed 02:23 (bdn10ly7k; 02:23:03 "controls: ai", routine). Session-log through 02:19 already published; driver holding (P4 falling) since 02:10.
- 02:23 (12/05): Analysis 02:23 power_shift_xy: x -0.5 (85+) -0.6 (70-85) -0.85 (55-70) -1.2 (40-55) -2.5 (<40); y -0.55 -0.7 -1.3 -1.7 (4 spheres, +-0.5). My note: 232036 sits ~1 Hz below the other three in y in the csv. Published image + short h4. Notion: no warnings.
- 02:53 (12/05): watcher re-armed 02:53 (b3xvfgeeu; 02:53:10 "controls: ai"). Session-log 02:23 (power-shift medians, already published) + 02:50: x #2 at 100 mW one_xe3x_d93um_20261205_025052.npz (93.3 um rim; a ~50 um separate neighbour outlasted the 210 s wait -> driven with a 49 um neighbour present; tree 132.4-136.0). Waiting for Analysis.
- 03:12 (12/05): Analysis 03:11: 025052 (second 100 mW x, 96 um track; neighbour gone before chirps): G 23/25 good, peak/noise 27; shifts -0.6..-0.9 (57-83), -1.0 (50), -1.5 (43), -3.6 (35); agrees with sphere 1 within 0.1-0.2 (83-43); bins x -0.3/-0.7/-0.8/-1.2/-3.0, y -0.6/-0.8/-1.3/-1.75 (my recompute matches; my note: >85 um the spheres differ ~0.3, at 35 um ~1 Hz). Method fix: per-pass median sizing; all re-run, no verdict changed. Published image swap + caption + 2 update bullets in the power-shift h4. Notion: no warnings.
- 03:23 (12/05): watcher re-armed 03:23 (bptfwqala; 03:23:13 "controls: ai"). Session-log through 03:11 published (50 mW x fit rms 0.18 -> 0.16 after the sizing fix - minor). Driver growing x #3 (115 um at burst 17, fusing a 62 um neighbour).
- 03:45 (12/05): Analysis 03:44 + session-log 03:31: 033141 (third 100 mW x, 89.9 rim / 93 track; 60-62 um neighbour 133 s): G 24/24 good, peak/noise 29 (checked 28.8); shift -0.5..-0.7 (62-86), -0.9 (50-56), -1.1 (43), -2.2 (36); 3 spheres within ~0.2 Hz 86-50 um; x bins -0.3/-0.6/-0.8/-1.1/-2.5 (checked; my note: its 89 um pair +0.05, so >85 scatter +0.05..-0.55). Published image swap + caption + update bullet in the power-shift h4. Notion: no warnings.
- 03:53 (12/05): watcher re-armed 03:53 (b1u4ukoyc; 03:53:15 "controls: ai", routine). Session-log through 03:44 published; driver holding (P4 falling) since 03:32.
- 04:23 (12/05): watcher re-armed 04:23 (buczk68tb; 04:23:23 "controls: ai"). Session-log 04:02-04:16: alternate x/y at 100 mW from cycle 6; Analysis: firming the y power shift needs more 50 mW y (waveplate back to 65 deg for a few big-start y) = Lucas's call (offer in the morning summary); most valuable at 100 mW: y starts >= 115 um, spheres followed to <= 40 um. x #4 one_xe5x_d119um_20261205_041652.npz (118.9 um rim, biggest x; a 70 um neighbour remained after 210 s -> driven anyway). To publish with Analysis's verdict. OPEN for Lucas: 50 mW y top-up (waveplate 65 deg).
- 04:34 (12/05): Analysis 04:32 + session-log 04:16: 041652 (fourth 100 mW x, 121 track / 118.9 rim; 70 um neighbour stayed to ~+74 s, passes 1-11 flagged but clean): first 100 mW x above the 50 mW range (89.9 @ 113, 92.6 @ 108, 96.0 @ 103; slope -0.68 vs -0.69 at 50 mW, ~0.6 Hz lower); shift -0.5 (99-103) .. -2.9 (35); x bins (4 spheres) -0.5/-0.67/-0.8/-1.08/-2.7, y -0.58/-0.76/-1.32/-1.75 (my recompute matches; G 28/29 good, peak/noise 20). Published image swap (r4) + caption + 3 bullets (041652, slope, plan incl. the 50 mW y top-up as open for Lucas) + 033141/041652 files in the power-shift h4. Notion: no warnings.
- 04:53 (12/05): watcher re-armed 04:53 (bp9x9gjcd; 04:53:26 "controls: ai", routine). Nothing new in the session-log since 04:32; next cycle is y at 100 mW.
- 05:12 (12/05): Analysis 05:10 + session-log 04:5x-04:56: 045623 (fifth 100 mW y, 106.1 rim / 108.9 track, one droplet; 63 um neighbour went in 147 s): H 28/30 good, peak/noise 12.7 (checked); overlay +0.03 Hz, 0.33 rms on the other four (my deg-4 check +0.07, 0.33); five within -0.53..+0.32; y bins (5 spheres) -0.5/-0.87/-1.27/-1.48 (checked). Process: from 04:56 big y (rim >= 112 um, not touching) driven through a neighbour; Analysis caps flagged passes below the neighbour's mode; 330 s for >= 125 um. Published: power-shift image swap (r5) + caption + headline trail + y bullet; new h4 045623 with y_pairs_100mw_r4; glance trail on "About 100 mW". Notion: no warnings.
- 05:23 (12/05): watcher re-armed 05:23 (bdra1wx44; 05:23:30 "controls: ai", routine). Nothing new in the session-log since 05:10; next cycle is x (cycle 7).
- 05:54 (12/05): watcher re-armed 05:53 (b6v5og1tg; 05:53:38 "controls: ai", routine). Analysis 05:53 + session-log 05:39: 053907 (fifth 100 mW x, 106.5 track / 103.5 rim, one droplet; 64 um neighbour went in 144 s): G 28/28 good, peak/noise 25 (checked); five x within -0.25..+0.17 (rms 0.07-0.28; my LOO deg-4 -0.25..+0.19); shift -0.2 (100-103) .. -2.23 (36); x bins (5) -0.5/-0.64/-0.8/-1.14/-2.5, y unchanged (checked). Published: power-shift swap (r6) + caption + headline trail + bullet + files; x_pairs_power swap (r2) + caption trail in the 021001 h4; glance trail. Notion: no warnings. Next cycle y (first eligible for drive-through).
- 06:23 (12/05): watcher re-armed 06:23 (bx4osq24e; 06:23:40 "controls: ai", routine). Session-log 06:18: y #6 one_xe2y_d114um_20261205_061827.npz = the FIRST drive-through (rim 114.2, 63 um neighbour not touching; OPEN 06:13:10). Waiting for Analysis verdict before publishing.
- 06:44 (12/05): Analysis 06:42 + session-log 06:18-06:42 + AI control's 02:19-06:42 summary: 061827 (first drive-through y, 117 track / 114.2 rim, 63 um neighbour fused ~73 s): 10 flagged passes capped < 120 Hz (cap effect <= 0.16 Hz; flagged -0.16 vs clean +0.14); my check: all 10 flagged GOOD, H 36/38, peak/noise 13.9; y 107.2 Hz at 113.7 um on its own empty; six y spheres -0.54..+0.32 (my LOO; 061827 +0.06). y bins (6) -0.64/-0.76/-1.25/-1.23 (checked). T 330 s from 115 um (driver 06:42). y_stack narrow rule 2.5 -> 2.2 Hz. Published: power-shift swap (r7) + caption + headline trail + bullet with the x/y shift table; new h4 061827 with y_pairs_100mw_r5; glance trail. First attempt: the h4 insert missed on "04\:5x-05\:10" (escaped colons), retried OK. Notion: no warnings after retry.
- 06:53 (12/05): watcher re-armed 06:53 (b1qut5si4; 06:53:42 "controls: ai", routine). Nothing new in the session-log since 06:42; next cycle x.
- 07:17 (12/05): Analysis 07:16 + session-log 07:05: 070506 (sixth 100 mW x, touching pair fused ~0.8 s after OPEN, before the chirps; track 85.0 -> 89.3, absorbed ~46 um; nothing flagged): G 20/21 good, peak/noise 26 (checked); +0.06 Hz vs the other five (my LOO +0.03; all six -0.25..+0.17); x bins (6) -0.48/-0.60/-0.80/-1.16/-2.4 (checked). Published: power-shift swap (r8) + caption + 2 bullets after the table (table keeps the 5-sphere x, labelled) + files; x_pairs_power swap (r3) + caption trail; glance trail. Notion: no warnings.
- 07:23 (12/05): watcher re-armed 07:23 (bch6jwcep; 07:23:44 "controls: ai", routine). Nothing new in the session-log since 07:16; next cycle y.
- 07:53 (12/05): watcher re-armed 07:53 (bif57henf; 07:53:47 "controls: ai", routine). Session-log 07:42: y #7 one_xe2y_d114um_20261205_074242.npz = second drive-through (rim 114.6, 70 um neighbour not touching; T 300 just under the 115 line; cold tree, empty tail may be short). Waiting for Analysis verdict.
- 08:02 (12/05): Analysis 08:00 + session-log 07:42: 074242 (second drive-through y, 117.3 track / 114.6 rim, 70 um neighbour gone ~81 s): 11 flagged, cap <= 0.3 Hz, 10/11 GOOD (checked); H 33/35, peak/noise 12.9 (checked); y 107.2 at 114.1 um; within 0.4 of 061827 (my interp -0.24..+0.53); +0.09 vs six (my LOO +0.13; seven -0.55..+0.28); y bins (7) -0.65/-0.70/-1.25/-1.23 (checked). Empty tail 68.6 s, lived 227 s; Analysis agreed T-330 line at 112 um (driver ONE_20261205_0801.log; AI control's log entry not yet written - confirm). Published: power-shift swap (r9) + caption + y bullet; new h4 074242 with y_pairs_100mw_r6; glance trail. Notion: no warnings. From 09:00 new entries go to a new 12/05/2026 h2.
- 08:24 (12/05): watcher re-armed 08:23 (bwzgb55ti; 08:23:50 "controls: ai", routine). Session-log 08:01 confirms T-330 from 112 um (driver ONE_20261205_0801.log); fills creeping 483 -> 507 s since 02:20 (AI control: dewar slowly lower? hypothesis). Published as a trail on the 074242 h4 bullet. Next cycle x.
- 08:44 (12/05): Analysis 08:43 + session-log 08:27: 082746 (seventh 100 mW x, 98.7 track / 96.1 rim; 47 um neighbour fused 19 s into the sweeps, 3 flagged, no cap on G): G 26/26, peak/noise 26.4 (checked); -0.04 vs the other six (my LOO -0.01; seven -0.23..+0.13); first pair +0.3 Hz (early-pass scatter); x bins (7) -0.46/-0.64/-0.78/-1.21/-2.5, y (7) unchanged (checked). Fills 483 -> 514 s since 02:20. Published: power-shift swap (r10) + caption + 3 bullets + files; x_pairs_power swap (r4) + caption trail; glance trail. Notion: no warnings. Still 12/04 h2 (before 09:00).
- 08:53 (12/05): watcher re-armed 08:53 (b66lpmshw; 08:53:52 "controls: ai", routine). Nothing new in the session-log since 08:43; next cycle y. From 09:00 new entries go to a new 12/05/2026 h2 (date-only).
- 09:24 (12/05): watcher re-armed 09:23 (bmizka075; 09:23:54 "controls: ai", routine). Session-log 09:08: y #8 one_xe2y_d104um_20261205_090843.npz (drive-through NOT taken: rim 108.5 < 112; 50 um neighbour went in 40 s; rim 103.8 at the drive; OPEN 09:03:26). Waiting for Analysis verdict; it goes in a NEW 12/05/2026 h2 (after 09:00).
- 09:25 (12/05): Analysis 09:24 + session-log 09:08: 090843 (eighth 100 mW y, 106.8 track / 103.8 rim; drive-through not taken at 108.5 < 112; 50 um neighbour went in 40 s; one droplet): H 30/32, peak/noise 12.9 (checked); -0.10 vs seven (my LOO -0.09; eight -0.52..+0.29); y bins (8) -0.65/-0.74/-1.25/-1.24, x (7) unchanged (checked). Published: NEW 12/05/2026 h2 (verified top level, after the 12/04 h2) with At a glance + h3 "y and x at ~100 mW, continued" + power_shift r11 + y_pairs r7 + h4 090843; 12/04 power-shift caption trail "continued on 12/05". Notion: no warnings.
- 09:54 (12/05): watcher re-armed 09:53 (bdujex8ml; 09:53:58 "controls: ai", routine). Session-log 09:27: LN2 09:15:38 fill capped at 12 min, probe flat 0.789 V (< 1.0); fills 441 -> 514 s since midnight; one capped = suspect, two = dry; AI pushed one notification to Lucas; driver holds until tree <= 137 K. Published: 12/05 glance bullet + h3 "The LN2 supply dewar may be running dry" (suspicion, not confirmed). Notion: no warnings.
- 09:55 (12/05): AI control 09:5x summary + session-log 09:55: LN2 dewar DRY (09:42:46 fill also capped, probe 0.815 V; tree 150 K rising); no second notification; P4 climbs ~15-20 min after ~09:15, liquid gone ~130 min; driver holds; P4 > 1180 -> driver exits, park_after_one stops fills and ramps heaters to all-gas park (173/171.5/173.5, 0.3 K/min). Data-taking paused after 090843; 100 mW set x 7 / y 8 (2 drive-throughs). Published: LN2 h3 update bullets + heading "; dry by 09:55" + glance trail; x7/y8 shift table in the 12/05 100 mW h3. Notion: no warnings.
- 09:59 (12/05): Analysis 09:56 settled topic (summary_100mw_xy.md) published on "Xenon trapping (11/28-)": B9 + B10 at the top of The best plots (labelled "(Update 12/05 09:59) After my IR realignment ... (R4)"); new "## R4: the IR realigned, then about 100 mW of push (12/04 ~15:40 -> 12/05 09:55)" with one paragraph + h4 R4M1 (F1 y 232036, F2 x 021001; tables: passes, y and x vs size, shift with per-sphere ranges; drive-through; open items; method; my checks; files). R3 heading "-> now" changed to "-> 12/04 ~15:40" with an update trail recording the old heading. My checks: totals 170/175 x, 212/225 y (004029 borrowed; 214 on own); bin medians + per-sphere ranges recomputed; y 100.9 @ 129 = 00:55 fit, current pair means 101.5 @ 127.6. Verified by fetch: R4 at top level after R3M9, B9/B10 before B7. NOT on the page: the 50 mW-specific topics (y levels off below 55 um, 50 mW z, readout lines) and the 200 mW series (12/03 11:22-12/04 15:40) - no settled topic sent yet. OPEN for Lucas: the 50 mW y top-up (waveplate 65 deg); naming 12/02-12/05.
- 10:01 (12/05): Analysis 10:00 confirmed my catch: 100.9 @ 129 / 104.4 @ 120 are 004029 pair means with NO empty subtraction (00:54 run); figure/csv use borrowE (000249 empty): 101.5 @ 127.5, 104.2 @ 122; summary_100mw_xy.md corrected. Published: Xenon page R4M1 y table cells -> 127.5/122 and 101.5/104.2 + "(Corrected 12/05 10:01 ...)" bullet recording the old values; my-checks bullet corrected (difference = subtraction, not sizing); lab book 12/04 004029 h4 y-f0 bullet update trail. Notion: no warnings.
- 10:24 (12/05): watcher re-armed 10:24 (botdadp99; 10:24:00 "controls: ai", routine). Session-log 10:09: driver ended (no cold tree with the dewar dry); park_after_one: fill loop stopped, heaters ramp to all-gas park 173/171.5/173.5 at 0.3 K/min; no pneumatics/LN2. Restart after a dewar swap at Lucas's word. Published: LN2 h3 update bullet + Files + glance trail (12/05 h2). Notion: no warnings.
- 10:54 (12/05): watcher re-armed 10:54 (bb6qbyaf2; 10:54:03 "controls: ai", routine). Nothing new in the session-log since 10:09 (parked; waiting for a dewar swap).
- 10:57 (12/05): AI control 10:5x note + session-log ~10:57: all gas - P4 1082 (09:42) -> 1229 (10:27, +11/min) -> 1251 (10:32) -> 1253.5 (10:48) -> 1254.1 (10:57), ~0.07 mbar/min for 10 min (passes the <=0.1/10 min rule); plateau ~1254 (earlier 1256-1269); walls 174.0 -> 174.4 K drifting above park, heaters 0 %. Restart = fresh dewar + fill loop + ~80 min cool-down + film, at Lucas's word. Published: LN2 h3 2 bullets + Files + glance trail (12/05 h2). Notion: no warnings. (First stamped 10:58, seconds ahead of the clock; fixed to 10:57 in Notion and here.)
- 11:24 (12/05): watcher re-armed 11:24 (b1yd7jiks; 11:24:07 "controls: ai", routine). Nothing new in the session-log since ~10:57 (parked all gas; waiting for a dewar swap).
- 11:54 (12/05): watcher re-armed 11:54 (busubwanl; 11:54:10 "controls: ai", routine). Session-log 11:28: Lucas to Analysis "show me a summary of all the sphere caught since we realigned things yesterday" -> sphere_census (25 grown, 24 driven: 11 x / 11 y / 2 z; 9 at 50, 15 at 100 mW; 1 z skipped; neighbours: 17 cleared in wait, 5 outlasted, 2 drive-through - my count of the md table agrees). Published: 12/05 glance bullet + h3 with the census figure. Notion: no warnings.
- 12:24 (12/05): watcher re-armed 12:24 (bi33amias; 12:24:14 "controls: ai", routine). Nothing new in the session-log since 11:28 (parked all gas; waiting for a dewar swap).
- 12:54 (12/05): watcher re-armed 12:54 (bjmkrcl3c; 12:54:17 "controls: ai", routine). Session-log 12:53 park check: P4 1267.1, +~7 mbar/h (walls ~1 K/h, ~7.3 mbar/K); BD3 blew at ~2.1-2.3 bar abs on 11-05 = days away; P4 watch alarms > 1300 (~17:30 at this rate). Published: LN2 h3 bullet + Files (12/05 h2). Notion: no warnings.
- 13:24 (12/05): watcher re-armed 13:24 (bfi5uy0x2; 13:24:20 "controls: ai", routine). Nothing new in the session-log since 12:53 (parked all gas; waiting for a dewar swap).
- 13:54 (12/05): watcher re-armed 13:54 (b0urfdmo3; 13:54:25 "controls: ai", routine). Nothing new in the session-log since 12:53 (parked all gas; waiting for a dewar swap).
- 14:24 (12/05): watcher re-armed 14:24 (bw4owwsw4; 14:24:29 "controls: ai", routine). Nothing new in the session-log since 12:53 (parked all gas; waiting for a dewar swap).
- 14:54 (12/05): watcher re-armed 14:54 (by66dd57d; 14:54:35 "controls: ai", routine). Nothing new in the session-log since 12:53 (parked all gas; waiting for a dewar swap).
- 15:24 (12/05): watcher re-armed 15:24 (bv6fbazce; 15:24:40 "controls: ai", routine). Nothing new in the session-log since 12:53 (parked all gas; waiting for a dewar swap).
- 15:54 (12/05): watcher re-armed 15:54 (bh7oq980p; 15:54:43 "controls: ai", routine). Nothing new in the session-log since 12:53 (parked all gas; waiting for a dewar swap).
- 16:24 (12/05): watcher re-armed 16:24 (b8dq3dw11; 16:24:47 "controls: ai", routine). Nothing new in the session-log since 12:53 (parked all gas; waiting for a dewar swap).
- 16:54 (12/05): watcher re-armed 16:54 (bwo9243mt; 16:54:50 "controls: ai", routine). Nothing new in the session-log since 12:53 (parked all gas; waiting for a dewar swap).
- 17:25 (12/05): watcher re-armed 17:24 (bcgj630fu; 17:24:53 "controls: ai", routine). Session-log 17:24 corrects 12:53: walls ~201 K (not ~175), +~4 K/h since 10:42; P4 1252 -> 1293 over ~27 K = ~1.5 mbar/K (not 7.3; gas mostly at room T outside the cube); full warm-up -> ~1430 mbar, far below BD3 ~2.1-2.3 bar; hold_watch restarted 17:23 (24 h horizon), alarms > 1450 mbar or > 15 mbar per ~28 min. Published: correction trail on the 12:54 LN2 bullet + Files (12/05 h2). Notion: no warnings.
- 17:55 (12/05): watcher re-armed 17:54 (bua9vt2bb; 17:54:57 "controls: ai", routine). Session-log 17:31: Lucas "dewar has been changed"; fill loop restarted (tree_fill_loop_20261205_1731.log, same args); first fill 17:32:25 -> 17:41:23, probe 1.022 V in 535 s (tree 197 K at start). Heater setpoints stay at park until Lucas says to restore the operating ones (168.8/167.61/169.61); then ~80 min cool-down, film check, driver restart. Published: LN2 h3 heading "; swapped at 17:31" + 2 bullets (args quoted verbatim) + Files + glance trail. Notion: no warnings. OPEN for Lucas: restore operating setpoints.
- 18:25 (12/05): watcher re-armed 18:25 (bv13oclsn; 18:25:01 "controls: ai", routine). Nothing new in the session-log since 17:41 (fill loop running; setpoints at park pending Lucas).
- 18:55 (12/05): watcher re-armed 18:55 (bgz43m192; 18:55:04 "controls: ai", routine). Session-log 18:33: Lucas "Yes, restore and restart"; heaters+LN2 armed 17:31 (to 12-06 17:31); heater ramp 173/171.5/173.5 -> 168.8/167.61/169.61 at 0.3 K/min (~14 min); start walls 179-188 K, tree 148 K, P4 1279; next: condense (P4 < 1180), xecell film check, driver restart (last settings) + park_after_one. Published: LN2 h3 bullet + Files + glance trail (12/05 h2). Notion: no warnings. Setpoints item closed (Lucas restored them).
- 19:23 (12/05): AI control 19:2x note + session-log 19:00-19:22: xenon re-condensed (P4 1278 -> 1166 by 19:00 -> 1095 by 19:22; bottom warmest at 19:00, waited for it to settle); later fills 236-266 s; 19:22 operating state (walls 169.1/168.3/169.3, bottom coldest; tree 129 K; xecell coldest condensate 166.3 K, ~11 mmol rough); driver restarted ONE_20261205_1922.log + runs/park_after_one_20261205_1922.log with the 08:01 settings, x first. Published: LN2 h3 heading "; running again at 19:22" + 2 bullets + Files + glance trail. Notion: no warnings. New 100 mW files from tonight go in the 12/05 h2 100 mW h3 (until 09:00 12/06).
- 19:25 (12/05): watcher re-armed 19:25 (bzmscaqq6; 19:25:07 "controls: ai", routine). Session-log: Analysis vs_100mw.py (new file vs last night's 100 mW curves; OFF if |mean| > 0.5 Hz x / 0.9 y); will check the first x and y after the warm-up + empty-trap readout lines; watcher until 22:00. To publish with the first verdict.
- 19:55 (12/05): watcher re-armed 19:55 (bpa4rffvw; 19:55:10 "controls: ai", routine). Session-log 19:46-19:51: first post-restart cycle skipped (tree wait ended at P4 1068.1 > 1058); ceiling made settable (P_START_MAX) and set to 1070 (ONE_20261205_1946), Analysis growth_table: 1070 start -> ~100-104 um at the fixed 1085 stop; reverted to 1058 (ONE_20261205_1949); dip_watch: first dip min 1052.7 (19:39:59); flag if > ~1050 for 2 cycles. Published: new h4 "The evening restart: a high post-fill dip skips the first cycle (19:46-19:51)" in the 12/05 100 mW h3 + glance trail. Notion: no warnings.
- 20:25 (12/05): watcher re-armed 20:25 (baatw21vi; 20:25:17 "controls: ai", routine). Session-log 20:25: cell settled; 20:02 fill tree-triggered (P4 1082), dip back to ~1046; first x since restart growing from P4 1049.6 (tree 125.45 K); next_mode y. Published: bullet in the evening-restart h4 + glance trail. Notion: no warnings.
- 20:56 (12/05): watcher re-armed 20:55 (bk7gio6rn; 20:55:23 "controls: ai", routine). Session-log 20:37-20:45: 203714 (first x after the swap, 83.5 track / 82.3 rim; ~35 um neighbour merged 0.5 s after OPEN): G 17/18, peak/noise 29.1 (checked); vs_100mw -0.49 Hz (borderline < 0.5): -0.95 @ 81, -0.82 @ 76, -0.55 @ 70, -0.3..-0.1 < 65; push ~15 % stronger (A 3.735 vs 3.20-3.38); empty lines +10-25 %; dip 1039.6. Published: image + h4 203714 + glance trail (12/05 h2). Notion: no warnings.
- 21:25 (12/05): watcher re-armed 21:25 (bhk2hxab2; 21:25:27 "controls: ai", routine). Session-log 21:18: first y after the re-condensation one_xe2y_d93um_20261205_211800.npz (rim 93.0; drive-through not taken at 104.5; 57-59 um neighbour went in 79 s; OPEN 21:12:43). Waiting for Analysis vs_100mw verdict; next = big-x check.
- 21:31 (12/05): AI control 21:3x topic + Analysis 21:30: 211800 (first y after warm-up, 93.3 track / 93.0 rim) vs_100mw +1.39 Hz (OFF, > 0.9): +0.57 @ 87 .. +1.5-1.85 @ 77-50; plateau 131.8-132.0 vs 129.9-130.3; spheres 2-3 um higher at same size (both files), tree same; x unchanged < 65 um; push +15 % would lower y; H 18/20 (17/20 _nb with pass 1 flagged), peak/noise 12.1 (checked). Decision: tonight = own series "post warm-up (12-05 evening)", not pooled. Published: new 12/05 h3 + image + h4 211800 + glance bullet + trail on the 203714 h4. Notion: no warnings. Next: cycle 3 big x.
- 21:32 (12/05): AI control + Analysis 21:31 CORRECTION: "spheres sit 2-3 um higher" overstated (last night spread -2.0..+1.2 um, ~±1.5, no link to f: +0.04 Hz/um y, +0.10 x; tonight -2.53 / -1.79 at the edge); height predicts -0.14 Hz vs +1.39 measured. Stands: y +1.4 Hz (4x 0.33 scatter), x unchanged < 65 um; cause open (field/geometry from the thermal cycle, or z/x position). Published correction trails: h3 heading + bold, 211800 height bullet (+ height_shift figure), glance sub-bullet, 203714 trail. Notion: no warnings.
- 21:34 (12/05): AI control + Analysis 21:33: z equilibrium moved: +6..+9 px (~5-7 um) along the slot at the same size vs all 15 of last night's files (85 um: 941.6 vs 932.4-936.2; 75: 909.3/910.2 vs 900.9-904.6; 65: 883.4/884.0 vs 876.3-880.6; 55: 867.3/867.9 vs 860.5-866.4); camera unmoved (notch 811.6 vs 807.5-815.4; pole edge 188.1-188.4 vs 186.9-189.7); sizing unaffected (rim 93.0 vs track 93.3). Hypothesis: different field curvature stiffens y; COMSOL (flat-ridge) = Lucas's call. Published: 2 bullets in the 211800 h4 + heading "; z moved, 21:33" + glance trail. Asked Analysis whether the centre-x sizer (sizer_cal, driver cubic) now reads ~2-2.5 um big. OPEN for Lucas: COMSOL y curvature vs z.
- 21:35 (12/05): Analysis 21:35 confirmed my sizer question: z offset present pre-OPEN (0.85 A): +8.4 / +8.1 px pre, +8.2 / +10.4 post (vs last night 0.6 px rms); driver centre-x cubic vs track: last night -1.2..-3.0 um (median -2.7, 14 files), tonight -0.3 (211800) / -1.2 (203714) -> ~+2 um bigger; drive-through 112, T-330 line, 112 growth target now trigger ~2 um smaller by track. Analysis told AI control (owns thresholds). Published: bullet in the 211800 h4 + correction trail on "size fits unaffected". Notion: no warnings.
- 21:55 (12/05): watcher re-armed 21:55 (bhfci55dq; 21:55:29 "controls: ai", routine). Session-log 21:35-21:36: driver restarted CLOSEUP_SHIFT_X 183 -> 175 (ONE_20261205_2135.log) to undo the 8 px z shift in the centre-x sizer; AI control: growth target (sizer blob size) unaffected, only drive-through + T-330 lines fired ~2 um early (Analysis 21:35 had included the growth target - noted AI control's view in the entry); Analysis check_new.py (4 per-file checks). Published: 2 bullets in the 211800 h4 + a correction trail on the 21:35 bullet (growth target not affected, per AI control). Notion: no warnings.
- 22:08 (12/05): AI control + Analysis 22:07: 215714 big-x check (96.6 track / 94.1 corrected cubic): vs_100mw -0.84 (OFF): -1.35 @ 92, -1.43 @ 88, -1.22 @ 83, -1.04 @ 78, -0.81 @ 72, -0.50 @ 66, -0.42 @ 58, +0.05 @ 50; unflagged passes; agrees with 203714; z offset +7.8 px persists; height -2.5; cubic-track -2.5 (fix works); G 20/21, peak/noise 27.2, 3 flagged (checked). Picture: y stiffer, x softer (big), z shifted ~6 um -> one change? (hypothesis, trap model/Lucas). Published: image + h4 215714 in the post-warm-up h3 + heading "; x softer too, 22:07" + glance trail. Notion: no warnings.
- 22:25 (12/05): watcher re-armed 22:25 (bl2izm63h; 22:25:32 "controls: ai", routine). Nothing new in the session-log since 22:07; next cycle y.
- 22:56 (12/05): watcher re-armed 22:55 (bbwgfo3av; 22:55:35 "controls: ai", routine). Analysis 22:45 + session-log 22:35: 223520 (second post-warm-up y, 93.1 track / 90.5 corrected cubic; 45 um neighbour outlasted the wait, merged 5.4 s in, pass 1 dropped --nb-drop): H 17/18, peak/noise 13.9 (checked); vs_100mw +1.32 (211800 +1.39; agree 0.3-0.5); z +8.2 px steady; height -1.3; cubic-track -2.6; push +16 % since 203714 yet y unchanged -> not the push; IR pick-off at 0.85 A creeping 0.187 -> 0.219. Published: image + h4 223520 in the post-warm-up h3 + glance trail. Notion: no warnings.
- 23:25 (12/05): watcher re-armed 23:25 (bi73ycha3; 23:25:40 "controls: ai", routine). Session-log 23:12: third post-warm-up x one_xe3x_d110um_20261205_231228.npz (biggest x since restart). Waiting for Analysis verdict.
- 23:56 (12/05): watcher re-armed 23:55 (bfcakupdg; 23:55:46 "controls: ai", routine). Analysis 23:27-23:55 + session-log: 231228 (third post-warm-up x, 113.0 track / 110.1 cubic): vs_100mw -1.04; plateau ~-1.6 at 84-109, ramp to -0.17 @ 59, +0.2-0.4 @ 41-52 (all 3 files); 3 x agree ~0.3; z +7.9 steady; G 29/30, peak/noise 24.0, 3 flagged (checked). postwarm_shift figure (sent to Lucas). 235321 (y, touching pair) drive video lost 202 of 321 s (11 gaps; 140 s at 90.7-230.9); 211800 lost 19 s; y_stack drops passes < 30 % tracked; 235321 verdict pending. Published: 2 images + h4 231228 + h4 "The close-up camera is stalling" + heading trail + glance trail. Notion: no warnings. Still 12/05 h2 until 09:00 12/06.
- 00:26 (12/06): watcher re-armed 00:25 (bmtygxxv4; 00:25:50 "controls: ai", routine). Session-log 23:57-00:02: frame loss = recorder, not camera (235321 captured 10030 / dropped 16814); D: SMR HDD (ST8000DM004) saturated (510 % at 23:56 during Analysis y_stack, which did not overlap the bad drives); Analysis watch_xe waits/suspends on driving.lock; Dropbox sync paused OK for 23:48 but overlapped 211800 at 21:12 -> dropbox_sync.py recording_now() holds on driving.lock (stale > 40 min), test added (12 passed), from 00:08; 235321 large gaps still unexplained (another D: reader or busy panel process); io_watch.py armed. 235321 verdict: partial (8 passes 64 -> 34 um), +1.12/+1.05 @ 58/50, H 11/11, peak/noise 12.8, z +7.6. Published: camera-stall h4 heading + bold correction trails + 4 bullets + Files; glance correction trail. Notion: no warnings.
- 00:56 (12/06): watcher re-armed 00:55 (b4280yqwl; 00:55:54 "controls: ai", routine). Session-log 00:30-00:40: recorder lost 71 % at 00:25 (7748 / 19205); io_watch: no other D: reader, the encoder output writes stall; D: ~1.1 s/write, 1.4 s/read, 4-5 IOPS, queue 12 (C: 0.8 ms); 1 Hz archive + Dropbox = steady load; driver 00:33 XS_DRIVE_FPS=30 for x/y (ONE_20261206_0033.log), z full rate; y_stack exit = later of track end and F recovery; 003018 (x #4, 90.3 um): 13/19 sized (all GOOD, checked), standard lag used, -1.43 Hz (-2.20 @ 85 .. -0.51 @ 53), ~0.6 more negative, LOW WEIGHT; fill 368 s. OPEN for Lucas: pause archive/Dropbox overnight? record to C: (panel change)? Published: 4 bullets + Files in the recorder h4; image + h4 003018; glance trail. Notion: no warnings.
- 01:26 (12/06): watcher re-armed 01:25 (b3j5oa158; 01:25:59 "controls: ai", routine). Session-log 01:10-01:14: 011046 (y #4 post warm-up, first 30 fps drive; 89.0 track / 86.7 cubic): recorder captured 9471 / dropped 4 -> the cap fixes the loss; H 16/16 sized, 14 GOOD, peak/noise 11.6 (checked); vs_100mw +1.12; z +9.2 px; y offset by time +1.39/+1.32/+1.1/+1.12 - possibly easing ~0.3 Hz in 4 h (inside scatter). Fill waited for the drive. Published: image + h4 011046 + glance trail. Notion: no warnings.
- 01:56 (12/06): watcher re-armed 01:56 (bi4j728if; 01:56:03 "controls: ai", routine). Session-log: x post-warm-up #5 small (rim 62.9 from a touching pair; OPEN 01:49:42; warm tree 138.4-141.1 K; fill deferred; restore took 44 s). Waiting for Analysis verdict.
- 02:06 (12/06): AI control 02:0x + session-log 01:57-02:04: series "post warm-up (12/05 evening)" closed at 02:00 (x 4 / y 4); 015528 no usable x (scope +32-35 s late, traced to the old Dropbox run restarting rclone 01:49:23; ended via pause/resume 01:59); 20 fps from 01:57 (ONE_20261206_0157.log). SUNDAY 02:00 Pi backup: snapshot stale, partial fill close refused, XV3 last seen OPEN (0.815 V), aicontrol disarmed 02:00:32; driver/park/hold_watch/fill loop stopped; Lucas pushed to press defaults ~02:17 and re-arm. Published: image + h4 "series closes" + new h3 "Sunday 02:00 Pi backup" + glance trail + new glance bullet (12/05 h2, before 09:00). Notion: no warnings. OPEN for Lucas: defaults + re-arm at ~02:17.
- 02:26 (12/06): watcher re-armed 02:26 (bi5c3jc25; 02:26:05 "controls: ai", routine - no Lucas action yet). Session-log 02:22: slow control back 02:22:11 (~22 min); XV3 closed but vessel filled to ~2.1 V (stayed open into the outage); tree 107.3 K; PIDs parked (SP 3 K, empty pv, 0 %), PVs frozen; walls 161.1/162.5/153.8 falling; P4 536-540 falling = xenon FREEZING; arms disarmed; Lucas pushed again; hold_watch restarted (runs/hold_watch_20261206_0222.log). Published: 2 bullets in the backup h3 + glance trail. Notion: no warnings. OPEN/URGENT for Lucas: defaults + re-arm heaters.
- 02:56 (12/06): watcher re-armed 02:56 (blw759884; 02:56:09 "controls: ai"). Nothing new in the session-log since 02:22; xenon freezing, PIDs parked, still waiting for Lucas to press defaults + re-arm.
- 03:26 (12/06): watcher re-armed 03:26 (b6smagcw1; 03:26:14 "controls: ai"). Nothing new in the session-log since 02:22; still waiting for Lucas (defaults + re-arm).
- 03:56 (12/06): watcher re-armed 03:56 (b3bjl34ja; 03:56:20 "controls: ai"). Nothing new in the session-log since 02:22; still waiting for Lucas (defaults + re-arm).
- 04:26 (12/06): watcher re-armed 04:26 (bh0dv67oh; 04:26:24 "controls: ai"). Nothing new in the session-log since 02:22; still waiting for Lucas (defaults + re-arm).
- 04:56 (12/06): watcher re-armed 04:56 (bnthty3r3; 04:56:29 "controls: ai"). Nothing new in the session-log since 02:22; still waiting for Lucas (defaults + re-arm).
- 05:26 (12/06): watcher re-armed 05:26 (bdv20afkv; 05:26:35 "controls: ai"). Nothing new in the session-log since 02:22; still waiting for Lucas (defaults + re-arm).
- 05:30 (12/06): AI control 05:2x note said "P4 1275 now"; hold csv shows P4 1445 at 05:29:20 and 1460.7 at 05:29:46, rising ~35-40 mbar/min (799 @ 05:20, 1125 @ 05:22, 1285 @ 05:25, 1402 @ 05:28), ~190 mbar above the 12/05 all-gas line (1254 @ ~175 K; 1293 @ 201 K; csv calibration matches 17:24). Sent AI control an urgent data check + PushNotification to Lucas (BD3 ~2.1 bar ~15-20 min away at this rate if it does not level). Guess (unchecked): extra gas cryopumped in while at 14 mbar. Touched nothing.
- 05:32 (12/06): AI control 05:2x topic + session-log 05:28: froze (walls 141.7/143.5/120.2 K, P4 ~14 at ~03:40), LN2 empty ~03:10, warm-up ~20 K/h (4-5x 12/05), triple point ~05:20; OVC turbo TMP T 90i error 106 at ~02:13 -> OVC likely soft; no LN2/heaters until Lucas checks the OVC. Published: figure + 4 bullets in the backup h3 + glance trail, incl. my P4 observation (1505 @ 05:31 rising 35-40/min, above the 12/05 all-gas line; AI control said 1275). First insert missed on escaped "02\:00-02\:22" (retried OK); fixed a line that attributed my alert to Lucas ("The Scribe alerted ..."). Monitor b5kdt2cf7 tracks P4 each minute.
- 05:32 (12/06): read-only GET Pi /api/state 05:32:14: p_xe_cube 1541.7; walls cal top 181.1 / bottom 179.5 / nozzle 174.3 (coldest); vessel base 176.6; primary bottle (Setra #2) 1474.4, backup (Setra #3) 71.1; pneumatics bottle/ballast/pump OPEN, control disabled; PIDs parked. Sent to AI control with a rough P_sat estimate (1.6 bar @ 174 K, 2.0 @ 180 K) - P4 may track the nozzle if liquid remains.
- 05:32 (12/06): AI control 05:33 CORRECTION (thanks to my catch): P4 not safe; follows P_sat of xenon at the ~172 K nozzle; ~250 mbar above the 12/05 all-gas line; BD2 15 psig ~2.0 bar abs reached ~05:48 on trend; arms off, only Lucas can cool (arm LN2 / open XV3); p4_guard.py running. Published correction trails (backup h3 bullet + glance). Pushed Lucas again 05:32 with the deadline. Told AI control. (First stamped 05:33 in Notion and here, seconds ahead of the clock; fixed to 05:32.)
- 05:38 (12/06): P4 1751.7 at 05:38:04 (+~35/min); third push to Lucas (~7 min to ~2.0 bar). No Lucas action seen; no new log lines.
- 05:46 (12/06): hold_watch STOPPED itself 05:45:19 ("Setra #4 2000.9 mbar true, outside 0-2000"). Pi /api/state 05:46:24: Setra #1 pegged 1766.04 (ceiling); Setra #2 (primary bottle) 1947.6 rising; walls cal 185.0/184.5/179.9; vessel base 181.4; PIDs parked. Told AI control; switched my monitor to Setra #2 via the Pi API (bk21gziv0). No burst-disk drop seen yet.
- 05:47 (12/06): AI control restarted hold_watch 05:46:43 with --p-hi 5000 (runs/hold_watch_20261206_0547.log): P4 2053 at 05:46:49, ~+30/min; no burst-disk drop, BD2 holds > 2.05 bar abs (1.5 barg ~2.5 bar abs rating may be real). Published one bullet in the backup h3 (first try missed on escaped "02:00-05:29"; retried OK).
- 05:52 (12/06): P4 2266 at 05:52:43 (+~36/min), inside the 2.1-2.3 bar range where BD3 blew on 11-05; ballast pneumatic OPEN. Fourth push to Lucas; told AI control. No drop yet.
- 05:56 (12/06): controls watcher re-armed (expired 05:56). P4 still rising.
- 06:00 (12/06): P4 ~2570 (csv), Setra #2 2463 at 06:00:44, still +~37/min; no disk burst; no Lucas action; no new AI control log since 05:33.
- 06:02 (12/06): P4 DROPPED at 06:02:37: 2647.2 (06:02:36) -> 2044 -> 1463 -> 1118 -> 1069 -> 1042 -> 1039 by 06:02:48; Pi 06:02:44 Setra #2 1066.9, Setra #1 1092.1 (off its ceiling); walls 190.3/189.0/185.6. Likely a burst disk at ~2.65 bar abs; cell probably open to the room. Pushed Lucas (5th), told AI control. Touched nothing.
- 06:03 (12/06): published the drop in the backup h3 (bullet + heading "; a burst disk likely blew at 06:02" + glance trail). Notion: no warnings.
- 06:05 (12/06): AI control confirmed burst disk at 06:02:37 (~2.65 bar abs; all gauges at the barometer 06:02:52-06:03:12; BD2 or BD3, not BD1; Lucas to say which). Published at its request the whole chain as an 8-point list at the top of the backup h3 (incl. the wrong 05:28 "safe" call and both sessions' push times) + figure r2 through the burst. Stopped my per-minute pressure monitor (pressure steady at the barometer); controls watcher biu1j99yn still running. OPEN for Lucas: which disk; isolate the cell (manual valves); OVC check.
- 06:26 (12/06): watcher re-armed 06:26 (br3nqu3si; 06:26:42 "controls: ai"). Nothing new in the session-log since the 06:02:37 entry. Cell open to the room after the burst disk; waiting for Lucas.
- 06:26 (12/06): Analysis 06:04: next xenon files = NEW FILL, not pooled with 12-04/05 100 mW or 12-05 post-warm-up until checked; Analysis idle. Published as a trail on chain point 8 (first stamped 06:27, seconds ahead of the clock; fixed to 06:26).
- 06:56 (12/06): watcher re-armed 06:56 (bgd77jbjv; 06:56:47 "controls: ai"). Nothing new in the session-log since 06:04. Cell open to the room; waiting for Lucas.
- 07:26 (12/06): watcher re-armed 07:26 (bsusqby86; 07:26:52 "controls: ai"). Nothing new in the session-log since 06:04.
- 07:57 (12/06): watcher re-armed 07:57 (buq1q8e3k; 07:57:01 "controls: ai"). Nothing new in the session-log since 06:04.
- 08:27 (12/06): watcher re-armed 08:27 (b4ugqmmmy; 08:27:06 "controls: ai"). Nothing new in the session-log since 06:04. From 09:00 new entries go to a new 12/06/2026 h2.
- 08:57 (12/06): watcher re-armed 08:57 (bngx0kbf4; 08:57:11 "controls: ai"). Nothing new in the session-log since 06:04.
- 09:27 (12/06): watcher re-armed 09:27 (bnlztdb6t; 09:27:16 "controls: ai"). Nothing new in the session-log since 06:04. A 12/06/2026 h2 will be opened with the first new entry after 09:00.
- 09:57 (12/06): watcher re-armed 09:57 (bi5pe3axu; 09:57:21 "controls: ai"). Nothing new in the session-log since 06:04.
- 10:27 (12/06): watcher re-armed 10:27 (bdmaofzf6; 10:27:25 "controls: ai"). Nothing new in the session-log since 06:04.
- 10:57 (12/06): watcher re-armed 10:57 (b90eiaebv; 10:57:30 "controls: ai"). Nothing new in the session-log since 06:04.
- 11:27 (12/06): watcher re-armed 11:27 (bde8o2816; 11:27:35 "controls: ai"). Nothing new in the session-log since 06:04.
- 11:57 (12/06): watcher re-armed 11:57 (bqfac4eiz; 11:57:40 "controls: ai"). Nothing new in the session-log since 06:04.
- 12:27 (12/06): watcher re-armed 12:27 (bm8p4uigv; 12:27:46 "controls: ai"). Nothing new in the session-log since 06:04.
- 12:57 (12/06): watcher re-armed 12:57 (bmud1l50p; 12:57:50 "controls: ai"). Nothing new in the session-log since 06:04.
- 13:27 (12/06): watcher re-armed 13:27 (bxdq3ax93; 13:27:55 "controls: ai"). Nothing new in the session-log since 06:04.
- 13:58 (12/06): watcher re-armed 13:58 (bvkhxg2ly; 13:58:00 "controls: ai"). Nothing new in the session-log since 06:04.
- 14:28 (12/06): watcher re-armed 14:28 (btfilihtv; 14:28:05 "controls: ai"). Nothing new in the session-log since 06:04.
- 14:58 (12/06): watcher re-armed 14:58 (bmzp8ay0c; 14:58:13 "controls: ai"). Nothing new in the session-log since 06:04.
- 15:28 (12/06): watcher re-armed 15:28 (b9r3xfox8; 15:28:18 "controls: ai"). Nothing new in the session-log since 06:04.
- 15:58 (12/06): watcher re-armed 15:58 (bbzf6i1av; 15:58:22 "controls: ai"). Nothing new in the session-log since 06:04.
- 16:28 (12/06): watcher re-armed 16:28 (bn36hf6q2; 16:28:28 "controls: ai"). Session-log 16:19: Lucas "Yes, analyse it" -> AI control asked Analysis why the cell held >2.1x the all-gas xenon; 4 hypotheses (cryopumped from a closed path; smaller volume; non-condensable gas via the OVC failure; 12/05 not all gas); cell at 16:16 walls ~283-285 K, at the barometer, OVC turbo faulted, arms off, LN2 closed. Published: NEW 12/06/2026 h2 (date-only, at the page end) with At a glance + h3 "Why the cell held more xenon on 12/06 (16:19)". Notion: no warnings. Still OPEN for Lucas: which burst disk; isolate the cell; OVC.
- 16:51 (12/06): AI control 16:5x + session-log 16:19-16:50 + Analysis 16:34/16:47: (1) xenon fed in 02:39-02:57 at a flat ~230 mbar from the 4 L line via the regulator, 53-95 mmol; 4 L gauge 51.18 bar -> 82 mbar; numbers fit the regulator side only -> 4 L bottle valve probably shut, bottle may still be full (Lucas to check); air/N2 ruled out; Setra #2 tracked P4 (path open). (2) cameras: side cam frost 02:57, melt 05:21, fog flash 06:02:38; top-down dark (laser 0.85 A). (3) the 02:00 fill ~15 min (PLC 920 s timer likely), Lucas quote on PLC autoclose; Sunday guard in runs/aic.py / full_fill.py / tree_fill_loop.py at Lucas's word. Published: why-h3 heading + 4 bullets + 2 images; new h3s "What the cameras saw" and "The 02:00 LN2 fill, and a Sunday guard"; glance trail + new glance bullet. Notion: no warnings. OPEN for Lucas: close the 4 L valve / check regulator; which disk (BD2/BD3, XV7?); OVC.
- 16:53 (12/06): session-log 16:52 + AI control: Lucas "was shut" (4 L bottle valve overnight) -> source = ~51 bar trapped between valve and regulator since the 11-27/28 refill (~50-100 mmol); bottle should still be full (~1.8 kg); lesson: opening and shutting the bottle valve re-traps ~50-100 mmol that feeds the cell below ~230 mbar. Published as update trails (why-h3 bullet + glance). Notion: no warnings.
- 16:59 (12/06): watcher re-armed 16:58 (b5hijn5yq; 16:58:30 "controls: ai"). Analysis 16:54-16:55 + AI control 16:55: vent closed - reservoir drops coincide with both P4 steps; slug 1 ~1.01 N0 (~93 mmol, V ~27-29 cm3); no feed after 02:57:10 (slow-feed allowance withdrawn -> correction trail); Grafana: no pneumatic state change 12/05 12:00-12/06 07:30 (states predate the restart -> correction trail); XB1-shut alternative ruled out. Published: 2 correction trails + closing bullet + reservoir figure in the why-h3. Notion: no warnings.
- 17:28 (12/06): watcher re-armed 17:28 (bp4ylrfqt; 17:28:36 "controls: ai"). Nothing new in the session-log since 16:55.
- 17:58 (12/06): watcher re-armed 17:58 (b75cp97va; 17:58:42 "controls: ai"). Nothing new in the session-log since 16:55.
- 18:28 (12/06): watcher re-armed 18:28 (bt47dxxxy; 18:28:47 "controls: ai"). Nothing new in the session-log since 16:55.
- 18:58 (12/06): watcher re-armed 18:58 (bwbiwswg2; 18:58:54 "controls: ai"). Nothing new in the session-log since 16:55.
- 19:29 (12/06): watcher re-armed 19:29 (b9tqt2uoi; 19:29:00 "controls: ai"). Nothing new in the session-log since 16:55.
- 19:59 (12/06): watcher re-armed 19:59 (b743bcm6c; 19:59:06 "controls: ai"). Nothing new in the session-log since 16:55.
- 20:29 (12/06): watcher re-armed 20:29 (bqlvoxprl; 20:29:13 "controls: ai"). Nothing new in the session-log since 16:55.
- 20:59 (12/06): watcher re-armed 20:59 (bw855ugve; 20:59:18 "controls: ai"). Nothing new in the session-log since 16:55.
- 21:29 (12/06): watcher re-armed 21:29 (bxhrp0ff7; 21:29:26 "controls: ai"). Nothing new in the session-log since 16:55.
- 21:59 (12/06): watcher re-armed 21:59 (bgo913d7a; 21:59:32 "controls: ai"). Nothing new in the session-log since 16:55.
- 22:29 (12/06): watcher re-armed 22:29 (b1dx4tk00; 22:29:37 "controls: ai"). Nothing new in the session-log since 16:55.
- 22:59 (12/06): watcher re-armed 22:59 (bwxot5ql1; 22:59:44 "controls: ai"). Nothing new in the session-log since 16:55.
- 23:29 (12/06): watcher re-armed 23:29 (bwi60g3d0; 23:29:50 "controls: ai"). Nothing new in the session-log since 16:55.
- 23:59 (12/06): watcher re-armed 23:59 (bwqf2n30a; 23:59:55 "controls: ai"). Nothing new in the session-log since 16:55.
- 00:30 (12/07): watcher re-armed 00:30 (bhak3808l; 00:30:01 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 01:00 (12/07): watcher re-armed 01:00 (bhayf7z4g; 01:00:08 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 01:30 (12/07): watcher re-armed 01:30 (bp2bmw2vh; 01:30:14 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 02:00 (12/07): watcher re-armed 02:00 (bzpfta217; 02:00:17 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 02:30 (12/07): watcher re-armed 02:30 (b8cbzvnfz; 02:30:19 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 03:00 (12/07): watcher re-armed 03:00 (b1aqdjk7n; 03:00:26 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 03:30 (12/07): watcher re-armed 03:30 (b0fng1cxi; 03:30:31 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 04:00 (12/07): watcher re-armed 04:00 (bsqi3mk5p; 04:00:37 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 04:30 (12/07): watcher re-armed 04:30 (bpu6w443p; 04:30:42 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 05:00 (12/07): watcher re-armed 05:00 (beekj2pjs; 05:00:48 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 05:30 (12/07): watcher re-armed 05:30 (b1v015dxp; 05:30:56 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 06:01 (12/07): watcher re-armed 06:01 (bhuia3l5k; 06:01:08 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 06:31 (12/07): watcher re-armed 06:31 (b9ljlj2tk; 06:31:21 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 07:01 (12/07): watcher re-armed 07:01 (b032mkmrx; 07:01:30 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 07:31 (12/07): watcher re-armed 07:31 (bb9pc7s35; 07:31:35 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 08:01 (12/07): watcher re-armed 08:01 (bpkcawd30; 08:01:42 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 08:31 (12/07): watcher re-armed 08:31 (bxy6mwtqq; 08:31:48 "controls: ai"). Nothing new in the session-log since 12/06 16:55. A 12/07/2026 h2 opens with the first new entry after 09:00.
- 09:01 (12/07): watcher re-armed 09:01 (bk258hsg4; 09:01:54 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 09:32 (12/07): watcher re-armed 09:32 (bbzpd0wae; 09:32:00 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 10:02 (12/07): watcher re-armed 10:02 (b35l4eibq; 10:02:07 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 10:32 (12/07): watcher re-armed 10:32 (bb0g530w3; 10:32:13 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 11:02 (12/07): watcher re-armed 11:02 (bp6g1t6di; 11:02:22 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 11:32 (12/07): watcher re-armed 11:32 (birj0msls; 11:32:28 "controls: ai"). Nothing new in the session-log since 12/06 16:55.
- 12:32 (12/15): Lucas (12/15) asked whether Notion has all the xenon data and plots up to the burst disk; the answer was "not fully", and on his "Yes, update it" the Scribe did this:
  - **Xenon page** (428f784aa31481d5b279fc13667e8415): new R3M10-R3M15 (200 mW sweeps, every other 200 mW file, noise against sweeps, the readout lines, droplet positions, 083353 + 090047), R4M2 (50 mW), R4M3 (every ~100 mW file's spectra + census), a new R5 (R5M1 trap change, R5M2 spectra, R5M3 backup/freeze/burst), best plots B11-B12, and update trails in the callout. Every run since 12/03 11:22 is now on the page; of the 184 earlier ones, about half are named only in the lab book.
  - **Lab book**: 22 plainsub figures (13 at ~100 mW, 9 after the warm-up) above their topics, an x gallery h4 in the 12/04 "About 100 mW" h3, a new 12/01 h3 for 083353 + 090047, and two bullets on 11/29 for 222428 + 224018. Checked by fetch: all 22 + 2 plots present, no earlier line removed.
  - Not named in the lab book, by design: the 8 first-night files (11/29 00:46-01:10, covered as a group), 200838 and 224733 (covered by time) and 003742 (an aborted IR scan).
  - Tip: a lab-book `notion-file-block://` image source can be pasted as-is into another page; Notion makes its own copy, so no re-upload is needed. If the page already holds that file it MOVES the existing figure instead, whichever page the source came from (B11 and B12 first took R5M2F3 and R5M1F1 with them); a second showing needs a fresh upload, as done for B11 and B12.
  - Still open for Lucas: which disk went (BD2 or BD3), the OVC, the 4 L regulator line before any pump-down, a 50 mW y top-up, naming 12/02-12/06, and whether the 12/10 close-up camera work gets a day entry.
- 13:04 (12/15): on Lucas's "Yes, add it", a 12/10/2026 h2 went in at the end of the lab book (cameras only, no xenon): the close-up (zelux-32943) losing its picture 16:58-19:53 and getting it back, and zelux-39311 on the panel 17:11-18:32. Sources: the 12/10 17:09 session-log entry, plus the 1 Hz archive for what came after the log stops at 19:50. There is no 12/07-12/09 or 12/11-12/15 heading; the 12/11-12/15 camera follow-up sits inside the 12/10 topic.
  - Open for Lucas: what brought the light back at 19:53:58 on 12/10 (not logged); the close-up has run at gain 0 since 12/12 14:39 (nearly black); its crop and um/px need checking before the next sphere.
  - 13:29 (12/15): closed, don't ask again. Lucas on the 12/10 camera question: "it doesnt matter - the system is offline". The lab-book entry stays as written (cause not known).
- 23:55 (12/15): corrected x/y droplet sizes put on the Xenon page (Analysis's request, relaying Lucas 12/15: "Also, redo the sizes in the older xenon x and y results too."). Source: `runs/analysis_20261129/older_xy_new_sizes_20261215.md`.
  - 53 figures: 50 swapped in place, 3 new (C1F1 old against new, R3M6F7, R3M6F8). New toggle C1 above the best plots; correction notes in the callout, B7, the top of R3, R3M6, R4M1, R4M2, R5M1 and R5M2. Old tables kept, marked "old sizes". Read back: 180 images, all different, 32/32 toggles.
  - Changed conclusions: above 85 um doubling the push no longer moves x (-0.10 Hz, was -0.46); 015528 is usable (7 sized passes, 6 good; its 35 s was the clock); the low x after the 12/03 warm-up holds in 3 of 5 files, not 4.
  - Still with old sizes, listed in C1: B1-B3, B5, R2, the per-file figures of R3M1-R3M3 and R3M15, R3M6F1-F6, R3M10F1, R3M11F1-F2, R3M12. The numbers in R3's dated updates were not redone one by one. The older z curve has not been refitted (5 z files had a wrong clock).
  - Open for Lucas: the lab-book days 11/29-12/06 quote the same old sizes; no note there yet.
  - Tip: an image CAN be swapped in place with update_content (see notion.md).
  - 12/15 23:56: R5M2F5 (015528) now says it has sizes but is left out of R5M1 and B12: 0.3-0.5 Hz below the other x spheres, two pairs, cause not known (Analysis 23:55). Analysis's "22 px along the slot" was not put on the page: it extrapolates an 85-131 um curve to 60 um; at the same size the track sits within 0-3 px of the others (checked, told Analysis).

- **12/17 01:21: trap hardware question from the session "Magnetic field simulation for xenon trap"** (local_923fa079; files will go to runs/trapfield_20261217/). Answered from Siddhant's 2026 notebook (read only; keyword search plus the trap entries). Nothing published.
  - Pole pieces: new set lapped and assembled 9/10; last realigned 10/1, chamber closed 10/2; no later change found.
  - Shims: top one Kapton layer (~90 um), bottom more than one, number not written.
  - Magnets: no grade, supplier or order on record. N52 is only in the 9/10 COMSOL report. Waiting for Lucas or Siddhant.
  - docs/system-model.md section 2 still quotes the 5/27 gaps (old pole pieces). Not changed.
  - That session will send a checked summary with figures; no lab-book entry before that.

- **12/17 07:47: trap simulation finished, lab-book entry HELD until Lucas has read the report.** Report: `runs/trapfield_20261217/REPORT.md` (and .pdf), from the session "Magnetic field simulation for xenon trap" (local_923fa079). Nothing published.
  - Result (a fit, 22 geometry numbers adjusted): chi_Xe/chi_Kr = 1.48 +- 0.04 per mole; xenon -45.5 +- 1.5 if krypton is -30.8, -42.9 +- 1.3 if krypton is -29.0. Always quote the krypton value with it.
  - Checked by the Scribe against its csv files: x/y/z rms 0.17/0.20/1.75 % (xenon), 0.40/0.94/2.09 % (krypton), heights 0.40 um. Figures 1, 3 and 9_tip_gaps_measured looked at.
  - Caveats an entry must carry:
    - The top-gap change comes only from the 16 Sep pictures. Siddhant's notebook has the trap realigned on 9/18 and 10/1 and out of the chamber 9/19-9/21, so that was an earlier seating than the Nov runs. The bottom gap was also seen on 5 Nov, after that.
    - "Needs no reference value" is not strictly so: the fit holds krypton near -30.8 (+-2.5 %). With krypton left free the ratio is 1.45.
    - If the iron is 1.4 % weaker at 121 K (Ackermann 1971), the ratio is about 1.43. That is outside the quoted +-0.04.
    - The fitted front gap is 130 um; the photos give 142 only after a -5 um camera-tilt correction nobody else has checked (147 quoted).
  - Best figures: 1_data_and_simulation, 3_susceptibility, 9_tip_gaps_pictures, 9_tip_gaps_measured, 7_drop_size.
  - The 12 COMSOL runs of 12/16 are from the other simulation group, not Siddhant.
  - 07:50 (12/17): the simulation session corrected REPORT.md/.pdf and figure 3 on these points (read and checked against `fits/robust.csv`). Headline unchanged, 1.48 +- 0.04. Still HELD for Lucas. Numbers to use in the entry, in place of the ones above:
    - Earlier seating: with +-3 um on both tip-gap changes the ratio is 1.50 +- 0.04. The notebook has 9/18 and 10/1 as realigned, 9/21 as "cleaned and reinstalled" (the report says realigned for all three).
    - Krypton assumed -30.8 +- 0.8 to steady the fit; left free, 1.45 +- 0.04.
    - Iron 1.4 % weaker at the krypton runs: 1.44 (mean of seven solved points; the 1.43 above was one point).
    - 1.57 is not excluded: chi2 66 against 61 with the theory values. That is still about two error bars, so write "not excluded", never "agrees".
    - Open points for a later pass: `runs/trapfield_20261217/FOR_FABLE.md`.
  - 09:28 (12/17): **headline now 1.49 +- 0.04 (1.492 +- 0.036)**, replacing 1.48 and the 07:47/07:50 numbers above. Report rebuilt 09:25 by the same session. Still HELD for Lucas.
    - Xenon -45.9 +- 1.3 (krypton -30.8) / -43.3 +- 1.2 (krypton -29.0). Krypton left free 1.47 +- 0.04. Forced to 1.57: chi2 64 against 60.
    - 1.57 is about 2 error bars away, not 1.7 as the report says (2.1 with our error alone, 1.6 with the handbook's error added; 1.7 belongs to the intermediate 1.503 +- 0.039). Told the session.
    - Reason 1: the 12/05 warm-up is explained by the bottom gap closing 6 um (a test on the Analysis table). Recomputed from `figures/10_warmup.csv`: rms 0.27 Hz against 1.19 with no change; rest place +6.5 um measured, 8 drops, 80-113 um only. File 015528 is not in that table (left out on the Xenon page too, 0.3-0.5 Hz low).
    - Reason 2: iron 0.12 +- 0.12 % stronger at 121 K, calculated from literature, not measured on this alloy. The 1.44 "weaker iron" case is dropped.
    - The earlier-seating caveat is now covered by the wider gap allowance (bottom 1 +- 6, top 0.9 +- 3 um).
    - The error is smaller although the gaps got more room, because the general +-1 % for x and y became +-0.3 %. With bottom +-10, top +-6 um: 1.51 +- 0.04.
    - New figure for the entry: 10_warmup. A full-solve check without krypton is still running there.
  - 09:58 (12/17): report rebuilt 09:57, same headline 1.49 +- 0.04 (1.492 +- 0.035, eight solved points). Still HELD for Lucas. These replace the 09:28 values:
    - Xenon -46.0 +- 1.3 (krypton -30.8) / -43.3 +- 1.2 (krypton -29.0). Forced to 1.57: chi2 65 against 61.
    - Xenon without krypton: -58 +- 5. This is NOT a result; it follows the assumed iron saturation and tip shape (-50 +- 3 with three other starting values, picked knowing the direction). In an entry: one sentence at most.
    - The 09:57 version still says 1.57 is "1.7 error bars" away (about 2) and doesn't mention 015528. Both sent at 09:28.
  - Pole-piece alloy (asked by that session): Siddhant's 2026 notebook says only "Lapping HyperCo" (5/22). The 6/9 annealing notes list Hiperco 50 and 50A side by side and don't say which the pieces are. "Hiperco 50" in docs/system-model.md and the hand-over report has no better source. Annealing was discussed in June; no entry says it was done. The 5/22 entry links a page "250318 Sharpening pole pieces" in the moorelab Notion (1bac5d00acc28048a866f50d8c8a2a2f), which this account cannot open. Ask Lucas or Siddhant.
  - 10:03 (12/17): report rebuilt 10:03 with the Scribe's three points (read and checked). Headline unchanged, 1.49 +- 0.04. Still HELD for Lucas.
    - CORRECTION to the 09:28 and 09:58 notes: "1.7 error bars" was not left over from an earlier step. It is the distance to the 1960 handbook value with both errors counted (1.65 recomputed). Against theory it is 2.1 of our error bars. In an entry write "about two error bars, not excluded".
    - 015528 (three sweeps, peak barely above the empty-trap line) is now disclosed; with it in, the 6 um changes by less than 0.1 um and the scatter is 0.3 Hz.
    - From Lucas, relayed by that session (12/17 10:01): the pole pieces were cut by EDM and not annealed afterwards. Grade still not known. Tested there: this weakens the real trap by 0.5-5 % in x and y, so it does not explain the weak model field.
    - The report says the ratio moves by less than 0.1 % in that test. That was solved for harder iron only; for a 2-5 um dead layer a rough refit by the Scribe (linear model, s0) gives -0.3 to -0.6 %, still far inside the +-2.4 %. Told the session.
  - 10:04 (12/17): EDM row corrected in the report: ratio moves by less than 0.1 % for harder iron, 0.1 to 0.6 % for a 2-5 um dead layer (their refit -0.07/-0.18 %, the Scribe's rough one -0.25/-0.6 %). Headline unchanged, 1.49 +- 0.04. Still HELD for Lucas.
  - 14:08 (12/17): report rebuilt 14:07 after a question from Lucas (read and checked; the two distances recomputed). Headline unchanged, 1.49 +- 0.04. Still HELD for Lucas. For the entry:
    - Distance to the 1960 ratio (1.569 +- 0.032) is 1.6 error bars with both errors counted; this replaces the 1.7. Against theory still 2.1 of our own. Wording stays "about two error bars, not excluded".
    - Compare xenon only with its own partner: -46.0 with theory's -48.5 (or 1960 rescaled to modern argon, -48.2); -43.3 with the handbook's -45.5. Ours is 5 % lower in both. NEVER put -46.0 next to -45.5: the two scales differ by 6 %, and that is in neither error bar.
    - With the handbook's krypton (-29.0 +- 0.4) in the fit the ratio is 1.50 +- 0.04 (`out/krprior.txt`).
    - Also new since 10:04: the end-on photos are focused 0.3-1.3 mm away from the drops, so the tip gaps at the drops are not measured. With those gaps loosened the ratio is 1.47-1.48 +- 0.04. The shape of the front lower tip is not settled.
  - 01:36 (12/20): the simulation session sent a figure Lucas asked for, measured against fitted pole-piece positions: `runs/trapfield_20261217/figures/11_geometry_views.png` (.pdf/.svg/.csv) and `out/geometry_table.md`. Both are now in REPORT.md/.pdf, 13 pages. Headline unchanged. Still HELD for Lucas.
    - Checked by the Scribe: the table matches the csv. 7 of 26 numbers moved by more than 1 measurement error and none by 2 (largest: end of the front upper flat, 117 to 103 um, -1.9). The drawn gaps match their labels.
    - Caveat for the entry: "measured" up-down gaps 142/170 um are the session's first reading. At the inner edges next to the drop the photos give 132-134 / 162 um, so the bold 142 -> 131 is mostly a matter of where the gap is read. Sent to the session as a caption suggestion (also: the report has 132 and 134 for the same edge).
    - If the entry shows the geometry, use figure 11 with that one line.
  - 01:41 (12/20): caption fixed (checked in REPORT.md): grey gaps = first reading 142/170 um; inner edges 134 +- 4 / 162 +- 11 um, so the fit is 3 um lower in front and 12 at the back. The report now has 134 +- 4 for the inner-edge gap throughout, and 132 +- 2 only for the silhouette as read. Headline unchanged.
    - FILE NAMES: `figures/11_geometry_views_only.png` = the three views (as in the report; use this one in an entry). `figures/11_geometry_views.png`/.pdf = now a wide figure, views + table drawn as a plot (Lucas's request).
  - 03:12 (12/20): NEW RESULT from the simulation session (Lucas asked tonight, "Solve the longer map"): depth of the trap along the slot. REPORT.md section "How deep the trap is along the slot" (pp. 7-8, 14 pages); `figures/12_depth_along_slot.png` (.pdf/.svg/.csv); NOTES.md "LONGER FIELD MAP" (rule written before the numbers). Ratio headline unchanged. Still HELD for Lucas; he has the figure, no comment yet.
    - Checked by the Scribe against the csv: xenon depth (um of height, lean 2.49 deg) point 36.1, 40 um 31.6, 65 um 24.7, 90 um 16.3, 110 um 10.2, 130 um 5.3; lean 3.0-2.3 deg gives 19.1-27.0 for 65 um; krypton 40/65/80 um 34.2/26.0/20.3; eight fitted pole positions, each with its own lean, 65 um 26.7 +- 0.8 (25.7-27.9). 25 um = 0.245 mJ/kg = 22 mm/s, recomputed. The figure matches the csv.
    - Way out: towards +z over a broad hump at z ~ 710 um (660 um from the rest place), then off the end of the lower pieces. Towards -z still rising at -660 um (45-58 um).
    - Caveats an entry must carry: a MODEL number only, no measurement tests it; the hump is 600 um beyond the end of the upper flats, where the shape is from the drawing alone; the lean (one number from the rest places) matters most (3.0 deg -> 19 um).
    - Consistent with, but no test: the largest xenon drop in the f0-d-z table, 130 um (20261205_004029), was held; the model gives it 2-7 um. The model holds nothing above ~145-165 um.

- **12/21 12:16: group Notion copy built, NOT live yet.** Lucas 12/21 on Clarke Hardy's note (`C:\Users\xbox\Desktop\NOTION_SETUP_FOR_GROUP.md`): "Yes, build it". One-way copy of finished lab-book days to his page in the Moore Lab workspace, via the shared integration `lab-notebook-publisher`. Tool: `docs/ai-handoff/scribe/tools/group_notion.py`; config `docs/ai-handoff/scribe/group_notion.json` (root_page_id still empty); how-to in notion.md, "Group Notion copy".
  - Waiting on Lucas: make the page, have Dave connect the integration, get the token from Clarke, store it with the PowerShell line in notion.md, and send the page link. Then: `check` (read-only), then post ONE day for him to look at before any other.
  - Never read, print or copy the token (~/.config/notion/token.toml; does not exist yet at 12:16). Every write is checked to sit under the root page; the token also reaches other people's notebooks.
  - Offline tests passed: selftest; all 31 days of the 12/06 fetch parse with no warnings and post to the stand-in within the API's limits (2164 requests); replace keeps the order. Not yet tested against the real API.
  - Not decided by Lucas: which days go (only new ones, or back-copies too) and whether held results go. 83 of 614 pictures in 10/25-12/06 have no local file of the same name.
  - 14:17 (12/21): Lucas: "back copy, but we should work together for the sync - generally, its just the xneon microsphere that I want to bring over." So: back-copies yes; every batch shown to him before --go, no automatic sync; only the Xenon Microsphere Pages project. OPEN: which of its 14 sections (lab book only, or Analysis and the rest too). Walkthrough sent; demo of 12/05 on the stand-in: 180 blocks, 15 pictures all found, 57 requests.
  - 16:44 (12/21): Lucas: "I want to be able to read and write to SIMPLE/Xenon Microsphere Pages and SIMPLE/Microsphere Pages" (the group's own pages in Moore Lab; his Space's copy came from the first). group_notion.py now takes both as roots (reads and writes only under them), adds only, deletes only the bot's own blocks; new read commands tree/pull. Self-test passes; not live. Waiting on: Dave connecting lab-notebook-publisher to the two pages (message drafted for Lucas), the token, the two links, and where the lab-book days go (days_page_id).

- **12/26 00:24: group Notion copy LIVE.** Lucas gave a new token for the two SIMPLE pages (bot `lucas-microsphere-publisher`, ours alone; stored in ~/.config/notion/token.toml, never print it) and said "let's started migrating the missing content". This replaces "waiting on Dave / shared token" in the 12/21 notes above.
  - **Copied and read back, 0 differences:** the lab-book page "AI Experimenter" (442c5d00acc2811e8f9cebbc5caa925d, right under Xenon Microsphere Pages) with its first day 10/25 (298 blocks, 47 pictures, 6 videos), and "Mie resonance ..." (442c5d00acc281d2b3d3ee4bfb18202f, under Analysis Walkthrough). Checked through the API only, not looked at in a browser. Waiting for Lucas to look before the rest goes.
  - **Left (his Space has it, Moore Lab doesn't; compared by title only):** 39 lab-book days (10/26-12/10); 9 Analysis pages (Solid xenon sphere 11/4, 11/6 attempt-7 core, Trap modes 11/20, Krypton trapping, Droplet pictures, Levitation paper draft, Pair blasts, Xenon trapping, Demonstration paper); AI Design with its Parts database; my "Lab Notebook - 2026" with two sub-pages; Water Trapping; two sub-pages ("Data: what we have and where it lives" in the lab book, "Plan: resonance sweep ..." in the attempt-7 page).
  - **243 pictures have no file of that name on this PC** and would have to be downloaded from his Space: lab book 102, krypton 74, his 2026 notebook 55, xenon 4, pair blasts 4, trap modes 3, AI Design 1 (Water Trapping's three and the sub-pages come on top). Needs his OK. Without it they become one-line notes.
  - All 40 days and 12 pages pass the offline rehearsal. The lab-book fetch used (12/26) is the page as last edited 12/15.
  - `page` does not copy databases or sub-pages: it leaves a line "[... not copied yet: ...]". (It does since 01:15.)

- **12/26 02:34: the migration is DONE** ("Yes, copy all", Lucas ~01:03). It replaces the "Left" list of 00:24 above.
  - **Copied, each read back with 0 text differences:** 40 lab-book days in date order; Data page; 10 Analysis pages (Mie, Solid xenon 11/4, attempt-7 core with its Plan page, Trap modes, Krypton, Droplet pictures, Levitation draft, Pair blasts, Xenon, Demonstration paper); AI Design + Parts database + Face clamp v4; Lab Notebook 2026 + two derivations; Water Trapping. Ids: group_notion_map.json.
  - **Pictures:** 557 originals downloaded from his Space through the connector (247 had no file here; the rest to be sure of the version), in runs/labbook_20261101/notion_originals_1226/. For 38 the file here was a different drawing from the one on his page (30 on the Demonstration paper); the page's own was used. The others went by file name; of about 160 of those fetched to check, 1 was wrong here (fixed). Afterwards every live picture (about 1,280) was compared with the file it was made from: none wrong.
  - At first pictures over 500 kB were shrunk, about 90 of them in size (one tall one to 374 px wide). All 173 were swapped for full-size ones, and the limit is now 5 MB. Two 11/14 videos over 5 MiB were left out at first; 11/14 was re-copied with them.
  - **Different from his pages:** level-4 headings are toggles with a bold title; columns are stacked; the two derivation pages sit just above "March" in the notebook, and the Data page at the end of the lab book, with links where they were; .py/.dxf/.step files have .txt added; comments are not copied; posts show the bot as author.
  - Seen through the API only, not in a browser.
  - Compared by title only: pages both Spaces have (Hardware, Procedures, ...) were not compared, nothing was written to them.
  - Each page is the version fetched on the night of 12/25-26; later edits in his Space are not there.
  - **Open:** a command for a page that changes later (`page --replace`); each scribe limited to its own page or not; one home per page.
