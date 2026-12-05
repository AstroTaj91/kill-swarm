"""GitHub issue form (.github/ISSUE_TEMPLATE/claim.yml) -> claim card, and the issue comment.

Used by .github/workflows/check-issue.yml:
    python3 -m killswarm.issue_card parse EVENT.json --card CARD.json [--github-output FILE]
    python3 -m killswarm.issue_card comment --out COMMENT.md [--report report.md] [...]
The issue body is untrusted text: it is only ever read from the event file here, never pasted into a shell.
"""
import argparse, hashlib, json, os, re, sys
from .schema import SAFE_ID, load_card

CLAIM_TYPES = ["candidate_object", "detection_method", "novelty_claim", "numerical_result"]
# issue form label -> card field (the labels in claim.yml must match these exactly)
FIELDS = {"Claim": "claim_text", "Claim type": "claim_type", "Passes if": "measurable", "Method": "method",
          "Evidence (one per line)": "evidence", "Prior work (one per line)": "prior_work",
          "Data sources (one per line)": "data_sources", "Options": "options"}
LIST_FIELDS = ("evidence", "prior_work", "data_sources")
REQUIRED = ("claim_text", "claim_type", "measurable")
OPTION_DEEP, OPTION_REGISTER = "deep", "register forecast"  # checkbox labels start with these words
NO_RESPONSE = "_No response_"
MAX_TEXT, MAX_ITEMS, MAX_ITEM = 4000, 30, 1000
MAX_COMMENT = 60000  # GitHub's limit is 65536 characters
MARKER = "kill-swarm body-sha256="
_HEADING = re.compile(r"^###\s+(.+?)\s*$")
_BULLET = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+")
_CHECKBOX = re.compile(r"^\s*-\s*\[([ xX])\]\s*(.+?)\s*$")

def body_sha(body):
    return hashlib.sha256((body or "").replace("\r\n", "\n").encode()).hexdigest()

def claim_id_for(number):
    if isinstance(number, bool) or not isinstance(number, int) or number < 1:
        raise ValueError("the issue number must be a positive whole number")
    cid = "".join(ch for ch in f"issue-{number}" if SAFE_ID.fullmatch(ch))
    assert SAFE_ID.fullmatch(cid)
    return cid

def sections(body):
    """{card field: raw text} from a rendered issue form body. A '### ' line that is not one of the
    form's labels is kept as text of the section it is in."""
    out, cur = {}, None
    for line in (body or "").replace("\r\n", "\n").split("\n"):
        m = _HEADING.match(line)
        if m and m.group(1) in FIELDS:
            cur = FIELDS[m.group(1)]
            if cur in out:
                raise ValueError(f"the form has the section '{m.group(1)}' twice")
            out[cur] = []
        elif cur is not None:
            out[cur].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}

def _text(v):
    return "" if v.strip() == NO_RESPONSE else v.strip()

def card_from_issue(body, number):
    """(card dict, {"deep": bool, "register": bool}). Raises ValueError with a plain message."""
    raw = sections(body)
    card = {"claim_id": claim_id_for(number)}
    for key in ("claim_text", "claim_type", "measurable", "method"):
        v = _text(raw.get(key, ""))
        if key == "claim_text":
            v = " ".join(v.split())  # one paragraph
        if len(v) > MAX_TEXT:
            raise ValueError(f"'{_label(key)}' is longer than {MAX_TEXT} characters")
        card[key] = v
    for key in LIST_FIELDS:
        items = [_BULLET.sub("", ln).strip() for ln in _text(raw.get(key, "")).split("\n")]
        items = [i for i in items if i]
        if len(items) > MAX_ITEMS:
            raise ValueError(f"'{_label(key)}' has more than {MAX_ITEMS} lines")
        if any(len(i) > MAX_ITEM for i in items):
            raise ValueError(f"a line in '{_label(key)}' is longer than {MAX_ITEM} characters")
        card[key] = items
    missing = [_label(k) for k in REQUIRED if not card[k]]
    if missing:
        raise ValueError("the form is missing: " + ", ".join(missing))
    if card["claim_type"] not in CLAIM_TYPES:
        raise ValueError(f"claim type must be one of {', '.join(CLAIM_TYPES)}")
    if not card["method"]:
        del card["method"]
    flags = {"deep": False, "register": False}
    for line in raw.get("options", "").split("\n"):
        m = _CHECKBOX.match(line)
        if m and m.group(1) in "xX":
            label = m.group(2).lower()
            if label.startswith(OPTION_DEEP):
                flags["deep"] = True
            elif label.startswith(OPTION_REGISTER):
                flags["register"] = True
    return card, flags

def _label(field):
    return next(k for k, v in FIELDS.items() if v == field)

def write_card(card, path):
    """Write the card and check it loads with the same rules as any other card."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as f:
        json.dump(card, f, indent=1)
    load_card(path)

def _one_line(s, n=300):
    return " ".join(str(s).split())[:n]

def _last_line(s, n=300):
    """The last non-empty line (a CLI refusal, or the error line at the end of a traceback)."""
    lines = [ln for ln in str(s or "").splitlines() if ln.strip()]
    return _one_line(lines[-1], n) if lines else ""

def _outputs(path, values):
    if not path:
        return
    with open(path, "a") as f:
        for k, v in values.items():
            f.write(f"{k}={_one_line(v, 500)}\n")

def parse_event(event_path, card_path, github_output=None):
    """Read the issue from a GitHub event file, write the card. Never raises on a bad form: it reports
    ok=false and the error (one line) so the workflow can post it."""
    with open(event_path) as f:
        issue = json.load(f).get("issue") or {}
    body = issue.get("body") or ""
    out = {"ok": "false", "deep": "false", "register": "false", "claim_id": "", "error": "",
           "body_sha": body_sha(body)}
    try:
        card, flags = card_from_issue(body, issue.get("number"))
        write_card(card, card_path)
        out.update(ok="true", deep=str(flags["deep"]).lower(), register=str(flags["register"]).lower(),
                   claim_id=card["claim_id"])
    except (ValueError, OSError) as e:
        out["error"] = _one_line(e)
    _outputs(github_output, out)
    return out

ZWSP = "\u200b"  # zero-width space: invisible, but it breaks every pattern below
# GitHub links '@name' when '@' follows start-of-text or a character outside ASCII [A-Za-z0-9_] (its \W is
# ASCII), so '@' after '@', 'é' or '中' counts. Break every such '@' (an e-mail like me@example.com stays).
_MENTION = re.compile(r"(?<![A-Za-z0-9_])@(?=[A-Za-z0-9])")
# An HTML entity (&#64;, &#x40;, &commat; ...) can decode to '@', '#', '<' or ':' when rendered: break them all.
_ENTITY = re.compile(r"&(?=#[0-9]+;?|#[xX][0-9A-Fa-f]+;?|[A-Za-z][A-Za-z0-9]*;)")
_LINK = re.compile(r"\]\s*(?=[(\[])")            # [text](url), ![alt](src), [text][ref]
_HTML = re.compile(r"<(?=[A-Za-z/!?])")           # <img ...>, <a ...>, <!-- -->, autolinks <https://...>
_REF = re.compile(r"#(?=[0-9])")                  # #12, owner/repo#12
_GH_REF = re.compile(r"(?i)\b(gh)-(?=[0-9])")      # GH-12
_URL = re.compile(r"(?i)(?<=[a-z0-9])://|\bwww\.(?=[a-z0-9])")

def no_mentions(text):
    """Model text must not notify anyone: '@name' -> '@<zero-width space>name', also when the '@' follows
    another '@' or a non-ASCII letter, and when it is written as an HTML entity (&#64;name)."""
    text = _ENTITY.sub("&" + ZWSP, text)
    return _MENTION.sub("@" + ZWSP, text)

def defang(text):
    """Untrusted text (model output, stderr, anything derived from the issue body) made inert for a GitHub
    comment: no mentions, links, images, raw HTML, issue or cross-repository references, or bare URLs.
    A zero-width space is put inside each pattern; the text still reads the same. build_comment also puts
    it inside a code block or code span, where GitHub renders none of these anyway."""
    t = no_mentions(str(text))
    t = _LINK.sub(lambda m: m.group(0) + ZWSP, t)
    t = _HTML.sub("<" + ZWSP, t)
    t = _REF.sub("#" + ZWSP, t)
    t = _GH_REF.sub(lambda m: m.group(1) + ZWSP + "-", t)
    t = _URL.sub(lambda m: m.group(0)[0] + ZWSP + m.group(0)[1:], t)
    return t

def _fence(text):
    """A fenced code block that the text cannot close: the fence is longer than any backtick run in it."""
    run = max((len(m) for m in re.findall(r"`+", text)), default=0)
    f = "`" * max(3, run + 1)
    return f"{f}text\n{text.rstrip(chr(10))}\n{f}"

def _code(text):
    """An inline code span holding one line of untrusted text (defanged as well)."""
    t = defang(text)
    if not t:
        return ""
    run = max((len(m) for m in re.findall(r"`+", t)), default=0)
    f = "`" * (run + 1)
    return f"{f} {t} {f}" if t.startswith("`") or t.endswith("`") else f"{f}{t}{f}"

def build_comment(sha, report_md=None, parse_error="", stderr="", rc="", register=False,
                  commit_outcome="", commit_sha=""):
    """The issue comment. Only the lines written here (header, notes, footer) are Markdown. Everything
    untrusted is defanged (see defang) and shown as code: report.md (model text) in a fenced code block,
    the stderr line, the parse error and the commit fields in code spans. So nothing the model, a traceback
    or the issue body writes can mention anyone, link, embed an image, post HTML or reference an issue."""
    L = [f"<!-- {MARKER}{_one_line(sha, 80)} -->"]
    if parse_error or not report_md:
        if parse_error:
            L.append(f"Kill Swarm could not read the claim form: {_code(_one_line(parse_error))}")
        else:
            L.append("Kill Swarm did not produce a report" + (f": {_code(_last_line(stderr))}" if stderr.strip() else "."))
        L.append("\nEdit the issue, then remove and re-add the `kill-swarm` label to run it again.")
        return "\n".join(L) + "\n"
    notes = []
    if register:
        if str(rc) == "0" and commit_outcome == "success":
            notes.append(f"Forecast logged in the ledger for the prospective test (commit {_code(_one_line(commit_sha, 40))}).")
        elif str(rc) == "0":
            notes.append("The forecast was registered in the run, but the ledger commit did not go through "
                         f"({_code(_one_line(commit_outcome, 40)) or 'not run'}); it is not in the repository.")
        else:
            notes.append(f"Not logged in the ledger: {_code(_last_line(stderr)) or 'the check did not finish'}")
    elif str(rc) not in ("", "0"):
        notes.append(f"The check ended with an error: {_code(_last_line(stderr))}")
    body = defang(report_md)
    tail = ("\n---\n" + "\n".join(f"- {n}" for n in notes) + "\n") if notes else ""
    cut = ""
    room = MAX_COMMENT - len("\n".join(L)) - len(tail) - 400
    if len(body) > room:
        body, cut = body[:room], "\n[Report cut to fit a GitHub comment; the full report.md is in the run's artifact.]\n"
    return "\n".join(L) + "\n" + _fence(body) + "\n" + cut + tail

def _read(path):
    if path and os.path.isfile(path):
        with open(path) as f:
            return f.read()
    return None

def main(argv=None):
    p = argparse.ArgumentParser(prog="python3 -m killswarm.issue_card")
    s = p.add_subparsers(dest="cmd", required=True)
    a = s.add_parser("parse"); a.add_argument("event"); a.add_argument("--card", required=True)
    a.add_argument("--github-output")
    a = s.add_parser("comment"); a.add_argument("--out", required=True); a.add_argument("--sha", default="")
    a.add_argument("--report"); a.add_argument("--parse-error", default=""); a.add_argument("--stderr")
    a.add_argument("--rc", default=""); a.add_argument("--register", default="false")
    a.add_argument("--commit-outcome", default=""); a.add_argument("--commit-sha", default="")
    x = p.parse_args(argv)
    if x.cmd == "parse":
        out = parse_event(x.event, x.card, x.github_output)
        print(json.dumps({k: out[k] for k in ("ok", "claim_id", "deep", "register", "error")}))
        return out
    text = build_comment(x.sha, _read(x.report), x.parse_error, _read(x.stderr) or "", x.rc,
                         x.register == "true", x.commit_outcome, x.commit_sha)
    os.makedirs(os.path.dirname(x.out) or ".", exist_ok=True)
    with open(x.out, "w") as f:
        f.write(text)
    return text

if __name__ == "__main__":
    main()
    sys.exit(0)
