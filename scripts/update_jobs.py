#!/usr/bin/env python3
"""
Thanet Jobs TV - data updater.

Pulls live vacancies from the DWP job site (Work Hub, jobs.service.gov.uk),
keeps only jobs that are:
  * in Thanet,
  * still open (closing date in the future),
  * entry level (no experience / qualifications demanded),
  * NOT self-employed,
then writes docs/jobs.json (with a QR code for each job) for the TV display.

Run:  python scripts/update_jobs.py
Test without internet:  python scripts/update_jobs.py --from-dump dump.json
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import time

from bs4 import BeautifulSoup

sys.path.insert(0, os.path.dirname(__file__))
from qr import make_qr, to_svg_path  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://www.jobs.service.gov.uk"
UA = "ThanetJobsTV/1.0 (community job board display; polite, cached, a few requests per run)"

# --------------------------------------------------------------------------- rules
SELF_EMPLOYED = [
    r"self[\s-]?employ", r"\bfreelance\b", r"\bfranchise\b", r"commission[\s-]only",
    r"be your own boss", r"pay per (audit|delivery|drop|visit|job)", r"\bper audit\b",
    r"\bsole trader\b", r"\bumbrella company\b", r"\bgig (?:work|economy)\b",
    r"unique taxpayer reference", r"\bsubcontractor\b",
]

# Phrases that SAY experience isn't needed - removed from the text before the
# experience rules run, so "No experience is required" never counts as "experience is required".
NOT_NEEDED = [
    r"no (?:previous |prior |formal )?(?:experience|qualifications?)\s*(?:is |are )?(?:needed|necessary|required|neccessary|essential)?",
    r"(?:experience|qualifications?)[^.]{0,160}(?:not essential|not required|not necessary|not a necessity|advantageous|an advantage|desirable|a bonus|a plus|beneficial|preferred but|welcome but)",
    r"(?:licen[cs]e|certificate|card|qualification)s?[^.]{0,40}(?:is |are |would be )?(?:preferred|desirable|advantageous|an advantage|a bonus|a plus|beneficial|not essential|not required)",
    r"routes? towards?[^.]{0,160}", r"qualified teacher (?:training|status)[^.]{0,40}if desired",
    r"not necessarily your experience", r"key skills\s*/?\s*experience required",
    r"whether you have years of experience", r"experience and skills? (?:we.re|we are) looking for",
    r"what skills and experience we.re looking for", r"up to degree level", r"degree level",
    r"(?:towards|toward|to gain|achieve|funded|fully funded|including)[^.]{0,40}(?:qualification|level\s*\d|nvq|qts|diploma|certificate)",
]

EXPERIENCE = [
    r"\d+\s*\+?\s*(?:-|to)?\s*\d*\s*(?:years?|yrs?)['’]?\s*(?:of\s+)?(?:relevant\s+|previous\s+|proven\s+|working\s+)?experience",
    r"experience\s+(?:is\s+)?(?:essential|required|necessary|a must)",
    r"experience and skills required", r"(?:essential|required) experience",
    r"(?:must|should|will)\s+(?:already\s+)?have\s+(?:previous\s+|prior\s+|relevant\s+|proven\s+|the\s+)?experience",
    r"(?:proven|previous|prior|demonstrable|significant|extensive|relevant)\s+experience\s+(?:in|of|as|within|working|operating|using|with)",
    r"have\s+experience\s+in\s+a\s+similar\s+role",
    r"(?:we are|we're|are you|looking for|seeking|recruit)\s+(?:an?\s+)?(?:highly\s+|suitably\s+)?experienced\b",
    r"\bexperienced\s+(?:and\s+\w+\s+)?(?:carer|cleaner|chef|cook|driver|nurse|teacher|support worker|house cleaner|professional|practitioner|teaching assistant)s?",
    r"experienced in [^.()]{0,40}\(?essential",
    r"some experience as an?", r"band\s*[3-9]\b", r"experience[^.]{0,80}is a must",
]
QUALIFICATION = [
    r"(?:must|should|will)\s+(?:have|hold)\s+QTS", r"QTS\s+(?:is\s+)?(?:essential|required)", r"\bwith QTS\b",
    r"\bNMC\b", r"\bHCPC\b", r"\bGMC\b", r"\bregistered (?:nurse|manager|social worker|midwife)",
    r"degree\s+(?:is\s+)?(?:essential|required)", r"(?:must|should)\s+(?:have|hold)\s+a\s+(?:relevant\s+)?degree",
    r"degree[- ]educated", r"educated to degree",
    r"(?:must|should)\s+(?:have|hold)\s+(?:an?\s+)?(?:level|nvq)\s*[3-7]",
    r"level\s*[3-7]\s+(?:\w+\s+){0,4}(?:qualification|diploma|certificate|award)[^.]{0,30}(?:essential|required)",
    r"\b(?:hgv|lgv|pcv|cpc|class\s*[12] licen[cs]e|c1 licen[cs]e|ppt licen[cs]e|ppt licen[cs]e)\b",
    r"\bSIA (?:licen[cs]e|badge)\b", r"\bchartered\b",
    r"\bqualified\s+(?:teacher|chef|electrician|plumber|accountant|nurse|engineer|mechanic|technician)",
    r"\bfully qualified\b",
]
# Cards a beginner can get in days (CSCS test, forklift course) - keep the job, show a badge instead of hiding it
CARD_NEEDED = [
    ("CSCS card", r"\bCSCS\b"),
    ("Forklift licence", r"\b(?:forklift|fork lift|flt|counterbalance|reach truck|rtitb|mhe)\b[^.]{0,40}\b(?:licen[cs]e|ticket|certificat\w*|qualif\w*)\b(?![^.]{0,30}\b(?:provided|given|desirable|preferred|not essential|an advantage)\b)"),
    ("Forklift licence", r"\b(?:licen[cs]e|ticket|certificat\w*)\b[^.]{0,20}\b(?:forklift|flt|counterbalance|reach truck)\b"),
]


def card_needed(text):
    for label, pat in CARD_NEEDED:
        if re.search(pat, text, re.I):
            return label
    return ""


SENIOR_TITLES = [
    r"\bmanager\b", r"\bsupervisor\b", r"\bteam leader\b", r"\bsenior\b", r"\blead\b", r"\bhead of\b",
    r"\bdeputy\b", r"\bdirector\b", r"\bconsultant\b", r"\bteacher\b", r"\blecturer\b", r"\bnurse\b",
    r"\bmidwife\b", r"\bengineer\b", r"\bsurgeon\b", r"\bparamedic\b", r"\b(?:anp|acp)\b", r"\bphysio",
    r"\b(?:gp|doctor|psychiatrist|dermatologist|physician|pharmacist|gastroenterologist)\b",
    r"\b(?:optometrist|audiologist|dentist|radiographer|paramedic|midwife|veterinary surgeon|vet surgeon|dispensing optician)\b",
    r"\bsolicitor\b", r"\btherapist\b", r"\banalyst\b", r"\baccountant\b", r"\bcontroller\b",
    r"\bspecialist\b", r"\bpractitioner\b", r"\bco-?ordinator\b", r"\bofficer\b",
    r"\bplanner\b", r"\bbuyer\b", r"\bdesigner\b", r"\bdeveloper\b", r"\bfellow\b", r"\blocum\b",
    r"\bchef\b", r"\bveterinary\b", r"\bvet\b", r"\btechnician\b", r"\belectrician\b", r"\bplumber\b",
    r"\bscientist\b", r"\bsocial worker\b", r"\bprofessor\b", r"\b(?:hgv|lgv|class [12]) driver\b",
    r"\badvis[oe]r\b", r"\bnavigator\b", r"\binspector\b", r"\bsurveyor\b", r"\bminder\b",
    r"\bsite manager\b", r"\bestimator\b", r"\bfitter\b", r"\bwelder\b", r"\bmechanic\b",
    r"\bjoiner\b", r"\bcarpenter\b", r"\bbricklayer\b", r"\bplasterer\b", r"\bpainter and decorator\b",
    r"\bfield sales\b", r"\bsales executive\b", r"\bbusiness development\b",
    r"\bhlta\b", r"\bhigher level teaching\b", r"\bsetter\b", r"\bsecretary\b", r"\bgraduate\b",
    r"\btutor\b", r"\bphysiologist\b", r"\bechocardiograph", r"\bhead\b", r"\bqualified\b",
    r"\bradiograph", r"\bpharmac", r"\bparalegal\b", r"\bsurveyor\b", r"\barchitect\b",
    r"\bcnc\b", r"\bmachinist\b", r"\bpsycholog", r"\bcounsell?or\b", r"\bsenco\b", r"\bpartner\b", r"\bassociate (?:dentist|director)\b",
]
NO_EXPERIENCE = [
    r"no (?:previous |prior )?experience\s*(?:is )?(?:needed|necessary|required|neccessary)?",
    r"full(?:,| and)? (?:paid )?training (?:is )?(?:given|provided)",
    r"training (?:is )?(?:provided|given)", r"experience (?:is )?not essential",
    r"don.t need any experience", r"we.ll train you", r"willing to learn",
]
LICENCE = [
    r"(?:driving licen[cs]e|driver.s licen[cs]e|own (?:car|vehicle)|access to (?:a |your own |own )?(?:car|vehicle)|car drivers?|drivers?)\b[^.]{0,80}(?:essential|required|must|needed|necessary|\byes\b)",
    r"(?:must|need to|required to|will need to)\s+(?:have|hold|be)\s+[^.]{0,40}(?:licen[cs]e|car|vehicle|driver)\b",
    r"requires?d?\s+(?:a\s+)?(?:full\s+|valid\s+|clean\s+)?(?:uk\s+)?driving licen[cs]e",
    r"essential[^.]{0,40}(?:driving licen[cs]e|own car|own vehicle)", r"\bcar required\b", r"must (?:be able to )?drive",
]
NOT_LICENCE = [
    r"(?:licen[cs]es?|cars?|vehicles?|drivers?|driving)\b[^.,;]{0,25}(?:desirable|preferred|not essential|an advantage|isn.t essential|is not essential|would be useful)",
    r"driving isn.t essential", r"(?:desirable|preferred)[^.,;]{0,30}(?:licen[cs]e|driver)",
    r"own transport when required",
]
LICENCE_WORDS = r"driving licen[cs]e|driver.s licen[cs]e|own car|own vehicle|access to (?:a |your own )?(?:car|vehicle)|car driver"


def needs_licence(job):
    text = re.sub("|".join(NOT_LICENCE), " ", f"{job['title']} . {job['description']}", flags=re.I)
    if _any(LICENCE, text):
        return True
    m = re.search(r"Essential requirements:(.*?)(?: \. [A-Z][\w ]{2,40}:|$)", text)
    return bool(m and re.search(LICENCE_WORDS, m.group(1), re.I))


def _any(patterns, text):
    for p in patterns:
        m = re.search(p, text, re.I)
        if m:
            return m.group(0)
    return None


# --------------------------------------------------------------------------- parsing
def parse_search(html):
    soup = BeautifulSoup(html, "html.parser")
    ids = []
    for el in soup.select('[data-testid^="searchResultCard-"]'):
        jid = el["data-testid"].split("-", 1)[1]
        if re.fullmatch(r"[0-9a-f]{24}", jid) and jid not in ids:
            ids.append(jid)
    if not ids:  # fallback: any link to a job advert
        for a in soup.find_all("a", href=True):
            m = re.fullmatch(r"/jobs/([0-9a-f]{24})", a["href"])
            if m and m.group(1) not in ids:
                ids.append(m.group(1))
    total = None
    m = re.search(r"of\s*<strong>\s*([\d,]+)\s*</strong>", html)
    if m:
        total = int(m.group(1).replace(",", ""))
    return ids, total


def _tid(soup, name):
    el = soup.select_one(f'[data-testid="{name}"]')
    if not el:
        return ""
    for b in el.find_all("button"):
        b.decompose()
    txt = re.sub(r"\s+", " ", el.get_text(" "))
    txt = re.sub(r"\(\s*(?:View on map)?\s*\)", "", txt)
    return txt.strip()


def parse_date(s):
    s = (s or "").strip().replace("Sept", "Sep")
    for fmt in ("%d %b %Y", "%d %B %Y"):
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def parse_detail(html, jid):
    soup = BeautifulSoup(html, "html.parser")
    h1 = soup.select_one('[data-testid="pageHeading"]') or soup.find("h1")
    # Summary + "Essential requirements" + any other sections, stopping at "Related jobs"
    sections = []
    for h2 in soup.find_all("h2"):
        name = h2.get_text(" ", strip=True)
        if re.search(r"related jobs", name, re.I):
            break
        sib = h2.find_next_sibling()
        if sib is not None:
            sections.append(f"{name}: " + sib.get_text(" "))
    if not sections:
        el = soup.select_one(".rawHtmlContainer")
        sections = [el.get_text(" ")] if el else []
    desc = re.sub(r"\s+", " ", " . ".join(sections))
    page_text = re.sub(r"\s+", " ", soup.get_text(" "))
    return {
        "id": jid,
        "title": h1.get_text(" ", strip=True) if h1 else "",
        "employer": _tid(soup, "companyName"),
        "pay": _tid(soup, "salary"),
        "hours": _tid(soup, "jobPattern"),
        "location": _tid(soup, "location"),
        "job_type": _tid(soup, "jobType"),
        "posted": str(parse_date(_tid(soup, "postingDate")) or ""),
        "closing": str(parse_date(_tid(soup, "closingDate")) or ""),
        "description": desc[:12000],
        "closed_notice": bool(re.search(r"no longer accepting|this job has (?:closed|expired)|vacancy (?:has )?closed", page_text, re.I)),
        "url": f"{BASE}/jobs/{jid}",
    }


# --------------------------------------------------------------------------- classify
def commute_minutes(location, cfg):
    """Door-to-door public transport minutes for a job location, from the commute table."""
    com = cfg.get("commute")
    if not com:
        return None
    for name in sorted(com["towns"], key=len, reverse=True):
        if re.search(r"\b" + re.escape(name) + r"\b", location, re.I):
            return com["towns"][name]
    m = re.search(r"\b([A-Z]{1,2}\d{1,2})\s*\d[A-Z]{2}\b|\b([A-Z]{1,2}\d{1,2})\b", location.upper())
    if m:
        return com["postcodes"].get(m.group(1) or m.group(2))
    return None


def shown_minutes(town, cfg):
    """Typical bus/train time from Margate shown on the card - looked up by the card's town so it is always consistent."""
    table = (cfg.get("commute") or {}).get("shown_minutes", {})
    for name in sorted(table, key=len, reverse=True):
        if re.search(r"\b" + re.escape(name) + r"\b", town, re.I):
            return table[name]
    return None


def nice_town(t, cfg):
    return (cfg.get("commute") or {}).get("postcode_names", {}).get(t, t)


def town_of(location, places):
    places = sorted(places, key=lambda p: (("Westwood" not in p), -len(p)))   # Westwood Cross first, then longest names
    for p in places:
        if re.search(r"\b" + re.escape(p) + r"\b", location, re.I):
            if p.upper().startswith("CT"):
                continue
            return "St Peter's" if "Peter" in p else p
    return "Thanet"


def annual_min(pay):
    nums = [float(n.replace(",", "")) for n in re.findall(r"£\s*([\d,]+(?:\.\d+)?)", pay)]
    if not nums:
        return None
    lo = min(nums)
    if re.search(r"a year|per annum|annum|p\.?a\.?", pay, re.I) or lo > 1000:
        return lo
    return None


APPRENTICE = re.compile(r"\bapprentic(?:e|eship|eships)\b", re.I)


def is_apprenticeship(job):
    return (job.get("source") == "Find an apprenticeship" or str(job.get("job_type", "")).lower() == "apprenticeship"
            or bool(APPRENTICE.search(job.get("title", ""))))


def classify_apprenticeship(job, cfg, today):
    """Apprenticeships are entry-level by design (paid training), so only the area, closing date,
    blocked-employer and self-employed checks apply - not the experience/qualification/pay rules."""
    for bad in cfg.get("exclude_places", []):
        if re.search(r"\b" + re.escape(bad) + r"\b", f"{job['location']} {job['title']}", re.I):
            return False, f"outside the commute area ({bad})", {}
    if not any(re.search(r"\b" + re.escape(p) + r"\b", job["location"], re.I) for p in cfg["allowed_places"]):
        return False, "outside the commute area", {}
    mins = commute_minutes(job["location"], cfg)
    if cfg.get("commute") and (mins is None or mins > cfg["commute"].get("max_minutes", 90)):
        return False, "over the commute limit", {}
    closing = parse_date_iso(job["closing"])
    if job.get("closed_notice") or not closing or (closing - today).days < cfg.get("hide_when_days_left_below", 1):
        return False, "closed / no closing date", {}
    emp = job["employer"].lower()
    for b in cfg.get("blocked_employers", []):
        if b.lower() in emp:
            return False, "blocked employer", {}
    if _any(SELF_EMPLOYED, f"{job['job_type']} . {job['title']} . {job['description']}"):
        return False, "self-employed", {}
    return True, "ok", {"licence": needs_licence(job), "no_experience": True, "travel_minutes": mins}


SITE = "https://eastkentjobs.github.io/"


def go_id(jid):
    """Short, stable id for the job's phone page (keeps the QR code small and quick to scan)."""
    import hashlib
    n = int(hashlib.sha1(jid.encode()).hexdigest()[:10], 16)
    out = ""
    while n:
        n, r = divmod(n, 36)
        out = "0123456789abcdefghijklmnopqrstuvwxyz"[r] + out
    return out


QR_LINKS = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8")).get("qr_links", "employer")
TRACKING = re.compile(r"^(utm_[a-z]+|gclid|fbclid|source|src|ref|referrer|campaign|channel|mc_[a-z]+)$", re.I)


def advert_link(url):
    """The employer's own advert, without tracking bits, so the QR code stays small and easy to scan."""
    from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
    try:
        u = urlsplit(url)
        q = [(k, v) for k, v in parse_qsl(u.query, keep_blank_values=True) if not TRACKING.match(k)]
        return urlunsplit((u.scheme, u.netloc, u.path, urlencode(q), ""))
    except ValueError:
        return url


def qr_for(jid, url=""):
    # Nothing shown in the Jobcentre links to our own site (DWP's request), so each job's QR code on the TV and the
    # hot jobs sheet opens the employer's own advert. "qr_links": "our_page" in config.json goes back to our job pages.
    link = SITE + "go.html?j=" + go_id(jid)
    if QR_LINKS != "our_page" and url.startswith("http"):
        link = advert_link(url)
    m = make_qr(link, "M" if len(link) <= 90 else "L")
    return {"path": to_svg_path(m, border=0), "size": len(m)}, link


def board_entry(jid, job, cfg, flags):
    qr, go_link = qr_for(jid, job.get("url", ""))
    return {
        "id": jid,
        "go": go_id(jid),
        "place": job.get("location", ""),
        "title": clean_title(job["title"]),
        "employer": tidy_employer(job["employer"]),
        "town": nice_town(town_of(job["location"], cfg["allowed_places"]), cfg),
        "pay": tidy_pay(job["pay"], job["description"]),
        "hours": job["hours"],
        "contract": job["job_type"],
        "closing": job["closing"],
        "licence": flags["licence"],
        "card": flags.get("card", ""),
        "travel_minutes": shown_minutes(nice_town(town_of(job["location"], cfg["allowed_places"]), cfg), cfg) or flags.get("travel_minutes"),
        "no_experience": flags["no_experience"],
        "url": job["url"],
        "source": job.get("source", "DWP Find a Job"),
        "posted": job.get("posted", ""),
        "closing_estimated": bool(job.get("closing_estimated")),
        "listed_only": bool(job.get("listed_only")),
        "qr": qr,
    }


# Reasons that only mean "not a first job" - the advert is local, open and genuine, so it belongs
# on the careers side (Pathway) even though it never goes on the TV board.
LEVEL_REASONS = (("not entry level", "Senior / management"), ("asks for experience", "Needs experience"),
                 ("needs a qualification", "Needs a qualification"), ("pay range suggests", "Higher pay"),
                 ("salary too high", "Higher pay"), ("NHS Band 3+", "Needs experience"))


# "Senior / management" covered everyone from a Greggs shift manager to a hospital consultant. Say what it is.
LEVEL_BY_TITLE = (
    ("Supervisor / team leader", r"\b(?:shift|duty|floor|assistant|deputy|night)\s+(?:manager|leader|lead|supervisor)\b|\bassistant\s+(?:store|shop)\s+manager\b|"
                                 r"\b(?:supervisor|team\s*leader|team\s*lead|shift\s*leader|key\s*holder|keyholder|chargehand|foreman|forewoman)\b"),
    ("Senior role", r"\bsenior\b|\bprincipal\b|\bchief\b"),
    ("Qualified / professional", r"\b(?:teacher|lecturer|tutor|nurse|midwife|gp|doctor|physician|consultant|surgeon|dentist|pharmacist|optometrist|"
                                 r"radiographer|paramedic|physio\w*|therapist|psycholog\w*|social\s*worker|solicitor|lawyer|accountant|"
                                 r"auditor|architect|surveyor|veterinary|vet|practitioner|clinical|clinician|registered|counsell?or)\b"),
    ("Skilled trade", r"\b(?:chef|cook|electrician|plumber|engineer|technician|mechanic|fitter|welder|fabricator|carpenter|joiner|"
                      r"bricklayer|plasterer|painter|decorator|roofer|hgv|class\s*[12]|butcher|baker)\b"),
    ("Management", r"\b(?:manager|director|head\s+of|head\b|lead|partner|executive|controller|officer)\b"),
)


def refine_level(level, title):
    if level != "Senior / management":
        return level
    for label, rx in LEVEL_BY_TITLE:
        if re.search(rx, title or "", re.I):
            return label
    return "Needs experience"


# "Ready for a step up?" - supervisor jobs that are a realistic next rung for Jobcentre customers: everyday
# work (shops, pubs, cafés, care, cleaning, catering, security, warehouses), modest pay. Shown at the end of the
# TV video in their own section, badged "Some experience helpful". They stay on Pathway once (as Supervisor).
STEP_UP_NOT = re.compile(r"engineer|analys|scien|laborator|technolog|\bit\b|software|developer|teacher|teaching|lecturer|nurse|"
                         r"clinical|registered|pharma|payroll|finance|account|electrical|mechanical|cover supervisor|midday|copy of", re.I)


def is_step_up(entry):
    """entry = a careers entry (career_entry). True for a realistic supervisor / team leader job."""
    if entry.get("level") != "Supervisor / team leader" or STEP_UP_NOT.search(entry.get("title", "")):
        return False
    nums = [float(x.replace(",", "")) for x in re.findall(r"£([\d,]+(?:\.\d+)?)", entry.get("pay") or "")]
    if not nums:
        return True                         # pay not stated: usually hourly shop/pub work
    top = max(nums)
    pay = entry.get("pay") or ""
    return top <= 16 if "/hr" in pay else top <= 31000 if "/yr" in pay else False


def career_level(reason):
    for start, label in LEVEL_REASONS:
        if reason.startswith(start):
            return label
    return ""


NO_DATE = "no closing date (cannot prove it is open)"


def undated_entry(jid, job, cfg, today):
    """A job with no closing date can't go on the TV (the video plays all week), but it was listed in this
    morning's feed, so it is open today: Pathway (rebuilt every morning) shows it as 'no closing date'."""
    trial = dict(job, closing=str(today + dt.timedelta(days=30)))
    ok, why, _ = classify(trial, cfg, today)
    lvl = "Entry level" if ok else career_level(why)
    if not lvl:
        return None
    e = career_entry(jid, job, cfg, lvl)
    e.update(closing="", nodate=True, entry=ok)
    return e


def career_entry(jid, job, cfg, level):
    return {
        "id": jid, "go": go_id(jid), "place": job.get("location", ""),
        "title": clean_title(job["title"]), "employer": tidy_employer(job["employer"]),
        "town": nice_town(town_of(job["location"], cfg["allowed_places"]), cfg),
        "pay": tidy_pay(job["pay"], job["description"]), "hours": job["hours"],
        "closing": job["closing"], "url": job["url"], "level": refine_level(level, job["title"]), "source": job.get("source", ""),
        "travel_minutes": shown_minutes(nice_town(town_of(job["location"], cfg["allowed_places"]), cfg), cfg),
    }


def still_open(job, today, cfg):
    d = parse_date_iso(job.get("closing"))
    return bool(d) and not job.get("closed_notice") and (d - today).days >= cfg.get("hide_when_days_left_below", 1)


def still_fits(j, cfg):
    """Yesterday's job brought back for a site that failed today: re-check it against today's rules
    (website pages, foreign places, shared village names), so a fixed mistake can't come back."""
    from platforms import foreign
    loc = j.get("place") or j.get("location") or ""
    return not (not_a_job(j.get("title")) or NOT_A_JOB_URL.search(j.get("url") or "") or foreign(loc)
                or elsewhere({"source": j.get("source"), "location": loc, "description": j.get("description", ""),
                              "url": j.get("url", "")}, cfg))


def write_careers(careers, failed, used, cfg, today):
    """docs/careers.json - every local job that needs experience or qualifications. Shown on Pathway only."""
    path = os.path.join(ROOT, "docs", "careers.json")
    if failed:       # keep yesterday's for feeds that failed today
        try:
            prev = json.load(open(path, encoding="utf-8"))
            careers += [j for j in prev.get("jobs", []) if j.get("source") in failed and not j.get("nodate") and j.get("closing", "") > str(today)
                        and still_fits(j, cfg)]
        except (OSError, ValueError):
            pass
    seen, out = set(), []
    for j in sorted(careers, key=lambda j: j["closing"] or "9999"):
        key = (j["title"].lower(), j["employer"].lower(), j["town"].lower())
        if key not in seen:
            seen.add(key); out.append(j)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"updated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                   "count": len(out), "jobs": out}, fh, ensure_ascii=False, indent=0)
    print(f"careers.json: {len(out)} experienced / qualified jobs")



REMOTE_PRO_RE = re.compile(r"\b(?:lawyer|solicitor|paralegal|barrister|paraplanner|underwriter|actuar|accountant|engineer|developer|"
                           r"architect|scientist|analyst|consultant|recruiter|manager|director|lead|head of|specialist|psycholog|"
                           r"therapist|pharmacist|doctor|gp|nurse|teacher|tutor|administrator - (?:databricks|salesforce|sap))\b", re.I)


def write_remote(cfg, today, log=print):
    """docs/remote.json - UK-wide fully-remote jobs for Pathway's "Remote jobs" page (never on the TV board)."""
    key = os.environ.get("REED_API_KEY", "").strip()
    path = os.path.join(ROOT, "docs", "remote.json")
    if not key or not cfg.get("remote_jobs", True):
        return
    try:
        from reed_source import fetch_remote
        raw = fetch_remote(key, log=log)
    except Exception as e:                       # keep yesterday's list if Reed fails
        log(f"Remote jobs failed: {e}")
        return
    out, seen, per_emp = [], set(), {}
    for j in raw:
        d = parse_date_iso(j["closing"])
        if not d or (d - today).days < 1:
            continue
        ok, why, _ = classify(dict(j, location="Margate"), cfg, today)     # same level rules as local jobs
        lvl = "Entry level" if ok else refine_level(career_level(why), j["title"])
        if ok and REMOTE_PRO_RE.search(j["title"]):     # professional roles that always need training/experience
            ok, lvl = False, "Asks for experience"
        if not lvl:
            continue
        key2 = (clean_title(j["title"]).lower(), j["employer"].lower())
        if key2 in seen or per_emp.get(j["employer"].lower(), 0) >= 4:     # at most 4 adverts per employer/agency
            continue
        seen.add(key2)
        per_emp[j["employer"].lower()] = per_emp.get(j["employer"].lower(), 0) + 1
        e = career_entry("reed:" + j["id"], dict(j, location="Margate"), cfg, lvl)
        e.update(town="Remote (UK)", entry=ok, remote=True, source="Reed")
        out.append(e)
    out.sort(key=lambda x: (not x["entry"], x["closing"]))
    out = out[: int(cfg.get("remote_max", 300))]
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"updated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                   "count": len(out), "jobs": out}, fh, ensure_ascii=False, indent=0)
    log(f"remote.json: {len(out)} remote jobs ({sum(x['entry'] for x in out)} entry level)")

def write_health(found_by, failed, cfg, today, secs_by=None):
    """Spot broken readers: a source that has found nothing for 7+ days usually means its website changed."""
    path = os.path.join(ROOT, "data", "source_health.json")
    try:
        h = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        h = {}
    for name in set(found_by) | set(failed):
        e = h.setdefault(name, {"first_seen": str(today), "last_found": ""})
        e["last_count"] = found_by.get(name, 0)
        e["failed_today"] = name in failed
        e["fail_streak"] = e.get("fail_streak", 0) + 1 if name in failed else 0
        if secs_by and name in secs_by:       # latest run time, used by the discovery governor
            e["secs"] = secs_by[name]
        if found_by.get(name, 0) > 0:
            e["last_found"] = str(today)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(h, fh, indent=1, sort_keys=True)
    stale = []
    for name, e in sorted(h.items()):
        since = e.get("last_found") or e.get("first_seen")
        if (today - dt.date.fromisoformat(since)).days >= 7 and name in (set(found_by) | set(failed)):
            stale.append({"name": name, "since": e.get("last_found") or "", "failing": e.get("failed_today", False)})
    with open(os.path.join(ROOT, "docs", "health.json"), "w", encoding="utf-8") as fh:
        json.dump({"checked": str(today), "stale": stale}, fh, ensure_ascii=False)
    if stale:
        print("!! Sources with no jobs for 7+ days: " + ", ".join(x["name"] for x in stale))


def write_go_index(today):
    """docs/go.json - what each QR code's phone page shows. Kept 30 days so a code on last week's
    USB video still works after the job drops off the board."""
    path = os.path.join(ROOT, "docs", "go.json")
    try:
        idx = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        idx = {}
    # every job gets its own page: TV board + apprenticeships (QR codes), and Pathway's experienced and remote jobs
    for name in ("jobs.json", "apprenticeships.json", "careers.json", "remote.json"):
        try:
            jobs = json.load(open(os.path.join(ROOT, "docs", name), encoding="utf-8"))["jobs"]
        except (OSError, ValueError, KeyError):
            continue
        for j in jobs:
            closing, est = j.get("closing") or "", bool(j.get("closing_estimated") or j.get("listed_only") or j.get("nodate"))
            if not closing:
                closing, est = str(today + dt.timedelta(days=28)), True
            key = j.get("go") or go_id(j["id"])
            if name in ("careers.json", "remote.json") and key in idx and idx[key].get("seen") == str(today):
                continue                     # already written from the TV board today
            e = {"t": j["title"], "e": j["employer"], "town": j["town"], "place": j.get("place") or j["town"],
                 "pay": j["pay"], "hours": j.get("hours", ""), "closing": closing, "est": est, "url": j["url"],
                 "app": name.startswith("app"), "src": j.get("source", ""), "seen": str(today)}
            if name == "remote.json":
                e["remote"] = True
            idx[key] = e
    cutoff = str(today - dt.timedelta(days=30))
    idx = {k: v for k, v in idx.items() if v["seen"] >= cutoff}
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(idx, fh, ensure_ascii=False, separators=(",", ":"))



def write_new_today(today):
    """docs/new.json - local jobs seen for the first time today (TV board + Pathway's experienced jobs).
    data/first_seen.json remembers when each job was first seen; jobs gone for 30 days are forgotten."""
    path = os.path.join(ROOT, "data", "first_seen.json")
    try:
        seen = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        seen = {}
    first_run = not seen
    current, new = set(), []
    for name in ("jobs.json", "careers.json"):
        try:
            jobs = json.load(open(os.path.join(ROOT, "docs", name), encoding="utf-8"))["jobs"]
        except (OSError, ValueError, KeyError):
            continue
        for j in jobs:
            key = j.get("go") or go_id(j["id"])
            current.add(key)
            if key not in seen:
                seen[key] = str(today - dt.timedelta(days=1)) if first_run else str(today)
            if seen[key] == str(today):
                new.append(key)
    cutoff = str(today - dt.timedelta(days=30))
    seen = {k: v for k, v in seen.items() if k in current or v >= cutoff}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(seen, fh, separators=(",", ":"))
    new = sorted(set(new))
    with open(os.path.join(ROOT, "docs", "new.json"), "w", encoding="utf-8") as fh:
        json.dump({"date": str(today), "count": len(new), "ids": new}, fh, separators=(",", ":"))
    print(f"new.json: {len(new)} local jobs new today")

def write_hot_week(today, force=False):
    """docs/hot-week.json - the weekly "Hot jobs" sheet for the Jobcentre desk.
    Picked once a week (the Monday update; on a Sunday it already picks for the coming week) and then kept,
    so the printed sheet is the same all week. Every job on it has a real closing date after that Sunday,
    so nothing closes before the next sheet. Best first: close to Thanet, no experience needed, new, pay shown,
    no licence/card needed; one job per employer."""
    path = os.path.join(ROOT, "docs", "hot-week.json")
    start = today + dt.timedelta(days=1) if today.weekday() == 6 else today - dt.timedelta(days=today.weekday())
    end = start + dt.timedelta(days=6)
    try:
        old = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    if not force and old.get("week_start") == str(start) and old.get("jobs"):
        for j in old["jobs"]:
            j["qr"] = qr_for(j["id"], j.get("url", ""))[0]
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(old, fh, ensure_ascii=False, separators=(",", ":"))
        print(f"hot-week.json: keeping this week's sheet (w/c {start})")
        return
    try:
        jobs = json.load(open(os.path.join(ROOT, "docs", "jobs.json"), encoding="utf-8"))["jobs"]
    except (OSError, ValueError, KeyError):
        return
    try:
        seen = json.load(open(os.path.join(ROOT, "data", "first_seen.json"), encoding="utf-8"))
    except (OSError, ValueError):
        seen = {}
    week_ago = str(today - dt.timedelta(days=7))
    # the very first run recorded every job at once: those dates say nothing about being new
    from collections import Counter
    first_day, n_first = (Counter(seen.values()).most_common(1) or [("", 0)])[0]
    seed_day = first_day if seen and first_day == min(seen.values()) and n_first > 0.5 * len(seen) else ""

    def band(j):
        m = j.get("travel_minutes") or 99
        return 0 if m <= 20 else 1 if m <= 30 else 2 if m <= 40 else 3

    def hourly(pay):
        m = re.search(r"£([\d.]+)(?:–£[\d.]+)?/hr", pay or "")
        return float(m.group(1)) if m else 0.0

    def is_new(j):
        f = seen.get(j.get("go") or "", "")
        return (f >= week_ago and f != seed_day) or (j.get("posted") or "") >= week_ago

    def score(j):
        return ([30, 20, 8, 0][band(j)] + (12 if j.get("no_experience") else 0) + (8 if is_new(j) else 0)
                + (6 if "£" in (j.get("pay") or "") else 0) + (3 if hourly(j.get("pay")) >= 12.71 else 0)
                - (10 if j.get("licence") or j.get("card") else 0))

    staying = {j["id"] for j in staying_cards(jobs, end)}      # cards still up on the noticeboard: not on the hot sheet too
    ok = [j for j in jobs if j.get("go") and j.get("qr") and not j.get("closing_estimated") and not j.get("listed_only")
          and (j.get("closing") or "") >= str(end) and j["id"] not in staying and not j.get("step_up")]
    picked, emps, titles = [], set(), set()
    for j in sorted(ok, key=lambda j: (-score(j), j.get("closing", ""), j.get("title", ""))):
        e = re.sub(r"\b(ltd|limited|plc|group|uk)\b|[^a-z]", "", (j.get("employer") or "").lower())
        t = re.sub(r"[^a-z]", "", (j.get("title") or "").lower())
        if e in emps or t in titles:
            continue
        emps.add(e); titles.add(t)
        picked.append(dict(j, new=is_new(j)))
        if len(picked) == 6:
            break
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"week_start": str(start), "week_end": str(end), "made": str(today), "from": len(ok), "jobs": picked},
                  fh, ensure_ascii=False, separators=(",", ":"))
    print(f"hot-week.json: {len(picked)} hot jobs for w/c {start} (from {len(ok)} open all week)")

def staying_cards(jobs, end):
    """Last week's noticeboard cards whose job is still advertised and open until the end of this week:
    they stay up (same number), so no paper is wasted."""
    try:
        old = json.load(open(os.path.join(ROOT, "docs", "cards-week.json"), encoding="utf-8")).get("jobs", [])
    except (OSError, ValueError):
        return []
    now = {j["id"]: j for j in jobs}
    return [dict(now[c["id"]], n=c["n"], new=False) for c in old
            if c.get("n") and c["id"] in now and (now[c["id"]].get("closing") or "9999") >= str(end)]


def write_cards_week(today, force=False):
    """docs/cards-week.json - the numbered job cards on the "Jobs on offer in your area" noticeboard.
    Each Monday: a card whose job is still open all week stays up with its number; a closed one is replaced by
    a new job with the same number, so only the new cards need printing. Never the same jobs as the hot sheet."""
    from job_cards import pick
    path = os.path.join(ROOT, "docs", "cards-week.json")
    try:
        hot = json.load(open(os.path.join(ROOT, "docs", "hot-week.json"), encoding="utf-8"))
    except (OSError, ValueError):
        hot = {}
    start = hot.get("week_start") or str(today - dt.timedelta(days=today.weekday()))
    end = dt.date.fromisoformat(hot.get("week_end") or str(dt.date.fromisoformat(start) + dt.timedelta(days=6)))
    try:
        old = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    if not force and old.get("week_start") == start and old.get("jobs"):
        for j in old["jobs"]:
            j["qr"] = qr_for(j["id"], j.get("url", ""))[0]
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(old, fh, ensure_ascii=False, separators=(",", ":"))
        print(f"cards-week.json: keeping this week's {len(old['jobs'])} cards (w/c {start})")
        return
    jobs = json.load(open(os.path.join(ROOT, "docs", "jobs.json"), encoding="utf-8"))["jobs"]
    count = int(json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8")).get("cards_per_week", 12))
    staying = [] if force else staying_cards(jobs, end)
    free = [n for n in range(1, count + 1) if n not in {c["n"] for c in staying}]
    fresh = pick(jobs, today, len(free), until=end + dt.timedelta(days=7),      # new cards: open at least two weeks, so they last
                 exclude={j["id"] for j in hot.get("jobs", [])} | {c["id"] for c in staying})
    cards = staying + [dict(j, n=n, new=True) for n, j in zip(free, fresh)]
    cards.sort(key=lambda c: c["n"])
    gone = [{"n": c["n"], "title": c["title"], "employer": c["employer"]} for c in old.get("jobs", [])
            if c.get("n") and c["n"] in free]
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"week_start": start, "made": str(today), "jobs": cards, "take_down": gone},
                  fh, ensure_ascii=False, separators=(",", ":"))
    print(f"cards-week.json w/c {start}: {len(staying)} cards stay up, {len(fresh)} new "
          f"(numbers {', '.join(str(c['n']) for c in cards if c['new']) or 'none'})")


def mark_paper_jobs():
    """Jobs on this week's hot sheet or noticeboard cards get "paper" in jobs.json, so the TV leaves them out
    (TV, cards and hot sheet never show the same job). Pathway still lists every job."""
    paper = {}
    for f, kind in (("hot-week.json", "hot"), ("cards-week.json", "card")):
        try:
            for j in json.load(open(os.path.join(ROOT, "docs", f), encoding="utf-8")).get("jobs", []):
                paper[j["id"]] = kind
        except (OSError, ValueError):
            pass
    p = os.path.join(ROOT, "docs", "jobs.json")
    d = json.load(open(p, encoding="utf-8"))
    for j in d["jobs"]:
        j.pop("paper", None)
        if j["id"] in paper:
            j["paper"] = paper[j["id"]]
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)
    print(f"Left off the TV (on paper this week): {sum(1 for j in d['jobs'] if j.get('paper'))} jobs")


def write_apprenticeships(apps, failed, used, cfg, today):
    """docs/apprenticeships.json - the separate apprenticeship board and video."""
    path = os.path.join(ROOT, "docs", "apprenticeships.json")
    if failed:
        try:
            prev = json.load(open(path, encoding="utf-8"))
            apps += [j for j in prev.get("jobs", []) if j.get("source") in failed and j.get("closing", "") > str(today)]
        except (OSError, ValueError):
            pass
    seen, unique = set(), []
    for j in sorted(apps, key=lambda j: (j.get("source") != "Find an apprenticeship", j["closing"])):
        k = (re.sub(r"[^a-z0-9]", "", j["title"].lower()), j["town"].lower(), re.sub(r"[^a-z0-9]", "", j["employer"].lower())[:12])
        if k not in seen:
            seen.add(k)
            unique.append(j)
    unique.sort(key=lambda j: (j["closing"], j["title"]))
    srcs = sorted({j["source"] for j in unique})
    out = {"generated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "source": (", ".join(srcs) or "no apprenticeships found today") +
                     (". Find an apprenticeship data under the Open Government Licence v3.0" if "Find an apprenticeship" in srcs else ""),
           "count": len(unique), "area": cfg.get("area_name", "Thanet"), "jobs": unique}
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(f"Apprenticeship board: {len(unique)} apprenticeships")


# Website pages that a careers-site reader can mistake for adverts ("Contact Us", "Using AI in your application")
NOT_A_JOB = re.compile(r"^(?:contact(?: us)?|about(?: us)?|faqs?|help|cookies?(?: policy)?|privacy(?: policy| notice)?|terms(?: (?:of use|and conditions))?|"
                       r"accessibility(?: statement)?|log ?in|sign ?in|register|registration|search|home|news|blog|benefits|"
                       r"(?:using|use of) ai\b.*|guidance(?: for applicants)?|application process|how to apply|applying|"
                       r"current vacancies|vacancies|all jobs|job alerts?|jobs by (?:email|rss)|working (?:at|for|with) us|why work.*|"
                       r"our (?:people|values|culture|benefits)|meet the team|life at .*|equality.*|diversity.*|modern slavery.*|"
                       r"saved (?:jobs|vacancies|searches)|shortlist(?:ed)?(?: jobs)?|my (?:jobs|applications|account|profile|shortlist)|"
                       r"favourites?|job basket|view (?:all|more) (?:jobs|vacancies)|see all (?:jobs|vacancies)|search (?:jobs|vacancies)|"
                       r"back to (?:search|results|jobs|vacancies)|create (?:an )?account|forgot(?:ten)? password|apply now|"
                       r"(?:vacancy |job )?search results?|(?:all |current |latest )?(?:jobs|vacancies|opportunities)(?: list)?|job search)$", re.I)
# links that are site pages, whatever their words say
NOT_A_JOB_URL = re.compile(r"[?&](?:SavedVacancies|saved|shortlist|favourites?)=|/(?:login|signin|sign-in|register|account|my-?account|"
                           r"saved-?jobs|shortlist|basket|candidate/(?:login|register))(?:[/?#.]|$)", re.I)


def not_a_job(title):
    """Why this can't be a real advert (blank or a website page), or ''."""
    t = (title or "").strip(" -|:")
    if len(re.sub(r"\W", "", t)) < 3:
        return "no job title"
    if NOT_A_JOB.match(t):
        return f"not a job advert ('{t}')"
    return ""


# Our village names that are also common elsewhere (Hampton in Middlesex and Virginia, Broomfield in Essex and
# Colorado, Westwood in LA...). From an employer's own national site they only count with a Kent clue.
SHARED_NAMES = {"hampton", "broomfield", "westwood", "minster", "greenhill", "monkton", "acol", "blean", "sturry", "hersden", "manston"}
KENT_CLUE = re.compile(r"\bkent\b|thanet|herne bay|westwood cross|whitstable|canterbury|margate|ramsgate|broadstairs|birchington|"
                       r"\bCT\s?\d{1,2}\b|\bME\s?\d{1,2}\b", re.I)
BOARDS = {"Reed", "NHS Jobs", "Teaching Vacancies", "Find an apprenticeship", "Adzuna"}


def elsewhere(job, cfg):
    """True when an employer's own site gives only a place name shared with somewhere outside Kent."""
    if job.get("source") in BOARDS:
        return False                       # those searches are already limited to our area
    loc = job.get("location") or ""
    hits = {p.lower() for p in cfg["allowed_places"] if re.search(r"\b" + re.escape(p) + r"\b", loc, re.I)}
    if not hits or not hits <= SHARED_NAMES:
        return False                       # a clearly local town (Margate, Dover...) is named
    if re.search(r",\s*\d{5}(?:-\d{4})?\s*$", loc):
        return True                        # "Hampton, 23666": an American zip code
    return not KENT_CLUE.search(loc + " " + (job.get("description") or "")[:3000] + " " + (job.get("url") or ""))


def classify(job, cfg, today):
    """Return (keep, reason, flags)."""
    bad = not_a_job(job.get("title")) or ("a website page, not an advert" if NOT_A_JOB_URL.search(job.get("url") or "") else "")
    if bad:
        return False, bad, {}
    from platforms import foreign
    if foreign(job.get("location")):        # Westwood CA, Margate FL, Dover DE... share our town names
        return False, f"outside the UK ({job.get('location')})", {}
    if elsewhere(job, cfg):
        return False, f"probably another {job.get('location')} (not in Kent)", {}
    text = f"{job['title']} . {job['description']}"
    if job["id"] in cfg.get("extra_block_ids", []):
        return False, "blocked id", {}
    forced = job["id"] in cfg.get("extra_allow_ids", [])

    for bad in cfg.get("exclude_places", []):
        if re.search(r"\b" + re.escape(bad) + r"\b", f"{job['location']} {job['title']}", re.I):
            return False, f"outside the commute area ({bad})", {}
    if not any(re.search(r"\b" + re.escape(p) + r"\b", job["location"], re.I) for p in cfg["allowed_places"]):
        return False, f"outside the commute area ({job['location'] or 'no location'})", {}
    mins = commute_minutes(job["location"], cfg)
    if cfg.get("commute") and (mins is None or mins > cfg["commute"].get("max_minutes", 90)):
        return False, f"over {cfg['commute'].get('max_minutes', 90)} min door to door ({job['location']})", {}
    closing = parse_date_iso(job["closing"])
    if job.get("closed_notice"):
        return False, "advert says closed", {}
    if not closing:
        return False, "no closing date (cannot prove it is open)", {}
    days_left = (closing - today).days
    if days_left < cfg.get("hide_when_days_left_below", 1):
        return False, f"expired / closing too soon ({job['closing']})", {}

    if not forced:
        emp = job["employer"].lower()
        for b in cfg.get("blocked_employers", []):
            if b.lower() in emp or b.lower() in job["title"].lower():
                return False, f"self-employed/blocked employer ({b})", {}
        hit = _any(SELF_EMPLOYED, f"{job['job_type']} . {text}")
        if hit:
            return False, f"self-employed ('{hit}')", {}
        hit = _any(SENIOR_TITLES, job["title"])
        if hit and not re.search(r"\b(?:trainee|apprentice|apprenticeship)\b", job["title"], re.I):
            return False, f"not entry level (title: '{hit}')", {}
        clean = text
        for p in NOT_NEEDED:
            clean = re.sub(p, " ", clean, flags=re.I)
        for pats, label in ((EXPERIENCE, "asks for experience"), (QUALIFICATION, "needs a qualification/licence")):
            hit = _any(pats + cfg.get("extra_reject_phrases", []), clean)
            if hit:
                return False, f"{label} ('{hit}')", {}
        nums = [float(n.replace(",", "")) for n in re.findall(r"£\s*([\d,]+(?:\.\d+)?)", job["pay"])]
        if nums and max(nums) > cfg.get("max_annual_salary_top", 45000):
            return False, f"pay range suggests commission/senior role ({job['pay']})", {}
        amin = annual_min(job["pay"])
        if amin and amin > cfg.get("max_annual_salary", 32000):
            return False, f"salary too high for entry level ({job['pay']})", {}
        if amin and ("nhs" in f"{job['employer']} {job['title']}".lower() or job.get("source") == "NHS Jobs") \
                and amin > cfg.get("nhs_max_annual_salary", 25500):
            return False, f"NHS Band 3+ pay - usually needs experience ({job['pay']})", {}

    flags = {
        "licence": needs_licence(job),
        "card": card_needed(clean if not forced else text),
        "no_experience": bool(_any(NO_EXPERIENCE, text)),
        "days_left": days_left,
        "travel_minutes": mins,
    }
    return True, "ok", flags


def parse_date_iso(s):
    try:
        return dt.date.fromisoformat(s)
    except (TypeError, ValueError):
        return None


def clean_title(t):
    t = re.split(r"\s*\|\|\s*", t)[0]
    t = t.split(" | ")[0]
    if "_" in t:
        t = t.split("_")[0]
    t = re.sub(r"^\d+\s*-\s*", "", t)                      # leading reference numbers
    t = re.sub(r"\s*\*+[^*]*\*+\s*", " ", t)                  # ** RELOCATION ** style shouting
    t = re.sub(r"\s*(?:P/T|F/T)?\s*@\s*£.*$", "", t, flags=re.I)  # "P/T@ £15/hr in X"
    t = re.sub(r"\s+-\s+(?:Canterbury|Folkestone|Kent|Thanet)\b.*$", "", t)
    t = re.sub(r"\s*\((?:TA|fixed[^)]*|temporary[^)]*|maternity[^)]*|permanent[^)]*)\)", "", t, flags=re.I)
    t = re.sub(r"\s+\d+\s*hrs?\b.*$", "", t, flags=re.I)
    t = re.sub(r"\s*-\s*(?:part[ -]time|full[ -]time|car required|flex(?:ible)? hours)\b", "", t, flags=re.I)
    t = re.sub(r"\s*-\s*£[\d.]+.*$", "", t)
    t = re.sub(r"\s+-\s+(?:QEQM|QEH|K&C|WHH)\b.*$", "", t)        # hospital site suffixes
    t = re.sub(r"\s*/+\s*", "/", t)
    t = re.sub(r"\s+", " ", t).strip(" -–")
    return t


def _money(x):
    v = float(x.replace(",", ""))
    return f"£{v:,.2f}" if v < 100 else f"£{v:,.0f}"


def tidy_pay(pay, description=""):
    """Short, TV-friendly pay text."""
    p = pay or ""
    m = re.search(r"actual\s*£\s*([\d,]+(?:\.\d+)?)", p, re.I)
    if m:
        return f"{_money(m.group(1))}/yr (part-time)"
    nums = re.findall(r"£\s*([\d,]+(?:\.\d+)?)", p)
    if nums:
        lo, hi = nums[0], nums[1] if len(nums) > 1 else nums[0]
        f_lo, f_hi = float(lo.replace(",", "")), float(hi.replace(",", ""))
        if (f_lo < 100) != (f_hi < 100):          # "£13.18 to £25,427" = hourly rate + yearly total: show the hourly rate
            hi = lo = (lo if f_lo < 100 else hi)
        elif f_hi < f_lo:
            if f_lo > 1000 and f_hi > 1000:       # schools: full-time figure first, then the actual part-time pay
                return f"{_money(hi)}/yr (part-time)"
            lo, hi = hi, lo                       # otherwise just put the range the right way round
        rng = _money(lo) if float(lo.replace(",", "")) == float(hi.replace(",", "")) else f"{_money(lo)}–{_money(hi)}"
        if re.search(r"a day|per day|daily", p, re.I):
            return f"{rng}/day"
        if re.search(r"hour|/hr|p/?h|per hr", p, re.I) or float(lo.replace(",", "")) < 100:
            if float(lo.replace(",", "")) < 7:       # e.g. "£3 night premium" - not the real wage (apprentice rates are ~£7.55+)
                return "See advert"
            return f"{rng}/hr"
        extra = " pro rata" if "pro rata" in p.lower() else ""
        return f"{rng}/yr{extra}"
    m = re.search(r"£\s*(\d+\.\d{2})\s*(?:per hour|an hour|p/?h|/hr|ph\b|hourly)", description, re.I)
    if m:
        return f"{_money(m.group(1))}/hr"
    if "national minimum" in p.lower():
        return "Minimum wage or above"
    if "apprentice minimum" in p.lower():
        return "Apprentice wage"
    return "See advert"


def tidy_employer(e):
    e = re.sub(r"\s+(?:limited|ltd\.?|plc|llp)$", "", e.strip(), flags=re.I)
    if e.lower() == "nhs jobs":
        return "NHS"
    if e.isupper() and " " in e:
        e = e.title()
    return e


# --------------------------------------------------------------------------- fetching
class Fetcher:
    def __init__(self, delay, dump=None):
        self.delay, self.dump = delay, dump
        if dump is None:
            import requests
            self.s = requests.Session()
            self.s.headers["User-Agent"] = UA

    def get(self, path):
        if self.dump is not None:
            if path not in self.dump:
                return 404, ""
            return 200, self.dump[path]
        for attempt in range(3):
            try:
                time.sleep(self.delay)
                r = self.s.get(BASE + path, timeout=30)
                if r.status_code in (429, 500, 502, 503, 504):
                    time.sleep(10 * (attempt + 1))
                    continue
                return r.status_code, r.text
            except Exception as e:  # network hiccup
                print("  retry after error:", e)
                time.sleep(5 * (attempt + 1))
        return 0, ""


# --------------------------------------------------------------------------- main
def employer_order(cfg, today, done, overnight=False):
    """Every company site to read (hand-added + robot-found), in reading order: sites that found local jobs in the
    last week first (so new or slow national sites can never use up the time before them), then the one
    finished longest ago."""
    try:      # companies the discovery robot found and switched on (scripts/discover.py)
        auto = [e for e in json.load(open(os.path.join(ROOT, "data", "auto_employers.json"), encoding="utf-8")) if e.get("enabled", True)]
    except (OSError, ValueError):
        auto = []
    manual = {e["name"] for e in cfg.get("employers", [])}
    allemp = cfg.get("employers", []) + [e for e in auto if e["name"] not in manual]
    try:
        hl = json.load(open(os.path.join(ROOT, "data", "source_health.json"), encoding="utf-8"))
    except (OSError, ValueError):
        hl = {}
    week_ago = str(today - dt.timedelta(days=7))
    productive = lambda e: (hl.get(e["name"], {}).get("last_found") or "") >= week_ago
    if overnight:    # overnight rounds: simply the site read longest ago first, so every site gets its turn
        order = sorted((e for e in allemp if e.get("enabled", True)), key=lambda e: (done.get(e["name"], ""), e["name"]))
    else:
        order = sorted((e for e in allemp if e.get("enabled", True)), key=lambda e: (not productive(e), done.get(e["name"], ""), e["name"]))
    return order, hl


def assign_shards(order, n, hl):
    """Split the sites between n reader machines so each gets about the same reading time (slowest first, each to
    the least busy machine). Each machine keeps the overall reading order. Same input -> same split."""
    if n <= 1:
        return [list(order)]
    load, share = [0.0] * n, [[] for _ in range(n)]
    pos = {e["name"]: k for k, e in enumerate(order)}
    for e in sorted(order, key=lambda e: (-(hl.get(e["name"], {}).get("secs") or 60), e["name"])):
        k = min(range(n), key=lambda i: (load[i], i))
        share[k].append(e); load[k] += hl.get(e["name"], {}).get("secs") or 60
    return [sorted(s, key=lambda e: pos[e["name"]]) for s in share]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-dump", help="JSON file {path: html} for offline testing")
    ap.add_argument("--today", help="override today's date (YYYY-MM-DD) for testing")
    ap.add_argument("--shard", help="I/N: only read company site share I of N (a parallel reader machine) and save it")
    ap.add_argument("--pool", help="overnight store (night/pool.json): reader machines use its site memory and read the sites read longest ago first")
    ap.add_argument("--workday", type=int, help="the separate slow Workday search: read only this many Workday companies (read longest ago first)")
    ap.add_argument("--night-pool", help="build the board from the overnight store: each company site's latest read tonight")
    ap.add_argument("--employer-results", help="folder of saved shares from the reader machines: use them instead of reading the sites here")
    args = ap.parse_args()

    cfg = json.load(open(os.path.join(ROOT, "config.json")))
    com = cfg.get("commute")
    if com:   # the commute table decides which places count
        mx = com.get("max_minutes", 90)
        cfg["allowed_places"] = [p for p, m in {**com["towns"], **com["postcodes"]}.items() if m <= mx]
    dump = json.load(open(args.from_dump, encoding="utf-8")) if args.from_dump else None
    if dump is not None and "pages" in dump:      # file saved by the Work Hub collector bookmark
        print(f"Using collected file from {dump.get('collected')} ({dump.get('thanet')} Thanet adverts)")
        dump = dump["pages"]
    f = Fetcher(cfg.get("request_delay_seconds", 1.0), dump)
    today = dt.date.fromisoformat(args.today) if args.today else dt.datetime.now(dt.timezone.utc).date()

    # Sources: official job feeds (Reed, Teaching Vacancies, NHS Jobs, Adzuna). Fully automatic.
    reed_jobs = None          # = jobs from the feeds (name kept for the code below)
    used, failed, short = [], [], []
    if dump is None:
        import sources
        import platforms  # noqa: F401  (adds the Lever/SmartRecruiters/... readers)
        places = cfg["allowed_places"]
        collected = []

        found_by, secs_by = {}, {}

        def run(name, fn):
            t0 = time.time()
            try:
                js = fn()
                collected.extend(js)
                used.append(name)
                found_by[name] = len(js)
                secs_by[name] = round(time.time() - t0, 1)
            except Exception as e:      # one feed failing never stops the others
                print(f"!! {name} failed: {e}")
                failed.append(name)
                secs_by[name] = round(time.time() - t0, 1)

        boards = not args.shard        # reader machines only read company sites; the main machine does the job boards
        reed_key = os.environ.get("REED_API_KEY", "").strip()
        if reed_key and boards:
            from reed_source import fetch
            def reed_all():
                out, seen_ids = [], set()
                for loc in cfg.get("search_locations", [cfg["search_location"]]):
                    out += fetch(reed_key, loc, 10, places=places)
                # extra searches for roles we want to catch every time (e.g. business analyst), wider than 10 miles
                # but still only jobs in our East Kent towns
                for x in cfg.get("reed_extra_searches", []):
                    out += fetch(reed_key, x.get("location", "Canterbury"), x.get("miles", 30), places=places, keywords=x["keywords"])
                keep = []
                for j in out:
                    if j["id"] not in seen_ids:
                        seen_ids.add(j["id"]); keep.append(dict(j, id="reed:" + j["id"], source="Reed"))
                return keep
            run("Reed", reed_all)
        if cfg.get("use_teaching_vacancies", True) and boards:
            run("Teaching Vacancies", lambda: sources.teaching_vacancies(places))
        if cfg.get("use_nhs_jobs", True) and boards:
            run("NHS Jobs", lambda: [j for loc in cfg.get("search_locations", [cfg["search_location"]])
                                     for j in sources.nhs_jobs(places, loc, 10)])
        faa_key = os.environ.get("FAA_API_KEY", "").strip()
        if cfg.get("use_apprenticeships", True) and boards:     # official API if a key is saved, otherwise the public website
            run("Find an apprenticeship", (lambda: sources.apprenticeships(faa_key, places)) if faa_key
                else (lambda: sources.apprenticeships_site(places)))
        emp_cache_path = os.path.join(ROOT, "data", "employer_cache.json")
        try:
            emp_cache = json.load(open(emp_cache_path, encoding="utf-8"))
        except (OSError, ValueError):
            emp_cache = {}
        pool = None
        pool_path = args.pool or args.night_pool
        if pool_path and os.path.exists(pool_path):
            try:
                pool = json.load(open(pool_path, encoding="utf-8"))
                emp_cache = pool.get("emp_cache") or emp_cache      # the overnight store's memory is the newest
            except (OSError, ValueError) as e:
                print(f"!! could not read the overnight store: {e}")
        # Rotation: sites that were cut off by the time limit (or never finished) go first, so none is missed twice running
        done = emp_cache.setdefault("_finished", {})
        order, hl = employer_order(cfg, today, done, overnight=bool(args.pool))
        n_shards = int(cfg.get("employer_shards", 1))

        def read_sites(sites):
            """Read these company sites in order until the time limit; returns (names finished, names cut short)."""
            for emp in sites:
                if time.time() > sources.DEADLINE:
                    short.append(emp["name"])        # no time left today: keep yesterday's jobs from it (below)
                    continue
                run(emp["name"], lambda emp=emp: sources.employer_site(emp, places, today, emp_cache))
                if time.time() <= sources.DEADLINE and emp["name"] not in failed:
                    done[emp["name"]] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
                elif emp["name"] not in failed:
                    short.append(emp["name"])        # time ran out part-way through this site

        if args.shard:
            # A reader machine: read only its share of the company sites, save the results for the main machine.
            me, n = (int(x) for x in args.shard.split("/"))
            if args.workday:     # the separate slow Workday search: a couple of companies per run, gently
                mine = [dict(e, crawl_delay=max(5, float(e.get("crawl_delay", 2)))) for e in order if e.get("mode") == "workday"][:args.workday]
            else:                # everything else; Workday has its own search (above), so it isn't asked twice
                mine = assign_shards([e for e in order if not (args.pool and e.get("mode") == "workday")], n, hl)[me]
            print(f"Reader {me + 1} of {n}: {len(mine)} company sites - {', '.join(e['name'] for e in mine)}")
            read_sites(mine)
            if args.workday:     # tried = back of the queue, even if Workday said "try later", so every company gets turns
                for e in mine:
                    done[e["name"]] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
            os.makedirs(os.path.join(ROOT, "shard-out"), exist_ok=True)
            out = {"shard": me, "of": n, "names": [e["name"] for e in mine], "jobs": collected, "found_by": found_by,
                   "secs_by": secs_by, "failed": failed, "short": short,
                   "done": {e["name"]: done[e["name"]] for e in mine if e["name"] in done},
                   "cache": {e["name"]: emp_cache.get(e["name"], {}) for e in mine}}
            with open(os.path.join(ROOT, "shard-out", f"shard-{me}.json"), "w", encoding="utf-8") as fh:
                json.dump(out, fh, ensure_ascii=False)
            print(f"Reader {me + 1}: {len(collected)} jobs from {len(used)} sites, {len(failed)} failed, {len(short)} out of time. "
                  f"Took {round((time.time() - (sources.DEADLINE - 60 * float(os.environ.get('EMPLOYER_MINUTES', '70')))) / 60)} min.")
            return
        if args.night_pool:
            # Morning build from the overnight store: every company site's latest read since yesterday evening.
            fresh_after = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=18)).isoformat(timespec="seconds")
            sites = (pool or {}).get("sites", {})
            for e in order:
                x = sites.get(e["name"])
                if x and x.get("read_at", "") >= fresh_after:
                    collected.extend(x["jobs"]); used.append(e["name"])
                    found_by[e["name"]] = x.get("found", len(x["jobs"])); secs_by[e["name"]] = x.get("secs") or 0
                    if x.get("partial"):
                        short.append(e["name"])
                else:
                    failed.append(e["name"])       # not read tonight: keep yesterday's jobs from it
            reads = sum(x.get("reads", 1) for x in sites.values())
            print(f"Overnight store: {len(used)} of {len(order)} company sites read since yesterday evening "
                  f"({reads} reads in all), {len(collected)} jobs; not read: {', '.join(failed) or 'none'}")
        elif args.employer_results:
            # The main machine: use what the reader machines read (all running at the same time).
            shares = assign_shards(order, n_shards, hl)
            got = set()
            for fn in sorted(os.listdir(args.employer_results)) if os.path.isdir(args.employer_results) else []:
                if not fn.endswith(".json"):
                    continue
                try:
                    r = json.load(open(os.path.join(args.employer_results, fn), encoding="utf-8"))
                except (OSError, ValueError) as e:
                    print(f"!! could not read {fn}: {e}")
                    continue
                got.add(r["shard"])
                collected.extend(r["jobs"]); found_by.update(r["found_by"]); secs_by.update(r["secs_by"])
                failed.extend(r["failed"]); short.extend(r["short"]); done.update(r["done"])
                used.extend(n for n in r["found_by"] if n not in r["failed"])
                for name, c in r["cache"].items():
                    emp_cache[name] = c
                print(f"Reader {r['shard'] + 1}: {len(r['jobs'])} jobs from {len(r['names'])} sites"
                      + (f"; out of time: {', '.join(r['short'])}" if r["short"] else ""))
            for k, share in enumerate(shares):
                if k not in got:       # that reader machine failed: keep yesterday's jobs from its sites
                    print(f"!! Reader {k + 1} sent nothing - keeping yesterday's jobs for its {len(share)} sites")
                    failed.extend(e["name"] for e in share)
        else:
            read_sites(order)
        os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
        with open(emp_cache_path, "w", encoding="utf-8") as fh:
            json.dump(emp_cache, fh, indent=0)
        az_id, az_key = os.environ.get("ADZUNA_APP_ID", "").strip(), os.environ.get("ADZUNA_APP_KEY", "").strip()
        if az_id and az_key and cfg.get("use_adzuna", True):
            run("Adzuna", lambda: [j for loc in cfg.get("search_locations", [cfg["search_location"]])
                                   for j in sources.adzuna(az_id, az_key, places, loc,
                                                           max_days_old=cfg.get("adzuna_max_days_old", 10))])
        write_health(found_by, failed, cfg, today, secs_by)
        if not collected:
            print("No jobs from any feed. Keeping the previous jobs.json.")
            sys.exit(1)
        reed_jobs = collected

    # 1. collect job ids from the search results
    loc = cfg["search_location"]
    reed_by_id = {j["id"]: j for j in reed_jobs or []}
    ids, page, total = list(reed_by_id), 1, None
    while reed_jobs is None and page <= cfg.get("max_search_pages", 40):
        status, html = f.get(f"/jobs/search?location={loc}&pageNumber={page}")
        if status != 200:
            print(f"search page {page}: HTTP {status}, stopping")
            break
        found, t = parse_search(html)
        total = total or t
        new = [i for i in found if i not in ids]
        ids += new
        print(f"search page {page}: {len(found)} jobs ({len(ids)} so far of {total})")
        if not found or (total and page >= -(-total // 10)):
            break
        page += 1
    if not ids:
        print("No jobs found - site may be down or changed. Keeping the previous jobs.json.")
        sys.exit(1)

    # 2. open every advert and classify it
    # Cache: adverts we already rejected are not re-opened for 7 days (keeps the load on the
    # DWP site small). Jobs that ARE on the board are re-checked every run.
    cache_path = os.path.join(ROOT, "data", "cache.json")
    try:
        cache = json.load(open(cache_path)) if dump is None else {}
    except (OSError, ValueError):
        cache = {}
    kept, report, apprentices, careers = [], [], [], []
    for jid in ids:
        c = cache.get(jid)
        if c and c["reason"] != "ok" and not re.search(r"CSCS|forklift|flt|counterbalance", c["reason"], re.I) and (today - dt.date.fromisoformat(c["checked"])).days < 7:
            report.append((jid, c["title"], c["reason"] + " (cached)"))
            lvl = career_level(c["reason"])
            if lvl and reed_jobs is not None and not is_apprenticeship(reed_by_id[jid]) and still_open(reed_by_id[jid], today, cfg):
                careers.append(career_entry(jid, reed_by_id[jid], cfg, lvl))
                if is_step_up(careers[-1]):
                    kept.append(dict(board_entry(jid, reed_by_id[jid], cfg, {"licence": False, "no_experience": False}), step_up=True, level=careers[-1]["level"]))
            elif c["reason"] == NO_DATE and reed_jobs is not None and not is_apprenticeship(reed_by_id[jid]):
                e = undated_entry(jid, reed_by_id[jid], cfg, today)
                if e:
                    careers.append(e)
            if reed_jobs is not None and is_apprenticeship(reed_by_id[jid]):     # may still suit the apprenticeship board
                ok, why, aflags = classify_apprenticeship(reed_by_id[jid], cfg, today)
                if ok:
                    apprentices.append(board_entry(jid, reed_by_id[jid], cfg, aflags))
            continue
        if reed_jobs is not None:
            job = reed_by_id[jid]
        else:
            status, html = f.get(f"/jobs/{jid}")
            if status != 200:
                if dump is None:
                    report.append((jid, "", f"advert not available (HTTP {status})"))
                continue                       # collector only opens Thanet adverts
            job = parse_detail(html, jid)
        keep, reason, flags = classify(job, cfg, today)
        report.append((jid, job["title"], reason))
        if not reason.startswith("expired"):
            cache[jid] = {"title": job["title"], "reason": reason, "checked": str(today)}
        if keep and not is_apprenticeship(job):       # apprenticeships have their own board and video
            kept.append(board_entry(jid, job, cfg, flags))
        elif career_level(reason) and not is_apprenticeship(job):   # experienced roles: careers side only
            careers.append(career_entry(jid, job, cfg, career_level(reason)))
            if is_step_up(careers[-1]):                              # ...plus the TV's "Ready for a step up?" pages
                kept.append(dict(board_entry(jid, job, cfg, {"licence": False, "no_experience": False}), step_up=True, level=careers[-1]["level"]))
        elif reason == NO_DATE and not is_apprenticeship(job):        # open today, but no closing date
            e = undated_entry(jid, job, cfg, today)
            if e:
                careers.append(e)
        if reed_jobs is not None and is_apprenticeship(job):
            ok, why, aflags = classify_apprenticeship(job, cfg, today)
            if ok:
                apprentices.append(board_entry(jid, job, cfg, aflags))

    # Feeds that failed, or that the morning ran out of time for, keep yesterday's jobs (still open, not already found
    # today) - on the board and on Pathway - so a slow morning never makes jobs vanish.
    gap = set(failed) | set(short)
    if gap:
        have = {j["id"] for j in kept} | {j["id"] for j in careers}
        for fname, target, label in (("jobs.json", kept, "board"), ("careers.json", careers, "Pathway")):
            try:
                prev = json.load(open(os.path.join(ROOT, "docs", fname), encoding="utf-8"))
            except (OSError, ValueError):
                continue
            carried = [j for j in prev.get("jobs", []) if j.get("source") in gap and j["id"] not in have
                       and (j.get("closing") or "9999") > str(today) and not not_a_job(j.get("title"))
                       and not NOT_A_JOB_URL.search(j.get("url") or "") and still_fits(j, cfg)]
            target += carried
            have |= {j["id"] for j in carried}
            print(f"Kept {len(carried)} {label} jobs from yesterday for feeds that failed or ran out of time today")
        if failed:
            print("  failed:", ", ".join(failed))
        if short:
            print("  out of time:", ", ".join(short))
    kept.sort(key=lambda j: (j.get("closing_estimated", False), j["closing"], j["title"]))
    seen_keys, unique = set(), []
    for j in kept:
        k = (re.sub(r"[^a-z0-9]", "", j["title"].lower()), j["town"].lower())
        if k not in seen_keys:
            seen_keys.add(k)
            unique.append(j)
    kept = sorted(unique, key=lambda j: (j["closing"], j["title"]))
    out = {
        "generated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": (", ".join(used + [f + " (yesterday's)" for f in failed]) +
                   (". Teaching Vacancies, NHS Jobs and Find an apprenticeship data under the Open Government Licence v3.0" if used else "")
                   if reed_jobs is not None else
                   "DWP Find a Job (jobs.service.gov.uk) - contains public sector information licensed under the Open Government Licence v3.0"),
        "count": len(kept),
        "area": cfg.get("area_name", "Thanet"),
        "jobs": kept,
    }
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    with open(os.path.join(ROOT, "docs", "jobs.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    if reed_jobs is not None:
        write_apprenticeships(apprentices, failed, used, cfg, today)
        write_careers(careers, failed, used, cfg, today)
        write_remote(cfg, today)
    write_go_index(today)
    write_new_today(today)
    write_hot_week(today)
    write_cards_week(today)
    mark_paper_jobs()
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    cache = {k: v for k, v in cache.items() if k in ids}          # forget adverts that have gone
    if dump is None:
        with open(cache_path, "w", encoding="utf-8") as fh:
            json.dump(cache, fh, indent=0)
    with open(os.path.join(ROOT, "data", "report.txt"), "w", encoding="utf-8") as fh:
        fh.write(f"Run {out['generated']}  kept {len(kept)} of {len(ids)}\n\n")
        for jid, title, reason in sorted(report, key=lambda r: (r[2] != "ok", r[2])):
            link = reed_by_id[jid]["url"] if jid in reed_by_id else f"{BASE}/jobs/{jid}"
            fh.write(f"{'KEEP' if reason == 'ok' else 'SKIP'} | {title[:60]:60} | {reason} | {link}\n")
    print(f"Done: {len(kept)} jobs on the board (checked {len(ids)}). See data/report.txt for why others were skipped.")


if __name__ == "__main__":
    main()
