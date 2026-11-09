# Style: how an entry looks and reads

Lucas's rules are in the shared memory file `lab-book-daily-entries.md`. The core is the 5-10 second rule: a reader gives a page 5-10 s before scanning, so those seconds must say what the entry holds. This file is how those rules came out in practice on 10/25 and 10/26. Open those two days on the page as worked examples.

## A day

- **Heading.** H2 toggle "M/D/YYYY", inside the month's H1 toggle. Lucas adds " - Name" at the end of the day. A new month needs a new H1 toggle ("November").
- **Opening.** One sentence on what the day was, then "At a glance:" with one line per topic: **bold topic name:** its result, in a few words. Same order as the topics below.
  > - **Triple point and calibration:** three phases held for 60 min; Setra #1 reads 1.17 % high, Setra #4 3.34 % low, bottom RTD 1.79 K high.
- **Topic order.** H3 topics go in order of importance. Lucas chose this for 10/25: "put Triple point and Trapping first, then the rest by importance". The toggles inside a topic stay in time order. When a later topic makes an earlier heading confusing, rename the heading (10/26: "Wrap-up" became "Night wrap-up and next steps").

## A topic (H3)

1. A **2-4 line summary**: what was done, what was found, why it matters.
2. The **lead picture or video**, with a one-line caption.
3. **H4 toggles**, one per run, hold or event.

## A run toggle (H4)

- **Title** is the time, the run and the outcome, in a few words:
  - "21:56 (hold 8) - 60 min: three phases held with small LN2 pulses"
  - "Why it would not hold (16:45-17:51)"
- **First block:** its own picture. Re-using a topic's chart is fine; upload it again and caption it for this toggle's part of it.
- **Second block:** one bold verdict line, the result in a sentence.
- **Then the details:** times, numbers, settings, caveats, file names. Short paragraphs or bullets.
- **Text-only toggles** are fine where there is nothing to picture: calibration tables, rules, next steps, file lists.

## Words

- **Plain, short sentences.** Times in 24 h EDT; numbers with units.
- **Voice.** "I" is Lucas; "the AI" is the AI. Name anyone else who did the work (Siddhant ran the 10/27 ballast test). Use they/them unless a person's pronouns are stated.
- **Say which number it is.**
  - Raw or true pressure, and which gauge. Setra #4, on the cube side of the chamber valve, is the chamber gauge. Setra #1 sits on Cross A and reads the gas lines; it tracks the cube only while the chamber valve is open (Lucas, 10/27).
  - PID value or calibrated RTD.
  - Setpoint or reading.
- **Captions** say what the picture shows and when, in one or two lines. Interpretation goes in the verdict, not the caption.
- **Pointers.** If a picture lives elsewhere on the page, point to it: "(the picture under the topic heading)".
- **Names.** File, script and run names go in inline code: `burst_20261026_164531`, `runs/tree_thermo.py`.
- **Corrections.** Fix the text. If a reader could have used the old number, add a short note, as on 10/25: "(Corrected from the run CSV and the AI's setpoint log: an earlier note said ...)".

## Checking numbers before publishing

The control session is usually right, but it has often had a number off. Check before you publish:

- **Recheck numbers you can read straight from a log:** times, pressures, wall temperatures, valve open and close times, durations, ranges. Use the `iso` column of the CSVs; [sources.md](sources.md) lists them.
- **Use true pressures:**
  - Setra #1 true = raw × 0.98840;
  - Setra #4 true = raw × 1.03455.

  The 10 s settle logs already have `p1_true` and `p4_true`. The register logs (`cryopump_*.csv`) are raw.
- **Recompute derived numbers:** unit conversions, ratios, ± ranges, mmol per mbar, rates.
- **Reread the verdict sentence** after changing a number. "More than" can turn into "as much as".
- **Use the log value when it disagrees,** and say so in your reply with the source. If its basis is unclear (a volume, a slope), ask instead of guessing.
- **Look at every picture before captioning it:** times in the image, what is labelled, what the colours mean.

Reference values used so far:
- **Xenon triple point:** 161.405 K, 817.7 mbar.
- **Calibration from hold 8 (10/25):**
  - Setra #1 reads +1.17 %;
  - Setra #4 reads −3.34 %;
  - the bottom RTD reads +1.79 K and the bottom PID value +2.07 K.
- **Liquid xenon vapour curve:** about 50-64 mbar/K near 163-169 K.
- **With every valve open (10/26):**
  - the system holds 9.6 mL/K: the bottle and ballast 6.8, the cube side 2.8;
  - 1 mmol of condensed xenon is about 8.7 mbar;
  - the film moves about 7.5 mmol per K of bottom temperature.
- **Cube and lines only (10/27):** about 2.4 mmol per K and about 30 mbar per mmol.
- **Droplet life, heat-limited:** t = ρLr²/(2kΔT). That is about 4 s divided by ΔT in K for a droplet of 10 µm radius (radius, not diameter).
