# Instrument On / Instrument Off

Lucas asked for this on 2026-12-20. Accounts and an On/Off switch for the whole rig decide what the AI may do, on the DAQ and on slow control. The code is in `xsphere_daq/instrument.py`, `accounts.py` and `notify.py`, and the page is `/instrument/` ("Instrument On/Off" in the panel's rail).

## What it does

- **Instrument ON.** The AI may use exactly the boxes ticked on the Instrument page, on both machines, with no time limit. Every signed-in person gets a status email:
  - when it turns on;
  - every 12 h while it stays on;
  - when it turns off.
- **Instrument OFF.** The AI may change nothing.
  - Stops and offs always pass, so a drive it started is never left running.
  - Turning it off moves no hardware.
- **Signed-in people drive by hand, on or off.** Signing in replaces the operator key for people. A browser that is not signed in (and has no key) can only look. On the DAQ, anything that is neither a signed-in person nor the key is treated as the AI.
- **The ticks can be set ahead of time**, with the instrument off.

| Who | May |
|---|---|
| Anyone | look; read `/instrument/api/state`, the status text, the grant |
| The operator key | make an account (every account needs it); turn off; change ticks; sign someone out; delete an account |
| A signed-in person | everything the key does except making accounts, plus **turn on** (a named person who gets the emails) |
| The AI | read only. Its writes to the DAQ pass only with the instrument on and their box ticked |

**How long it stays on.** It stays on across panel restarts, until someone turns it off or the last signed-in person signs out. A sign-in lasts until its owner signs out, someone signs it out, or the account is deleted.

## The DAQ boxes

Each box opens these write routes for the AI:

| Box | Routes | Ticked on a fresh install |
|---|---|---|
| Nebulizer bursts | `/experiment/api/burst`, `/rigol/` | yes |
| Laser current | `/wfg/api/laser/*`, `/wfg/` CH1, the older `/laser/` | yes |
| IR waveplate | `/laserpower/` | no |
| Tip-tilt mirror | `/tiptilt/`, `/piezo/`, `/rigol2/`, `/wfg/` CH2 | no |
| AWG noise uploads | `/awgnoise/` (plus the target's own box: laser for `dg1022z:1`, tip-tilt otherwise) | yes |
| Focus stage | `/lens/` | no |
| Chopper | `/chopper/` | yes |
| PicoScope | `/scope/` | yes |
| Cameras and recordings | `/cameras/`, `/acquire/` | yes |
| RGA scans | `/rga/`: scans, trends, single masses, leak checks (`/rga/api/leak*`, with the filament already on), mass lock, zero (CA), MI MF SA NF, TP?, IN0, connect. People only (any box): the filament, ionizer, multiplier, degas, IN1/IN2, CL, TP0/TP1, storage, tuning, the terminal, release | no |

The fresh-install ticks follow the 11-27 working agreement: bursts and the laser yes; the mirror, waveplate and lens only after asking.

The RGA box (Lucas 2026-12-20) lets the AI scan, never switch the head. Its people-only routes are refused to the AI even when the box is ticked. Its stops (`/rga/api/stop`, `filament-stop`, `cdem-stop`, `degas/stop`, `masslock-stop`, `leak/stop`) always pass. A leak check never turns the filament on, so the AI can run one only after a person has. Separately, the RGA's own pressure interlock on `vac_ghs` refuses the filament, a degas and the multiplier to everyone. Only a signed-in person may override it, with a written reason, which is logged.

Other rules on the DAQ side:

- **A `/wfg/` write that names no channel** needs both the laser box and the tip-tilt box.
- **Never gated:**
  - stops and offs (`/stop`, `-stop`, `/unmodulate`, `/siggen-off`, `/api/off`, `/wfg/api/laser/off`);
  - `/wfg/api/preview` and `/awgnoise/api/build`, which only compute.
- **People only:** `/slow/api/set` (the dashboard's slow-control cards: LN2 and pneumatic valves, turbo mode, zone expressions). Until now it had no check at all. The AI drives slow control only through the Pi's aicontrol service, inside its limits.
- **Nebulizer bursts** follow the instrument with no expiry. The budget is 10 % of any 24 h (8640 s), with the same longest burst (15 s) and gap (3 s). The 24 h window is kept in memory, so a panel restart starts it afresh.
  - The old AI-access arm (`/experiment/api/arm`, `/api/access`) answers 409 and points here.
  - The dashboard's AI-access button shows Instrument ON/OFF and opens this page.
- **A run-list hand-over** auto-approves the AI's run lists only while the instrument is on. When it is off they wait for a person, as they would with no hand-over.
- **Still in force:** the controls lock (a person can always take the controls), the laser's rails and its Enable lock, the K-Cubes (operator only), readiness.

## The slow-control boxes

Heaters, LN2 valves, pneumatic gas valves and turbo pumps. Ticked on a fresh install: heaters and LN2 only.

- **They take effect only once aicontrol is updated** to read the signed grant. The prompt for that session is below.
- **Until then**, its arms are still set on the Pi's Control page, as before.
- **The page lists the Pi's own groups** once the Pi publishes them. It also shows what the Pi says is in force.

## Setting up email

The sender is an SMTP account someone sets up for the rig. It is not created by the AI. On 12-21 Lucas chose a Gmail account just for the rig.

**The quick way (Gmail).** At the DAQ PC, in a terminal in the repo, run `python -m xsphere_daq.notify setup`. It asks for:

- the rig's Gmail address;
- the app password, hidden as you type;
- where to send a test email.

It writes the file below and sends the test. `python -m xsphere_daq.notify test <address>` sends another test later.

**Without an app password (Google Apps Script).** On 12-21 Google would not give the new rig account an app password. Gmail no longer takes a normal account password over SMTP, so the other way is a small script in the rig's own Google account that sends what the panel posts to it. Run `python -m xsphere_daq.notify setup-google`. It:

- writes the script with a fresh random secret to `%USERPROFILE%\.xsphere\rig_mailer.gs` and opens it in Notepad;
- walks you through pasting it at https://script.google.com and deploying it as a web app (Execute as: Me, Who has access: Anyone);
- asks for the web app URL (it ends in `/exec`), writes `notify.json` as `{"apps_script_url", "secret", "from", "panel_url", "every_hours"}`, and sends a test.

Only someone with the secret can make the script send. A consumer Google account can send to about 100 recipients a day this way, far more than two emails a day per person. Running the command again keeps the secret of a script already pasted.

**By hand (any provider).** Put the account's details in `%USERPROFILE%\.xsphere\notify.json` on the DAQ PC. Never put them in the repo: the file holds a password.

```json
{
  "smtp_host": "smtp.gmail.com",
  "smtp_port": 587,
  "starttls": true,
  "username": "the-rig-account@gmail.com",
  "password": "the app password",
  "from": "xsphere rig <the-rig-account@gmail.com>",
  "panel_url": "http://192.168.8.198:8000/instrument/"
}
```

- **Gmail** needs 2-step verification on the account and an app password (Google Account → Security → App passwords). Any provider's SMTP works the same way.
- **Port 465:** add `"ssl": true` instead of STARTTLS.
- **Interval:** `"every_hours"` changes the 12.
- **No restart needed:** the file is read at every send.
- **To check it**, press "Send me a test email" on the page.
- **Without the file**, nothing is sent and the page says so in orange.

**Texts.** The phone number on each account is kept for texts later. Lucas chose email only for now.

## Files

| What | Where |
|---|---|
| Accounts, with scrypt password hashes | `%USERPROFILE%\.xsphere\accounts.json` |
| Sign-ins, stored as token hashes only | `%USERPROFILE%\.xsphere\sessions.json` |
| On/off, the ticks, the last status email | `%USERPROFILE%\.xsphere\instrument.json` |
| The secret shared with slow control | `%USERPROFILE%\.xsphere\instrument.secret` (made on first start; copy to the Pi) |
| The email account | `%USERPROFILE%\.xsphere\notify.json` (you write it) |
| The log: on/off, ticks, sign-ups, sign-ins, emails, the AI's refused writes | `D:\xsphere-data\instrument\<day>.jsonl` |

Where test and simulated panels keep these files:

- **A `--slow sim` panel** keeps everything beside its runs (`runs-sim\instrument`), never in `~/.xsphere`.
- **A test panel** (`create_panel` without `instrument=`) keeps the old rules.
- **A panel started with `--slow auto` for testing** would share the rig's accounts and send emails. Start such panels with `--instrument off` or `--instrument <folder>`.

## For the AI sessions

- **`python -m xsphere_daq.instrument watch`** prints one line per On, Off and tick change. Attach it as a Monitor beside the controls watcher. "INSTRUMENT OFF" means: stop driving; stops still pass.
- **A refused write** gets 403, with `{"detail": …, "instrument": {"on", "needs"}}`. The detail names the box to ask for.
- **`rig_status`** says "AI access: ON (Instrument ON, nebulizer ticked, …; no time limit)" or why it is off.

## What it protects, honestly

- **What it stops:** anyone on the LAN, and any tool, from turning the rig on or giving itself rights. Accounts need the operator key. Turning on needs a password sign-in. The AI's HTTP calls carry no sign-in cookie.
- **What it does not stop:**
  - a process on this PC that deliberately reads `~/.xsphere` or a browser's cookie store;
  - a person who signs in inside an AI's own browser pane: that pane then has their rights. Sign in in your own browser.
- **Plain HTTP:** the panel is served without encryption, as before, so passwords cross the LAN in the clear when signing in from another machine.

## The slow-control side: the contract

The DAQ is the authority for both machines. Slow control reads one signed document.

### The grant

`GET http://<daq>:8000/instrument/api/grant`; the DAQ is 192.168.8.198 on DHCP today:

```json
{"v": 1, "issuer": "xsphere-daq", "seq": 7, "issued_ts": 1797753600.0,
 "issued_utc": "2026-12-20T08:00:00Z", "valid_s": 60.0, "on": true,
 "since_utc": "2026-12-20T07:00:00Z", "by": "Test Person",
 "slow": {"heaters": true, "ln2": true, "pneumatic": false, "turbo": false},
 "daq": {"nebulizer": true, "laser": true},
 "sig": "6d484f7e40464bb4750288bbf6742ae5531f0dfb6f1cdd0a304c53e6269c7c85"}
```

That one is a test vector: secret = the ASCII string `0123456789abcdef` repeated 4 times (64 characters).

**The signature:**

```
sig = HMAC-SHA256(key = secret file's text, stripped, as ASCII bytes (NOT hex-decoded),
                  msg = json.dumps(grant_without_sig, sort_keys=True, separators=(",", ":"),
                                   ensure_ascii=True).encode("ascii")).hexdigest()
```

In Python, re-serializing the parsed JSON reproduces the bytes, because floats round-trip.

**When to trust a grant:**

- the signature is good;
- `abs(now - issued_ts) <= valid_s` (60 s);
- `seq` is not lower than the last accepted one. The DAQ keeps `seq` across restarts.

**What the grant means:**

- `on` false, or no trusted grant: the AI gets nothing.
- Otherwise the AI gets group G only if `slow[G]` is true, and still inside the Pi's rails.
- A group the grant does not name is off.

### Signing a person in on the Pi

1. Send the browser to `http://<daq>:8000/instrument/handoff?to=<url-encoded Pi URL>`. The `to` address must start with `http://xbox-pi:8088/`, `http://192.168.8.116:8088/`, or the same two on `:8089`.
2. The DAQ signs the person in if needed. It then redirects to `<to>?xsphere_token=<b64url(json)>.<b64url(mac)>`:
   - `mac = HMAC-SHA256(secret, json_bytes).digest()`;
   - the claims are `{"v":1,"typ":"person","sub":<account id>,"name":…,"aud":"xsphere-slow-control","iat":…,"exp":iat+120,"nonce":…}`.
3. The Pi checks the mac, `aud`, `exp` and an unused `nonce`, then sets a session of its own.

## The prompt for the slow-control session

In `docs/ai-handoff/slow-control-instrument-prompt.md`: give it to the session that works on Moore-Lab/xsphere-slow-control.
