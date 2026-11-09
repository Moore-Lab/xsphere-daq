---
name: sunday-0200-backup-parks-pids
description: "Every Sunday at 02:00 local the Pi's root cron backup stops the IOTstack (mosquitto included) for ~16.5 min; slow control restarts and the heater PIDs park, so a cold cube freezes. No other night."
metadata:
  node_type: memory
  type: project
  originSessionId: 76eae7fa-2162-41ba-8bb6-f7b22cb555bc
  modified: 2026-11-02T00:06:55.751Z
---

Root's crontab on the Pi runs `0 2 * * 0 /usr/local/bin/runbackup.sh`, the IOTstack backup. It does `docker-compose down`, which stops the mosquitto broker, then tars the volumes, then `docker-compose up -d`. Found by the 11-01 overnight review from the Pi's journal and backup log.

- **The outage grows with the InfluxDB volume.** It was 13m14s on 09-27 and 16m31s on 11-01 (11.5 GB), about +40 s per week.
- **What it does, in order:**
  1. At +10 s the PV interlock forces SP 3 K and OUT 0 % on all three zones, because the LabJack RTDs reach the PLC driver over MQTT.
  2. At +30 s aicontrol disarms heaters and LN2.
  3. At +60 s the slow-control MQTT watchdog exits. systemd retries every 60 s until the broker is back.
  4. The fresh process starts with empty `pid_*_pv_expr` and setpoint expressions, so the PIDs stay parked ([[aicontrol-setpoint-lessons]]).
- **Seen on 10-11, 10-18, 10-25 and 11-01**, the Sundays in the journal. No broker loss on any of the 18 other nights since 10-10. The DST change played no part.
- **The next run is Sunday 11-08 at 02:00 EST.**

**Why:** on 11-01 the backup froze the cube, which was cold from a 01:49 pulse, and nobody saw the parked PIDs until a 09:35 re-arm froze it again.

**How to apply:**
- Never plan an unattended cold hold across Sunday 02:00 local unless Lucas has moved or paused the job. End Saturday-night holds early, or warn Lucas before the night starts.
- After any Sunday night, check the PV sources and setpoints before any LN2.
- The fix is Lucas's call. Options: move or pause the cron during campaigns, back up InfluxDB live without stopping mosquitto, or make slow control reconnect instead of exiting.
- On the Pi, `StartLimitIntervalSec=600` sits in `[Service]`, where systemd ignores it. Moving it to `[Unit]` would leave slow control failed during the backup.

Related: [[slow-control-frozen-snapshot]], [[aicontrol-setpoint-lessons]].
