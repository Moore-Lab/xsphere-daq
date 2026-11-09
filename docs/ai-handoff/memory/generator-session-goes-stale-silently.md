---
name: generator-session-goes-stale-silently
description: "A DG822 that re-enumerates on USB leaves the running panel's VISA session dead: writes refused, reads silently stale, readiness still says \"generator connected\""
metadata:
  node_type: memory
  type: project
  originSessionId: 333b33eb-5a29-4590-b023-22a7d1936c68
  modified: 2026-11-02T23:09:16.929Z
---

On 2026-11-02 the nebulizer's DG822 (DG8A262801366) re-arrived on USB at 16:26:32 (a replug or
power cycle while a second DG822 was being added), long after the panel (started 10-28) had
opened it. From then on the panel's writes failed ("instrument refused OUTPut2 OFF") while its
reads failed silently: the committed rigol_dg822 (5fee3f7) keeps the old value when a query
returns None and records no error. So /rigol/api/state, the nebulizer state and readiness's
"generator connected" all showed pre-16:26 values, with AI bursts armed.

**Why:** a refused CH1 write means a burst that does not start, or one that cannot be stopped.

**How to apply:** before trusting the generator's state after anyone has touched USB cables or
instruments, compare `Get-PnpDeviceProperty -InstanceId 'USB\VID_1AB1&PID_0643\DG8A262801366'
-KeyName DEVPKEY_Device_LastArrivalDate` with the panel process's start time; a later arrival
means the session is stale. Recovery is a reconnect to the explicit resource (two DG822s are on
the bus) or a panel restart: the operator's call. Related: [[launch-bat-edit-while-running]].
