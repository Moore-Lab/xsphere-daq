"""Messages to the people running the instrument: email for now (2026-12-20).

Lucas: "If you are logged in, every 12 hours you should get an email or a text
message telling you that the instrument is on and give you a status update of
the state of the machine (pressure, temperature, AI status)." He chose email
only for now; the phone number on each account waits for a text service.

SETTING IT UP: ``python -m xsphere_daq.notify setup`` at the rig writes the
file for a Gmail sender (Lucas chose a rig Gmail, 12-21) and sends a test; the
app password is asked with getpass. By hand: the sender is an SMTP account
someone sets up for the rig (any provider's SMTP works), written
into ``notify.json`` in the instrument's folder (``~/.xsphere/notify.json``
on the rig). Never in the repo: it holds a password. Example::

    {
      "smtp_host": "smtp.gmail.com",
      "smtp_port": 587,
      "starttls": true,
      "username": "rig.account@gmail.com",
      "password": "the app password",
      "from": "xsphere rig <rig.account@gmail.com>",
      "panel_url": "http://192.168.8.198:8000/instrument/"
    }

``smtp_port`` 465 with ``"ssl": true`` uses SMTPS instead of STARTTLS.
``every_hours`` (default 12) changes the status interval. Without the file,
or with it incomplete, nothing is sent and the Instrument page says so.
"""

from __future__ import annotations

import json
import os
import smtplib
import ssl
import time
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from typing import Iterable, List, Optional

REQUIRED = ("smtp_host", "from")
# The other way to send (12-21: Google would not give the rig Gmail an app
# password): a Google Apps Script web app in the rig account that mails what
# the panel posts to it, if the shared secret matches. See APPS_SCRIPT.
APPS_SCRIPT_REQUIRED = ("apps_script_url", "secret")
APPS_SCRIPT_NAME = "xsphere rig"
DEFAULT_EVERY_H = 12.0


class Mailer:
    def __init__(self, folder: str, sender=None):
        self.path = os.path.join(folder, "notify.json")
        # ``sender(cfg, msg)`` replaces the SMTP send (tests).
        self._sender = sender

    def config(self) -> dict:
        try:
            with open(self.path, encoding="utf-8-sig") as fh:
                cfg = json.load(fh)
            return cfg if isinstance(cfg, dict) else {}
        except FileNotFoundError:
            return {}
        except (OSError, ValueError) as exc:
            return {"_error": f"{os.path.basename(self.path)} could not be read: {exc}"}

    def status(self) -> dict:
        """Is email set up? Never returns the password."""
        cfg = self.config()
        if cfg.get("_error"):
            return {"configured": False, "why": cfg["_error"], "file": self.path}
        if cfg.get("apps_script_url"):
            missing = [k for k in APPS_SCRIPT_REQUIRED if not cfg.get(k)]
        else:
            missing = [k for k in REQUIRED if not cfg.get(k)]
        if missing:
            return {"configured": False, "file": self.path,
                    "why": ("email is not set up: " + ", ".join(missing) + " missing in "
                            + self.path) if cfg else
                           f"email is not set up: no {self.path}"}
        if cfg.get("apps_script_url"):
            return {"configured": True, "file": self.path, "via": "apps_script",
                    "from": cfg.get("from") or APPS_SCRIPT_NAME,
                    "host": "Google Apps Script", "every_hours": self.every_hours()}
        return {"configured": True, "file": self.path, "via": "smtp", "from": cfg.get("from"),
                "host": f"{cfg['smtp_host']}:{cfg.get('smtp_port', 587)}",
                "every_hours": self.every_hours()}

    def every_hours(self) -> float:
        try:
            h = float(self.config().get("every_hours", DEFAULT_EVERY_H))
            return h if h > 0 else DEFAULT_EVERY_H
        except (TypeError, ValueError):
            return DEFAULT_EVERY_H

    def panel_url(self) -> str:
        return str(self.config().get("panel_url") or "")

    def send(self, to: Iterable[str], subject: str, body: str) -> dict:
        """Send one message to every address in ``to``. Never raises."""
        to = [t for t in to if t]
        if not to:
            return {"sent": False, "why": "no one to send to"}
        st = self.status()
        if not st["configured"]:
            return {"sent": False, "why": st["why"]}
        cfg = self.config()
        msg = EmailMessage()
        msg["From"] = cfg.get("from") or APPS_SCRIPT_NAME
        msg["To"] = ", ".join(to)
        msg["Subject"] = subject
        msg["Date"] = formatdate(localtime=True)
        msg["Message-ID"] = make_msgid(domain="xsphere-daq")
        msg.set_content(body)
        try:
            if self._sender is not None:
                self._sender(cfg, msg)
            elif cfg.get("apps_script_url"):
                _apps_script_send(cfg, msg)
            else:
                _smtp_send(cfg, msg)
            return {"sent": True, "to": to, "t": time.time()}
        except Exception as exc:                       # never sink the caller
            return {"sent": False, "why": f"{type(exc).__name__}: {exc}", "to": to}


def _apps_script_send(cfg: dict, msg: EmailMessage) -> None:
    """POST the message to the rig account's Apps Script web app (APPS_SCRIPT).

    Google answers a web-app POST with a 302 to script.googleusercontent.com;
    the script has already run by then, and following the redirect (urllib
    turns it into a GET) fetches its JSON answer.
    """
    import urllib.request
    name = cfg.get("from") or APPS_SCRIPT_NAME
    if "<" in name:                                  # "xsphere rig <x@y>" -> "xsphere rig"
        name = name.split("<")[0].strip() or APPS_SCRIPT_NAME
    data = json.dumps({"secret": cfg["secret"],
                       "to": [t.strip() for t in str(msg["To"]).split(",") if t.strip()],
                       "subject": str(msg["Subject"]), "body": msg.get_content(),
                       "name": name}).encode("utf-8")
    req = urllib.request.Request(cfg["apps_script_url"], data=data, method="POST",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=float(cfg.get("timeout_s", 30))) as resp:
        raw = resp.read().decode("utf-8", "replace")
    try:
        ans = json.loads(raw)
    except ValueError:
        # An HTML page instead of JSON: usually the deployment is not "Anyone"
        # or the URL is the editor's, not the /exec one.
        raise RuntimeError("the Apps Script did not answer with JSON (is it deployed as a "
                           "web app with access 'Anyone', and is the URL the one ending "
                           "in /exec?)")
    if not ans.get("ok"):
        raise RuntimeError(f"the Apps Script refused: {ans.get('why') or ans}")


def _smtp_send(cfg: dict, msg: EmailMessage) -> None:
    host, port = cfg["smtp_host"], int(cfg.get("smtp_port", 587))
    timeout = float(cfg.get("timeout_s", 20))
    ctx = ssl.create_default_context()
    if cfg.get("ssl") or port == 465:
        server = smtplib.SMTP_SSL(host, port, timeout=timeout, context=ctx)
    else:
        server = smtplib.SMTP(host, port, timeout=timeout)
    try:
        server.ehlo()
        if not (cfg.get("ssl") or port == 465) and cfg.get("starttls", True):
            server.starttls(context=ctx)
            server.ehlo()
        if cfg.get("username"):
            server.login(cfg["username"], cfg.get("password", ""))
        server.send_message(msg)
    finally:
        try:
            server.quit()
        except Exception:
            pass


# ------------------------------------------------------------ the report ----
def _num(v, fmt: str) -> str:
    try:
        return format(float(v), fmt)
    except (TypeError, ValueError):
        return "?"


def _clock(t: Optional[float]) -> str:
    if not t:
        return "?"
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(t))


def status_text(inst: dict, cond: Optional[dict] = None, extra: Optional[dict] = None
                ) -> str:
    """The status message: instrument, pressure, temperatures, AI.

    ``inst`` is Instrument.state(); ``cond`` is rig.conditions() (or None when
    the panel has no experiment surface); ``extra`` carries what only the panel
    knows: the controls holder, AI nebulizing in the last hours, the slow-control
    AI service's own view, the last AI actions.
    """
    extra = extra or {}
    L: List[str] = []
    if inst.get("on"):
        by = (inst.get("by") or {}).get("name") or "?"
        L.append(f"The instrument is ON, since {_clock(inst.get('since'))} (turned on by {by}).")
    else:
        L.append("The instrument is OFF.")
    names = [p["name"] for p in inst.get("signed_in") or []]
    L.append("Signed in: " + (", ".join(names) if names else "nobody") + ".")
    L.append("")

    L.append("PRESSURE AND TEMPERATURES")
    if not cond:
        L.append("  (this panel has no experiment surface: no conditions to report)")
    else:
        slow = cond.get("slow") or {}
        sig = slow.get("signals") or {}

        def v(sid, fmt, unit):
            s = sig.get(sid) or {}
            fresh = s.get("freshness")
            mark = "" if fresh in ("fresh", None) else f" ({fresh})"
            return f"{_num(s.get('value'), fmt)} {unit}{mark}"

        if not slow.get("ok"):
            L.append(f"  slow control is not answering: {slow.get('error') or '?'}")
        L.append(f"  Chamber (Setra #4): {v('p_chamber_setra4', '.1f', 'mbar')}"
                 f"    Ballast (Setra #1, since 12-21): {v('p_xe_cube', '.1f', 'mbar')}")
        L.append(f"  Cube top {v('t_cube_top_cal', '.2f', 'K')}, bottom "
                 f"{v('t_cube_bottom_cal', '.2f', 'K')}, nozzle {v('t_cube_nozzle_cal', '.2f', 'K')}")
        L.append(f"  LN2 vessel base {v('t_lnvessel_base', '.1f', 'K')}, LN2 probe "
                 f"{v('level_cryostat_probe', '.2f', 'V')}")
        L.append(f"  Heaters: top {v('pid_top_output', '.0f', '%')}, bottom "
                 f"{v('pid_bottom_output', '.0f', '%')}, nozzle {v('pid_nozzle_output', '.0f', '%')}")
        il = (sig.get("interlocks_ok") or {}).get("value")
        L.append(f"  Interlocks: {'ok' if il else 'NOT OK' if il is False else '?'}")
        sat = (cond.get("saturation") or {}).get("summary")
        if sat:
            L.append(f"  {sat}")
        ready = (cond.get("readiness") or {}).get("summary")
        if ready:
            L.append(f"  Readiness: {ready}")
    L.append("")

    L.append("AI")
    perms = inst.get("permissions") or {}
    labels = {g["key"]: g["label"] for g in inst.get("daq_groups") or []}
    slabels = {g["key"]: g["label"] for g in inst.get("slow_groups") or []}
    daq_on = [labels.get(k, k) for k, ok in (perms.get("daq") or {}).items() if ok]
    slow_on = [slabels.get(k, k) for k, ok in (perms.get("slow") or {}).items() if ok]
    state = "may use" if inst.get("on") else "would get, once turned on"
    L.append(f"  On the DAQ the AI {state}: " + (", ".join(daq_on) or "nothing"))
    L.append(f"  On slow control the AI {state}: " + (", ".join(slow_on) or "nothing"))
    if extra.get("controls"):
        c = extra["controls"]
        L.append(f"  Controls: held by {c.get('holder', '?')}"
                 + (f" since {_clock(c.get('since'))}" if c.get("since") else ""))
    if extra.get("nebulized"):
        n = extra["nebulized"]
        L.append(f"  AI nebulizing, last 24 h: {n.get('bursts', 0)} burst(s), "
                 f"{_num(n.get('used_s'), '.0f')} s of {_num(n.get('budget_s'), '.0f')} s allowed")
    if extra.get("slow_ai"):
        L.append(f"  Slow-control AI service: {extra['slow_ai']}")
    if extra.get("last_ai"):
        L.append(f"  Last AI action on the DAQ: {extra['last_ai']}")
    L.append("")
    url = extra.get("panel_url")
    L.append("To turn it off, or sign out (the last sign-out turns it off): "
             + (url if url else "the Instrument page on the DAQ panel (/instrument/)") + ".")
    return "\n".join(L)


# ------------------------------------------------------------- the setup ----
GMAIL = {"smtp_host": "smtp.gmail.com", "smtp_port": 587, "starttls": True}
DEFAULT_PANEL_URL = "http://192.168.8.198:8000/instrument/"


def _default_folder() -> str:
    # Same rule as instrument.default_folder (not imported: instrument imports us).
    return os.environ.get("XSPHERE_ACCOUNTS_DIR") or os.path.join(
        os.path.expanduser("~"), ".xsphere")


def setup(folder: Optional[str] = None, address: Optional[str] = None,
          password: Optional[str] = None, to: Optional[str] = None,
          panel_url: Optional[str] = None, overwrite: Optional[bool] = None,
          ask=input, ask_secret=None, out=print, sender=None) -> int:
    """Write notify.json for a Gmail sender and send one test message.

    Run by a person at the rig (``python -m xsphere_daq.notify setup``): the app
    password is read with getpass, so it is never echoed, never on a command
    line and never seen by whoever wrote the command. Returns 0 when the test
    email went out.
    """
    import getpass
    ask_secret = ask_secret or getpass.getpass
    folder = folder or _default_folder()
    path = os.path.join(folder, "notify.json")
    if os.path.exists(path) and not overwrite:
        if overwrite is False or ask(f"{path} exists. Replace it? [y/N] ").strip().lower() \
                not in ("y", "yes"):
            out("Left it as it was.")
            return 1
    address = (address or ask("Rig Gmail address: ")).strip()
    if "@" not in address:
        out("That is not an email address.")
        return 1
    if password is None:
        password = ask_secret("App password (16 letters; hidden as you type): ")
    password = "".join(password.split())          # Google shows it in groups of 4
    if not password:
        out("No password given: nothing written.")
        return 1
    to = (to or ask(f"Send the test email to [{address}]: ").strip() or address)
    cfg = dict(GMAIL, username=address, password=password,
               **{"from": f"xsphere rig <{address}>"},
               panel_url=panel_url or DEFAULT_PANEL_URL, every_hours=DEFAULT_EVERY_H)
    os.makedirs(folder, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=2)
    os.replace(tmp, path)
    out(f"Wrote {path}.")
    res = Mailer(folder, sender=sender).send(
        [to], "xsphere rig: email is set up",
        "This is a test from the xsphere DAQ panel.\n\n"
        "The rig sends an email when the instrument is turned on or off, and a "
        f"status update every {DEFAULT_EVERY_H:g} hours while it is on, to everyone "
        f"signed in.\n\nInstrument page: {cfg['panel_url']}\n")
    if res.get("sent"):
        out(f"Test email sent to {to}. The panel uses it from now on; no restart needed.")
        return 0
    out(f"The test email did not go out: {res.get('why')}")
    if "535" in str(res.get("why")) or "Authentication" in str(res.get("why")):
        out("Gmail refused the sign-in: use an app password (Google Account > Security >"
            " 2-Step Verification > App passwords), not the account password.")
    out(f"{path} was kept; run this again to replace it.")
    return 1


APPS_SCRIPT = """// xsphere rig mailer (xsphere_daq/notify.py). The DAQ panel posts
// {secret, to, subject, body, name}; this sends it from the account that owns
// the script. Deploy > New deployment > Web app, Execute as: Me,
// Who has access: Anyone. The secret is what keeps others from using it.
const SECRET = '__SECRET__';

function doPost(e) {
  let d;
  try { d = JSON.parse(e.postData.contents); }
  catch (err) { return out_({ok: false, why: 'not JSON'}); }
  if (d.secret !== SECRET) return out_({ok: false, why: 'wrong secret'});
  const to = [].concat(d.to || []).map(String).filter(String).join(',');
  if (!to) return out_({ok: false, why: 'no one to send to'});
  MailApp.sendEmail({to: to, subject: String(d.subject || 'xsphere rig'),
                     body: String(d.body || ''), name: String(d.name || 'xsphere rig')});
  return out_({ok: true, quota_left: MailApp.getRemainingDailyQuota()});
}

function doGet() { return out_({ok: true, alive: true}); }

function out_(o) {
  return ContentService.createTextOutput(JSON.stringify(o))
      .setMimeType(ContentService.MimeType.JSON);
}
"""

APPS_SCRIPT_STEPS = """\
1. Open {script_file} (Notepad has it open if it could) and copy all of it.
2. In a browser signed in to the rig's Google account, go to
   https://script.google.com and press "New project".
3. Select everything in the editor, paste over it, and save (Ctrl+S).
4. Deploy > New deployment > the gear > Web app.
   Execute as: Me.  Who has access: Anyone.  Press Deploy.
5. Google asks to authorize: pick the rig account. If it says
   "Google hasn't verified this app": Advanced > Go to ... (unsafe) > Allow.
   (It is your own script; it can only send mail as the rig account.)
6. Copy the "Web app" URL (it ends in /exec) and paste it below.
"""


def setup_google(folder: Optional[str] = None, url: Optional[str] = None,
                 to: Optional[str] = None, panel_url: Optional[str] = None,
                 overwrite: Optional[bool] = None, ask=input, out=print, sender=None,
                 open_file=None) -> int:
    """Set up the Apps Script sender: no app password, no 2-step verification.

    Writes the script (with a fresh secret) next to notify.json, walks the
    person through pasting and deploying it, then writes notify.json and sends
    a test. Returns 0 when the test went out.
    """
    import secrets
    folder = folder or _default_folder()
    path = os.path.join(folder, "notify.json")
    if os.path.exists(path) and not overwrite:
        if overwrite is False or ask(f"{path} exists. Replace it? [y/N] ").strip().lower() \
                not in ("y", "yes"):
            out("Left it as it was.")
            return 1
    os.makedirs(folder, exist_ok=True)
    script_file = os.path.join(folder, "rig_mailer.gs")
    secret = None
    if os.path.exists(script_file):               # keep the secret of a script already pasted
        import re
        m = re.search(r"const SECRET = '([0-9a-f]{32,})'", open(script_file, encoding="utf-8").read())
        secret = m.group(1) if m else None
    secret = secret or secrets.token_hex(24)
    with open(script_file, "w", encoding="utf-8") as fh:
        fh.write(APPS_SCRIPT.replace("__SECRET__", secret))
    if url is None:
        if open_file is None and os.name == "nt":
            open_file = lambda f: __import__("subprocess").Popen(["notepad.exe", f])
        if open_file:
            try:
                open_file(script_file)
            except Exception:
                pass
        out(APPS_SCRIPT_STEPS.format(script_file=script_file))
        url = ask("Web app URL: ")
    url = (url or "").strip()
    if not url.startswith("https://script.google.com/") or not url.rstrip("/").endswith("/exec"):
        out("That is not a web app URL: it starts with https://script.google.com/ and "
            "ends in /exec. Nothing written; run this again (the script keeps its secret).")
        return 1
    to = (to or ask("Send the test email to: ")).strip()
    if "@" not in to:
        out("That is not an email address. Nothing written.")
        return 1
    cfg = {"apps_script_url": url, "secret": secret, "from": APPS_SCRIPT_NAME,
           "panel_url": panel_url or DEFAULT_PANEL_URL, "every_hours": DEFAULT_EVERY_H}
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=2)
    os.replace(tmp, path)
    out(f"Wrote {path}.")
    res = Mailer(folder, sender=sender).send(
        [to], "xsphere rig: email is set up",
        "This is a test from the xsphere DAQ panel.\n\n"
        "The rig sends an email when the instrument is turned on or off, and a "
        f"status update every {DEFAULT_EVERY_H:g} hours while it is on, to everyone "
        f"signed in.\n\nInstrument page: {cfg['panel_url']}\n")
    if res.get("sent"):
        out(f"Test email sent to {to}. The panel uses it from now on; no restart needed.")
        return 0
    out(f"The test email did not go out: {res.get('why')}")
    out(f"{path} was kept; fix the deployment and run "
        f"`python -m xsphere_daq.notify test {to}`, or run this again.")
    return 1


def main(argv: Optional[List[str]] = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="python -m xsphere_daq.notify",
                                 description="Email for the Instrument On/Off page.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("setup", help="write notify.json for a Gmail sender and send a test")
    s.add_argument("--address", help="the rig's Gmail address (asked if left out)")
    s.add_argument("--to", help="where the test goes (default: the rig address)")
    s.add_argument("--panel-url", help=f"link in the emails (default {DEFAULT_PANEL_URL})")
    s.add_argument("--folder", help="default ~/.xsphere (or XSPHERE_ACCOUNTS_DIR)")
    g = sub.add_parser("setup-google",
                       help="send through a Google Apps Script (no app password needed)")
    g.add_argument("--to", help="where the test goes (asked if left out)")
    g.add_argument("--panel-url", help=f"link in the emails (default {DEFAULT_PANEL_URL})")
    g.add_argument("--folder", help="default ~/.xsphere (or XSPHERE_ACCOUNTS_DIR)")
    t = sub.add_parser("test", help="send a test with the notify.json that is there")
    t.add_argument("to")
    t.add_argument("--folder")
    a = ap.parse_args(argv)
    if a.cmd == "setup":
        return setup(a.folder, a.address, to=a.to, panel_url=a.panel_url)
    if a.cmd == "setup-google":
        return setup_google(a.folder, to=a.to, panel_url=a.panel_url)
    m = Mailer(a.folder or _default_folder())
    res = m.send([a.to], "xsphere rig: test", "A test from the xsphere DAQ panel.\n")
    print("sent" if res.get("sent") else f"not sent: {res.get('why')}")
    return 0 if res.get("sent") else 1


if __name__ == "__main__":
    raise SystemExit(main())
