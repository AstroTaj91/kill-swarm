"""Citation identifier check: find arXiv ids and DOIs, optionally test that they resolve."""
import re, urllib.request, urllib.error

DOI_RE = re.compile(r"10\.\d{4,9}/\S+")
# new style, by date: YYMM 0704-1412 has 4 digits after the dot, YYMM 1501 on has 5 (arXiv scheme);
# old style archive/YYMMNNN (e.g. astro-ph/0601001)
_MM = r"(?:0[1-9]|1[0-2])"
_NEW4 = rf"(?:07(?:0[4-9]|1[0-2])|(?:0[89]|1[0-3]){_MM}|14{_MM})\.\d{{4}}"
_NEW5 = rf"(?:1[5-9]|[2-9]\d){_MM}\.\d{{5}}"
ARXIV_RE = re.compile(rf"(?<![\w.])(?:{_NEW4}|{_NEW5}"
                      rf"|[A-Za-z]+(?:-[A-Za-z]+)*(?:\.[A-Za-z]{{2}})?/\d{{2}}{_MM}\d{{3}})(?!\d)")

def extract_ids(citations):
    """Return a de-duplicated list like 'arxiv:2502.09858' and 'doi:10.1000/xyz'."""
    out = []
    for c in citations:
        dois = [d.rstrip(".,;:)]}>\"'") for d in DOI_RE.findall(c)]
        rest = DOI_RE.sub(" ", c)
        for i in [f"doi:{d}" for d in dois] + [f"arxiv:{a}" for a in ARXIV_RE.findall(rest)]:
            if i not in out:
                out.append(i)
    return out

def _url(i):
    kind, val = i.split(":", 1)
    return f"https://export.arxiv.org/abs/{val}" if kind == "arxiv" else f"https://doi.org/{val}"

def _default_fetch(url):
    req = urllib.request.Request(url, method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code

def check(ids, fetch=None):
    """fetch(url) -> status code. 2xx/3xx verified, 404 unverified, else (or on any error) unchecked."""
    fetch = fetch or _default_fetch
    out = {"verified": [], "unverified": [], "unchecked": []}
    for i in ids:
        try:
            s = fetch(_url(i))
        except Exception:
            out["unchecked"].append(i); continue
        if 200 <= s < 400:
            out["verified"].append(i)
        elif s in (404, 410):
            out["unverified"].append(i)
        else:
            out["unchecked"].append(i)
    return out
