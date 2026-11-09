---
name: pi-deploy-path
description: "Deploying slow-control/aicontrol code to the Pi — ssh by IP (key login, passwordless sudo); the Pi can't fetch from GitHub, so push straight into its repo; restart only the changed service, aicontrol only with XV3 closed"
metadata:
  node_type: memory
  type: reference
  originSessionId: 630e565b-fa98-41c4-8142-caf9181ac031
  modified: 2026-10-30T17:40:31.836Z
---

How code reaches the Pi (`xbox-pi`, checkout `~/xsphere-slow-control`), as done on 2026-10-30 for the heater grace.

- **SSH by IP.** `ssh 192.168.8.116` works from the DAQ PC: user xbox, key login, passwordless sudo. `ssh xbox-pi` fails with "Host key verification failed", because the host key is known only under the IP.
- **The Pi cannot fetch from GitHub.** Its `origin` is `git@github.com:Moore-Lab/xsphere-slow-control.git`, and GitHub refuses it.
  - Push from the DAQ PC straight into the Pi's repo, by SHA, to a branch that is not checked out there: `git push ssh://192.168.8.116/home/xbox/xsphere-slow-control <sha>:refs/heads/<branch>`.
  - Then run `git checkout <branch>` on the Pi.
  - Push to GitHub too, over HTTPS from the DAQ PC ([[git-push-from-rig]]).
- **Pre-check without touching the live checkout.**
  - Extract a copy: `git archive <branch> | tar -x -C /tmp/x`.
  - Import it with `~/miniconda3/envs/slowcontrol/bin/python` (Python 3.11).
  - That env has no pytest, so the tests run on the DAQ PC.
- **Restart only what changed.**
  - `sudo systemctl restart xsphere-aicontrol` drops every AI arm, and the owner must re-arm.
  - It also ends a running thermostat: `thermo_keeper` exits on "ln2 disarmed", and `wobble_ab` stops after its block.
  - So restart only with XV3 closed, within 4 min after a pulse closes, and tell the control session first. The thermostat never opens sooner than that (`--gap 4`; the control session confirmed this on 10-30).
  - Restart only when the owner can re-arm right away. On 10-30 the re-arm came 2 h 18 min after the restart, and the AI's LN2 thermostat was off all that time.
  - Restarting `xsphere-slowcontrol` clears the PID expressions and drops setpoints to 3 K. Avoid it unless its code changed.
- **Current branch.** Since 2026-10-30 the Pi runs `claude/heater-arm-esp32-grace` (1c20b49), not `claude/pid-windup-fix`. Anything else deployed there must be based on that branch or merged with it.

Related: [[aicontrol-setpoint-lessons]].
