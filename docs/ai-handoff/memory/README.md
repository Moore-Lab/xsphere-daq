# Memory files from the old account

These are copies, taken on 2026-10-28 and **refreshed on 2026-11-03** (37 files with the index), of the Claude Code
auto-memory for this project. New since 10-28 include `watch-sphere-stop-when-gone`, `laser-and-scope-control`,
`generator-session-goes-stale-silently`, `trap-slow-thermal-response`, `operator-nebulizes-while-ai-sets-up`,
`pump-down-goes-to-cold-trap`, `xsphere-trap-is-magnetic`, `triple-point-signatures`, `ln2-short-pulses-dont-cool`,
`sunday-0200-backup-parks-pids`, `pi-deploy-path`, `scribe-*` and `siddhant-runs-pump-procedures`. A session on the
same Windows account opened in `C:\Users\xbox\Desktop\xsphere-daq` loads the originals by itself; these copies are for
another account. The originals live in
`C:\Users\xbox\.claude\projects\C--Users-xbox-Desktop-xsphere-daq\memory\`. Both the control session and the scribe
wrote and used them.

`MEMORY.md` is the index: one line per memory. Each other file holds one fact or lesson: frontmatter (name,
description, type), the lesson, then **Why** and **How to apply**. `[[name]]` links point to other files here.

## Installing them for the new account

Claude Code keeps auto-memory per project under the user's `.claude` folder.
- **Same Windows user, same folder:** the new account may already see the originals. Check whether your memory index
  lists "Setra #4 is the chamber gauge". If it does, nothing to do.
- **Otherwise:** copy every `*.md` here (except this README) into your project memory folder, and keep `MEMORY.md` as
  the index:
  `%USERPROFILE%\.claude\projects\C--Users-xbox-Desktop-xsphere-daq\memory\`

Treat them like any memory: true when written. If one names a file, register or number, check it still holds before
relying on it, and update or delete it when it turns out wrong.

## Most important for the control role

1. `ai-control-working-agreement.md`: what you may do, and when to ask.
2. `setra4-is-the-chamber-gauge.md`: which gauge is the cube.
3. `aicontrol-setpoint-lessons.md`: arms, limits, interlocks, the XV3 close after stopping a loop.
4. `read-pressure-for-where-xenon-is.md`, `rtd-superheat-not-proof-of-no-liquid.md`, `nebulizer-liquid-depth.md`.
5. `observe-live-glance-and-decide.md`, `wait-for-thermal-lag.md`, `thin-film-by-warming.md`.
6. Since 10-29: `watch-sphere-stop-when-gone.md` and `laser-and-scope-control.md` (laser runs),
   `ln2-empty-is-not-urgent.md` (when the liquid is gone), `sunday-0200-backup-parks-pids.md` (next 11-08).

`../control/lessons.md` is the same knowledge, ordered and with numbers. Read that first.
