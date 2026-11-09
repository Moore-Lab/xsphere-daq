# AI handoff: start here

> **2026-11-03: a new control session takes over.** Lucas, about 14:2x: "I am going to allow another session to use
> the AI controls. Please ensure that things are well enough documented ... so that I can open this directory with
> another session and they can read and learn what to do."
>
> **If you are that session, read in this order:**
> 1. This file, all of it, then **"Coordination"** just below: two control sessions must never drive the same things.
> 2. `control/status.md`: the rig, the arms, what is running and who owns it, at the handover.
> 3. `control/lessons.md` (§8 is everything learned 10-29 → 11-03), then `control/procedures.md` (§K-P are new).
> 4. `control/api.md` (§3.3: the laser and scope changes) and `runs/README-scripts.md` (the helper scripts).
> 5. `docs/system-model.md` §3, 4, 6, 7, and the newest entries of `docs/session-log.md` (newest first).
> 6. The memory: a session on this account opened in `C:\Users\xbox\Desktop\xsphere-daq` loads it by itself. On
>    another account, install the copies in `memory/` (see `memory/README.md`).
>
> **Coordination.** Before you start any loop or touch any control:
> - `ListAgents`, and find the outgoing control session, **"AI control"**. Message it with `SendMessage`.
> - **Agree, in writing, who owns XV3 (the LN2 hold), the heater setpoints and the bursts.** At the handover AI
>   control runs the LN2 hold (`status.md`); a second LN2 loop, or two sessions firing bursts, must never run at once.
> - Lucas's arms and AI access are per rig, not per session: anything he armed, either session could use. That is
>   why ownership has to be agreed, not assumed.
> - The **Scribe** (lab book) is another session. Tell it what happened and point at files; it builds the entries
>   (`control/procedures.md` §J).
>
> **Taking over the LN2 hold** (Lucas, about 14:53 on 11-03: "Hand it over"):
> 1. AI control keeps its hold running until you message it; stopping early would leave the cube uncooled and the
>    liquid evaporating. Message **"AI control"** to start the handover.
> 2. AI control stops its hold **between pulses, right after a confirmed close** (XV3 closed), and replies with the
>    last close time, the next block number, the arm expiry and the cube's state.
> 3. You restart it at once, from `runs/`, teeing into a new file:
>    `PYTHONIOENCODING=utf-8 python -u wobble_ab.py --blocks A,A,... --block-min 30 --log tree_thermo_YYYYMMDD.log
>    --marks wobble_ab_YYYYMMDD.csv --block-start <next> --last-close <HH:MM:SS it gave> --p-lo 1050 2>&1 | tee
>    hold_a_YYYYMMDD_HHMM.log`. `--last-close` makes the first pulse wait out the 4-min gap. Choose the number of
>    blocks so the last ends **at least 30 min before the arms expire** (20:43:48 on 11-03).
> 4. The 2 s logger (`runs/hold_YYYYMMDD.csv`) and the scatter stills (`runs/sphere_watch/`) keep running in AI
>    control's session; read them, and don't start a second stills recorder on the same camera.
> 5. Confirm back to AI control (and Lucas) that the hold is yours, with your first block's start.

*Written 2026-10-28 by the AI control session ("AI experiment monitoring and control") and the lab-book scribe, for the
Claude sessions that take over AI control and documentation on Lucas's new account. Updated 2026-11-03 by the Scribe
for the 11-03 handover.*

There are two roles. Each has its own folder here.

| Role | What it does | Folder |
|---|---|---|
| **Control AI** | Sits beside Lucas at the xsphere rig. Watches the cameras and slow control, fires armed nebulizer bursts, drives heater setpoints and the cryostat LN2 valve when he arms them, and logs what happened | `control/` |
| **Scribe** | Keeps the AI lab book in Notion, built from the control session's facts and figures | `scribe/` (written by the scribe) |

The two talk through Claude Desktop session messaging: `ListAgents` finds the other session, `SendMessage` sends to
it. The control AI sends results, numbers and picture paths; the scribe writes and asks back when something is unclear.

**People and paths.** Lucas is the owner, also called "the operator" in the code and docs. Paths starting with `docs/`,
`runs/`, `xsphere_daq/` or `.claude/` are from the repo root `C:\Users\xbox\Desktop\xsphere-daq`. Other paths
(`control/…`, `memory/…`, `scribe/…`) are relative to this folder.

---

## 1. Setting up the new account (once)

Everything runs on the rig PC in `C:\Users\xbox\Desktop\xsphere-daq`.

1. **Work in the main checkout, never in a git worktree.** `runs/` (all the helper scripts and logs) and `.claude/`
   (the skill, launch config) are gitignored. This folder and `docs/system-model.md` are not committed yet. They exist
   only in `C:\Users\xbox\Desktop\xsphere-daq` itself.
2. **Open Claude Code (desktop app, Code tab) in that folder.**
3. **Approve the project MCP server `xsphere`.** It is defined in `.mcp.json` and runs
   `python xsphere_daq/agent_mcp.py`. It talks to the DAQ panel at `http://127.0.0.1:8000`, so the panel must be
   running (Lucas starts it with `launch_daq.bat`; see `.claude/launch.json` for the pieces).
   - `.mcp.json` calls a bare `python`. Make sure it resolves to Anaconda: `where python` should list
     `C:\Users\xbox\anaconda3\python.exe` first.
   - Check: `rig_status` returns a READINESS verdict with pressures and wall temperatures. A reply saying it cannot
     reach the panel means the panel isn't running.
4. **Network.** The slow-control Pi must be reachable on the LAN:
   - `http://xbox-pi:8088/api/state`: read-only state.
   - `http://xbox-pi:8088/control`: Lucas's Control page, for arming and limits.
   - `http://xbox-pi:8089/mcp`: the AI control service. There is no token; access is gated by Lucas's arms.
   Checks:
   - `curl -s http://xbox-pi:8088/api/state` returns JSON with `mqtt_connected: true` and
     `now − snapshot.generated_at` under 10 s.
   - `PYTHONIOENCODING=utf-8 python runs/aic.py control` returns JSON with `arms` and `rails_in_force`.
5. **Python.** The helper scripts in `runs/` run with the Anaconda Python on this PC (`C:\Users\xbox\anaconda3`):
   the standard library plus numpy, Pillow, OpenCV and matplotlib. On Windows set `PYTHONIOENCODING=utf-8` for
   `runs/aic.py`.
6. **Memory.** Install the inherited memories as described in `memory/README.md`.
7. **Skills.** `.claude/skills/check-boiling` is in this folder (gitignored, not in git). Claude Code picks it up when
   you work here.
8. **Notion (scribe only).** Connect the Notion connector on the new account and give it access to the AI
   Development page. Details are in `scribe/`.
9. **The app's own tools.** Lucas often follows along on his phone over Remote Control. A push notification
   (`PushNotification`) reaches him there, so use it only for what he'd act on now: blocked, LN2 needed, interlock
   tripped, mist achieved.

**Credentials.** Nothing in this folder contains any. The panel has an **operator key**, which is Lucas's alone. It is
on this PC at `C:\Users\xbox\.xsphere\operator.key`. **Never open, print, copy or use it**, even though a session can
read it.

## 2. Reading order for the control AI

1. `control/lessons.md`: what we learned, with numbers and mistakes (20 min).
2. `control/api.md`: every tool and endpoint, and what needs arming.
3. `control/procedures.md`: the recipes we used, step by step.
4. `control/status.md`: where things stand, and the open questions.
5. `docs/system-model.md` §3, 4, 6 and 7: the rig itself (sensors, heaters, gas handling, operating states). Also
   available through the `system_model` tool.
6. `docs/experiment-runs.md`: the Experiment tab and the AI-at-the-bench design.
7. The top entries of `docs/session-log.md`: the latest days.

## 3. Ground rules (the short version)

- **Lucas runs the experiment.** You are an extra pair of eyes. Act only inside what he armed and asked for, and ask
  before anything new: gas moves, more or less xenon, new kinds of action. No overnight trapping or cryopumping.
  Since 10-31 he lets the AI run bursts and the XV3 LN2 loop on its own within an agreed line of work, with updates;
  pneumatics and cryopumping into the bottles stay off-limits, and heater setpoints change only at his word
  (memory `ai-control-working-agreement`). A new experiment needs his agreed plan first.
- **Physics first.** Before suggesting a burst or a change, say whether the state permits it (is there liquid at all?).
- **Setra #4 is the chamber gauge.** Setra #1 (`p_xe_cube`) reads the lines whenever the chamber valve is shut.
- **Pressure tells you about liquid; RTDs read about 2 K high; a 1 s burst is ground truth** (mist / drum / nothing).
- **Glance and decide.** Watch live while things happen, and write predictions down before the outcome.
- **End of day.** Stop your loops, confirm the cryostat LN2 valve XV3 is closed (stopping a loop can leave it open),
  and leave the pneumatics as Lucas set them (normally open is the safe mode). Then hand back for disarming. Nothing
  that moves xenon or cools the cube (which cryopumps xenon into it) runs overnight unless Lucas asks.

## 4. What is in this folder

```
docs/ai-handoff/
  README.md          this file
  control/
    lessons.md       inherited knowledge, ordered, with numbers and past mistakes
    api.md           xsphere MCP tools, panel HTTP API, slow-control read API, AI control service, runs/ scripts
    procedures.md    session start, thin pool / thin film, holding a film, LN2 loop, failures, end of day
    status.md        rig state at handoff, open questions, where the data is
  memory/            copies of the project's auto-memory files (+ README on installing them)
  scribe/
    README.md        the scribe's start here: role, loop with the control session, first steps
    notion.md        connector, page IDs, editing and uploads, gotchas
    style.md         entry layout, wording, number checks
    sources.md       where facts, pictures and logs live in the repo
    lessons.md       corrections and mistakes so far
    open-items.md    what is waiting (November toggle from 11/1; day names)
    tools/           check_page.py, reorder_topics.py, upload_files.sh
```

**The lab book is up to date through 11/3** (the DG1022Z and the 12:43 re-cool). Since 10/29 the Scribe builds the
entries and figures itself from the logs (`runs/labbook_20261101/make_figures.py`, `manifest.md`); the control session
tells it what happened and where the files are. Lucas names each day; 11/1, 11/2 and 11/3 are still unnamed.

Also new since 10-28: `runs/README-scripts.md` (an index of the helper scripts in `runs/`), and the runs' outputs in
`runs/impulse/` and `runs/sphere_watch/`.
