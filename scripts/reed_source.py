"""
Reed.co.uk official Jobseeker API -> job dicts in the same shape the filters use.
Docs: https://www.reed.co.uk/developers/jobseeker
Auth: API key as the Basic-auth username, empty password.
"""
import datetime as dt
import html
import re
import time

import requests

BASE = "https://www.reed.co.uk/api/1.0"


def _g(d, *names, default=""):
    """Read a field whatever its exact capitalisation (the docs list labels, not keys)."""
    low = {k.lower(): v for k, v in d.items()}
    for n in names:
        v = low.get(n.lower())
        if v not in (None, ""):
            return v
    return default


def _date(s):
    s0 = str(s or "").strip().split("T")[0].split(" ")[0]
    for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(s0, fmt).date()
        except ValueError:
            pass
    return None


def _text(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", str(h or "")))).strip()


def _pay(d):
    lo, hi = _g(d, "minimumSalary"), _g(d, "maximumSalary")
    unit = str(_g(d, "salaryType", "salary_type")).lower()
    if not lo and not hi:
        return ""
    per = "an hour" if "hour" in unit else "a day" if "day" in unit else "a week" if "week" in unit else "a month" if "month" in unit else "a year"
    if not unit:
        v = float(lo or hi)
        per = "an hour" if v < 50 else "a day" if v < 1000 else "a year"
    lo, hi = lo or hi, hi or lo
    return f"£{lo} to £{hi} {per}"


def _hours(d):
    jt = str(_g(d, "jobType", "contractTime")).lower()
    if "part" in jt or _g(d, "partTime") is True:
        return "Part-time"
    if "full" in jt or _g(d, "fullTime") is True:
        return "Full-time"
    return ""


def fetch(api_key, location="Margate", miles=10, delay=0.3, log=print, places=None, keywords=None):
    """places: only open the full advert for results whose location matches one of these."""
    s = requests.Session()
    s.auth = (api_key, "")
    s.headers["User-Agent"] = "ThanetJobsTV/1.0"

    def get(url, params=None):
        for attempt in range(3):
            r = s.get(url, params=params, timeout=30)
            if r.status_code == 429:
                time.sleep(20 * (attempt + 1))
                continue
            r.raise_for_status()
            return r.json()
        r.raise_for_status()

    results, skip = [], 0
    while True:
        params = {"locationName": location, "distanceFromLocation": miles, "resultsToTake": 100, "resultsToSkip": skip}
        if keywords:
            params["keywords"] = keywords
        data = get(f"{BASE}/search", params)
        page = _g(data, "results", default=[]) or []
        results += page
        total = int(_g(data, "totalResults", default=0) or 0)
        log(f"Reed search{' for ' + repr(keywords) if keywords else ''}: {len(results)} of {total}")
        skip += 100
        if not page or skip >= total or skip >= 2000:
            break
        time.sleep(delay)

    if places:
        pat = re.compile(r"\b(?:" + "|".join(re.escape(p) for p in places) + r")\b", re.I)
        results = [r for r in results if pat.search(str(_g(r, "locationName")))]
        log(f"Reed: {len(results)} results are in Thanet")
    jobs = []
    for r in results:
        jid = str(_g(r, "jobId", "id"))
        loc = str(_g(r, "locationName"))
        detail = {}
        try:
            time.sleep(delay)
            detail = get(f"{BASE}/jobs/{jid}") or {}
        except Exception as e:  # keep going with the search data
            log(f"  details for {jid} failed: {e}")
        d = {**r, **detail}
        if not jobs:
            try:
                import json, os
                os.makedirs("data", exist_ok=True)
                json.dump({k: (str(v)[:120]) for k, v in d.items()}, open("data/reed_sample_fields.json", "w"), indent=1)
            except Exception:
                pass
        closing = _date(_g(d, "expirationDate", "expiryDate", "closingDate"))
        jobs.append({
            "id": jid,
            "title": _text(_g(d, "jobTitle", "title")),
            "employer": _text(_g(d, "employerName")),
            "pay": _pay(d),
            "hours": _hours(d),
            "location": loc or _text(_g(d, "locationName")),
            "job_type": str(_g(d, "contractType")).title(),
            "posted": str(_date(_g(d, "datePosted", "date")) or ""),
            "closing": str(closing or ""),
            "description": _text(_g(d, "jobDescription", "description"))[:12000],
            "closed_notice": False,
            "url": _g(d, "jobUrl", "url", default=f"https://www.reed.co.uk/jobs/{jid}"),
        })
    return jobs


REMOTE_RE = re.compile(r"\b(?:fully remote|remote|work(?:ing)? from home|wfh)\b", re.I)
REMOTE_DESC_RE = re.compile(r"\b(?:fully remote|100% remote|remote[- ]first|(?:this is a|a fully|a) remote (?:role|position|job)|work(?:ing)? from home (?:role|position|job|full[- ]time)|home[- ]based role)\b", re.I)
NOT_REMOTE_RE = re.compile(r"\bhybrid\b|\b\d\s*days? (?:a|per) week in (?:the |our )?office\b|\boffice[- ]based\b|\bfield[- ]based\b", re.I)
SELF_EMPLOYED_RE = re.compile(r"self[- ]employed|commission[- ]only|freelance|independent contractor|\bIR35\b|\bper day\b|/day\b|\bday rate\b|"
                              r"franchise|be your own boss|start(?:-up)? (?:fee|cost)|investment (?:is )?required|pay (?:a|an) .{0,20}fee|"
                              r"network marketing|\bmlm\b|multi[- ]level|survey taker|paid surveys|crypto|forex|trading signals", re.I)
# jobs done in people's homes or out and about are not "remote", even if the advert says home-based
HANDS_ON_RE = re.compile(r"\b(?:care|carer|support worker|nurse|nursing|driver|cleaner|engineer - field|technician|installer|domiciliary)\b", re.I)
SKIP_EMPLOYERS_RE = re.compile(r"\boutlier\b|scale ai|dataannotation|remotasks", re.I)


def fetch_remote(api_key, max_results=600, delay=0.3, log=print):
    """UK-wide fully-remote jobs from Reed's search (no per-job calls: about 6-10 API calls a day).
    Leaves out hybrid jobs, self-employed / commission-only / pay-to-join adverts."""
    s = requests.Session()
    s.auth = (api_key, "")
    s.headers["User-Agent"] = "ThanetJobsTV/1.0"
    seen, out = set(), []
    for kw in ("remote", "work from home", "fully remote"):
        skip = 0
        while skip < max_results // 3:
            r = s.get(f"{BASE}/search", params={"keywords": kw, "resultsToTake": 100, "resultsToSkip": skip}, timeout=30)
            if r.status_code == 429:
                time.sleep(20); continue
            r.raise_for_status()
            page = _g(r.json(), "results", default=[]) or []
            for d in page:
                jid = str(_g(d, "jobId", "id"))
                if jid in seen:
                    continue
                seen.add(jid)
                title, loc, desc = _text(_g(d, "jobTitle")), str(_g(d, "locationName")), _text(_g(d, "jobDescription"))
                blob = f"{title} {loc} {desc}"
                emp = _text(_g(d, "employerName"))
                if not REMOTE_RE.search(f"{title} {loc}") and not REMOTE_DESC_RE.search(desc):
                    continue
                if NOT_REMOTE_RE.search(blob) or SELF_EMPLOYED_RE.search(f"{blob} {_pay(d)}") or SKIP_EMPLOYERS_RE.search(emp):
                    continue
                if HANDS_ON_RE.search(title) and not re.search(r"\bremote\b", title, re.I):
                    continue
                closing = _date(_g(d, "expirationDate", "expiryDate"))
                out.append({"id": jid, "title": title, "employer": _text(_g(d, "employerName")), "pay": _pay(d),
                            "hours": _hours(d), "job_type": str(_g(d, "contractType")).title(), "location": loc, "posted": str(_date(_g(d, "date")) or ""),
                            "closing": str(closing or ""), "description": desc, "closed_notice": False,
                            "url": _g(d, "jobUrl", default=f"https://www.reed.co.uk/jobs/{jid}")})
            if len(page) < 100:
                break
            skip += 100
            time.sleep(delay)
    log(f"Reed remote: {len(seen)} looked at, {len(out)} fully remote")
    return out
