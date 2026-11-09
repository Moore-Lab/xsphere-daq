# What the first scribe learned

## What Lucas asked for

- **The 5-10 second rule** and hierarchical detail (heading, summary, per-run plot and verdict, then details). He wrote it out on 10/26; the memory file `lab-book-daily-entries.md` has his full words. A wall of text is invisible to a person.
- **A picture on every run toggle**, at the top, with its verdict right under it.
- **Topics in order of importance** within a day (10/25), with the toggles inside a topic in time order.
- **Day names are his.** He named 10/25 "Teaching AI the system". He has not named 10/26.

## Kinds of errors caught in the control session's drafts

Check every draft for these:
- **Times that were later refined.**
  - The 02:42:40 thaw became 02:41:22.
  - The boiling onset moved from 02:53:20 to 02:51:35.
  - On the page, write the refined time and note the first one where readers may have seen it.
- **A timeline told from memory, not the log.** Plateau 3 on 10/25 was said to be holding at 18:41. The run CSV and the setpoint log showed it sliding from 18:39:30.
- **Counts.** LN2 pulses, thermostat opens and bursts. Count them in `runs/ln2_pulses.csv` or the journal.
- **Radius against diameter** in droplet sizes and lifetimes.
- **"As read" against "corrected".** A superheat of 2.8 K as read was about 1-2 K once the RTD offset was taken out. Say which one you give.
- **Rates that depend on unit definitions** that were never checked, such as the nozzle PID's Kp and Ki. Mark them as estimates.
- **Misread pictures.** A fixed glint on the pole face was first taken for a trapped particle.
- **Ranges quoted from a smoothed view.**
  - 10/26: 1101-1113 mbar, where the log says 1097-1116 mbar true.
  - 10/26: "the bottom was coldest" at a burst where its PID value was 0.2 K above the top's.
- **Comparisons with earlier days.** The 10/27 draft said a 12 s droplet pair beat "any droplet on 10/26 (8.9 s)". The 10/26 entry has 17.3 s from the 00:45 bursts; 8.9 s was only the afternoon film's best. Check such claims against the page itself.
- **Who did it.** "I" is Lucas, but not everyone at the bench is Lucas. Siddhant runs the pump-on-the-sphere procedures in person (10/27 ballast test, 10/28 from about 16:13). The 10/27 entry, its chart title and two captions first credited the ballast test to Lucas ("the owner"). Check who did each hands-on step, in the text and in the picture's own labels.
- **A draft chart that plots noise.** The 10/28 draft tracked the 12:33 particle's position, but the dots scattered just as much after the particle was gone. Check a measurement against a stretch where the answer is known (here: nothing in the trap).
- **A logged "every valve open" that wasn't yet.** On 10/28 the ballast pneumatic opened at 18:09:49, but Setra #4 stayed flat until the chamber opened at about 18:14:30. Read valve states from the gauges, not from the note.
- **The 5 s panel history misses short pulses.** It missed the 1 s AI bursts at 18:38 and 19:14 on 10/28, so "no pulse" from it means "none logged".
- **A derived number resting on an assumption that later proved wrong.** The 3.5× steadier-film figure first rested on a cube-side 5.0 mL/K that assumed all gas at 14:02. The control session re-based it on 2.8 mL/K; the result stayed about 3.4×.

## The first scribe's own mistakes

- **I over-applied a correction.** The control session said the frozen xenon sat 5-7 K below the coldest RTD. I changed the page's "118 K" to fit, and it then confirmed 118 K was right. Apply a correction only to the sentence it targets, after checking the source. If unsure, ask before editing.
- **I changed a number without rereading its sentence.** I swapped ±1.5 for ±1 mmol and wrote "as much as the gap" where the swing was still more than the gap. Reread the verdict after every number change.
- **I put an image in the middle of a paragraph**, and it showed as text. Images go on their own line.
- **I let uploads expire.** I created uploads, wrote text for too long, and lost them. Now I write the text first with placeholders and upload last.
- **I wrote bare file names**, and Notion turned them into fake links. Use inline code.
- **I tried to re-caption reused images** in a `replace_content`, and the captions were ignored. The 16 images that needed new captions had to be uploaded again.
- **I left a duplicate image** that `update_content` could not remove. Only a full `replace_content` removed it.
- **I spent effort on a chart the data couldn't support.** The xsphere `history` tool returns only about the last hour, and the settle log had a gap. Check coverage before you plan a chart.
- **Shell and Python on Windows:**
  - Use `chr(92)` for a backslash inside a Python heredoc.
  - Put long tokens in a TSV, not inline in one bash line.
  - Set `PYTHONIOENCODING=utf-8`.

- **Reusing a picture moves it (11/2).** Writing an existing `notion-file-block://` source into new content moves that block,
  caption and all, out of its old toggle; the new caption is ignored. To show a figure twice, upload the PNG again
  (`file-upload://`). And `update_content` can't match an image block, so anchor every edit on text. The 11/2 review
  moved seven pictures out of 10/30-11/1 this way; they were put back by writing their sources at the old anchors
  (check: every source sits after the same line as in the earlier fetch).

- **Read the figure against its own claims (11/3).** The DG1022Z check was sent as "verified" on RMS numbers that
  were all true, yet its own figure showed the comb's peaks off the dotted grid and the noise edge past the cutoff
  line: the arb playback ran 1.22× fast. RMS is frequency-blind, a ±75 Hz tone window caught shifted peaks
  (identical amplitudes at neighbouring tones were the tell), and "exact to 0.01 Hz" was an FFT bin 25 Hz wide.
  Before writing "verified", look at the picture and the script's tolerances, not only the summary numbers.
- **Moving a picture can tuck a superseded one away.** To lead with a corrected figure without deleting the old one,
  insert the new upload and write the old block's source into a "first check" sub-toggle: it moves there.

## Habits that worked

- **Verify after every edit.** Fetch the page, run `tools/check_page.py`, read the outline, and then report.
- **Recompute before arguing.** For the 3.5× figure I wrote out the numbers, nR/P at 1105 mbar → 9.56 mL/K, minus 6.76 → 2.80, and the control session confirmed its basis. Show the arithmetic in the reply.
- **Lead each reply with the outcome:** "Done: ...", then the changes and the question.
- **Keep the lab book's voice and the session log's facts apart.** The log is for the next AI; the page is for a person scanning.
