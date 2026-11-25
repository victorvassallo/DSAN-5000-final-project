import re

import pandas as pd

OLD_CLOSE = re.compile(r"Closing Date\s*:?\s+(\d{2}/\d{2}/\d{4})\s+(\d{2}/\d{2}/\d{4})")
NEW_ORIG = re.compile(r"Closing Date \(Original\).*?\n\s*\S+\s+(\d{2}-\w{3}-\d{4})", re.S)
NEW_ACT = re.compile(r"Closing Date \(Actual\).*?\n\s*\S+\s+(\d{2}-\w{3}-\d{4})", re.S)
LESSONS = re.compile(
    r"^\s*(?:\d+\.|[A-Z]\.)?\s*(?:Key\s+)?Lessons(?:\s+Learned|\s+of\s+Broad\s+Applicability)?\s*:?\s*$"
    r"|^\s*\d+\.\s*Lessons(?: of Broad Applicability)?\s*:",
    re.M | re.I,
)
NEXT = re.compile(r"^\s*\d+\.\s+[A-Z][A-Za-z ]{3,40}(?::|\?)?\s*$|Assessment Recommended|Audit Recommended|Comments on Quality|Quality of (?:the )?ICR|Ratings Summary", re.M)
NUM = re.compile(r"(?<![\w/])\d[\d,]*(?:\.\d+)?(?![\w/])")
NEW_COMMIT = re.compile(r"Original Commitment\s+(\d[\d,]*\.?\d*)")
NEW_ACTUAL = re.compile(r"^\s*Actual\s+(\d[\d,]*\.?\d*)", re.M)
CREDIT = re.compile(r"/\s*Credit\s*\(US\$M\s*\)?")
COST = re.compile(r"Project Costs?")
STOP = re.compile(r"Cofinanc|Board Approval|Sector|Partners|Closing")
HEADER = re.compile(r"^.*(?:Independent Evaluation Group|Page \d+ of \d+|Report Review|Report Number|ICR Review).*$", re.M | re.I)

CAUSES = {
    "Procurement delays": "Procurement was slow and contract awards were delayed by bidding problems and complaints.",
    "Land and resettlement": "Land acquisition and resettlement of affected people delayed civil works.",
    "Weak implementing capacity": "The implementing agency lacked the capacity and staff to manage the project.",
    "Counterpart funding": "The government did not provide its counterpart funds and budget allocations on time, delaying works.",
    "Unrealistic design": "The project design was overly complex and its objectives were too ambitious and unrealistic for the time and capacity available.",
    "Weak monitoring and evaluation": "The results framework had poor indicators, no baseline data and weak monitoring.",
    "Political change": "A change of government and shifting political priorities reduced commitment to the project.",
    "Conflict and insecurity": "Armed conflict, insecurity and a coup disrupted implementation and supervision.",
    "Natural disaster": "A flood, cyclone, earthquake or other natural disaster damaged works and diverted resources.",
    "Macroeconomic crisis": "A financial crisis, currency devaluation and inflation raised costs and cut budgets.",
}


def closing_dates(t):
    m = OLD_CLOSE.search(t)
    if m:
        return pd.to_datetime(m[1], format="%m/%d/%Y"), pd.to_datetime(m[2], format="%m/%d/%Y")
    o, a = NEW_ORIG.search(t), NEW_ACT.search(t)
    return (pd.to_datetime(o[1], format="%d-%b-%Y") if o else pd.NaT,
            pd.to_datetime(a[1], format="%d-%b-%Y") if a else pd.NaT)


def lessons(t):
    hs = list(LESSONS.finditer(t))
    if not hs:
        return ""
    s = hs[-1].end()
    e = NEXT.search(t, s)
    return HEADER.sub(" ", t[s:e.start() if e and e.start() - s < 8000 else s + 4000])


def squash(t):
    return re.sub(r"\s+", " ", t).strip()


def _num(x):
    return float(x.replace(",", ""))


def _pair(t, start):
    m = start.search(t)
    if not m:
        return None
    e = STOP.search(t, m.end())
    v = [_num(x) for x in NUM.findall(t[m.end():min(e.start() if e else len(t), m.end() + 400)])]
    return v[:2] if len(v) >= 2 and v[0] > 0 else None


def money(t):
    t = t[:6000]
    o, a = NEW_COMMIT.search(t), NEW_ACTUAL.search(t)
    if o and a and _num(o[1]) > 0:
        return _num(a[1]) / _num(o[1]), None
    loan, cost = _pair(t, CREDIT), _pair(t, COST)
    return (loan[1] / loan[0] if loan else None), (cost[1] / cost[0] if cost else None)
