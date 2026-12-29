#!/usr/bin/env python3
"""Build and check a capability profile, and test a plan against it.

Usage:
  profile.py --init [--dir DIR]
  profile.py --interview [--dir DIR]
  profile.py --route [--dir DIR]
  profile.py --check [--dir DIR]
  profile.py --plan PLAN [--dir DIR]
  profile.py --minimal [--dir DIR]
  profile.py --template-plan [--dir DIR]
  profile.py --self-test

Exit codes: 0 clean, 1 problems found, 2 bad usage.
"""
import argparse, datetime, json, os, sys

TEMPLATE = """\
# What this project actually has. Fill it in by asking, not by assuming.
# "unknown" is a value: the checker treats it as a blocker, never as zero.
project: ""
updated: ""

frame:                      # the entry interview. Answer it before anything is planned.
  field: ""                 # the niche in your words: mechanistic interpretability, health economics
  starting_point: ""        # question | area  (a question skips ideation; an area does not)
  question: ""              # one sentence, with a failure condition. Blank is fine only if starting_point is area
  purpose: ""               # course | competition | journal | thesis | preprint | internal
  team: ""                  # solo | team
  team_roles: ""            # if team: who does what. Hours go under people:
  data_status: ""           # exists | collect | both
  deliverable: ""           # paper | paper+code | paper+code+data | talk | thesis | report
  citation_style: ""        # the style the target requires: venue | venue:NAME | apa7 | mla9 | chicago-author-date
                            # | chicago-notes | ieee | vancouver | bst:PATH, or unset when no venue is chosen yet
  done: ""                  # what done looks like to you, in one sentence
  continuing: ""            # no, or what it continues: draft, dataset, code, rejected submission

compute:
  devices:
    - name: ""              # how you refer to it: lab-3090-1
      kind: ""              # the model: RTX 3090, A100 80GB
      vram_gb: 0
      count: 1
      hours_per_week: 0     # hours you can actually book, not hours it exists
      shared_with: ""       # who else books it
      notes: ""
  cloud:
    provider: ""
    budget_usd: 0
    gpu_hours_available: 0

equipment:
  - name: ""                # the instrument, by name: Zeiss LSM 880, not "a microscope"
    location: ""
    access: ""              # own | shared | booked | external | none
    hours_per_week: 0
    notes: ""

software:
  - name: ""
    version: ""
    licence: ""             # open | site | seat | none
    seats: 1
    expires: ""

data:
  - name: ""
    access: ""              # owned | licensed | public | restricted | none
    conditions: ""          # DUA, IRB, embargo, citation requirement
    size_gb: 0
    location: ""

people:
  - name: ""
    role: ""                # pi | student | ra | collaborator | advisor
    hours_per_week: 0
    weeks: 0

money:
  total_usd: 0
  committed_usd: 0
  notes: ""

time:
  start: ""                 # YYYY-MM-DD
  deadline: ""              # YYYY-MM-DD
  hours_per_week_available: 0   # your own hours, the scarcest number here
"""

PLAN_TEMPLATE = """\
# What the study needs. Anything not listed is not required.
name: ""
stage: ""                   # design | run | analyse | write | submit. The citation style has to be fixed by write.
scope:                      # what the plan asks the study to contain. Capped by the time tier.
  experiments: 0
  baselines: 0
  ablations: 0
  seeds: 0
requires:
  gpu_hours: 0
  vram_gb: 0
  devices: []               # device names from capabilities.yaml
  equipment: []             # instrument names
  software: []              # software names
  data: []                  # dataset names
  people: []                # [{name: "x", hours: 120}]
  cost_usd: 0
  weeks: 0
"""

def load(path):
    try:
        import yaml
    except ImportError:
        sys.exit("pyyaml is required: pip install pyyaml")
    if not os.path.exists(path):
        return None
    with open(path) as f:
        try:
            return yaml.safe_load(f) or {}
        except Exception as e:
            sys.exit("%s does not parse: %s" % (path, e))

def is_blank(v):
    return v is None or (isinstance(v, str) and v.strip() in ("", "unknown", "Unknown", "UNKNOWN"))

def num(v, default=0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default

def pl(n, word):
    n = int(n)
    return "%d %s%s" % (n, word, "" if n == 1 else "s")

def fmt(x):
    x = float(x)
    return str(int(x)) if x == int(x) else ("%.1f" % x)

def date(s):
    try:
        return datetime.date.fromisoformat(str(s))
    except Exception:
        return None

FRAME_CHOICES = {
    "starting_point": ["question", "area"],
    "purpose": ["course", "competition", "journal", "thesis", "preprint", "internal"],
    "team": ["solo", "team"],
    "data_status": ["exists", "collect", "both"],
    "deliverable": ["paper", "paper+code", "paper+code+data", "talk", "thesis", "report"],
}

# The style a reference list has to be in. "venue" means the target's own style and overrides
# the general one, because the venue's own style is the thing that decides. "unset" is a real
# answer, not a blank: no venue has been chosen yet, so no style is fixed yet.
CITATION_STYLES = ["venue", "apa7", "mla9", "chicago-author-date", "chicago-notes", "ieee", "vancouver", "unset"]
WRITING_STAGES = ("write", "submit")

def citation_style_of(p):
    return str(((p.get("frame") or {}).get("citation_style")) or "").strip().lower()

def citation_style_problem(v):
    """None when the value is usable, else the sentence that says what is allowed."""
    s = str(v or "").strip().lower()
    if s in CITATION_STYLES:
        return None
    if s.startswith("bst:") and len(s) > 4:
        return None
    if s.startswith("venue:") and len(s) > 6:
        return None
    return ("%r is not a citation style. One of: %s, venue:NAME, bst:PATH, or unset when no venue is chosen yet."
            % (v, ", ".join(CITATION_STYLES)))

# weeks left, tier, label, experiments, baselines, ablations, seeds
DEPTH = [
    (6, "sprint", "six weeks or fewer", 1, 1, 1, 3),
    (13, "paper", "seven to thirteen weeks", 3, 2, 2, 3),
    (26, "full", "fourteen to twenty-six weeks", 6, 4, 4, 5),
    (None, "extended", "more than twenty-six weeks", 12, 8, 8, 5),
]

INTERVIEW = [
    ("field", "Which field, and which niche inside it? Their words, not the journal's."),
    ("starting_point", "Do you already have a research question, or only an area? question | area."),
    ("question", "If question: say it in one sentence, and say what result would prove you wrong."),
    ("purpose", "What is this for? course | competition | journal | thesis | preprint | internal."),
    ("team", "Solo or team? solo | team."),
    ("team_roles", "If team: who does what, and who owns which part. Hours go under people:."),
    ("data_status", "Does the data already exist, or does it have to be collected? exists | collect | both."),
    ("deliverable", "What ships? paper | paper+code | paper+code+data | talk | thesis | report."),
    ("citation_style", "Which citation style does the target require? venue (the venue's own, which overrides any general "
                       "choice) | venue:NAME | apa7 | mla9 | chicago-author-date | chicago-notes | ieee | vancouver | "
                       "bst:PATH. Write unset only if no venue is chosen yet; it has to be fixed before writing."),
    ("done", "What does done look like to you? One sentence."),
    ("continuing", "Are you continuing something already started? no, or what exists: draft, dataset, code, reviews."),
    ("time", "What is the deadline, and what does it mean: a course end, a submission date, a defence?"),
]

def depth_for(weeks):
    for cap, tier, label, ex, bl, ab, sd in DEPTH:
        if cap is None or weeks <= cap:
            return {"tier": tier, "label": label, "weeks": weeks,
                    "experiments": ex, "baselines": bl, "ablations": ab, "seeds": sd}

def check_frame(p):
    problems = []
    f = p.get("frame") or {}
    if not isinstance(f, dict) or not f:
        problems.append("frame: missing. Run --interview first: field, question or area, purpose, team, data, deliverable, done.")
        return problems
    if is_blank(f.get("field")):
        problems.append("frame/field: no field. It decides which of the other questions matter.")
    for key, allowed in FRAME_CHOICES.items():
        v = f.get(key)
        if is_blank(v):
            problems.append("frame/%s: not answered. One of: %s." % (key, ", ".join(allowed)))
        elif str(v).strip().lower() not in allowed:
            problems.append("frame/%s: %r is not one of: %s." % (key, v, ", ".join(allowed)))
    sp = str(f.get("starting_point") or "").strip().lower()
    if sp == "question" and is_blank(f.get("question")):
        problems.append("frame/question: starting_point is question but no question is written down. The pipeline would skip ideation and reach the novelty check with nothing to check.")
    if sp == "area" and not is_blank(f.get("question")):
        problems.append("frame/question: starting_point is area but a question is written down. If it is a real question, set starting_point to question so ideation is skipped.")
    if str(f.get("team") or "").strip().lower() == "team" and is_blank(f.get("team_roles")):
        problems.append("frame/team_roles: team is set and nobody's role is written down.")
    cs = f.get("citation_style")
    if is_blank(cs):
        problems.append("frame/citation_style: not answered. Which style does the target require: venue, apa7, mla9, chicago-author-date, chicago-notes, ieee, vancouver, bst:PATH, or unset if no venue is chosen yet.")
    else:
        bad = citation_style_problem(cs)
        if bad:
            problems.append("frame/citation_style: %s" % bad)
    if is_blank(f.get("done")):
        problems.append("frame/done: no definition of done. One sentence in their words, or the project has no edge.")
    if is_blank(f.get("continuing")):
        problems.append("frame/continuing: not answered. 'no' is an answer; blank is not.")
    return problems

def route(p):
    f = p.get("frame") or {}
    t = p.get("time") or {}
    wl = weeks_left(t)
    d = depth_for(wl)
    sp = str(f.get("starting_point") or "").strip().lower()
    purpose = str(f.get("purpose") or "").strip().lower()
    data = str(f.get("data_status") or "").strip().lower()
    deliv = str(f.get("deliverable") or "").strip().lower()
    out = []
    out.append("Entry: skills/capability-profile (this file). Field: %s." % (f.get("field") or "not answered"))
    cs = citation_style_of(p)
    if cs and cs != "unset":
        out.append("Citation style: %s." % cs)
    elif cs == "unset":
        out.append("Citation style: not yet fixed. Legitimate until a venue is chosen; it has to be set before the writing stage, or the citation reviewer has nothing to check the form against.")
    out.append("")
    out.append("Branch: starting_point is %s" % (sp or "not answered"))
    if sp == "question":
        out.append("  Ideation is skipped. The question exists, so the next stage is the prior-art check.")
        out.append("  1. skills/check-originality and skills/novelty-duplication-advisory")
        out.append("  2. skills/literature-review, and skills/systematic-review if purpose is thesis or journal")
        out.append("  3. skills/research-gap-finder, to confirm the gap is still open")
    elif sp == "area":
        out.append("  Ideation runs first. There is no question to check yet.")
        out.append("  1. skills/interview-me, to turn the area into a structured spec")
        out.append("  2. skills/scientific-brainstorming, for candidate directions")
        out.append("  3. skills/hypothesis-generation, for the falsifiable claim")
        out.append("  4. skills/idea-posterior, then the prior-art check in the question branch")
    else:
        out.append("  Not answered. Run --interview: this one decides whether ideation runs at all.")
    out.append("")
    out.append("Depth: %.1f weeks left, tier %s (%s)" % (wl, d["tier"], d["label"]))
    out.append("  up to %s, %s, %s, %s" % (pl(d["experiments"], "experiment"), pl(d["baselines"], "baseline"),
                                            pl(d["ablations"], "ablation"), pl(d["seeds"], "seed")))
    if d["tier"] == "sprint":
        out.append("  one claim, one dataset, one comparison. The rest is named as future work, not attempted.")
    elif d["tier"] == "paper":
        out.append("  a claim with its baseline suite trimmed to what the argument needs.")
    elif d["tier"] == "full":
        out.append("  a claim, an ablation per component, a sensitivity analysis, a second dataset if it is usable.")
    else:
        out.append("  thesis shape: the above, a secondary question, cross-dataset generalisation.")
    out.append("")
    out.append("Then, in order:")
    n = 1
    if data in ("collect", "both"):
        out.append("  %d. skills/ethics-review, then skills/dataset-curation: the data has to be collected." % n); n += 1
    out.append("  %d. skills/metric-choice, then skills/experimental-design, then skills/preregister" % n); n += 1
    out.append("  %d. skills/data-leakage-audit, while it can still change the design" % n); n += 1
    out.append("  %d. skills/project-timeline, built from the tier above" % n); n += 1
    out.append("  %d. run, log, analyse: skills/experiment-tracking, skills/statistical-analysis, skills/interpret-results" % n); n += 1
    if "code" in deliv:
        out.append("  %d. skills/prepare-artifacts: the deliverable includes released code." % n); n += 1
    out.append("  %d. skills/scientific-writing, then the checkers, then skills/review-panel/01-panel" % n); n += 1
    if purpose == "competition":
        out.append("  %d. skills/parse-cfp: the competition rules and deadline are the constraint." % n); n += 1
    elif purpose in ("journal", "thesis", "preprint"):
        out.append("  %d. skills/select-venue and skills/parse-cfp" % n); n += 1
    if deliv in ("talk", "thesis"):
        out.append("  %d. skills/talk-builder for the talk, skills/rehearse-qa for the defence" % n); n += 1
    return out, d

def check_profile(p):
    problems, warnings = [], []
    if is_blank(p.get("project")):
        problems.append("project: no name. One line, so the profile is findable.")
    problems += check_frame(p)
    cs = citation_style_of(p)
    if cs == "unset":
        warnings.append("frame/citation_style: not yet fixed. That is legitimate before a venue is chosen; it becomes a blocker once the plan reaches the writing stage, because a reference list cannot be checked against a style nobody picked.")
    c = p.get("compute") or {}
    devices = c.get("devices") or []
    cloud = c.get("cloud") or {}
    if not devices and not num(cloud.get("gpu_hours_available")):
        warnings.append("compute: no device and no cloud hours. If the work needs compute at all, this is the first thing to fix.")
    for d in devices:
        n = d.get("name") or "?"
        if is_blank(d.get("name")): problems.append("compute: a device with no name. A device you cannot refer to is not in the profile.")
        if is_blank(d.get("kind")): problems.append("compute/%s: no model. 'a GPU' is not a capability." % n)
        if num(d.get("vram_gb")) <= 0: problems.append("compute/%s: no VRAM. This is what decides which models fit." % n)
        if num(d.get("count")) <= 0: problems.append("compute/%s: count is zero." % n)
        if num(d.get("hours_per_week")) <= 0: problems.append("compute/%s: no bookable hours per week. Hours it exists are not hours you can use." % n)
    if not is_blank(cloud.get("provider")) and num(cloud.get("budget_usd")) <= 0 and num(cloud.get("gpu_hours_available")) <= 0:
        warnings.append("compute/cloud: a provider is named but there is no budget and no hours.")
    for e in p.get("equipment") or []:
        n = e.get("name") or "?"
        if is_blank(e.get("name")): problems.append("equipment: an item with no name. Name the instrument.")
        if is_blank(e.get("access")): problems.append("equipment/%s: access unknown. own, shared, booked, external or none." % n)
        elif e.get("access") == "none": warnings.append("equipment/%s: access is none. It does not exist for this project." % n)
        elif num(e.get("hours_per_week")) <= 0: warnings.append("equipment/%s: access is %s but no hours per week." % (n, e.get("access")))
    for s in p.get("software") or []:
        n = s.get("name") or "?"
        if is_blank(s.get("name")): problems.append("software: an item with no name.")
        if is_blank(s.get("licence")): problems.append("software/%s: licence unknown. A licence you have not checked is a licence you may not have." % n)
        elif s.get("licence") == "none": warnings.append("software/%s: licence is none. It cannot be used in the study as written." % n)
        if num(s.get("seats"), 1) <= 0: problems.append("software/%s: zero seats." % n)
    for d in p.get("data") or []:
        n = d.get("name") or "?"
        if is_blank(d.get("name")): problems.append("data: a dataset with no name.")
        if is_blank(d.get("access")): problems.append("data/%s: access unknown. owned, licensed, public, restricted or none." % n)
        elif d.get("access") in ("none", "restricted") and is_blank(d.get("conditions")):
            problems.append("data/%s: access is %s and no condition is written down. Name the DUA, the IRB approval or the embargo." % (n, d.get("access")))
    for m in p.get("people") or []:
        n = m.get("name") or "?"
        if is_blank(m.get("name")): problems.append("people: a person with no name.")
        if num(m.get("hours_per_week")) <= 0: problems.append("people/%s: no hours per week." % n)
        if num(m.get("weeks")) <= 0: problems.append("people/%s: no weeks. Hours without weeks is not a budget." % n)
    mo = p.get("money") or {}
    if num(mo.get("total_usd")) <= 0: warnings.append("money: no total. If nothing is being spent, say so with 0 committed and a note.")
    if num(mo.get("committed_usd")) > num(mo.get("total_usd")):
        problems.append("money: committed exceeds total. That is already an overdraft.")
    t = p.get("time") or {}
    if num(t.get("hours_per_week_available")) <= 0: problems.append("time: no hours per week available. This is the constraint that decides the rest.")
    sd, dd = date(t.get("start")), date(t.get("deadline"))
    if not dd: problems.append("time: no deadline, or not YYYY-MM-DD. A project without a date has no size.")
    if sd and dd and sd > dd: problems.append("time: start is after the deadline.")
    return problems, warnings

def weeks_left(t, today=None):
    dd = date(t.get("deadline"))
    if not dd: return 0
    today = today or datetime.date.today()
    return max(0, (dd - today).days / 7.0)

PAPER_LIKE = ("paper", "paper+code", "paper+code+data", "thesis", "report")

def check_plan(p, plan):
    problems = []
    stage = str(plan.get("stage") or "").strip().lower()
    deliv = str(((p.get("frame") or {}).get("deliverable")) or "").strip().lower()
    cs = citation_style_of(p)
    if stage in WRITING_STAGES and deliv in PAPER_LIKE and (cs == "" or cs == "unset"):
        problems.append("frame/citation_style: the plan is at the %s stage and the citation style is still %s. A reference list cannot be checked against a style nobody chose: set venue, venue:NAME, apa7, mla9, chicago-author-date, chicago-notes, ieee, vancouver, or bst:PATH."
                        % (stage, "unset" if cs == "unset" else "unanswered"))
    req = plan.get("requires") or {}
    c = p.get("compute") or {}
    devices = c.get("devices") or []
    cloud = c.get("cloud") or {}
    t = p.get("time") or {}
    weeks = num(req.get("weeks")) or weeks_left(t)
    named = req.get("devices") or []
    pool = [d for d in devices if not named or d.get("name") in named]
    for n in named:
        if n not in [d.get("name") for d in devices]:
            problems.append("device %r is not in the profile. It does not exist for this project." % n)
    if named and not pool:
        problems.append("none of the named devices exist: %s" % ", ".join(named))
    if devices:
        biggest = max(devices, key=lambda d: num(d.get("vram_gb")))
        if num(req.get("vram_gb")) > num(biggest.get("vram_gb")):
            problems.append("needs %s GB of VRAM; the largest device is %s with %s GB." % (req.get("vram_gb"), biggest.get("name"), biggest.get("vram_gb")))
    elif num(req.get("vram_gb")):
        problems.append("needs %s GB of VRAM; the profile lists no device at all." % req.get("vram_gb"))
    cap = sum(num(d.get("hours_per_week")) * num(d.get("count"), 1) for d in pool) * weeks
    cap += num(cloud.get("gpu_hours_available"))
    if num(req.get("gpu_hours")) > cap:
        problems.append("needs %s GPU-hours; %.0f are available in %s weeks on %s." % (
            req.get("gpu_hours"), cap, ("%.1f" % weeks).rstrip("0").rstrip("."),
            ", ".join(d.get("name") for d in pool) or "nothing"))
    eq = {e.get("name"): e for e in (p.get("equipment") or [])}
    for n in req.get("equipment") or []:
        if n not in eq: problems.append("equipment %r is not in the profile." % n)
        elif eq[n].get("access") == "none": problems.append("equipment %r exists but access is none." % n)
    sw = {s.get("name"): s for s in (p.get("software") or [])}
    for n in req.get("software") or []:
        if n not in sw: problems.append("software %r is not in the profile." % n)
        elif sw[n].get("licence") == "none": problems.append("software %r has no licence." % n)
    dt = {d.get("name"): d for d in (p.get("data") or [])}
    for n in req.get("data") or []:
        if n not in dt: problems.append("dataset %r is not in the profile." % n)
        elif dt[n].get("access") in ("none", "restricted"):
            problems.append("dataset %r is %s: %s" % (n, dt[n].get("access"), dt[n].get("conditions") or "no condition recorded"))
    pp = {m.get("name"): m for m in (p.get("people") or [])}
    for want in req.get("people") or []:
        n, hours = want.get("name"), num(want.get("hours"))
        if n not in pp: problems.append("person %r is not in the profile." % n); continue
        avail = num(pp[n].get("hours_per_week")) * num(pp[n].get("weeks"))
        if hours > avail: problems.append("%s needs %s hours; %s are available." % (n, fmt(hours), fmt(avail)))
    mo = p.get("money") or {}
    remaining = num(mo.get("total_usd")) - num(mo.get("committed_usd"))
    if num(req.get("cost_usd")) > remaining:
        problems.append("needs $%s; $%s remains of the budget." % (fmt(num(req.get("cost_usd"))), fmt(remaining)))
    wl = weeks_left(t)
    if num(req.get("weeks")) > wl:
        problems.append("needs %s weeks; %s remain before the deadline." % (req.get("weeks"), fmt(wl)))
    d = depth_for(wl)
    scope = plan.get("scope") or {}
    for k in ("experiments", "baselines", "ablations", "seeds"):
        want = num(scope.get(k))
        if want > d[k]:
            problems.append("scope/%s: the plan asks for %s; a %s project allows %d (tier: %s, %s weeks left)." % (
                k, fmt(want), d["tier"], d[k], d["tier"], fmt(wl)))
    return problems

def minimal(p):
    c = p.get("compute") or {}; t = p.get("time") or {}; mo = p.get("money") or {}
    devices = c.get("devices") or []
    wl = weeks_left(t)
    cap = sum(num(d.get("hours_per_week")) * num(d.get("count"), 1) for d in devices) * wl + num((c.get("cloud") or {}).get("gpu_hours_available"))
    vram = max([num(d.get("vram_gb")) for d in devices] or [0])
    people = sum(num(m.get("hours_per_week")) * num(m.get("weeks")) for m in (p.get("people") or []))
    usable = [d.get("name") for d in (p.get("data") or []) if d.get("access") in ("owned", "licensed", "public")]
    d = depth_for(wl)
    print("The envelope, as written down")
    print("  GPU-hours before the deadline : %.0f" % cap)
    print("  largest single device VRAM    : %s GB" % (vram or "none"))
    print("  person-hours                  : %.0f" % people)
    print("  money remaining               : $%.0f" % (num(mo.get("total_usd")) - num(mo.get("committed_usd"))))
    print("  weeks left                    : %s" % fmt(wl))
    print("  datasets with legal access    : %s" % (", ".join(usable) or "none"))
    print("  tier from the time budget     : %s (%s)" % (d["tier"], d["label"]))
    print()
    print("The smallest study that still answers the question, in that tier")
    print("  1. One dataset from the legally usable list. Not two.")
    print("  2. One baseline you can reproduce, and one comparison. Up to %d baselines fit, %d do not." % (d["baselines"], d["baselines"] + 1))
    print("  3. %d seeds if the metric is noisy; one if it is deterministic, and say why." % d["seeds"])
    print("  4. The smallest model that fits the VRAM above, not the one in the related work.")
    print("  5. %d ablation%s, the one%s the claim depends on. The rest go in the limitations." % (
        d["ablations"], "" if d["ablations"] == 1 else "s", "" if d["ablations"] == 1 else "s"))
    print("  6. Budget half the GPU-hours the estimate says. The other half is debugging.")
    if d["tier"] == "sprint":
        print("  7. A sprint has no room for a second question. Write it down for the next project.")
    print()
    print("If that does not fit, shrink the claim, not the honesty: a narrower question answered")
    print("inside the envelope is a paper; a wide one that cannot run is a proposal.")

def _fixture(**frame):
    """A complete profile with one answer varied, so a self-test varies one thing at a time."""
    f = {"field": "x", "starting_point": "area", "question": "", "purpose": "journal", "team": "solo",
         "team_roles": "", "data_status": "exists", "deliverable": "paper", "done": "a paper",
         "continuing": "no", "citation_style": "apa7"}
    f.update(frame)
    return {"project": "t", "frame": f,
            "time": {"start": "2026-12-01", "deadline": "2027-03-01", "hours_per_week_available": 10},
            "money": {"total_usd": 0, "committed_usd": 0, "notes": "nothing spent"},
            "people": [{"name": "a", "role": "pi", "hours_per_week": 5, "weeks": 10}]}

def _has(items, *words):
    return any(all(w in x for w in words) for x in items)

def self_test():
    """The rules this file exists to enforce, each on a fixture. A blank style and an unset
    style are different answers, and a style that is unset is only fatal at the writing stage."""
    cases = []

    def case(name, fn):
        cases.append((name, fn))

    case("blank citation_style is a blocker", lambda: _has(check_profile(_fixture(citation_style=""))[0], "citation_style", "not answered"))
    case("blank citation_style raises no unset warning", lambda: not _has(check_profile(_fixture(citation_style=""))[1], "citation_style"))
    case("unset citation_style is not a blocker", lambda: not _has(check_profile(_fixture(citation_style="unset"))[0], "citation_style"))
    case("unset citation_style is a warning", lambda: _has(check_profile(_fixture(citation_style="unset"))[1], "citation_style", "not yet fixed"))
    case("unset blocks a plan at the write stage", lambda: _has(check_plan(_fixture(citation_style="unset"), {"stage": "write", "requires": {"weeks": 4}}), "citation_style", "still unset"))
    case("unset blocks a plan at the submit stage", lambda: _has(check_plan(_fixture(citation_style="unset"), {"stage": "submit", "requires": {"weeks": 4}}), "citation_style", "still unset"))
    case("unset does not block a plan at the design stage", lambda: not _has(check_plan(_fixture(citation_style="unset"), {"stage": "design", "requires": {"weeks": 4}}), "citation_style"))
    case("unset does not block a plan with no stage", lambda: not _has(check_plan(_fixture(citation_style="unset"), {"requires": {"weeks": 4}}), "citation_style"))
    case("unset does not block a talk at the write stage", lambda: not _has(check_plan(_fixture(citation_style="unset", deliverable="talk"), {"stage": "write", "requires": {"weeks": 4}}), "citation_style"))
    case("a fixed style passes the write stage", lambda: not _has(check_plan(_fixture(citation_style="apa7"), {"stage": "write", "requires": {"weeks": 4}}), "citation_style"))
    case("apa7 is accepted", lambda: not _has(check_profile(_fixture(citation_style="apa7"))[0], "citation_style"))
    case("chicago notes is accepted", lambda: not _has(check_profile(_fixture(citation_style="chicago-notes"))[0], "citation_style"))
    case("a bst path is accepted", lambda: not _has(check_profile(_fixture(citation_style="bst:refs/apa.bst"))[0], "citation_style"))
    case("a named venue is accepted", lambda: not _has(check_profile(_fixture(citation_style="venue:NeurIPS"))[0], "citation_style"))
    case("venue alone is accepted", lambda: not _has(check_profile(_fixture(citation_style="venue"))[0], "citation_style"))
    case("a prose style is rejected", lambda: _has(check_profile(_fixture(citation_style="APA 7"))[0], "citation_style", "not a citation style"))
    case("an unknown style is rejected", lambda: _has(check_profile(_fixture(citation_style="harvard"))[0], "citation_style", "not a citation style"))
    case("an empty bst path is rejected", lambda: _has(check_profile(_fixture(citation_style="bst:"))[0], "citation_style", "not a citation style"))
    case("a clean profile has no blockers", lambda: not check_profile(_fixture())[0])
    case("committed over total is a blocker", lambda: _has(check_profile({**_fixture(), "money": {"total_usd": 10, "committed_usd": 20}})[0], "committed exceeds total"))

    failed = 0
    for name, fn in cases:
        try:
            ok = bool(fn())
        except Exception as e:
            ok = False
            name = "%s (raised %s)" % (name, e)
        if not ok:
            failed += 1
            print("FAIL", name)
    print("%d/%d passed" % (len(cases) - failed, len(cases)))
    return 1 if failed else 0

def main():
    ap = argparse.ArgumentParser(description="Capability and constraint profile")
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--interview", action="store_true")
    ap.add_argument("--route", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--plan")
    ap.add_argument("--minimal", action="store_true")
    ap.add_argument("--template-plan", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--dir", default=".")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    cap = os.path.join(a.dir, "capabilities.yaml")
    if a.init:
        if os.path.exists(cap):
            sys.exit("capabilities.yaml already exists: edit it, or move it first")
        open(cap, "w").write(TEMPLATE)
        print("wrote", cap)
        print("Fill it in by asking. Run --check when the blanks are gone.")
        return 0
    if a.interview:
        print("The entry interview. Ask in order, one at a time, and write the answers under frame:")
        print("in capabilities.yaml. Do not guess: an unanswered question is a question, not a default.")
        for i, (k, q) in enumerate(INTERVIEW, 1):
            print("  %2d. %-15s %s" % (i, k + ":", q))
        print()
        print("Two answers change the pipeline itself: starting_point (a question skips ideation) and the")
        print("deadline (the weeks left set the depth tier). Run --route once they are written down.")
        return 0
    if a.template_plan:
        out = os.path.join(a.dir, "plan.yaml")
        if os.path.exists(out): sys.exit("plan.yaml already exists")
        open(out, "w").write(PLAN_TEMPLATE); print("wrote", out); return 0
    p = load(cap)
    if p is None:
        sys.exit("no capabilities.yaml in %s: run with --init" % a.dir)
    if a.route:
        lines, d = route(p)
        if a.json:
            print(json.dumps({"route": lines, "tier": d}, indent=1))
        else:
            for ln in lines: print(ln)
        return 0
    if a.check or (not a.plan and not a.minimal):
        problems, warnings = check_profile(p)
        if a.json:
            print(json.dumps({"problems": problems, "warnings": warnings}, indent=1))
        else:
            for w in warnings: print("WARN ", w)
            for pr in problems: print("BLOCK", pr)
            print("%d blockers, %d warnings" % (len(problems), len(warnings)))
        if problems: return 1
    if a.plan:
        plan = load(a.plan)
        if plan is None: sys.exit("no such plan file: %s" % a.plan)
        problems = check_plan(p, plan)
        if a.json: print(json.dumps({"plan": plan.get("name", ""), "problems": problems}, indent=1))
        else:
            for pr in problems: print("BLOCK", pr)
            print("%d unmet requirements" % len(problems))
        if problems: return 1
    if a.minimal:
        minimal(p)
    return 0

if __name__ == "__main__":
    sys.exit(main())
