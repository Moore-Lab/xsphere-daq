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
  page's 11/6 text does not state as a verdict). The xenon test is now on the page (Lucas, 11/9: "Write up 11/9 verdict"): 11/8 h3 + glance, an 11/6 update line, fig69. The 11/6 Analysis page still states the withdrawn 11/7 reading. Xenia's pipeline: write only when asked.
- Still with Lucas: day names (11/1-11/8); delete the old fig66 image on 11/7 by hand; the fig50-53 swap on 11/3.
