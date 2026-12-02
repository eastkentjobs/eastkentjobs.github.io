"""
Weekly email to front of house: everything to print for the Jobcentre this week, so nobody has to fetch it.

Sent once a week by the Monday morning update (or the next update if Monday's didn't run) through Brevo's email service:
  * the hot jobs sheet (PDF)
  * only the NEW noticeboard cards (A3 and A4, for green card) - cards still open stay up
  * which numbered cards to take down and put up

GitHub secrets it needs (Settings -> Secrets and variables -> Actions), for ONE of the two free services:
  BREVO_API_KEY   from brevo.com -> SMTP & API -> API keys
     or
  MAILJET_API_KEY and MAILJET_SECRET_KEY   from mailjet.com -> Account settings -> API keys
  EMAIL_FROM      an address verified in Brevo (Senders), e.g. the project's shared email
  EMAIL_TO        who gets it, e.g. front of house; several separated by commas
Without them it does nothing (and says so). data/email_sent.json remembers the week already sent.

    python scripts/weekly_email.py            # send if this week's hasn't gone yet
    python scripts/weekly_email.py --preview  # write email-preview.html instead of sending
    python scripts/weekly_email.py --force    # send again
"""
import argparse
import base64
import datetime as dt
import html
import json
import os
import sys

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SENT = os.path.join(ROOT, "data", "email_sent.json")


def load(name):
    try:
        return json.load(open(os.path.join(DOCS, name), encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def nice(d):
    d = dt.date.fromisoformat(d)
    return f"{d.day} {d.strftime('%b')}"


def build():
    hot, cards = load("hot-week.json"), load("cards-week.json")
    week = hot.get("week_start") or cards.get("week_start")
    new = [c for c in cards.get("jobs", []) if c.get("new")]
    down = cards.get("take_down", [])
    stay = len(cards.get("jobs", [])) - len(new)
    e = html.escape
    li = lambda c: f"<li><b>No. {c['n']}</b> {e(c['title'])} ({e(c['employer'])})</li>"
    parts = [f"<p>Hello,</p><p>Here's what to print for the jobs noticeboard and desk for the week of <b>{nice(week)}</b>. "
             "Everything is attached; print at <b>Actual size / 100%</b> (not \"Fit to page\").</p>",
             f"<h3>1. Hot jobs sheet</h3><p>Print <i>Hot jobs this week.pdf</i> for the desk ({len(hot.get('jobs', []))} jobs).</p>",
             "<h3>2. Noticeboard cards</h3>"]
    if new:
        if down:
            parts.append("<p><b>Take down:</b></p><ul>" + "".join(li(c) for c in down) + "</ul>")
        parts.append("<p><b>Print and put up</b> (onto green card, cut along the dotted lines):</p><ul>"
                     + "".join(li(c) for c in new) + "</ul>")
        if stay:
            parts.append(f"<p>The other {stay} cards stay up - their jobs are still open.</p>")
        parts.append("<p>Use <i>New cards A3.pdf</i> (6 a sheet) if the printer takes A3 card, otherwise <i>New cards A4.pdf</i> (3 a sheet).</p>")
    else:
        parts.append("<p>No changes this week: every card stays up.</p>")
    parts.append("<p>Each QR code opens the employer's own advert. This email is sent automatically every week.</p>")
    subject = f"Jobs to print w/c {nice(week)}: hot jobs" + (f" + {len(new)} new card{'s' if len(new) != 1 else ''}" if new else ", cards unchanged")
    files = [("Hot jobs this week.pdf", "hot-jobs-this-week.pdf")]
    if new:
        files += [("New cards A3.pdf", "job-cards-A3-green-card.pdf"), ("New cards A4.pdf", "job-cards-A4-green-card.pdf")]
    att = []
    for name, f in files:
        p = os.path.join(DOCS, "usb", f)
        if os.path.exists(p):
            att.append({"name": name, "content": base64.b64encode(open(p, "rb").read()).decode()})
        else:
            print(f"!! missing {f} - not attached")
    return week, subject, "\n".join(parts), att


REPO = os.environ.get("GITHUB_REPOSITORY", "eastkentjobs/eastkentjobs.github.io")


def release(out_dir):
    """Write this week's GitHub release (the files + notes). GitHub emails everyone who follows the project's
    releases (e.g. the project's Outlook inbox, which forwards it to front of house)."""
    hot, cards = load("hot-week.json"), load("cards-week.json")
    week = hot.get("week_start") or cards.get("week_start")
    new = [c for c in cards.get("jobs", []) if c.get("new")]
    down = cards.get("take_down", [])
    tag = f"print-{week}"
    files = [("Hot-jobs-this-week.pdf", "hot-jobs-this-week.pdf")]
    if new:
        files += [("New-cards-A3.pdf", "job-cards-A3-green-card.pdf"), ("New-cards-A4.pdf", "job-cards-A4-green-card.pdf")]
    os.makedirs(out_dir, exist_ok=True)
    import shutil
    got = []
    for name, f in files:
        src = os.path.join(DOCS, "usb", f)
        if os.path.exists(src):
            shutil.copy(src, os.path.join(out_dir, name))
            got.append(name)
    link = lambda n: f"https://github.com/{REPO}/releases/download/{tag}/{n}"
    li = lambda c: f"- **No. {c['n']}** {c['title']} ({c['employer']})"
    md = [f"Here's what to print for the jobs noticeboard and desk for the week of **{nice(week)}**. "
          "Print at **Actual size / 100%** (not \"Fit to page\").", "",
          f"### 1. Hot jobs sheet\n[Download: Hot jobs this week (PDF)]({link('Hot-jobs-this-week.pdf')}) - for the desk.", "",
          "### 2. Noticeboard cards"]
    if new:
        if down:
            md += ["**Take down:**"] + [li(c) for c in down] + [""]
        md += ["**Print onto green card and put up** (cut along the dotted lines):"] + [li(c) for c in new] + [""]
        stay = len(cards.get("jobs", [])) - len(new)
        if stay:
            md.append(f"The other {stay} cards stay up - their jobs are still open.\n")
        md.append(f"[Download: New cards, A3 (6 a sheet)]({link('New-cards-A3.pdf')}) · "
                  f"[Download: New cards, A4 (3 a sheet)]({link('New-cards-A4.pdf')})")
    else:
        md.append("No changes this week: every card stays up.")
    md += ["", "Each QR code opens the employer's own advert. Sent automatically every Monday; "
           "the same files are always on https://eastkentjobs.github.io/week.html"]
    title = f"Jobs to print w/c {nice(week)}" + (f" - hot jobs + {len(new)} new card{'s' if len(new) != 1 else ''}" if new else " - hot jobs, cards unchanged")
    open(os.path.join(out_dir, "notes.md"), "w", encoding="utf-8").write("\n".join(md))
    open(os.path.join(out_dir, "title.txt"), "w", encoding="utf-8").write(title)
    open(os.path.join(out_dir, "tag.txt"), "w", encoding="utf-8").write(tag)
    print(f"Release ready: {tag} | {title} | {', '.join(got)}")


def due(week, force):
    """This week's not sent yet, and it's Monday or later (Sunday's update makes next week's sheets early)."""
    try:
        sent = json.load(open(SENT, encoding="utf-8"))
    except (OSError, ValueError):
        sent = {}
    if force:
        return True
    if sent.get("week") == week:
        print(f"This week's sheets (w/c {week}) have already been sent")
        return False
    if dt.date.today() < dt.date.fromisoformat(week):
        print(f"Next week's sheets are ready; they go out on Monday ({nice(week)})")
        return False
    return True


def mark_sent(week, how):
    os.makedirs(os.path.dirname(SENT), exist_ok=True)
    json.dump({"week": week, "sent": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "how": how},
              open(SENT, "w", encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--no-record", action="store_true", help="a test: don't mark this week as sent")
    ap.add_argument("--release", metavar="DIR", help="if this week's sheets are due, write the GitHub release files to DIR")
    ap.add_argument("--mark-sent", action="store_true", help="record this week as sent (after the release was published)")
    a = ap.parse_args()
    week, subject, body, att = build()
    if not week:
        sys.exit("No weekly picks yet - nothing to send")
    if a.mark_sent:
        mark_sent(week, "GitHub release")
        return
    if a.release:
        if due(week, a.force):
            release(a.release)
        return
    if a.preview:
        open(os.path.join(ROOT, "email-preview.html"), "w", encoding="utf-8").write(f"<h2>{html.escape(subject)}</h2>{body}"
            + "".join(f"<p>📎 {html.escape(x['name'])}</p>" for x in att))
        print("Preview:", subject, "|", ", ".join(x["name"] for x in att))
        return
    try:
        sent = json.load(open(SENT, encoding="utf-8"))
    except (OSError, ValueError):
        sent = {}
    if sent.get("week") == week and not a.force:
        print(f"This week's email (w/c {week}) has already been sent")
        return
    if dt.date.today() < dt.date.fromisoformat(week) and not a.force:
        print(f"Next week's sheets are ready; the email goes on Monday ({nice(week)})")
        return
    key, frm, to = (os.environ.get(k, "").strip() for k in ("BREVO_API_KEY", "EMAIL_FROM", "EMAIL_TO"))
    mj_key, mj_secret = (os.environ.get(k, "").strip() for k in ("MAILJET_API_KEY", "MAILJET_SECRET_KEY"))
    smtp_pw = os.environ.get("SMTP_PASSWORD", "").strip()           # an ordinary mailbox, e.g. a free GMX account
    if not ((key or (mj_key and mj_secret) or smtp_pw) and frm and to):
        print("Weekly email not set up yet (needs BREVO_API_KEY - or MAILJET_API_KEY + MAILJET_SECRET_KEY - "
              "plus EMAIL_FROM and EMAIL_TO secrets) - skipped")
        if a.no_record:
            sys.exit(1)       # a test run should show red when it can't send
        return
    rcpt = [x.strip() for x in to.split(",") if x.strip()]
    if smtp_pw:      # a mailbox's own outgoing server (GMX: mail.gmx.com, port 587), with real attachments
        import smtplib
        from email.message import EmailMessage
        m = EmailMessage()
        m["From"], m["To"], m["Subject"] = f"East Kent Jobs <{frm}>", ", ".join(rcpt), subject
        m.set_content("This week's job sheets to print are attached. (Open in an email app that shows HTML for the full list.)")
        m.add_alternative(body, subtype="html")
        for x in att:
            m.add_attachment(base64.b64decode(x["content"]), maintype="application", subtype="pdf", filename=x["name"])
        host = os.environ.get("SMTP_HOST", "mail.gmx.com")
        with smtplib.SMTP(host, int(os.environ.get("SMTP_PORT", "587")), timeout=60) as sv:
            sv.starttls()
            sv.login(os.environ.get("SMTP_USER", "").strip() or frm, smtp_pw)
            sv.send_message(m)
        print(f"Sent: {subject} ({len(att)} attachments) to {to} via {host}")
        if not a.no_record:
            mark_sent(week, host)
        return
    if key:          # Brevo
        r = requests.post("https://api.brevo.com/v3/smtp/email", timeout=60, headers={"api-key": key, "accept": "application/json"},
                          json={"sender": {"name": "East Kent Jobs", "email": frm}, "to": [{"email": x} for x in rcpt],
                                "subject": subject, "htmlContent": body, "attachment": att})
    else:            # Mailjet
        r = requests.post("https://api.mailjet.com/v3.1/send", timeout=60, auth=(mj_key, mj_secret),
                          json={"Messages": [{"From": {"Email": frm, "Name": "East Kent Jobs"}, "To": [{"Email": x} for x in rcpt],
                                              "Subject": subject, "HTMLPart": body,
                                              "Attachments": [{"ContentType": "application/pdf", "Filename": x["name"],
                                                               "Base64Content": x["content"]} for x in att]}]})
    if r.status_code >= 300:
        sys.exit(f"Email not sent: {r.status_code} {r.text[:300]}")
    print(f"Sent: {subject} ({len(att)} attachments) to {to}")
    if a.no_record:
        return
    os.makedirs(os.path.dirname(SENT), exist_ok=True)
    json.dump({"week": week, "sent": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "subject": subject},
              open(SENT, "w", encoding="utf-8"))


if __name__ == "__main__":
    main()
