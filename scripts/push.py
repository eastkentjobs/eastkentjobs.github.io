#!/usr/bin/env python3
"""Send the daily "new local jobs today" alert to the phones that turned alerts on.

TEST PHASE: the only subscriber is held in the GitHub secret PUSH_TEST, created on the
phone itself (Pathway #alerts-test page): {"sub": <push subscription>, "key": <VAPID private key, base64url>, "pub": ...}.
Usage: python scripts/push.py [--test]
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    raw = os.environ.get("PUSH_TEST", "").strip()
    if not raw:
        print("No alert subscribers set up (secret PUSH_TEST is empty) - nothing to send.")
        return 0
    from pywebpush import webpush, WebPushException
    blobs = json.loads(raw)
    blobs = blobs if isinstance(blobs, list) else [blobs]
    try:
        new = json.load(open(os.path.join(ROOT, "docs", "new.json"), encoding="utf-8"))
    except (OSError, ValueError):
        new = {"count": 0}
    n = int(new.get("count", 0))
    if "--test" in sys.argv:
        msg = {"title": "East Kent Jobs (test)", "body": "Alerts are working. From tomorrow you will get the number of new local jobs each morning.", "url": "./#alljobs"}
    elif n == 0:
        print("No new local jobs today - no alert sent.")
        return 0
    else:
        msg = {"title": "East Kent Jobs", "body": f"{n} new local job{'s' if n != 1 else ''} today. Tap to see them.", "url": "./#alljobs?new=1"}
    sent = 0
    for b in blobs:
        try:
            webpush(subscription_info=b["sub"], data=json.dumps(msg), vapid_private_key=b["key"],
                    vapid_claims={"sub": "mailto:noreply@eastkentjobs.github.io"}, ttl=12 * 3600)
            sent += 1
        except WebPushException as e:
            print("Could not send to one phone:", getattr(e.response, "status_code", ""), str(e)[:200])
    print(f"Alert sent to {sent} of {len(blobs)} phone(s): {msg['body']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
