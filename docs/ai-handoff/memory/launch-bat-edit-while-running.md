---
name: launch-bat-edit-while-running
description: Editing launch_daq.bat while a panel launched from it runs makes its console re-run the launch line (old roster) when the panel exits
metadata:
  node_type: memory
  type: feedback
  originSessionId: d86a7e31-7a7c-4271-9786-03a033e116c3
  modified: 2026-10-26T20:58:09.216Z
---

Never edit `launch_daq.bat` while a panel started from it is running and then restart via POST /shutdown. cmd.exe resumes a running batch file by byte offset, so after the panel exits it continues mid-file and can re-run the launch line with the CAMERAS it set at launch. On 2026-10-26 that respawned the old-roster panel 6 s after shutdown. It won the port-8000 race against the new launch and cost each Zelux ~10 acquisition errors.

**Why:** the live panel's console window has been sitting inside the batch file for days; any insertion above the launch line shifts the offset it resumes from.

**How to apply:** before restarting the live panel after editing the launcher, kill the old launcher's cmd.exe (parent of the panel python) after the panel exits, or edit only after it has exited. After any POST /shutdown, wait ~8 s and confirm no `xsphere_daq.panel` process reappeared before launching. Related: [[daq-server-platform]].
