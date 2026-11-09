---
name: git-push-from-rig
description: The rig PC pushes to GitHub over HTTPS via gh's credential helper (SSH key is rejected); push submodules first, by explicit SHA
metadata:
  type: reference
---

**Plain `git push` works from the rig PC, over HTTPS** (set up 2026-10-15). The SSH key
`~/.ssh/id_ed25519` is still rejected by GitHub (`Permission denied (publickey)`), so SSH
remotes must not come back:

- `gh auth setup-git` installed `gh` (account `eldarro`, `repo` scope) as the global
  credential helper, scoped to `https://github.com` and `https://gist.github.com` only.
- Every remote in the xsphere-daq tree — parent, dock, picoscope-4824a,
  RIGOLDG822_controller, and the dock's nested basler-acA1440 / zelux-cs165mu — is HTTPS.
  `.gitmodules` was already HTTPS. xsphere-slow-control on the desktop is HTTPS too.
- `gh config set git_protocol https -h github.com`, so `gh repo clone` makes HTTPS
  remotes. The *host-level* setting is the one that counts; the global one was already
  https while the host one said ssh.

If a push ever fails with `publickey`, a remote has gone back to `git@github.com:` —
switch it with `git remote set-url origin https://github.com/<owner>/<repo>.git`.

Two rules that still apply:

- **Push submodules before the parent**, and check every pointer resolves first:
  `gh api repos/Moore-Lab/<repo>/commits/<sha>`. Pushing the parent while a submodule
  holds unpushed commits publishes dangling pointers and breaks
  `clone --recurse-submodules`. (The Rigol submodule's repo is `RIGOLDG822_controller`.)
- **Push an explicit SHA (`git push origin <sha>:main`), never a bare `main`**, when
  another session might be working: one committed twice between a pre-push check and the
  push, and both commits went out unreviewed.
