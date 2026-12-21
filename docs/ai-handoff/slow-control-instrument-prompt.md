# Prompt for the slow-control session: Instrument On/Off

Give everything below the line to the Claude session that works on Moore-Lab/xsphere-slow-control. It is written to stand on its own.

---

The DAQ panel (Moore-Lab/xsphere-daq, on the DAQ PC at 192.168.8.198:8000) now has **Instrument On / Instrument Off** with accounts. Lucas asked for this on 2026-12-20. He wants one switch and one set of tick boxes for what the AI may do on **both** machines. Please change aicontrol so that, on slow control, **the AI's controls are enabled exactly when the instrument is on and their box is ticked**. Plan it first, show me the plan, and don't deploy to the Pi until I say so.

## What the DAQ side does (already built; docs/instrument.md in xsphere-daq)

- People make accounts (name, email, phone, password; the operator key is needed for every account). A signed-in person turns the instrument on.
- The instrument stays on until someone turns it off or the last signed-in person signs out. Every signed-in person gets a status email every 12 h.
- The Instrument page has two sets of tick boxes: what the AI may use on the DAQ, and **what the AI may use on slow control**.
  - The slow-control keys are your aicontrol groups: `heaters`, `ln2`, `pneumatic`, plus `turbo`, which doesn't exist yet (see below).
  - Lucas can tick them ahead of time, with the instrument off.
- The DAQ publishes all of that as one signed document, **the grant**:

```
GET http://192.168.8.198:8000/instrument/api/grant
{"v": 1, "issuer": "xsphere-daq", "seq": 7, "issued_ts": 1797753600.0,
 "issued_utc": "2026-12-20T08:00:00Z", "valid_s": 60.0, "on": true,
 "since_utc": "2026-12-20T07:00:00Z", "by": "Test Person",
 "slow": {"heaters": true, "ln2": true, "pneumatic": false, "turbo": false},
 "daq": {"nebulizer": true, "laser": true},
 "sig": "6d484f7e40464bb4750288bbf6742ae5531f0dfb6f1cdd0a304c53e6269c7c85"}
```

**The signature:**

```
sig = HMAC-SHA256(key = the shared secret file's text, stripped, as ASCII bytes (do NOT hex-decode it),
                  msg = json.dumps(grant_without_the_sig_key, sort_keys=True,
                                   separators=(",", ":"), ensure_ascii=True).encode("ascii")).hexdigest()
```

**The test vector.** The grant above is a real test vector. With secret = `"0123456789abcdef" * 4` (that 64-character ASCII string), the signature must come out to exactly that `sig`. Put it in your tests. Re-serializing the parsed JSON in Python gives the same bytes, because floats round-trip.

**The shared secret** lives on the DAQ PC at `%USERPROFILE%\.xsphere\instrument.secret`. The panel makes it on its first start with this feature.

- It needs a copy on the Pi: a gitignored file readable only by the service user. Choose where, and make the path a config setting.
- Never log it, never serve it, and never give an AI tool a way to read it.
- Ask Lucas before copying it over.

## What to build in aicontrol

### 1. Read the grant

Poll the grant URL, about every 10 s, from a config setting: the DAQ's address is on DHCP.

**Trust a grant only if all of these hold:**

- the signature is good (constant-time compare);
- `abs(pi_clock - issued_ts) <= valid_s`. The two clocks agreed to about 1 s on 12-20;
- `seq` is not lower than the last grant you accepted. The DAQ keeps `seq` across restarts.

### 2. What an AI write needs

An AI write to group G is allowed only when all three hold:

1. a grant trusted within the last `valid_s`;
2. `grant.on` is true;
3. `grant.slow[G]` is true.

The rails still apply on top, unchanged: the per-item permissions and numeric limits Lucas sets on the Control page are the fine-grained whitelist. A group the grant doesn't name is off.

This replaces the per-group arm buttons and their 8 h or 24 h expiry. "Indefinite AI control" means no expiry while the instrument is on.

- Keep the interlock-driven disarms you already have: PID saturation, level-stale grace, snapshot age, and the rest.
- After such an auto-disarm, decide with Lucas whether the group comes back by itself when the condition clears, or only after a person acts.
- Say in your plan which you propose.

### 3. Fail closed, without thrashing

- **No trusted grant:** refuse AI writes at once, and say why ("no fresh grant from the DAQ: …").
- **When to tear down:** stop running ramps, as a disarm does today, only when a trusted grant says off or unticked, or when no trusted grant has arrived for a grace time. Propose a value, for example 3 min. The panel restarts and the Sunday 02:00 broker outage are known gaps.
- **Hardware:** never move hardware on any of these transitions. Disarming still moves nothing.

### 4. Add a `turbo` group

Lucas's example: "with the slow control machine we enable access to the turbo controls."

- **What it covers:** AI start, stop and mode of the turbos (the TurboVac drivers; `turbo_<name>_mode` local/on/off).
- **Rails:** per turbo, at least `may_start`, `may_stop` and `may_set_mode`; deny by default like the other rails.
- **The human locks:** the PLC/human enable locks (`turbo_control_enabled`, `pneumatic_control_enabled`) stay people's switches.
  - An AI turbo write needs the lock already enabled.
  - The AI must never be able to change either lock.
- **Any other control:** if the AI should have it, give it a group too, so that every AI control is whitelisted by a box.

### 5. Publish what you have, for the DAQ page and its status email

- **`GET /api/v1/instrument/groups`** returns `{"groups": [{"key": "heaters", "label": "Heaters", "what": "one line on what it lets the AI do"}, …]}`, with every AI group. The DAQ page renders its slow-control tick boxes from this list.
- **`GET /api/v1/instrument`** returns:

  ```
  {"available": true, "on": bool, "grant_age_s": float|null, "seq": int|null, "by": str|null,
   "in_force": {"heaters": bool, …}, "why": "…"}
  ```

  `in_force` is what an AI write would actually get now; `why` explains anything not in force.
- **Add the same object as `"instrument"`** in the `xsphere/status/ai_control` payload. The DAQ's 12 h status email reads it from the slow-control snapshot.
- **The Host guard:** both endpoints must answer GETs from 192.168.8.198. Check that the fixed-Host guard allows the DAQ's requests to `http://xbox-pi:8089`.

### 6. The Control page

- **The AI card** becomes a read-only view in place of the arm buttons:
  - "Instrument ON/OFF (from the DAQ)", who turned it on, the grant's age;
  - which groups are in force, and why the others aren't;
  - a link to the DAQ's Instrument page, http://192.168.8.198:8000/instrument/.
- **Sign-in for the AI features.** Saving rails, and anything else on the Pi that widens what the AI may do, should need a person signed in with their DAQ account. Use the DAQ's hand-off; the Pi never sees a password:
  1. Send the browser to `http://192.168.8.198:8000/instrument/handoff?to=<url-encoded return URL>`. The DAQ accepts return URLs starting with `http://xbox-pi:8088/`, `http://192.168.8.116:8088/`, or the same two on `:8089`.
  2. The DAQ signs the person in if needed. It then redirects to `<return URL>?xsphere_token=<b64url(claims_json)>.<b64url(mac)>`. Base64url has no padding: add `=` back before decoding.
     - `mac = HMAC-SHA256(secret, claims_json_bytes).digest()`, the raw 32 bytes;
     - claims: `{"v":1, "typ":"person", "sub":"<account id>", "name":"…", "aud":"xsphere-slow-control", "iat":…, "exp":iat+120, "nonce":"…"}`.
  3. Verify the mac, `aud == "xsphere-slow-control"`, `exp > now`, and that the `nonce` is unused. Then set your own session cookie, for example 12 h, HttpOnly, SameSite=Lax.
  4. Record the person's name in the audit log for rails saves.

### 7. The AI's tools

- `get_ai_control` (and the REST equivalent) should report the instrument state, the grant's age and `in_force`.
- A refused write should say which box to ask a person to tick, or that the instrument is off.
- There must be no AI tool that changes the grant, the ticks or the secret.

### 8. Fallback

Keep a config switch (for example `instrument.mode: "grant" | "arms"`) so Lucas can go back to the old arm buttons if the DAQ is down for long. Default it to "grant" once deployed.

## Rules for the work

- **Tests on the DAQ PC.** The Pi's env has no pytest. Cover:
  - the test vector;
  - a forged grant, a stale grant, and a lower `seq`;
  - off and unticked;
  - the grace time;
  - the turbo rails;
  - the hand-off token: good, expired, replayed, wrong `aud`.
- **Deploying** follows the usual path:
  - the Pi can't fetch from GitHub, so push by SHA into its repo over ssh;
  - base the work on what the Pi runs;
  - restart only `xsphere-aicontrol`, with XV3 closed;
  - tell the AI control session first;
  - only when Lucas can act on the new page right away: the restart drops every arm.
- **Ask first** before deploying, before copying the secret, and before any change to the PLC or slow-control service.
- **Before you finish,** tell me the config keys you added, where the secret goes, and what the DAQ page should expect from the two new endpoints. If any of the contract above doesn't fit aicontrol, say so rather than bending it silently.
