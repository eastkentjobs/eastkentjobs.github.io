"""
Readers for the off-the-shelf job systems many employers use. Each one reads the system's public
job feed (the same one the employer's own careers page uses), so adding a company is one line:
    {"name": "Example Ltd", "mode": "lever", "slug": "example"}
All of them return the same job dicts as sources._job, and keep only jobs in our area.
"""
import datetime as dt
import html
import re
import xml.etree.ElementTree as ET

import sources
from sources import _job, _session, _thanet, _text, _date, _pay_in_text, _hours

TIMEOUT = 45


def _ms(v):
    try:
        return str(dt.datetime.utcfromtimestamp(int(v) / 1000).date())
    except (TypeError, ValueError, OverflowError):
        return str(v or "")[:10]


# Big international employers have shops in places that share our town names (Westwood CA, Hampton VA,
# Broomfield CO, Margate FL, Dover DE, Canterbury NH...). Those locations always carry a country or US/Canadian
# state/province code; ours never do.
US_STATES = ("AL|AK|AZ|AR|CA|CO|CT|DE|DC|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|MS|MO|MT|NE|NV|NH|NJ|NM|NY|NC|ND|OH|OK|OR|"
             "PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY|PR|ON|QC|BC|AB|MB|NS|NB|NSW|VIC|QLD")
STATE_NAMES = ("Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|"
               "Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|"
               "Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|"
               "Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington DC|West Virginia|Wisconsin|"
               "Wyoming|Ontario|Quebec|British Columbia|Alberta|Queensland|Victoria, Australia")
FOREIGN = re.compile(r"\b(?:USA|U\.S\.A\.?|United States|Canada|Australia|New Zealand|Ireland|Jamaica|Tasmania)\b|"
                     r"(?:^|[\s,])(?:" + STATE_NAMES + r")\s*(?:$|[,;/)]|\d)|"       # "Broomfield, Colorado" - not "Georgia House"
                     r",\s*(?:" + US_STATES + r")(?:\s+\d{5}(?:-\d{4})?)?\s*(?:$|[,;/)])|"      # "Dover, DE" / "Margate, FL 33063"
                     r"\bUS-(?:" + US_STATES + r")\b|(?:^|\s)(?:" + US_STATES + r")-[A-Z][a-z]|[a-z]-(?:" + US_STATES + r")$")   # "US-CO-...", "VA-Hampton", "Hampton-VA"


def foreign(loc):
    return bool(FOREIGN.search(loc or ""))


def _keep(emp, places, today, out, ident, title, loc, url, desc="", closing=None, posted="", hours=""):
    if not title or not _thanet(f"{loc}", places) or foreign(loc):
        return
    out.append(_job(emp, ident, title, loc, url, today, pay=_pay_in_text(desc), hours=hours or _hours(f"{title} {desc[:300]}"),
                    closing=closing, posted=posted, description=desc))


def lever(emp, places, today, cache, log=print):
    s = _session()
    host = "https://api.eu.lever.co" if emp.get("eu") else "https://api.lever.co"
    d = s.get(f"{host}/v0/postings/{emp['slug']}", params={"mode": "json"}, timeout=TIMEOUT).json()
    out = []
    for x in d if isinstance(d, list) else []:
        cat = x.get("categories") or {}
        locs = " / ".join([cat.get("location") or ""] + list(cat.get("allLocations") or []))
        _keep(emp, places, today, out, x.get("id"), x.get("text"), locs, x.get("hostedUrl"),
              desc=x.get("descriptionPlain") or _text(x.get("description")), posted=_ms(x.get("createdAt")),
              hours=_hours(cat.get("commitment") or ""))
    log(f"{emp['name']}: {len(d) if isinstance(d, list) else 0} adverts (Lever), {len(out)} local jobs")
    return out


def smartrecruiters(emp, places, today, cache, log=print):
    s, out, offset, total = _session(), [], 0, None
    while total is None or offset < min(total, 1000):
        d = s.get(f"https://api.smartrecruiters.com/v1/companies/{emp['slug']}/postings",
                  params={"limit": 100, "offset": offset, "country": "gb"}, timeout=TIMEOUT).json()
        total = d.get("totalFound", 0)
        rows = d.get("content") or []
        for x in rows:
            l = x.get("location") or {}
            loc = ", ".join(v for v in [l.get("city"), l.get("region"), l.get("fullLocation")] if v)
            _keep(emp, places, today, out, x.get("id"), x.get("name"), loc,
                  f"https://jobs.smartrecruiters.com/{emp['slug']}/{x.get('id')}",
                  posted=str(x.get("releasedDate") or "")[:10], hours=_hours((x.get("typeOfEmployment") or {}).get("label") or ""))
        if not rows:
            break
        offset += 100
    log(f"{emp['name']}: {total or 0} adverts (SmartRecruiters), {len(out)} local jobs")
    return out


def workable(emp, places, today, cache, log=print):
    d = _session().get(f"https://apply.workable.com/api/v1/widget/accounts/{emp['slug']}", timeout=TIMEOUT).json()
    out = []
    for x in d.get("jobs") or []:
        locs = [x.get("city") or "", x.get("state") or ""] + [l.get("city") or "" for l in x.get("locations") or []]
        _keep(emp, places, today, out, x.get("shortcode"), x.get("title"), ", ".join(v for v in locs if v),
              x.get("url") or x.get("application_url"), posted=str(x.get("published_on") or "")[:10],
              hours=_hours(x.get("employment_type") or ""))
    log(f"{emp['name']}: {len(d.get('jobs') or [])} adverts (Workable), {len(out)} local jobs")
    return out


def recruitee(emp, places, today, cache, log=print):
    d = _session().get(f"https://{emp['slug']}.recruitee.com/api/offers/", timeout=TIMEOUT).json()
    out = []
    for x in d.get("offers") or []:
        loc = ", ".join(v for v in [x.get("city"), x.get("location"), x.get("postal_code")] if v)
        _keep(emp, places, today, out, x.get("id"), x.get("title"), loc, x.get("careers_url"),
              desc=_text(x.get("description")), closing=_date(x.get("close_at")), posted=str(x.get("published_at") or "")[:10],
              hours=_hours(x.get("employment_type_code") or ""))
    log(f"{emp['name']}: {len(d.get('offers') or [])} adverts (Recruitee), {len(out)} local jobs")
    return out


def pinpoint(emp, places, today, cache, log=print):
    d = _session().get(f"https://{emp['slug']}.pinpointhq.com/postings.json", timeout=TIMEOUT).json()
    out = []
    for x in d.get("data") or []:
        l = x.get("location") or {}
        loc = ", ".join(v for v in [l.get("city"), l.get("name"), l.get("province"), l.get("postal_code")] if isinstance(v, str) and v)
        _keep(emp, places, today, out, x.get("id"), x.get("title"), loc, x.get("url"),
              desc=_text(x.get("description")), closing=_date(x.get("deadline_at")), hours=_hours(x.get("employment_type_text") or ""))
    log(f"{emp['name']}: {len(d.get('data') or [])} adverts (Pinpoint), {len(out)} local jobs")
    return out


def ashby(emp, places, today, cache, log=print):
    d = _session().get(f"https://api.ashbyhq.com/posting-api/job-board/{emp['slug']}", timeout=TIMEOUT).json()
    out = []
    for x in d.get("jobs") or []:
        addr = ((x.get("address") or {}).get("postalAddress") or {})
        loc = ", ".join(v for v in [x.get("location"), addr.get("addressLocality"), addr.get("postalCode")] if v)
        _keep(emp, places, today, out, x.get("id") or x.get("jobUrl"), x.get("title"), loc, x.get("jobUrl"),
              desc=x.get("descriptionPlain") or "", posted=str(x.get("publishedAt") or "")[:10], hours=_hours(x.get("employmentType") or ""))
    log(f"{emp['name']}: {len(d.get('jobs') or [])} adverts (Ashby), {len(out)} local jobs")
    return out


def personio(emp, places, today, cache, log=print):
    dom = emp.get("domain", "de")
    t = _session().get(f"https://{emp['slug']}.jobs.personio.{dom}/xml", timeout=TIMEOUT).text
    out, n = [], 0
    try:
        root = ET.fromstring(t)
    except ET.ParseError:
        root = None
    for p in (root.findall(".//position") if root is not None else []):
        n += 1
        g = lambda k: (p.findtext(k) or "").strip()
        desc = " ".join(_text(html.unescape(v.findtext("value") or "")) for v in p.findall(".//jobDescription"))
        _keep(emp, places, today, out, g("id"), g("name"), g("office"),
              f"https://{emp['slug']}.jobs.personio.{dom}/job/{g('id')}", desc=desc, posted=g("createdAt")[:10],
              hours=_hours(g("schedule")))
    log(f"{emp['name']}: {n} adverts (Personio), {len(out)} local jobs")
    return out


def teamtailor(emp, places, today, cache, log=print):
    base = emp.get("base") or f"https://{emp['slug']}.teamtailor.com"
    t = _session().get(base.rstrip("/") + "/jobs.rss", timeout=TIMEOUT).text
    out, n = [], 0
    for item in re.findall(r"<item>([\s\S]*?)</item>", t):
        n += 1
        g = lambda tag: html.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", (re.search(rf"<{tag}[^>]*>([\s\S]*?)</{tag}>", item) or [None, ""])[1])).strip()
        locs = " ".join(re.findall(r"<tt:(?:city|location|name)[^>]*>([^<]*)<", item))
        desc = _text(g("description"))
        _keep(emp, places, today, out, g("guid") or g("link"), g("title"), f"{locs} {desc[:400]}", g("link"), desc=desc)
    log(f"{emp['name']}: {n} adverts (Teamtailor), {len(out)} local jobs")
    return out


def workday(emp, places, today, cache, log=print):
    """Workday careers sites (Aldi, Pret, Bupa, Southeastern...). Their robots.txt allows the careers pages and
    lists every advert in a sitemap whose links carry the place and title ('/job/Canterbury/Team-Member_JR123'),
    so local adverts are picked out without opening the rest. Each local advert's details come from the data
    the advert page itself loads. slug = 'tenant.wd3.myworkdayjobs.com/SiteName'."""
    import time
    import urllib.robotparser
    host, site = emp["slug"].split("/", 1)
    site = re.sub(r"^[a-z]{2}-[A-Z]{2}/", "", site)      # 'en-GB/ALDI_UK' -> 'ALDI_UK'
    tenant, base, delay = host.split(".")[0], "https://" + host, float(emp.get("crawl_delay", 2))
    s = _session()
    rp = urllib.robotparser.RobotFileParser()
    try:
        rp.parse(s.get(base + "/robots.txt", timeout=TIMEOUT).text.splitlines())
    except Exception:
        rp.parse([])
    ua = s.headers.get("User-Agent", "*")
    r = s.get(f"{base}/{site}/siteMap.xml", timeout=TIMEOUT)
    if r.status_code != 200:
        # 429 = "too many requests, try later": Workday often says this to GitHub's machines. Count it as a failed
        # read (earlier jobs are kept) and try again next hour - never as "no jobs".
        raise RuntimeError(f"Workday said {r.status_code} - will try again next round")
    links = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", r.text)
    local = []
    for u in links:
        m = re.search(r"/job/([^/]+)/([^/?#]+)", u)
        if m and _thanet(f"{m.group(1)} {m.group(2)}".replace("-", " "), places) and not foreign(m.group(1).replace("-", " ")):
            local.append((u, m.group(1), m.group(2)))
    ecache = cache.setdefault(emp["name"], {})
    for k in list(ecache):            # forget adverts no longer listed
        if k not in {u for u, _, _ in local}:
            del ecache[k]
    out, opened, busy = [], 0, False
    for u, place, slug in local:
        rest = u.split("/job/", 1)[1]
        api = f"{base}/wday/cxs/{tenant}/{site}/job/{rest}"
        c = ecache.get(u)
        info = c.get("info") if c and sources._fresh(c, today) else None
        if info is None and not busy and rp.can_fetch(ua, api) and time.time() < sources.DEADLINE and opened < int(emp.get("max_new_pages_per_run", 60)):
            time.sleep(delay)
            opened += 1
            try:
                rr = s.get(api, headers={"Accept": "application/json"}, timeout=TIMEOUT)
                if rr.status_code == 429:
                    busy = True           # asked to slow down: open no more adverts this round
                    raise RuntimeError("429")
                d = rr.json()
                j = d.get("jobPostingInfo") or {}
                info = {k: j.get(k) for k in ("title", "location", "additionalLocations", "timeType", "startDate", "postedOn", "endDate", "jobReqId", "jobDescription")}
                info["jobDescription"] = _text(info.get("jobDescription"))[:6000]
                ecache[u] = {"checked": str(today), "info": info}
            except Exception:
                info = None
        title_guess = re.sub(r"_[A-Z]*-?\d[\w-]*$", "", slug).replace("---", "\x00").replace("-", " ").replace("\x00", " - ")
        ident = (re.findall(r"_([A-Z]*-?\d[\w-]*)$", slug) or [slug[-30:]])[0]
        if info:
            loc = " / ".join(x for x in [info.get("location") or ""] + list(info.get("additionalLocations") or []) if x) or place.replace("-", " ")
            if not _thanet(loc, places) and not _thanet(place.replace("-", " "), places):
                continue
            desc = info.get("jobDescription") or ""
            _keep(emp, places, today, out, info.get("jobReqId") or ident, info.get("title") or title_guess,
                  loc if _thanet(loc, places) else place.replace("-", " "), u, desc=desc,
                  closing=_date(info.get("endDate")), posted=str(info.get("startDate") or ""),
                  hours=_hours(info.get("timeType") or ""))
        else:
            _keep(emp, places, today, out, ident, title_guess, place.replace("-", " "), u)
    log(f"{emp['name']}: {len(links)} adverts (Workday), {len(local)} in our area, {opened} opened, {len(out)} local jobs")
    return out


MODES = {"workday": workday, "lever": lever, "smartrecruiters": smartrecruiters, "workable": workable, "recruitee": recruitee,
         "pinpoint": pinpoint, "ashby": ashby, "personio": personio, "teamtailor": teamtailor}
sources.SPECIAL_MODES.update(MODES)

# How to spot each system on a careers page: (mode, pattern capturing the company's slug)
DETECT = [
    ("workday", r"//([a-z0-9-]+\.wd\d+\.myworkdayjobs\.com/(?:[a-z]{2}-[A-Z]{2}/)?(?!wday\b)[A-Za-z0-9_-]+)"),
    ("greenhouse", r"(?:boards|job-boards)(?:\.eu)?\.greenhouse\.io/(?:embed/job_board\?for=)?([A-Za-z0-9_-]+)"),
    ("lever", r"jobs\.(?:eu\.)?lever\.co/([A-Za-z0-9._-]+)"),
    ("smartrecruiters", r"(?:careers|jobs)\.smartrecruiters\.com/([A-Za-z0-9_-]+)"),
    ("workable", r"apply\.workable\.com/([A-Za-z0-9_-]+)"),
    ("recruitee", r"//([A-Za-z0-9-]+)\.recruitee\.com"),
    ("pinpoint", r"//([A-Za-z0-9-]+)\.pinpointhq\.com"),
    ("ashby", r"jobs\.ashbyhq\.com/([A-Za-z0-9._-]+)"),
    ("personio", r"//([A-Za-z0-9-]+)\.jobs\.personio\.(?:de|com)"),
    ("teamtailor", r"//([A-Za-z0-9-]+)\.teamtailor\.com"),
]
# Systems we know we cannot read (they block automated reading or need a login)
UNSUPPORTED = [("successfactors", r"successfactors\.(?:com|eu)|jobs\.sap\.com"),
               ("taleo", r"taleo\.net"), ("icims", r"icims\.com"), ("oracle", r"oraclecloud\.com/hcmUI"),
               ("avature", r"avature\.net"), ("jobvite", r"jobs\.jobvite\.com")]
NOISE_SLUGS = {"embed", "js", "css", "static", "api", "www", "jobs", "careers", "assets", "cdn"}
