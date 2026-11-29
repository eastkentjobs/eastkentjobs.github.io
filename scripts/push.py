#!/usr/bin/env python3
"""Send the daily "new local jobs today" alert to the phones that turned alerts on.

Two lists of phones, both optional:
  * everyone who tapped "Turn on daily job alerts" in Pathway – kept by the small alert
    server whose address is in docs/alerts.json. This workflow proves who it is with
    GitHub's built-in sign-in (OIDC), so no password is stored anywhere;
  * the early test phone in the GitHub secret PUSH_TEST (from Pathway's #alerts-test page).

Usage: python scripts/push.py [--test]
"""
import json, os, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIENCE = "ekj-alerts"


def server_url():
    try:
        return (json.load(open(os.path.join(ROOT, "docs", "alerts.json"), encoding="utf-8")).get("server") or "").rstrip("/")
    except (OSError, ValueError):
        return ""


def github_id_token():
    u, t = os.environ.get("ACTIONS_ID_TOKEN_REQUEST_URL"), os.environ.get("ACTIONS_ID_TOKEN_REQUEST_TOKEN")
    if not u or not t:
        raise RuntimeError("GitHub sign-in not available (workflow needs 'id-token: write')")
    req = urllib.request.Request(u + "&audience=" + AUDIENCE, headers={"Authorization": "Bearer " + t})
    return json.load(urllib.request.urlopen(req, timeout=20))["value"]


def call(server, path, token, body=None):
    req = urllib.request.Request(server + path, data=None if body is None else json.dumps(body).encode(),
                                 method="GET" if body is None else "POST",
                                 headers={"Authorization": "Bearer " + token, "Content-Type": "application/json",
                                          "User-Agent": "eastkentjobs-alerts"})
    return json.load(urllib.request.urlopen(req, timeout=30))


def main():
    test = "--test" in sys.argv
    targets = []   # (subscription, vapid private key, source)
    raw = os.environ.get("PUSH_TEST", "").strip()
    if raw:
        blobs = json.loads(raw)
        for b in (blobs if isinstance(blobs, list) else [blobs]):
            targets.append((b["sub"], b["key"], "test"))
    server, token = server_url(), None
    if server:
        try:
            token = github_id_token()
            lst = call(server, "/list", token)
            subs = lst.get("subs", [])
            print(f"Alert list: {len(subs)} phone(s) signed up.")
            if test and len(subs) > 3:
                print("Test alert: more than 3 phones signed up, so the test only goes to the PUSH_TEST phone (never to the public).")
            else:
                targets += [(s, lst["key"], "list") for s in subs]
        except Exception as e:
            print("Could not read the alert list:", str(e)[:200])
    if not targets:
        print("No alert subscribers yet - nothing to send.")
        return 0

    try:
        new = json.load(open(os.path.join(ROOT, "docs", "new.json"), encoding="utf-8"))
    except (OSError, ValueError):
        new = {"count": 0}
    n = int(new.get("count", 0))
    if test:
        msg = {"title": "East Kent Jobs", "body": "Job alerts are working. You'll get the number of new local jobs at 9am each day.", "url": "./#alljobs"}
    elif n == 0:
        print("No new local jobs today - no alert sent.")
        return 0
    else:
        msg = {"title": "East Kent Jobs", "body": f"{n} new local job{'s' if n != 1 else ''} today. Tap to see them.", "url": "./#alljobs?new=1"}

    from pywebpush import webpush, WebPushException
    sent, gone, seen = 0, [], set()
    for sub, key, src in targets:
        if sub.get("endpoint") in seen:
            continue
        seen.add(sub.get("endpoint"))
        try:
            webpush(subscription_info=sub, data=json.dumps(msg), vapid_private_key=key,
                    vapid_claims={"sub": "mailto:noreply@eastkentjobs.github.io"}, ttl=12 * 3600, timeout=20)
            sent += 1
        except WebPushException as e:
            code = getattr(e.response, "status_code", None)
            if code in (404, 410) and src == "list":
                gone.append(sub["endpoint"])      # alerts turned off or app deleted on that phone
            else:
                print("Could not send to one phone:", code or "", str(e)[:160])
        except Exception as e:
            print("Could not send to one phone:", str(e)[:160])
    if gone and server and token:
        try:
            call(server, "/remove", github_id_token(), {"endpoints": gone})   # fresh sign-in: they only last minutes
        except Exception as e:
            print("Could not tidy the list:", str(e)[:160])
    print(f"Alert sent to {sent} of {len(seen)} phone(s): {msg['body']}" + (f" ({len(gone)} old phone(s) removed from the list)" if gone else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
